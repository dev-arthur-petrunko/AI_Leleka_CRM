<div align="center">

# 🦩 AI Leleka CRM

**Multi-tenant SaaS CRM for small business in Ukraine — sales, orders, delivery,
AI-powered inbox and analytics in one place.**

[![CI](https://github.com/dev-arthur-petrunko/AI_Leleka_CRM/actions/workflows/ci.yml/badge.svg)](https://github.com/dev-arthur-petrunko/AI_Leleka_CRM/actions/workflows/ci.yml)
![tests](https://img.shields.io/badge/tests-95%20passed%20%2B%204%20skipped-brightgreen)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

**English** | [🇺🇦 Українська](README.ua.md)

<img src="docs/screenshots/today-desktop.png" alt="AI Leleka CRM — Today screen" width="850">

</div>

---

## ✨ Why Leleka

| | |
|---|---|
| 📇 **Clients & deals** | Kanban with drag & drop, pipelines, tags, tasks with due dates and a daily *Today* dashboard |
| 📦 **Orders & delivery** | Orders, items, payments, shipments & returns, Nova Poshta tracking, sources (Prom, Rozetka, website, manual) |
| 📊 **Shop analytics** | Revenue by day **and by sales channel**, AOV, LTV, RFM, churn-risk list and forecast |
| 💬 **Unified inbox** | Telegram bot dialogs flow straight to the manager's inbox with reply templates |
| 🔔 **Smart notifications** | Bell with a server-side unread counter — badges go quiet once you read them |
| 🤖 **Automations & webhooks** | Signed inbound webhooks, trigger-based workflows, stuck-sync monitoring |
| 🔌 **Integrations** | Marketplace, Nova Poshta, fiscalization, AI analytics — credentials stored Fernet-encrypted |
| 💳 **Billing** | Per-seat tariffs, LiqPay/Mono invoices, paid features gated on the **API** (402), not just in UI |
| 🔐 **Security by default** | Tenant isolation on every query, RBAC, 2FA, rate limiting, audit trail, **Sign-In with Google** |
| 🎨 **Polished UI** | Light/dark (*Ранок / Вечір*) themes, mobile-first, smooth animations, `prefers-reduced-motion`, Ctrl+K palette |

## 📸 Screenshots

<table>
  <tr>
    <td align="center"><img src="docs/screenshots/today-dark.png" width="400" alt="Today — dark theme"><br><sub>Today · dark theme</sub></td>
    <td align="center"><img src="docs/screenshots/deals-kanban.png" width="400" alt="Deals kanban"><br><sub>Deals kanban</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/orders.png" width="400" alt="Orders"><br><sub>Orders</sub></td>
    <td align="center"><img src="docs/screenshots/clients.png" width="400" alt="Clients"><br><sub>Clients</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/analytics.png" width="400" alt="Analytics"><br><sub>Analytics · revenue & channels</sub></td>
    <td align="center"><img src="docs/screenshots/settings.png" width="400" alt="Settings"><br><sub>Settings & tariffs</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><img src="docs/screenshots/today-mobile.png" width="260" alt="Mobile"><br><sub>Mobile 390px</sub></td>
  </tr>
</table>

## 🛠 Tech stack

| Layer | Tech |
|---|---|
| **Backend** | FastAPI · Python 3.12 · SQLAlchemy · Alembic · Celery (worker + beat) |
| **Data** | PostgreSQL 16 · Redis 7 (queues, caches, notification inbox) |
| **Frontend** | React 18 · TypeScript · Vite · TanStack Query · Tailwind · Recharts |
| **Bot** | aiogram 3 (Telegram) |
| **Infra** | Docker Compose · Caddy (SPA/API routing by `Accept` header) · GitHub Actions CI |

## 🚀 Quick start

```bash
git clone https://github.com/dev-arthur-petrunko/AI_Leleka_CRM.git
cd AI_Leleka_CRM
cp backend/.env.example backend/.env
# set in .env: SECRET_KEY (openssl rand -hex 32) and CREDENTIALS_KEY (Fernet generate_key)
# optional: GOOGLE_CLIENT_ID (Google Cloud Console → OAuth client ID) enables Sign-In with Google
docker compose up --build
```

- **App:** http://localhost:8000 · **API docs:** http://localhost:8000/docs
- Without Docker: export the same env vars, then `uvicorn app.main:app --reload` from `backend/`.

## ✅ Tests & quality gates

```bash
# backend (in container, same env as CI)
docker compose exec -T -e DATABASE_URL=postgresql+psycopg2://leleka:leleka@db:5432/leleka_test \
  api python -m pytest -q          # 95 passed, 4 skipped
ruff check backend

# frontend
cd frontend && npm run build       # tsc + vite
node scripts/check-contrast.mjs    # 16/16 color pairs pass
python scripts/snapshots.py        # 24 UI regression screenshots
```

CI runs all of the above on every push — red never merges.

## 🌐 Production

`docker-compose.prod.yml`: DB/Redis without external ports, 2 uvicorn workers,
Celery worker + beat, Caddy in front. Backups: `scripts/backup.sh` (cron 03:00, 14 rotations).
Monitoring: optional `SENTRY_DSN`.

## 🔐 Security highlights

- **Tenant isolation**: every query against business tables carries `WHERE tenant_id = …` — enforced and tested.
- **Secrets**: default repo secrets are considered compromised; the app refuses to start without a strong `SECRET_KEY`.
- **Credentials**: integration keys are Fernet-encrypted at rest and never returned by the API.
- **RBAC**: writes for owner/admin/manager, integrations & tariffs for owner only (with audit).
- **Rate limiting**: 10/min on `/auth/login` and `/auth/google`, 60/min on `/auth/refresh`, Redis-backed with in-memory fallback.
- **Sign-In with Google**: ID tokens verified server-side (RS256 via Google JWKS, audience + issuer + `email_verified`), login only for confirmed emails — pre-registration hijack is blocked.
- **Hardened responses**: security headers (nosniff, frame-deny, HSTS, referrer policy), timing-equalized password login (no account enumeration by response time).
- **GDPR**: only anonymized data goes to AI providers; client data erasure endpoint included.

## 📚 Project docs

- [`docs/AGENT_PLAN.md`](docs/AGENT_PLAN.md) — roadmap, phases 0–8, agent rules
- [`docs/AGENT_PLAN_UI.md`](docs/AGENT_PLAN_UI.md) — UI phase
- [`docs/brand.md`](docs/brand.md) — brand & mascot (leleka 🦩)
- [`CLAUDE.md`](CLAUDE.md) — rules for AI agents working on this repo

---

<div align="center">
<sub>Built by <a href="https://github.com/dev-arthur-petrunko">Arthur Petrunko</a> · arthurpetrunko@gmail.com</sub>
</div>
