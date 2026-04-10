import sqlite3

from backend.config import DB_PATH


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with conn() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                collected_at TEXT NOT NULL,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                details TEXT NOT NULL,
                image_url TEXT,
                source_url TEXT NOT NULL
            )
            """
        )
        db.commit()


def replace_products(collected_at: str, products: list[dict]):
    with conn() as db:
        db.execute("DELETE FROM products")
        for product in products:
            db.execute(
                """
                INSERT INTO products (collected_at, title, summary, details, image_url, source_url)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    collected_at,
                    product["title"],
                    product["summary"],
                    product["details"],
                    product.get("image_url"),
                    product["source_url"],
                ),
            )
        db.commit()


def all_products():
    with conn() as db:
        rows = db.execute("SELECT * FROM products ORDER BY id ASC").fetchall()
    return [dict(row) for row in rows]


def get_product(product_id: int):
    with conn() as db:
        row = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    return dict(row) if row else None
