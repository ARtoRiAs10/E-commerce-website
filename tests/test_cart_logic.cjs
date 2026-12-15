"use strict";
// TDD for pure cart logic (src/lib/cart.js) — also imported by the Node bench.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { addItem, setQty, cartTotalCents, formatMoney } = require("../src/lib/cart.js");
const A = { id: 1, name: "Salmon", price_cents: 1299 };
const B = { id: 2, name: "Bread", price_cents: 499 };
test("add merges quantities, totals in cents", () => {
  let items = addItem([], A, 2);
  items = addItem(items, A, 1);
  items = addItem(items, B, 1);
  assert.equal(items.length, 2);
  assert.equal(cartTotalCents(items), 1299 * 3 + 499);
  assert.equal(formatMoney(cartTotalCents(items)), "$43.96");
});
test("setQty 0 removes; invalid qty throws", () => {
  assert.equal(setQty([{ ...A, qty: 2 }], 1, 0).length, 0);
  assert.throws(() => addItem([], A, 0));
  assert.throws(() => addItem([], A, 1.5));
});
