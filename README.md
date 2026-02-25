# Fieldtrix

Multi-tenant, hierarchical field sales management platform.

## Stack
- **Backend**: Python / Flask · Flask-JWT-Extended · SQLAlchemy · Flask-Bcrypt
- **Database**: PostgreSQL (local)
- **Frontend**: React 18 + Vite · React Router v6

---

## Project Structure

```
fieldtrix/
├── backend/
│   ├── app/
│   │   ├── __init__.py          # App factory + CLI commands
│   │   ├── config.py            # Config (dev / prod)
│   │   ├── extensions.py        # Shared extension instances
│   │   ├── models/              # SQLAlchemy ORM models
│   │   │   ├── organization.py
│   │   │   ├── role.py          # Role + Permission + RolePermission
│   │   │   ├── user.py
│   │   │   ├── refresh_token.py
│   │   │   └── audit_log.py
│   │   ├── routes/              # Blueprint route handlers
│   │   │   ├── auth.py          # /api/v1/auth/*
│   │   │   ├── users.py         # /api/v1/users/*
│   │   │   ├── organizations.py # /api/v1/organizations/*
│   │   │   ├── roles.py         # /api/v1/roles/*
│   │   │   └── audit.py         # /api/v1/audit/*
│   │   ├── middleware/
│   │   │   └── rbac.py          # @require_permission, @require_level decorators
│   │   └── utils/
│   │       ├── audit.py         # log_action() helper
│   │       └── responses.py     # success() / error() helpers
│   ├── migrations/
│   │   └── 001_initial_schema.sql
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
└── frontend/
    ├── src/
    │   ├── api/                 # Axios instance + per-resource helpers
    │   ├── context/AuthContext.jsx
    │   ├── components/
    │   │   ├── ProtectedRoute.jsx
    │   │   ├── RoleGuard.jsx    # Hides UI elements by permission / level
    │   │   └── Navbar.jsx
    │   └── pages/
    │       ├── Login.jsx
    │       ├── Dashboard.jsx
    │       ├── Users.jsx
    │       └── Audit.jsx
    ├── package.json
    └── vite.config.js
```

---

## Quick Start

### 1 — Database

```sql
-- In psql or pgAdmin, create the database:
CREATE DATABASE fieldtrix;

-- Then run the migration:
\i backend/migrations/001_initial_schema.sql
```

### 2 — Backend

```bash
cd backend

# Copy and fill .env
copy .env.example .env

# Create a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt

# Seed role permissions
flask --app run seed-permissions

# Bootstrap your first organisation + National Sales Head
flask --app run create-org "Acme Corp" "acme" admin@acme.com "StrongP@ss1"

# Start the dev server
flask --app run run
# API available at http://localhost:5000
```

### 3 — Frontend

```bash
cd frontend
npm install
npm run dev
# App available at http://localhost:5173
```

---

## Role Hierarchy

| Level | Role Name                  | Key Capabilities                          |
|-------|----------------------------|-------------------------------------------|
| 1     | National Sales Head        | Full access — all users, reports, audit, settings |
| 2     | Zonal Manager              | Manage users up to Regional level, audit  |
| 3     | Regional Manager           | Create/view users in region, view audit   |
| 4     | Area Sales Manager         | View team, reports                        |
| 5     | Territory Sales Officer    | Self-service only                         |

---

## Security Design

### Multi-tenancy
- Every business table carries `org_id`.
- `org_id` is **always taken from the JWT claims**, never from client input.
- PostgreSQL Row-Level Security (RLS) is enabled as a secondary defence layer.

### Authentication
- Passwords hashed with **bcrypt** (cost factor 12).
- Short-lived **access tokens** (15 min, HS256 JWT).
- **Refresh tokens** stored as SHA-256 hashes — revocable server-side.
- Axios interceptor performs a silent refresh on 401, then clears session.

### RBAC
| Decorator | Effect |
|---|---|
| `@require_active_user` | Any valid, active JWT |
| `@require_permission("x:y")` | Role must hold named permission |
| `@require_level(max_level=N)` | Role level must be ≤ N (higher authority) |

Frontend `<RoleGuard>` mirrors these checks — actions and menu items are **not rendered** (not hidden with CSS) for unauthorised users.

### Audit Log
CUD operations (Create / Update / Delete) are logged in `audit_logs` with:
- who (user_id, org_id)
- what (entity_type, entity_id)
- before/after state (old_data, new_data as JSONB)
- when, from where (ip_address, user_agent)

SELECT queries are intentionally **not** logged to avoid log pollution.

---

## API Reference (summary)

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/v1/auth/login` | — | Login, get tokens |
| POST | `/api/v1/auth/refresh` | Refresh JWT | New access token |
| POST | `/api/v1/auth/logout` | — | Revoke refresh token |
| GET  | `/api/v1/auth/me` | Access JWT | Current user + permissions |
| GET  | `/api/v1/users/` | L1–L5 | List visible users |
| POST | `/api/v1/users/` | `user:create` | Create user |
| PATCH| `/api/v1/users/:id` | `user:edit` | Update user |
| DELETE | `/api/v1/users/:id` | L1–L2 | Deactivate user |
| GET  | `/api/v1/roles/` | Any | List roles |
| GET  | `/api/v1/organizations/me` | Any | Current org |
| GET  | `/api/v1/audit/` | L1–L3 | Audit log |
