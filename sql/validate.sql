-- Run only after the full collection against a freshly seeded local database.
SELECT 'DB-01 Order count = 1' AS check_name, COUNT(*) = 1 AS passed FROM orders
UNION ALL
SELECT 'DB-02 Order total = 1720000', COUNT(*) = 1 FROM orders WHERE total=1720000 AND status='PLACED'
UNION ALL
SELECT 'DB-03 Order lines match cart', COUNT(*) = 2 AND SUM(quantity*unit_price) = 1720000
  AND SUM(CASE WHEN (product_id=101 AND quantity=3 AND unit_price=490000) OR (product_id=102 AND quantity=1 AND unit_price=250000) THEN 1 ELSE 0 END) = 2 FROM order_items
UNION ALL
SELECT 'DB-04 Stock decremented correctly', COUNT(*) = 3 FROM products
  WHERE (id=101 AND stock=2) OR (id=102 AND stock=2) OR (id=103 AND stock=0)
UNION ALL
SELECT 'DB-05 Cart cleared', COUNT(*) = 0 FROM cart
UNION ALL
SELECT 'DB-06 No orphaned order lines', COUNT(*) = 0 FROM order_items i LEFT JOIN orders o ON i.order_id=o.id LEFT JOIN products p ON i.product_id=p.id WHERE o.id IS NULL OR p.id IS NULL;
