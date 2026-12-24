PRAGMA foreign_keys = ON;

CREATE TABLE customer (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    display_name TEXT NOT NULL CHECK(length(trim(display_name)) > 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE product (
    id INTEGER PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_price_cents INTEGER NOT NULL CHECK(typeof(unit_price_cents)='integer' AND unit_price_cents >= 0),
    stock INTEGER NOT NULL CHECK(typeof(stock)='integer' AND stock >= 0)
);
CREATE TABLE cart_line (
    customer_id INTEGER NOT NULL REFERENCES customer(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES product(id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL CHECK(typeof(quantity)='integer' AND quantity BETWEEN 1 AND 99),
    PRIMARY KEY (customer_id, product_id)
);
CREATE TABLE customer_order (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customer(id) ON DELETE RESTRICT,
    status TEXT NOT NULL CHECK(status IN ('pending','completed','cancelled')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE order_line (
    order_id INTEGER NOT NULL REFERENCES customer_order(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES product(id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL CHECK(typeof(quantity)='integer' AND quantity BETWEEN 1 AND 99),
    unit_price_cents INTEGER NOT NULL CHECK(typeof(unit_price_cents)='integer' AND unit_price_cents >= 0),
    PRIMARY KEY (order_id, product_id)
);
CREATE INDEX order_customer_idx ON customer_order(customer_id);
CREATE VIEW order_total AS
SELECT o.id, o.customer_id, o.status,
       COALESCE(SUM(l.quantity*l.unit_price_cents),0) AS total_cents
FROM customer_order AS o LEFT JOIN order_line AS l ON l.order_id=o.id
GROUP BY o.id, o.customer_id, o.status;
