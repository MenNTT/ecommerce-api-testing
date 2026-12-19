"""Generate the versioned collection and test cases from one source of truth."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
cases = []
def add(req, title, category, priority, method, path, status, assertion, expected, body=None, auth=False, setup=""):
    id = f"API-{len(cases)+1:02}"
    cases.append(dict(id=id, requirement=req, title=title, type=category, priority=priority, method=method, path=path,
                      status=status, assertion=assertion, expected=expected, body=body, auth=auth, setup=setup))

def error(code):
    return f"pm.expect(data.error).to.eql('{code}');"

add("R01","Valid login","Positive","High","POST","/auth/login",200,
    "pm.expect(data.token).to.be.a('string').and.not.empty; pm.environment.set('token', data.token);","Non-empty bearer token returned",{"email":"qa@example.test","password":"demo123"})
add("R01","Invalid password","Negative","High","POST","/auth/login",401,error("INVALID_CREDENTIALS"),"Invalid credentials rejected",{"email":"qa@example.test","password":"wrong"})
add("R01","Malformed login payload","Negative","Medium","POST","/auth/login",400,error("INVALID_BODY"),"Malformed JSON rejected","{")
add("R02","List products","Positive","High","GET","/products",200,"pm.expect(data.items.map(p => p.id)).to.eql([101,102,103]); data.items.forEach(p => { pm.expect(p.price).to.be.a('number'); pm.expect(p.stock).to.be.at.least(0); });","Three seeded products with valid prices and stock")
add("R02","Case-insensitive search","Positive","High","GET","/products?q=keyboard",200,"pm.expect(data.items.map(p => p.id)).to.eql([101]);","Only Mechanical Keyboard returned")
add("R02","Search with no results","Negative","Medium","GET","/products?q=not-found",200,"pm.expect(data.items).to.eql([]);","Empty results array")
add("R02","Existing product details","Positive","High","GET","/products/101",200,"pm.expect(data.id).to.eql(101); pm.expect(data.price).to.eql(490000); pm.expect(data.stock).to.eql(5);","Product ID, price and stock match fixture")
add("R02","Unknown product","Negative","Medium","GET","/products/999",404,error("PRODUCT_NOT_FOUND"),"Product not found")
add("R03","Unauthenticated cart","Negative","High","GET","/cart",401,error("UNAUTHORIZED"),"Access denied without bearer token")
add("R03","Initial empty cart","Positive","High","GET","/cart",200,"pm.expect(data.items).to.eql([]); pm.expect(data.total).to.eql(0);","No cart items; zero total",auth=True)
add("R03","Zero quantity","Boundary","High","PUT","/cart/items/101",400,error("INVALID_QUANTITY"),"Quantity 0 rejected",{"quantity":0},True)
add("R03","Negative quantity","Boundary","High","PUT","/cart/items/101",400,error("INVALID_QUANTITY"),"Quantity -1 rejected",{"quantity":-1},True)
add("R03","Non-integer quantity","Negative","Medium","PUT","/cart/items/101",400,error("INVALID_QUANTITY"),"Fractional quantity rejected",{"quantity":1.5},True)
add("R03","Quantity above stock","Boundary","High","PUT","/cart/items/101",409,error("INSUFFICIENT_STOCK"),"Quantity 6 rejected (stock 5)",{"quantity":6},True)
add("R03","Out-of-stock product","Boundary","High","PUT","/cart/items/103",409,error("INSUFFICIENT_STOCK"),"Quantity 1 rejected for stock 0",{"quantity":1},True)
add("R03","Unknown product in cart","Negative","Medium","PUT","/cart/items/999",404,error("PRODUCT_NOT_FOUND"),"Unknown product rejected",{"quantity":1},True)
add("R03","Invalid updates do not mutate cart","Negative","High","GET","/cart",200,"pm.expect(data.items).to.eql([]); pm.expect(data.total).to.eql(0);","Cart remains empty after invalid requests",auth=True)
add("R04","Checkout empty cart","Negative","High","POST","/checkout",409,error("EMPTY_CART"),"No empty order can be created",auth=True)
add("R03","Add maximum available quantity","Boundary","High","PUT","/cart/items/101",200,"pm.expect(data.items[0].quantity).to.eql(5); pm.expect(data.total).to.eql(2450000);","Quantity 5 accepted; total 2,450,000 VND",{"quantity":5},True)
add("R03","Update existing quantity","Positive","High","PUT","/cart/items/101",200,"pm.expect(data.items.length).to.eql(1); pm.expect(data.items[0].quantity).to.eql(3); pm.expect(data.total).to.eql(1470000);","Single item updated to quantity 3; total 1,470,000 VND",{"quantity":3},True)
add("R03","Add second product","Positive","High","PUT","/cart/items/102",200,"pm.expect(data.items.map(i=>i.product_id)).to.eql([101,102]); pm.expect(data.total).to.eql(1720000);","Two products and total 1,720,000 VND",{"quantity":1},True)
add("R04","Checkout requires authentication","Negative","High","POST","/checkout",401,error("UNAUTHORIZED"),"Unauthenticated checkout rejected")
add("R04","Successful checkout","Positive","High","POST","/checkout",201,"pm.expect(data.id).to.be.a('number'); pm.expect(data.status).to.eql('PLACED'); pm.expect(data.total).to.eql(1720000); pm.environment.set('orderId', data.id);","Order created with correct status and total",auth=True)
add("R04","Cart cleared after checkout","Positive","High","GET","/cart",200,"pm.expect(data.items).to.eql([]); pm.expect(data.total).to.eql(0);","Cart cleared; total zero",auth=True)
add("R04","Repeat checkout cannot duplicate order","Negative","High","POST","/checkout",409,error("EMPTY_CART"),"Empty-cart error on second checkout",auth=True)
add("R05","View created order","Positive","High","GET","/orders/{{orderId}}",200,"pm.expect(data.id).to.eql(Number(pm.environment.get('orderId'))); pm.expect(data.status).to.eql('PLACED'); pm.expect(data.total).to.eql(1720000); pm.expect(data.items).to.deep.eql([{product_id:101,quantity:3,unit_price:490000},{product_id:102,quantity:1,unit_price:250000}]);","Persisted lines, quantities, prices and total match checkout",auth=True)
add("R05","Unknown order","Negative","Medium","GET","/orders/999",404,error("ORDER_NOT_FOUND"),"Unknown order rejected",auth=True)
add("R05","Order requires authentication","Negative","High","GET","/orders/{{orderId}}",401,error("UNAUTHORIZED"),"Unauthenticated access denied")
add("R04","Keyboard stock after checkout","Positive","High","GET","/products/101",200,"pm.expect(data.stock).to.eql(2);","Stock reduced from 5 to 2 after purchase of 3")
add("R04","Mouse stock after checkout","Positive","High","GET","/products/102",200,"pm.expect(data.stock).to.eql(2);","Stock reduced from 3 to 2 after purchase of 1")

collection = {"info":{"name":"E-commerce API Testing — Local Demo","description":"Run all requests in sequence against a freshly initialized local demo API.","schema":"https://schema.getpostman.com/json/collection/v2.1.0/collection.json"}, "item":[]}
for case in cases:
    request = {"method":case["method"],"header": [{"key":"Accept","value":"application/json"}],
        "url": "{{baseUrl}}" + case["path"]}
    if case["auth"]:
        request["header"].append({"key":"Authorization","value":"Bearer {{token}}"})
    if case["body"] is not None:
        request["header"].append({"key":"Content-Type","value":"application/json"})
        request["body"] = {"mode":"raw","raw":case["body"] if isinstance(case["body"],str) else json.dumps(case["body"])}
    script = [
        f"pm.test('{case['id']} | HTTP {case['status']}', function () {{ pm.response.to.have.status({case['status']}); }});",
        f"pm.test('{case['id']} | JSON content type', function () {{ pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); }});",
        f"pm.test('{case['id']} | {case['title']}', function () {{",
        "  const data = pm.response.json();",
        "  " + case["assertion"],
        "});"
    ]
    collection["item"].append({"name":f"{case['id']} | {case['title']}","request":request,
        "event":[{"listen":"test","script":{"type":"text/javascript","exec":script}}]})
(root/"postman/ecommerce.collection.json").write_text(json.dumps(collection,indent=2)+"\n")
environment = {"name":"Local E-commerce Demo","values":[{"key":"baseUrl","value":"http://127.0.0.1:8080","enabled":True},{"key":"token","value":"","enabled":True},{"key":"orderId","value":"","enabled":True}],"_postman_variable_scope":"environment"}
(root/"postman/local.environment.json").write_text(json.dumps(environment,indent=2)+"\n")
with (root/"docs/test-cases.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["Test ID","Requirement ID","Test Scenario","Type","Priority","Method","Endpoint","Authentication","Test Data","Steps","Expected Status","Expected Result"])
    for c in cases:
        writer.writerow([c["id"],c["requirement"],c["title"],c["type"],c["priority"],c["method"],c["path"],"Bearer token" if c["auth"] else "None",
        json.dumps(c["body"],ensure_ascii=False) if c["body"] is not None else "",
        "Start clean; run previous cases in order; send request; verify status and response.",c["status"],c["expected"]])
