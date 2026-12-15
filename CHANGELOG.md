# Changelog

## 1.1.0
- Made the frontend buildable for the first time: added missing `package.json`/lockfile (react 18, react-router-dom 6, react-icons), fixed Router v5→v6 usage, added `registerPage` shim, replaced the dead CRA placeholder test with a real smoke test.
- Added FastAPI backend (`backend/`): seeded catalogue, server-priced checkout with transactional stock decrement + oversell 409, admin-token product creation, SQLite persistence.
- Pure cart logic (`src/lib/cart.js`) + API client; tests: backend 8 (incl. BDD checkout scenarios), cart logic 2, Jest smoke 1. Docker compose (frontend nginx + backend), CI for both stacks, GPL-3.0-or-later.

## 1.0.0
- Static React storefront sections (banner/categories/products/deals/contact/newsletter/footer), mock cart/checkout pages.
