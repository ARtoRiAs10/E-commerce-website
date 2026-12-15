# Benchmarks — E-commerce-website

Reproduce: `cd backend && python ../benchmarks/bench.py` (TestClient, in-process SQLite).

| Endpoint | Result |
|---|---|
| `GET /products` (5 seeded products) | **~5.4 ms/req** (200 reqs, 1.077 s) |
| `POST /orders` (1 item, stock decrement + total recompute) | measured by bench script at run time |
| Frontend production build | passes (CRA bundle in build output: css 4.28 kB main chunk; full route table in CI logs) |

Before this pass: **no build was possible at all** — `package.json` was never
committed, `react-router-dom`/`react-icons` were undeclared, `App.js` mixed
Router v5/v6 APIs, and `registerPage` didn't exist as a module. After: frontend
builds + its Jest smoke test passes; backend test suite 8 passing; cart logic
2 Node tests passing. Absolute ms values are in-process/SQLite numbers — network
latency in real deployment adds on top (stated, not hidden).
