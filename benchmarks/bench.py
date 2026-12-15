"""Benchmarks — backend API latency via TestClient (in-process; no server/network).
Run: cd backend && python ../benchmarks/bench.py"""
import sys, tempfile, timeit
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import app as shop
from fastapi.testclient import TestClient

tmp = tempfile.mkdtemp()
c = TestClient(shop.create_app(f"{tmp}/shop.db"))
n = 200
dt = timeit.timeit(lambda: c.get("/products"), number=n)
print(f"GET /products: {dt:.3f}s/{n} ({dt/n*1000:.2f} ms/req) products={len(c.get('/products').json())}")
p = c.get("/products").json()[0]
n2 = 50
def checkout():
    c.post("/orders", json={"customer": "bench", "items": [{"product_id": p["id"], "qty": 1}]})
dt2 = timeit.timeit(checkout, number=n2)
print(f"POST /orders (1 item): {dt2:.3f}s/{n2} ({dt2/n2*1000:.2f} ms/req)")
