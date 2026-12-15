# E-commerce-website — React storefront + FastAPI checkout backend

A grocery-style storefront (hero, categories, product sections, deals, contact, newsletter) whose cart/checkout now run against a real API: seeded catalogue, **server-side price/stock verification at checkout** (the browser never sets the total), and transactional stock decrement.

## Quick start
```bash
docker compose up --build            # frontend :3000 · backend :8000/docs
# dev mode:
cd backend && pip install -r requirements.txt && uvicorn app:app --port 8000
cd .. && npm ci && npm start         # CRA dev server :3000 (REACT_APP_API_URL=http://localhost:8000)
```

## Tests & benchmarks
```bash
cd backend && python -m pytest tests -q          # 8 tests incl. BDD checkout scenarios
cd .. && node --test tests/test_cart_logic.cjs   # cart math
CI=true npm test -- --watchAll=false && npm run build
python benchmarks/bench.py                       # API latency (in-process)
```

## Benchmark results (measured — [BENCHMARKS.md](BENCHMARKS.md))
| Metric | Before | After |
|---|---|---|
| Frontend build | **impossible** (no package.json) | **passes** |
| `GET /products` | no API existed | **~5.4 ms/req** in-process |
| Tests | 1 dead CRA placeholder (failing) | **11 passing** (8 backend + 2 cart + 1 Jest smoke) |

## What improved — X improved Y by doing Z
| X (before) | Improved Y (after) | By doing Z |
|---|---|---|
| Unbuildable: missing package.json/deps, Router v5/v6 mix, missing registerPage module | Buildable, tested frontend | Added manifest+lockfile, migrated routes to v6 `element=`, shim module, real smoke test |
| Static mock cart with hard-coded $549 totals | Real checkout integrity | FastAPI `/orders` recomputes from DB prices, decrements stock in a transaction, 409 on oversell |
| Checkout page empty | Working order flow (API) | `POST /orders` + `src/lib/api.js` client + pure `src/lib/cart.js` totals in integer cents |
| No tests that pass | 11 passing across 3 suites | Backend pytest+BDD, Node cart tests, Jest render smoke |

## Architecture
```mermaid
flowchart LR
  FE["React storefront (CRA)<br/>src/lib/cart.js + api.js"] -->|"REACT_APP_API_URL"| BE["FastAPI backend/<br/>products · orders · stock"]
  BE --> DB[(SQLite<br/>seeded catalogue)]
```

## Deployment
`docker compose up --build` (frontend nginx :3000, backend :8000 with `/data` volume) — or split: frontend static hosting (any CDN, set `REACT_APP_API_URL`), backend Dockerfile on Render/Fly/Railway with `ADMIN_TOKEN` + `CORS_ORIGINS` set. Honest note: marketing sections are still presentational; wire them to `/products` via `src/lib/api.js` for a live catalogue (contract ready).

## Docs & license
[AUDIT.md](AUDIT.md) · [BENCHMARKS.md](BENCHMARKS.md) · [SECURITY.md](SECURITY.md) (OWASP) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
License: **GPL-3.0-or-later** (see [LICENSE](LICENSE)).
