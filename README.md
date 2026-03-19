# Jolserik Auth Backend

Async FastAPI backend scaffold with public, user, and admin endpoints, JWT authentication, role-based guards, and a fake in-memory database.

## Run

```bash
python -m pip install -e .[dev]
copy .env.example .env
uvicorn app.main:app --reload
```

## Test

```bash
python -m pytest
```

## Endpoints

| Group | Endpoint |
|---|---|
| system | `GET /` |
| system | `GET /health` |
| public auth | `POST /api/v1/public/auth/register` |
| public auth | `POST /api/v1/public/auth/login` |
| public auth | `POST /api/v1/public/auth/refresh` |
| user auth | `GET /api/v1/user/auth/me` |
| user auth | `POST /api/v1/user/auth/logout` |
| user auth | `POST /api/v1/user/auth/logout-all` |
| user auth | `GET /api/v1/user/auth/sessions` |
| user | `GET /api/v1/user/profile` |
| user | `PATCH /api/v1/user/profile` |
| admin | `GET /api/v1/admin/users` |
| admin | `GET /api/v1/admin/users/{user_id}` |
| admin | `POST /api/v1/admin/users` |
| admin | `PATCH /api/v1/admin/users/{user_id}` |
| admin | `PATCH /api/v1/admin/users/{user_id}/role` |
| admin | `PATCH /api/v1/admin/users/{user_id}/deactivate` |

## Curl Examples

```bash
curl -X POST http://127.0.0.1:8000/api/v1/public/auth/register -H "Content-Type: application/json" -d "{\"email\":\"user@example.com\",\"full_name\":\"Test User\",\"password\":\"Password1\"}"
```

```bash
curl -X POST http://127.0.0.1:8000/api/v1/public/auth/login -H "Content-Type: application/json" -d "{\"email\":\"admin@example.com\",\"password\":\"Admin1234\"}"
```

```bash
curl -X POST http://127.0.0.1:8000/api/v1/public/auth/refresh -H "Content-Type: application/json" -d "{\"refresh_token\":\"<refresh-token>\"}"
```

```bash
curl http://127.0.0.1:8000/api/v1/user/auth/me -H "Authorization: Bearer <access-token>"
```

## Notes

- Access token expiry defaults to `15` minutes.
- Refresh token expiry defaults to `7` days.
- The fake DB resets on process restart.
- More advanced RBAC and real database persistence are intentionally deferred.
