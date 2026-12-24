from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent

def open_lab(path: str = ":memory:", *, seed: bool = True) -> sqlite3.Connection:
    """Crea un laboratorio nuevo; no usar con DB existente ni remota."""
    if path != ":memory:" and Path(path).exists():
        raise FileExistsError("El laboratorio se crea únicamente en un archivo nuevo")
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))
    if seed:
        conn.executescript((BASE / "seed.sql").read_text(encoding="utf-8"))
    return conn

def checkout_simulated(conn: sqlite3.Connection, customer_id: int) -> int:
    """Convierte carrito en orden local dentro de una única transacción.

    Valida stock y guarda el precio histórico. No integra pagos ni redes.
    """
    with conn:
        lines = conn.execute(
            "SELECT p.id,l.quantity,p.unit_price_cents FROM cart_line l "
            "JOIN product p ON p.id=l.product_id WHERE l.customer_id=? ORDER BY p.id",
            (customer_id,),
        ).fetchall()
        if not lines:
            raise ValueError("Carrito vacío")
        order_id = conn.execute(
            "INSERT INTO customer_order(customer_id,status) VALUES(?,'pending')",
            (customer_id,),
        ).lastrowid
        for product_id, quantity, unit_price in lines:
            changed = conn.execute(
                "UPDATE product SET stock=stock-? WHERE id=? AND stock>=?",
                (quantity, product_id, quantity),
            ).rowcount
            if changed != 1:
                raise ValueError("Stock insuficiente")
            conn.execute(
                "INSERT INTO order_line(order_id,product_id,quantity,unit_price_cents) "
                "VALUES(?,?,?,?)", (order_id, product_id, quantity, unit_price),
            )
        conn.execute("DELETE FROM cart_line WHERE customer_id=?", (customer_id,))
        return int(order_id)
