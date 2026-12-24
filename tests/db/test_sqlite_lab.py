"""Casos DB de integridad, consultas y transacciones (offline)."""
import sqlite3
import pytest
from db.lab import open_lab, checkout_simulated

pytestmark = pytest.mark.db

@pytest.fixture
def lab():
    conn = open_lab()
    try:
        yield conn
    finally:
        conn.close()

def scalar(conn, sql, args=()):
    return conn.execute(sql,args).fetchone()[0]

def test_foreign_keys_enabled(lab):
    assert scalar(lab,"PRAGMA foreign_keys") == 1

def test_seed_has_no_orphan_rows(lab):
    assert lab.execute("PRAGMA foreign_key_check").fetchall() == []

def test_catalog_availability(lab):
    assert lab.execute("SELECT sku FROM product WHERE stock=0").fetchall() == [("DRESS-01",)]

def test_join_cart_to_customers_and_catalog(lab):
    rows = lab.execute("SELECT p.sku,l.quantity,l.quantity*p.unit_price_cents "
                       "FROM cart_line l JOIN product p ON p.id=l.product_id "
                       "JOIN customer c ON c.id=l.customer_id WHERE c.id=? ORDER BY p.id",(1,)).fetchall()
    assert rows == [("TOP-01",2,100000),("TEE-01",1,40000)]

def test_group_by_completed_revenue_excludes_other_states(lab):
    rows = lab.execute("SELECT p.category,SUM(l.quantity*l.unit_price_cents) FROM order_line l "
                       "JOIN customer_order o ON o.id=l.order_id "
                       "JOIN product p ON p.id=l.product_id WHERE o.status='completed' "
                       "GROUP BY p.category ORDER BY p.category").fetchall()
    assert rows == [("Men",40000),("Women",90000)]

def test_order_view_totals(lab):
    assert lab.execute("SELECT id,total_cents FROM order_total ORDER BY id").fetchall() == [
        (1,130000),(2,60000),(3,80000)]

def test_insert_update_delete_cart(lab):
    with lab:
        lab.execute("INSERT INTO cart_line VALUES(?,?,?)",(3,1,1))
        assert scalar(lab,"SELECT quantity FROM cart_line WHERE customer_id=3") == 1
        lab.execute("UPDATE cart_line SET quantity=? WHERE customer_id=?",(2,3))
        assert scalar(lab,"SELECT quantity FROM cart_line WHERE customer_id=3") == 2
        lab.execute("DELETE FROM cart_line WHERE customer_id=?",(3,))
        assert scalar(lab,"SELECT COUNT(*) FROM cart_line WHERE customer_id=3") == 0

def test_duplicate_product_in_same_cart_rejected(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("INSERT INTO cart_line VALUES(?,?,?)",(1,1,1))

@pytest.mark.parametrize("quantity",[0,-1,100,1.5],ids=["zero","negative","too-high","fraction"])
def test_cart_quantity_constraint(lab,quantity):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("INSERT INTO cart_line VALUES(?,?,?)",(3,1,quantity))

@pytest.mark.parametrize("quantity",[1,99],ids=["lower-bound","upper-bound"])
def test_cart_quantity_boundaries(lab,quantity):
    with lab:
        lab.execute("INSERT INTO cart_line VALUES(?,?,?)",(3,1,quantity))
    assert scalar(lab,"SELECT quantity FROM cart_line WHERE customer_id=3") == quantity

def test_no_cart_for_nonexistent_customer(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("INSERT INTO cart_line VALUES(?,?,?)",(999,1,1))

def test_email_uniqueness_ignores_case(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("INSERT INTO customer(email,display_name) VALUES(?,?)",
                    ("ALPHA@example.invalid","Synthetic Duplicate"))

def test_product_price_cannot_be_negative(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("UPDATE product SET unit_price_cents=-1 WHERE id=1")

def test_product_stock_cannot_be_negative(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("UPDATE product SET stock=-1 WHERE id=1")

def test_invalid_order_status_rejected(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("UPDATE customer_order SET status='unknown' WHERE id=1")

def test_product_delete_restricted_by_cart_and_order(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("DELETE FROM product WHERE id=1")

def test_order_delete_cascades_local_lines(lab):
    with lab:
        lab.execute("DELETE FROM customer_order WHERE id=1")
    assert scalar(lab,"SELECT COUNT(*) FROM order_line WHERE order_id=1") == 0
    assert scalar(lab,"SELECT COUNT(*) FROM product") == 4

def test_checkout_simulated_updates_stock_and_order(lab):
    order = checkout_simulated(lab,1)
    assert scalar(lab,"SELECT total_cents FROM order_total WHERE id=?",(order,)) == 140000
    assert scalar(lab,"SELECT stock FROM product WHERE id=1") == 6
    assert scalar(lab,"SELECT stock FROM product WHERE id=2") == 9
    assert scalar(lab,"SELECT COUNT(*) FROM cart_line WHERE customer_id=1") == 0
    assert scalar(lab,"SELECT COUNT(*) FROM cart_line WHERE customer_id=2") == 1

def test_checkout_preserves_historical_price(lab):
    order = checkout_simulated(lab,1)
    with lab:
        lab.execute("UPDATE product SET unit_price_cents=999 WHERE id=1")
    assert scalar(lab,"SELECT total_cents FROM order_total WHERE id=?",(order,)) == 140000
    assert scalar(lab,"SELECT total_cents FROM order_total WHERE id=1") == 130000

def test_checkout_empty_cart_does_not_create_order(lab):
    before=scalar(lab,"SELECT COUNT(*) FROM customer_order")
    with pytest.raises(ValueError,match="Carrito vacío"):
        checkout_simulated(lab,3)
    assert scalar(lab,"SELECT COUNT(*) FROM customer_order") == before

def test_checkout_insufficient_stock_rolls_back_everything(lab):
    with lab:
        lab.execute("INSERT INTO cart_line VALUES(?,?,?)",(1,3,1))
    before = lab.execute("SELECT id,stock FROM product ORDER BY id").fetchall()
    orders = scalar(lab,"SELECT COUNT(*) FROM customer_order")
    cart = lab.execute("SELECT * FROM cart_line ORDER BY customer_id,product_id").fetchall()
    with pytest.raises(ValueError,match="Stock insuficiente"):
        checkout_simulated(lab,1)
    assert lab.execute("SELECT id,stock FROM product ORDER BY id").fetchall() == before
    assert scalar(lab,"SELECT COUNT(*) FROM customer_order") == orders
    assert lab.execute("SELECT * FROM cart_line ORDER BY customer_id,product_id").fetchall() == cart

def test_explicit_rollback_after_rejected_update(lab):
    with pytest.raises(sqlite3.IntegrityError), lab:
        lab.execute("UPDATE product SET stock=7 WHERE id=1")
        lab.execute("UPDATE product SET stock=-2 WHERE id=2")
    assert scalar(lab,"SELECT stock FROM product WHERE id=1") == 8

def test_existing_database_not_overwritten(tmp_path):
    p=tmp_path/"existing.sqlite"
    p.write_bytes(b"untouched")
    with pytest.raises(FileExistsError):
        open_lab(str(p))
    assert p.read_bytes() == b"untouched"
