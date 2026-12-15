"use strict";
/* Pure cart logic — single source for totals; component state mirrors it.
   Prices are integer cents server-side; client totals are display-only. */
function addItem(items, product, qty = 1) {
  if (!Number.isInteger(qty) || qty < 1) throw new Error("qty must be a positive integer");
  const found = items.find((i) => i.id === product.id);
  if (found) return items.map((i) => (i.id === product.id ? { ...i, qty: i.qty + qty } : i));
  return [...items, { id: product.id, name: product.name, price_cents: product.price_cents, qty }];
}
function setQty(items, id, qty) {
  if (qty <= 0) return items.filter((i) => i.id !== id);
  return items.map((i) => (i.id === id ? { ...i, qty } : i));
}
function cartTotalCents(items) {
  return items.reduce((sum, i) => sum + i.price_cents * i.qty, 0);
}
function formatMoney(cents) {
  return "$" + (cents / 100).toFixed(2);
}
const api = { addItem, setQty, cartTotalCents, formatMoney };
if (typeof module !== "undefined" && module.exports) module.exports = api;
