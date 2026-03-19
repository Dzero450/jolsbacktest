# Implementation Plan - Additions for Demo

## What to Add to Implementation Plan

---

### Security (for Бауыржан)

1. **Rate limiting on `/login`** — add `slowapi` limits (e.g., 5 attempts per minute per IP)

2. **SECRET_KEY validation** — fail fast at startup if `SECRET_KEY` is missing or default value

3. **Token invalidation endpoint** — `POST /api/v1/private/auth/logout-all` to revoke all user sessions at once

4. **Logout revokes refresh token** — mark as revoked in DB, not just client-side deletion

---

### Demo Readiness (for Адульбек, Владимир)

5. **Seed admin account** — `INITIAL_ADMIN_EMAIL` + `INITIAL_ADMIN_PASSWORD` in env, created on startup

6. **Seed test users** — 2-3 users for demo (e.g., `test@test.com / test1234`)

7. **Seed data script** — `scripts/seed_users.py` or auto-seed on first run

8. **Health check with DB status** — `GET /health` returns `{ "status": "ok", "db": "connected" }`

---

### Config & Defaults (for Акназар)

9. **Document token expiry** — access token: 15 minutes, refresh token: 7 days. Add rationale.

10. **Add token expiry to config** — `ACCESS_TOKEN_EXPIRE_MINUTES`, `REFRESH_TOKEN_EXPIRE_DAYS` as env vars with defaults

11. **Add app name** — `APP_NAME`, `APP_VERSION` in settings for `/` endpoint

---

### API Completeness (for Руслан, Алишер)

12. **`GET /` root endpoint** — returns `{ "name": "app", "version": "1.0.0", "docs": "/docs" }`

13. **`POST /api/v1/private/auth/logout-all`** — revoke all refresh sessions for current user

14. **OpenAPI tags** — add tags to routers for clean docs: `auth`, `users`, `public`

---

### Testing (for Жансая)

15. **Test fixtures** — `tests/fixtures/` with user factory, token helpers, test client setup

16. **Seed data in tests** — conftest.py creates test users automatically

---

### Documentation

17. **README.md** — one page with:
    - How to run (`pip install`, `cp .env.example .env`, `uvicorn app.main:app --reload`)
    - API overview (endpoints table)
    - Example curl requests for register, login, refresh, me
    - Test command (`pytest`)

---

## Priority Order

| # | Item | Why |
|---|------|-----|
| 1 | Seed admin/test users | Demo won't work without data |
| 2 | Rate limiting on login | Security concern, jury will notice |
| 3 | Health check | Backend readiness signal |
| 4 | README with curl examples | How to demo without Postman |
| 5 | Token expiry config | Clear defaults with rationale |
| 6 | Root endpoint | Polish, not critical |
| 7 | Logout-all | Completeness |
| 8 | Test fixtures | Clean tests |
| 9 | OpenAPI tags | Cleaner docs |
