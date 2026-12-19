"""Local, synthetic e-commerce API for QA practice; not a production application."""
import argparse
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

TOKEN = "local-demo-token"
PRODUCTS = [(101, "Mechanical Keyboard", 490000, 5), (102, "Wireless Mouse", 250000, 3), (103, "USB Cable", 90000, 0)]

def init_db(path):
    with sqlite3.connect(path) as db:
        db.executescript("""
        DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS cart; DROP TABLE IF EXISTS products;
        CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL, stock INTEGER NOT NULL);
        CREATE TABLE cart(product_id INTEGER PRIMARY KEY REFERENCES products(id), quantity INTEGER NOT NULL CHECK(quantity > 0));
        CREATE TABLE orders(id INTEGER PRIMARY KEY, total INTEGER NOT NULL, status TEXT NOT NULL);
        CREATE TABLE order_items(order_id INTEGER REFERENCES orders(id), product_id INTEGER REFERENCES products(id),
             quantity INTEGER NOT NULL, unit_price INTEGER NOT NULL, PRIMARY KEY(order_id, product_id));
        """)
        db.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", PRODUCTS)

def rows(db, sql, params=()):
    return [dict(r) for r in db.execute(sql, params)]

def cart_data(db):
    items = rows(db, """SELECT p.id AS product_id, p.name, p.price AS unit_price, c.quantity,
      p.price*c.quantity AS subtotal FROM cart c JOIN products p ON p.id=c.product_id ORDER BY p.id""")
    return {"items": items, "total": sum(i["subtotal"] for i in items)}

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def error_json(self, status, error):
        self.send_json(status, {"error": error})

    def body(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            return data if isinstance(data, dict) else None
        except (ValueError, TypeError):
            return None

    def route(self):
        path = urlsplit(self.path)
        parts = path.path.strip("/").split("/")
        method = self.command
        if path.path == "/health" and method == "GET":
            return self.send_json(200, {"status": "ok"})
        if path.path == "/auth/login" and method == "POST":
            body = self.body()
            if body is None:
                return self.error_json(400, "INVALID_BODY")
            if body.get("email") == "qa@example.test" and body.get("password") == "demo123":
                return self.send_json(200, {"token": TOKEN})
            return self.error_json(401, "INVALID_CREDENTIALS")
        with sqlite3.connect(self.server.db_path) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            if parts[0] == "products" and method == "GET":
                if len(parts) == 1:
                    q = parse_qs(path.query).get("q", [""])[0]
                    products = rows(db, "SELECT * FROM products ORDER BY id")
                    if self.server.seed_defects:
                        found = [p for p in products if q in p["name"]]
                    else:
                        found = [p for p in products if q.casefold() in p["name"].casefold()]
                    return self.send_json(200, {"items": found})
                if len(parts) == 2:
                    found = rows(db, "SELECT * FROM products WHERE id=?", (parts[1],))
                    return self.send_json(200, found[0]) if found else self.error_json(404, "PRODUCT_NOT_FOUND")
            if parts[0] in ("cart", "orders", "checkout"):
                if self.headers.get("Authorization") != "Bearer " + TOKEN:
                    return self.error_json(401, "UNAUTHORIZED")
                if path.path == "/cart" and method == "GET":
                    return self.send_json(200, cart_data(db))
                if parts[:2] == ["cart", "items"] and len(parts) == 3 and method == "PUT":
                    product = rows(db, "SELECT * FROM products WHERE id=?", (parts[2],))
                    if not product:
                        return self.error_json(404, "PRODUCT_NOT_FOUND")
                    payload = self.body()
                    quantity = payload.get("quantity") if payload is not None else None
                    if type(quantity) is not int or quantity < 1:
                        return self.error_json(400, "INVALID_QUANTITY")
                    if quantity > product[0]["stock"]:
                        return self.error_json(409, "INSUFFICIENT_STOCK")
                    db.execute("INSERT INTO cart VALUES (?,?) ON CONFLICT(product_id) DO UPDATE SET quantity=excluded.quantity",
                               (product[0]["id"], quantity))
                    db.commit()
                    return self.send_json(200, cart_data(db))
                if path.path == "/checkout" and method == "POST":
                    cart = cart_data(db)
                    if not cart["items"]:
                        return self.error_json(409, "EMPTY_CART")
                    db.execute("BEGIN IMMEDIATE")
                    for item in cart["items"]:
                        current = db.execute("SELECT stock FROM products WHERE id=?", (item["product_id"],)).fetchone()
                        if current["stock"] < item["quantity"]:
                            db.rollback()
                            return self.error_json(409, "INSUFFICIENT_STOCK")
                    order_id = db.execute("INSERT INTO orders(total,status) VALUES (?,?)", (cart["total"], "PLACED")).lastrowid
                    for item in cart["items"]:
                        db.execute("INSERT INTO order_items VALUES (?,?,?,?)",
                                   (order_id, item["product_id"], item["quantity"], item["unit_price"]))
                        if not self.server.seed_defects:
                            db.execute("UPDATE products SET stock=stock-? WHERE id=?", (item["quantity"], item["product_id"]))
                    db.execute("DELETE FROM cart")
                    db.commit()
                    return self.send_json(201, {"id": order_id, "total": cart["total"], "status": "PLACED"})
                if parts[0] == "orders" and len(parts) == 2 and method == "GET":
                    order = rows(db, "SELECT * FROM orders WHERE id=?", (parts[1],))
                    if not order:
                        return self.error_json(404, "ORDER_NOT_FOUND")
                    order[0]["items"] = rows(db, "SELECT product_id, quantity, unit_price FROM order_items WHERE order_id=? ORDER BY product_id", (parts[1],))
                    return self.send_json(200, order[0])
        return self.error_json(404, "NOT_FOUND")

    do_GET = do_POST = do_PUT = route

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--db", default="demo.sqlite")
    parser.add_argument("--seed-defects", action="store_true")
    args = parser.parse_args()
    db_path = Path(args.db)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    init_db(db_path)
    server = HTTPServer(("127.0.0.1", args.port), Handler)
    server.db_path = str(db_path)
    server.seed_defects = args.seed_defects
    print(f"Demo API: http://127.0.0.1:{args.port} | seeded defects: {args.seed_defects}", flush=True)
    server.serve_forever()
