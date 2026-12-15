# AUDIT — E-commerce-website (SKILL.md Phase 0; Modules A+B)

Detected: **React storefront frontend only** (CRA-era components, static mock cart/checkout, no backend, no `package.json`) — and it could not build.

## Findings closed
- **P0 Unbuildable frontend**: missing `package.json`/lockfile (react, react-router-dom, react-icons all undeclared — `npm install` impossible from the repo as found). Added CRA package.json + lockfile.
- **P0 Broken routing**: `App.js` used v5 `component=` props inside v6 `<Routes>` and a bare `<Router>` (v6 requires BrowserRouter) → runtime/build failures. Migrated to v6 `element=` + `BrowserRouter`.
- **P1 Missing module**: `App.js` imports `./Component/registerPage` but the file was `registration_Form.js` → added re-export shim `registerPage.js`.
- **P1 Dead test**: default CRA `App.test.js` asserted "learn react" text that doesn't exist → replaced with a real render smoke test.
- **P1 No commerce backend**: cart/checkout were static HTML mocks with hard-coded prices ($549). Added FastAPI backend: seeded products, server-side price/stock recomputation at checkout (client totals never trusted), transactional stock decrement, 409 on oversell, admin-token product creation, security headers, CORS allowlist.
- **P2 Static cart logic untestable**: extracted pure `src/lib/cart.js` (add/setQty/total/format, integer cents) + `src/lib/api.js` client; Node tests pin the math.

## Honest limits
Frontend sections (banner/category/product displays) remain presentational mocks with local assets; wire `ProductSection`/cart UI to `src/lib/api.js` (`REACT_APP_API_URL`) for live catalogue data — the API contract is ready and tested. Auth pages are UI only (no credential backend) — do not collect real passwords until an auth service exists.

Gates: backend pytest 8 ✓ | node cart tests 2 ✓ | Jest smoke ✓ | CRA build ✓ | bench ✓
