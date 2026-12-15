"""E-commerce API: products, cart-total recomputation, and checkout orders.

Trust model: prices/stock live server-side (SQLite). Checkout recomputes totals
from the DB and decrements stock transactionally — client-sent prices/totals
are never trusted. Product creation requires X-Admin-Token when configured.
"""
import os, sqlite3
from contextlib import contextmanager

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = os.getenv("DB_PATH", "./shop.db")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")

SEED = [
    ("Salmon Fillet 500g", "Fresh fish", 1299, 40),
    ("Sourdough Loaf", "Bakery", 499, 120),
    ("Cold-pressed Olive Oil", "Pantry", 1899, 25),
    ("Free-range Eggs x12", "Dairy & Eggs", 649, 200),
    ("Heirloom Tomatoes 1kg", "Produce", 399, 80),
]


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS products(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          category TEXT NOT NULL DEFAULT '', price_cents INTEGER NOT NULL CHECK(price_cents>=0),
          stock INTEGER NOT NULL CHECK(stock>=0));
        CREATE TABLE IF NOT EXISTS orders(
          id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT NOT NULL,
          total_cents INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'placed');
        CREATE TABLE IF NOT EXISTS order_items(
          order_id INTEGER NOT NULL REFERENCES orders(id), product_id INTEGER NOT NULL,
          qty INTEGER NOT NULL, unit_price_cents INTEGER NOT NULL);
        """)
        if c.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            c.executemany("INSERT INTO products(name,category,price_cents,stock) VALUES (?,?,?,?)", SEED)


def create_app(db_path=None):
    global DB_PATH
    if db_path: DB_PATH = db_path
    init_db()
    app = FastAPI(title="E-commerce API", version="1.0.0")
    origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type", "X-Admin-Token"])

    @app.middleware("http")
    async def headers(request, call_next):
        resp = await call_next(request)
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        return resp

    class ProductIn(BaseModel):
        name: str = Field(min_length=1, max_length=120)
        category: str = Field(default="", max_length=60)
        price_cents: int = Field(ge=0)
        stock: int = Field(ge=0)

    class OrderItemIn(BaseModel):
        product_id: int = Field(ge=1)
        qty: int = Field(ge=1, le=1000)

    class OrderIn(BaseModel):
        customer: str = Field(min_length=1, max_length=80)
        items: list[OrderItemIn] = Field(min_length=1, max_length=100)

    def require_admin(x_admin_token: str | None):
        if ADMIN_TOKEN and x_admin_token != ADMIN_TOKEN:
            raise HTTPException(401, "admin token required")

    @app.get("/health")
    def health(): return {"status": "healthy"}

    @app.get("/products")
    def list_products(category: str | None = None):
        with db() as c:
            q, args = "SELECT * FROM products", []
            if category: q += " WHERE category=?"; args.append(category)
            return [dict(r) for r in c.execute(q + " ORDER BY id", args)]

    @app.get("/products/{pid}")
    def get_product(pid: int):
        with db() as c:
            r = c.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            if not r: raise HTTPException(404, "product not found")
            return dict(r)

    @app.post("/products", status_code=201)
    def create_product(p: ProductIn, x_admin_token: str | None = Header(default=None)):
        require_admin(x_admin_token)
        with db() as c:
            cur = c.execute("INSERT INTO products(name,category,price_cents,stock) VALUES (?,?,?,?)",
                            (p.name, p.category, p.price_cents, p.stock))
            return {"id": cur.lastrowid, **p.model_dump()}

    @app.post("/orders", status_code=201)
    def place_order(order: OrderIn):
        with db() as c:
            total, lines = 0, []
            for item in order.items:
                row = c.execute("SELECT * FROM products WHERE id=?", (item.product_id,)).fetchone()
                if not row: raise HTTPException(404, f"product {item.product_id} not found")
                if row["stock"] < item.qty: raise HTTPException(409, f"insufficient stock for product {item.product_id}")
                total += row["price_cents"] * item.qty
                lines.append((item.product_id, item.qty, row["price_cents"]))
            for pid, qty, _ in lines:
                c.execute("UPDATE products SET stock = stock - ? WHERE id=?", (qty, pid))
            cur = c.execute("INSERT INTO orders(customer,total_cents) VALUES (?,?)", (order.customer, total))
            oid = cur.lastrowid
            c.executemany("INSERT INTO order_items(order_id,product_id,qty,unit_price_cents) VALUES (?,?,?,?)",
                          [(oid, pid, qty, price) for pid, qty, price in lines])
            return {"order_id": oid, "total_cents": total, "status": "placed", "items": len(lines)}

    return app


app = create_app()
