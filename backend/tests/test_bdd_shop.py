"""BDD scenarios mirroring tests/bdd/shop.feature (API-level, same fixture)."""
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, scenario, then, when

FEATURE = str(Path(__file__).resolve().parents[2] / "tests" / "bdd" / "shop.feature")


@pytest.fixture()
def state(client):
    return {"client": client}


@scenario(FEATURE, "Checkout decrements stock and recomputes total")
def test_checkout(): pass


@scenario(FEATURE, "Overselling is rejected")
def test_oversell(): pass


@given("products priced in cents with known stock")
def given_products(state):
    state["product"] = state["client"].get("/products").json()[0]


@given(parsers.parse("a product with stock {n:d}"))
def given_stock(state, n, client):
    r = client.post("/products", json={"name": f"Scarce-{n}", "category": "T", "price_cents": 100, "stock": n},
                    headers={"X-Admin-Token": "adm-test"})
    assert r.status_code == 201
    state["product"] = r.json()


@when(parsers.parse("I place an order for {qty:d} units of a {price:d}-cent product"))
def when_order(state, qty, price):
    p = state["product"]
    assert p["price_cents"] == price
    state["before"] = p["stock"]
    state["resp"] = state["client"].post("/orders", json={"customer": "BDD", "items": [{"product_id": p["id"], "qty": qty}]})


@when(parsers.parse("I order {qty:d} units"))
def when_order_n(state, qty):
    pid = state["product"]["id"]
    state["resp"] = state["client"].post("/orders", json={"customer": "BDD", "items": [{"product_id": pid, "qty": qty}]})


@then(parsers.parse("the order total is {total:d} cents"))
def then_total(state, total):
    assert state["resp"].json()["total_cents"] == total


@then("the product stock decreased by 2")
def then_stock(state):
    pid = state["product"]["id"]
    assert state["client"].get(f"/products/{pid}").json()["stock"] == state["before"] - 2


@then(parsers.parse("the API responds {code:d}"))
def then_code(state, code):
    assert state["resp"].status_code == code
