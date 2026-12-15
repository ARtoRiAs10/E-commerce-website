# Security & OWASP checklist

Report via GitHub Security Advisories. No payment data is collected/handled here.

| OWASP 2021 | Control |
|---|---|
| A01 Broken access control | Product creation guarded by `ADMIN_TOKEN` (X-Admin-Token) when set (401 tested); read endpoints are public catalogue data by design. |
| A03 Injection | All SQL parameterised (`?` placeholders); checkout recomputes prices/stock server-side — tampered client totals are ignored (tested). |
| A04 Insecure design / abuse | Stock checks (409 oversell), qty bounds (1–1000/item, ≤100 items), customer/name length caps via pydantic. |
| A05 Misconfiguration | CORS allowlist via env (default localhost:3000), nosniff/DENY headers, docs not disabled flag noted for prod hardening. |
| A02 Secrets | `ADMIN_TOKEN` + DB path via env only (`backend/.env.example`); never commit `.env`. |
| Frontend XSS | React escapes by default; no dangerouslySetInnerHTML added. Registration/login forms are UI-only (no credential storage) — flagged in AUDIT.md. |
