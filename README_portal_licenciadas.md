# Franchisee Portal

A self-service web portal for franchisees to view their commercial conditions, track commissions, explore business opportunities, and submit requests — replacing ad-hoc communication through WhatsApp and email.

## The Problem

Franchisees had no centralized place to check their own commercial terms, see pending commissions, or formally request changes. All communication happened through informal channels, creating friction for both the franchisees and the internal operations team.

## The Solution

A FastAPI backend powering a franchisee-facing portal where each franchisee logs in and accesses their own data:

- **Commercial conditions** — their specific pricing rules and terms
- **Commission history** — what they've earned and what's pending payment
- **Opportunities** — business opportunities made available by the franchisor
- **Requests** — formal channel to submit and track requests
- **Commercial rules** — the rule set that governs their relationship

## Tech Stack

- **Python 3** / **FastAPI** — REST API backend
- **SQLAlchemy** + **PostgreSQL** — relational data with Alembic migrations
- **Alembic** — versioned schema migrations (3 migration files covering initial schema through phase 3 features)
- **JWT authentication** — franchisee login with secure token handling
- **Jinja2** — server-side HTML rendering

## Project Structure

```
app/
├── main.py               # App entry point
├── core/
│   ├── config.py         # Settings from environment
│   ├── database.py       # Session management
│   └── security.py       # JWT + password hashing
├── api/v1/
│   ├── auth.py           # Login endpoint
│   ├── licenciadas.py    # Franchisee management (admin)
│   ├── comissoes.py      # Commission data
│   ├── condicoes.py      # Commercial conditions
│   ├── oportunidades.py  # Opportunities listing
│   ├── regras.py         # Commercial rules
│   ├── solicitacoes.py   # Request submission and tracking
│   └── portal.py         # Portal-facing aggregated endpoints
├── models/               # SQLAlchemy models
└── alembic/
    └── versions/         # 001 schema, 002 commissions/opportunities, 003 rules/requests
```

## Key Features

- **Per-franchisee data isolation** — each franchisee sees only their own data
- **Versioned schema** — Alembic migrations track all schema evolution cleanly
- **Request workflow** — franchisees submit requests with status tracking (pending → in review → resolved)
- **Opportunity board** — internal team publishes opportunities; franchisees can view and respond
- **Audit log** — all data changes tracked for compliance

## Setup

```bash
pip install -r requirements.txt
```

Configure `.env`:

```env
DATABASE_URL=postgresql://user:password@host/dbname
SECRET_KEY=your-secret-key
```

Run migrations:

```bash
alembic upgrade head
```

Start the app:

```bash
uvicorn app.main:app --reload
```

## API Structure

All routes versioned under `/api/v1/`. Authentication via Bearer token — franchisee receives a JWT on login used for all subsequent requests.

## Requirements

- Python 3.10+
- PostgreSQL
- Alembic for migrations
