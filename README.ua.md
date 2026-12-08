<div align="center">

# 🦩 AI Leleka CRM

**Багатотенантний SaaS CRM для малого бізнесу України — продажі, замовлення,
доставка, AI-інбокс і аналітика в одному місці.**

[![CI](https://github.com/dev-arthur-petrunko/AI_Leleka_CRM/actions/workflows/ci.yml/badge.svg)](https://github.com/dev-arthur-petrunko/AI_Leleka_CRM/actions/workflows/ci.yml)
![tests](https://img.shields.io/badge/tests-95%20passed%20%2B%204%20skipped-brightgreen)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

[🇬🇧 English](README.md) | **Українська**

<img src="docs/screenshots/today-desktop.png" alt="AI Leleka CRM — екран «Сьогодні»" width="850">

</div>

---

## ✨ Що вміє Leleka

| | |
|---|---|
| 📇 **Клієнти та угоди** | Канбан із drag & drop, воронки, теги, задачі з дедлайнами та денний дашборд «Сьогодні» |
| 📦 **Замовлення та доставка** | Замовлення, позиції, оплати, відправлення й повернення, трекінг Нової Пошти, джерела (Prom, Rozetka, сайт, вручну) |
| 📊 **Аналітика магазину** | Виручка по днях **і по каналах продажів**, AOV, LTV, RFM, список ризику відтоку та прогноз |
| 💬 **Єдиний інбокс** | Діалоги з Telegram-бота потрапляють прямо до менеджера, з готовими шаблонами відповідей |
| 🔔 **Розумні сповіщення** | Дзвінок із серверним лічильником непрочитаних — бейдж зникає після прочитання |
| 🤖 **Автоматизація та вебхуки** | Підписані вебхуки, тригерні сценарії, моніторинг «завислої» синхронізації |
| 🔌 **Інтеграції** | Маркетплейс, Нова Пошта, фіскалізація, AI-аналітика — ключі зберігаються шифром Fernet |
| 💳 **Білінг** | Тарифи за місце, рахунки LiqPay/Mono, платні фічі гейтяться на **API** (402), а не лише в UI |
| 🔐 **Безпека за замовчуванням** | Ізоляція тенантів у кожному запиті, RBAC, 2FA, rate limiting, аудит-лог, **вхід через Google** |
| 🎨 **Доглянутий UI** | Теми світла/темна («Ранок / Вечір»), mobile-first, плавні анімації, `prefers-reduced-motion`, палітра Ctrl+K |

## 📸 Скриншоти

<table>
  <tr>
    <td align="center"><img src="docs/screenshots/today-dark.png" width="400" alt="Сьогодні — темна тема"><br><sub>Сьогодні · темна тема</sub></td>
    <td align="center"><img src="docs/screenshots/deals-kanban.png" width="400" alt="Канбанд угод"><br><sub>Канбан угод</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/orders.png" width="400" alt="Замовлення"><br><sub>Замовлення</sub></td>
    <td align="center"><img src="docs/screenshots/clients.png" width="400" alt="Клієнти"><br><sub>Клієнти</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/analytics.png" width="400" alt="Аналітика"><br><sub>Аналітика · виручка й канали</sub></td>
    <td align="center"><img src="docs/screenshots/settings.png" width="400" alt="Налаштування"><br><sub>Налаштування та тарифи</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><img src="docs/screenshots/today-mobile.png" width="260" alt="Мобільна версія"><br><sub>Мобільна версія 390px</sub></td>
  </tr>
</table>

## 🛠 Технології

| Шар | Стек |
|---|---|
| **Бекенд** | FastAPI · Python 3.12 · SQLAlchemy · Alembic · Celery (worker + beat) |
| **Дані** | PostgreSQL 16 · Redis 7 (черги, кеші, інбокс сповіщень) |
| **Фронтенд** | React 18 · TypeScript · Vite · TanStack Query · Tailwind · Recharts |
| **Бот** | aiogram 3 (Telegram) |
| **Інфра** | Docker Compose · Caddy (маршрутизація SPA/API за заголовком `Accept`) · GitHub Actions CI |

## 🚀 Швидкий старт

```bash
git clone https://github.com/dev-arthur-petrunko/AI_Leleka_CRM.git
cd AI_Leleka_CRM
cp backend/.env.example backend/.env
# у .env вказати: SECRET_KEY (openssl rand -hex 32) і CREDENTIALS_KEY (Fernet generate_key)
# опційно: GOOGLE_CLIENT_ID (Google Cloud Console → OAuth client ID) — вмикає вхід через Google
docker compose up --build
```

- **Застосунок:** http://localhost:8000 · **Документація API:** http://localhost:8000/docs
- Без Docker: ті самі змінні в env, далі `uvicorn app.main:app --reload` з `backend/`.

## ✅ Тести та якість

```bash
# бекенд (у контейнері, середовище як у CI)
docker compose exec -T -e DATABASE_URL=postgresql+psycopg2://leleka:leleka@db:5432/leleka_test \
  api python -m pytest -q          # 95 passed, 4 skipped
ruff check backend

# фронтенд
cd frontend && npm run build       # tsc + vite
node scripts/check-contrast.mjs    # 16/16 пар кольорів проходять
python scripts/snapshots.py        # 24 скриншоти для регресії UI
```

CI виконує всі перевірки на кожному пуші — червоний статус не мержиться.

## 🌐 Продакшн

`docker-compose.prod.yml`: БД/Redis без зовнішніх портів, 2 uvicorn-воркери,
Celery worker + beat, попереду Caddy. Бекапи: `scripts/backup.sh` (cron 03:00, ротація 14).
Моніторинг: опційний `SENTRY_DSN`.

## 🔐 Безпека — ключове

- **Ізоляція тенантів**: кожен запит до бізнес-таблиць має `WHERE tenant_id = …` — перевірено тестами.
- **Секрети**: дефолтні ключі з репозиторію вважаються скомпрометованими; застосунок не стартує без міцного `SECRET_KEY`.
- **Ключі інтеграцій**: шифруються Fernet і ніколи не повертаються через API.
- **RBAC**: запис — owner/admin/manager, інтеграції та тарифи — тільки owner (з аудитом).
- **Rate limiting**: 10/хв на `/auth/login` і `/auth/google`, 60/хв на `/auth/refresh`, Redis із фолбеком в пам'ять.
- **Вхід через Google**: ID-токени перевіряє сервер (RS256 через JWKS Google, audience + issuer + `email_verified`), вхід лише для підтвердженої пошти — атака «зайняти акаунт першим» закрита.
- **Загартовані відповіді**: security-заголовки (nosniff, frame-deny, HSTS, referrer), вирівнювання часу bcrypt у логіні (нема переліку акаунтів за часом).
- **GDPR**: до AI-провайдерів потрапляють лише знеособлені дані; є endpoint видалення даних клієнта.

## 📚 Документація проєкту

- [`docs/AGENT_PLAN.md`](docs/AGENT_PLAN.md) — дорожня карта, фази 0–8, правила агентів
- [`docs/AGENT_PLAN_UI.md`](docs/AGENT_PLAN_UI.md) — UI-фаза
- [`docs/brand.md`](docs/brand.md) — бренд і маскот (лелека 🦩)
- [`CLAUDE.md`](CLAUDE.md) — правила для AI-агентів, що працюють у репозиторії

---

<div align="center">
<sub>Створив <a href="https://github.com/dev-arthur-petrunko">Arthur Petrunko</a> · arthurpetrunko@gmail.com</sub>
</div>
