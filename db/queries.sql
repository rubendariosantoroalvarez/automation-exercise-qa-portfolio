-- SELECT: inventario no disponible.
SELECT sku,name FROM product WHERE stock=0 ORDER BY sku;
-- JOIN: contenido del carrito con precio actual.
SELECT c.display_name,p.sku,l.quantity,l.quantity*p.unit_price_cents AS subtotal_cents
FROM cart_line l JOIN customer c ON c.id=l.customer_id
JOIN product p ON p.id=l.product_id ORDER BY c.id,p.id;
-- GROUP BY: ventas completadas por categoría.
SELECT p.category,SUM(l.quantity*l.unit_price_cents) AS revenue_cents
FROM customer_order o JOIN order_line l ON l.order_id=o.id
JOIN product p ON p.id=l.product_id WHERE o.status='completed'
GROUP BY p.category ORDER BY p.category;
-- INSERT/UPDATE/DELETE: cambios transaccionales sólo laboratorio.
BEGIN;
INSERT INTO cart_line(customer_id,product_id,quantity) VALUES(3,1,1);
UPDATE cart_line SET quantity=2 WHERE customer_id=3 AND product_id=1;
DELETE FROM cart_line WHERE customer_id=3 AND product_id=1;
ROLLBACK;
-- Integridad: debe devolver cero filas.
PRAGMA foreign_key_check;
