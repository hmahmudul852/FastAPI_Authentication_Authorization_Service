## Auth Service (FastAPI)

FastAPI-based authentication microservice with JWT access tokens, refresh tokens (HTTP-only cookies), role-based access control, PostgreSQL, and Docker support.

### Features

- **User registration**: `POST /auth/register`
- **Login** (access + refresh): `POST /auth/login`
- **Refresh token rotation**: `POST /auth/refresh`
- **Logout** (revoke refresh): `POST /auth/logout`
- **Current user**: `GET /auth/me`
- **RBAC-protected user listing**: `GET /users/` (admin only)
- **User detail**: `GET /users/{user_id}`
- **Health check**: `GET /health`

Interactive API docs are available at `/docs` (Swagger UI) and `/redoc`.

### How it works (high level)

- **Access tokens (JWT)**: short-lived JWT returned from `POST /auth/login` and `POST /auth/refresh`. Send it as `Authorization: Bearer <access_token>`.
- **Refresh tokens (JWT + rotation)**: long-lived JWT stored in an HTTP-only cookie named `refresh_token` (cookie path `/auth`).
  - `POST /auth/refresh` validates the refresh token against the database and **rotates it** (revokes the old refresh token record and issues a new one).
- **RBAC**: Users have roles (e.g., `user`, `admin`). Endpoints can require roles (e.g., `/users/` requires `admin`).
- **Persistence**: Users, roles, and refresh tokens are stored in PostgreSQL via async SQLAlchemy. Alembic is included for migrations.

### Configuration

Environment variables (commonly set via Docker or a local `.env` file):

- **`DATABASE_URL`**: e.g. `postgresql+asyncpg://auth_user:auth_password@db:5432/auth_db`
- **`JWT_SECRET_KEY`**: signing secret for JWTs (set a strong value in production)
- **`JWT_ALGORITHM`**: default `HS256`
- **`ACCESS_TOKEN_EXPIRE_MINUTES`**: default `15`
- **`REFRESH_TOKEN_EXPIRE_DAYS`**: default `7`
- **`CORS_ORIGINS`**: optional, comma-separated list (e.g. `http://localhost:3000`)
- **`COOKIE_SECURE`**: default `true` (set `false` for local HTTP testing)
- **`COOKIE_SAMESITE`**: default `lax`

### Running locally with Docker (recommended)

```bash
docker-compose up --build
```

The backend API will be available at `http://localhost:8000` and the React frontend at `http://localhost:5173`.

Default environment variables (set in `docker-compose.yml`):

- `DATABASE_URL=postgresql+asyncpg://auth_user:auth_password@db:5432/auth_db`
- `JWT_SECRET_KEY=supersecretkey`
- `JWT_ALGORITHM=HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES=15`
- `REFRESH_TOKEN_EXPIRE_DAYS=7`

### Database migrations (Alembic)

This repository includes Alembic and an initial migration under `alembic/versions/`.

- Run migrations against the database pointed to by `DATABASE_URL`:

```bash
python -m pip install -r requirements.txt
alembic upgrade head
```

### Running without Docker

1) Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2) Export env vars (example):

```bash
export DATABASE_URL="postgresql+asyncpg://auth_user:auth_password@localhost:5432/auth_db"
export JWT_SECRET_KEY="change-me"
export COOKIE_SECURE="false"
```

3) Run the API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Authentication usage

- **Login**: `POST /auth/login` returns an access token and sets the refresh cookie.
- **Call protected endpoints**: pass access token as a bearer token:

```bash
curl -H "Authorization: Bearer <access_token>" http://localhost:8000/auth/me
```

- **Refresh**: call `POST /auth/refresh` (your HTTP client must include cookies).
- **Logout**: `POST /auth/logout` revokes the current refresh token (if present) and clears the cookie.

### Frontend (React + Vite)

- Located in `frontend/`.
- React 18 + TypeScript, React Router v6, Axios, Tailwind CSS.
- Authentication:
  - Access token stored in memory (React context).
  - Refresh token stored in HTTP-only cookie managed by the backend.
  - Axios instance automatically attaches `Authorization: Bearer <token>` and refreshes on 401 using `/auth/refresh`.
- Pages:
  - `/login`, `/register`, `/dashboard`, `/profile`, `/admin` (admin-only).

#### Frontend dev server (without Docker)

```bash
cd frontend
npm install
npm run dev
```

By default it expects the backend at `http://localhost:8000` (override with `VITE_API_BASE_URL`).

### Testing

Tests use an isolated SQLite database via dependency overrides (no PostgreSQL required for unit/integration tests).

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

### Project layout

- **`app/main.py`**: FastAPI application entrypoint
- **`app/config.py`**: settings (Pydantic v2 via `pydantic-settings`)
- **`app/database.py`**: async SQLAlchemy engine/session
- **`app/models.py`**: ORM models (`User`, `Role`, `RefreshToken`)
- **`app/security.py`**: password hashing + JWT encode/decode
- **`app/dependencies.py`**: `get_current_user`, `require_roles`
- **`app/routers/auth.py`**: register/login/refresh/logout/me
- **`app/routers/users.py`**: user endpoints (admin-only list, `/users/me`)
- **`alembic/`**: migrations
- **`tests/`**: pytest suite for auth + RBAC flows
- **`frontend/`**: React 18 + Vite + TS frontend

### Quick run summary

1. **Full stack via Docker**:
   - `docker-compose up --build`
   - Open `http://localhost:5173` (frontend) and sign up / log in.
2. **Backend only**:
   - `python -m pip install -r requirements.txt`
   - `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
3. **Frontend only**:
   - `cd frontend && npm install && npm run dev`

