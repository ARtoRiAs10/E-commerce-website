import pytest
from fastapi.testclient import TestClient

import app as shop



def test_health_and_seed_products(client):
    assert client.get("/health").json()["status"] == "healthy"
    products = client.get("/products").json()
    assert len(products) == 5 and client.get("/products?category=Bakery").json()[0]["name"] == "Sourdough Loaf"


def test_checkout_recomputes_total_and_decrements_stock(client):
    p = client.get("/products").json()[0]
    r = client.post("/orders", json={"customer": "Ada", "items": [{"product_id": p["id"], "qty": 2}]})
    assert r.status_code == 201
    assert r.json()["total_cents"] == p["price_cents"] * 2
    assert client.get(f"/products/{p['id']}").json()["stock"] == p["stock"] - 2


def test_oversell_rejected_409(client):
    p = client.get("/products").json()[0]
    r = client.post("/orders", json={"customer": "Ada", "items": [{"product_id": p["id"], "qty": p["stock"] + 1}]})
    assert r.status_code == 409


def test_unknown_product_404_and_validation_422(client):
    assert client.post("/orders", json={"customer": "A", "items": [{"product_id": 9999, "qty": 1}]}).status_code == 404
    assert client.post("/orders", json={"customer": "", "items": []}).status_code == 422


def test_admin_token_guards_product_creation(client):
    body = {"name": "New", "category": "X", "price_cents": 100, "stock": 1}
    assert client.post("/products", json=body).status_code == 401
    assert client.post("/products", json=body, headers={"X-Admin-Token": "adm-test"}).status_code == 201


def test_security_headers_present(client):
    assert client.get("/health").headers["x-content-type-options"] == "nosniff"
