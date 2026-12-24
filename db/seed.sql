INSERT INTO customer(id,email,display_name) VALUES
 (1,'alpha@example.invalid','Synthetic Alpha'),
 (2,'beta@example.invalid','Synthetic Beta'),
 (3,'gamma@example.invalid','Synthetic Gamma');
INSERT INTO product(id,sku,name,category,unit_price_cents,stock) VALUES
 (1,'TOP-01','Practice Top','Women',50000,8),
 (2,'TEE-01','Practice T-shirt','Men',40000,10),
 (3,'DRESS-01','Practice Dress','Women',100000,0),
 (4,'SHIRT-01','Practice Shirt','Kids',60000,3);
INSERT INTO cart_line(customer_id,product_id,quantity) VALUES (1,1,2),(1,2,1),(2,4,1);
INSERT INTO customer_order(id,customer_id,status) VALUES
 (1,1,'completed'),(2,2,'pending'),(3,1,'cancelled');
INSERT INTO order_line(order_id,product_id,quantity,unit_price_cents) VALUES
 (1,1,2,45000),(1,2,1,40000),(2,4,1,60000),(3,2,2,40000);
