# Contributing

```bash
# backend
cd backend && pip install -r requirements.txt -r requirements-dev.txt && python -m pytest tests -q
# frontend
npm ci && node --test tests/test_cart_logic.cjs && CI=true npm test -- --watchAll=false && npm run build
# full stack
docker compose up --build   # frontend :3000, backend :8000/docs
```

Money rules: integer cents everywhere; totals only ever recomputed server-side. GPL-3.0-or-later.
