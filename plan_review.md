# Plan Review — FastAPI Public/Private Auth Backend

**Verdict: Solid architecture, but has security gaps, over-engineering traps, and missing test strategy details that will cost you time at a hackathon.**

Severity scale: 🔴 CRITICAL — 🟡 WARNING — 🔵 NIT

---

## 🔴 CRITICAL Issues

### 1. Token-family revocation is a time sink with no demo payoff

The plan specifies: "if a revoked refresh token is reused, revoke the full family" with `family_id` tracking and `hashed_jti` storage.

This is a production-grade token rotation scheme (RFC 6819 §5.2.2.3). For an MVP hackathon demo, you're adding:
- A `family_id` column and propagation logic across refresh cycles
- A hash-comparison step on every refresh call
- A "detect reuse → revoke family" branch that requires a separate repository method
- At least 2-3 dedicated tests just for family revocation

**Judges care that you *have* token revocation. They will not test replay attacks against your refresh endpoint.** Strip `family_id` down to a simple boolean `is_revoked` flag on the session. You can mention family-based revocation in your README as a "production roadmap" item — that scores the same points with 20% of the work.

### 2. `hashed_jti` adds complexity with zero hackathon value

Hashing the JTI before storing it is a defense against database leaks. Your database is an in-memory Python dict that dies on restart. There is no database to leak. Every minute spent on JTI hashing is a minute not spent on something a judge will actually see.

**Drop `hashed_jti`. Store the plain `jti`. Move on.**

### 3. Seeded demo user has a weak password that violates your own schema

The additions file suggests `test@test.com / test1234`. Your plan requires "min 8 chars, one uppercase, one digit." The password `test1234` has no uppercase letter. Your seed script will fail your own validation unless you either:
- Bypass validation during seeding (security smell), or
- Use passwords like `Test1234` (then document *that* in the README)

This will bite you during the live demo. Fix it in the plan now.

### 4. No test isolation strategy for the fake in-memory store

The plan says the fake DB is a "process-local singleton." Tests share state by default. Without an explicit reset mechanism between tests, test ordering will cause flaky failures. The plan mentions `conftest.py` and `tests/fixtures/` but never specifies:
- How the singleton store is cleared between tests
- Whether `httpx.AsyncClient` spins up per-test or per-module
- Whether seed data is applied per-test or once

**Add to plan:** a `clear_store()` method on the fake store, called via a pytest fixture with `autouse=True` at function scope, and a `create_app()` factory so each test gets a clean dependency graph.

### 5. No password hashing timing-attack mitigation specified

The plan says "bcrypt with per-password salt" for hashing, but doesn't address the login path for nonexistent users. If login returns `InvalidCredentialsError` immediately for unknown emails but runs bcrypt for known emails, the response time difference leaks which emails are registered. This is a classic enumeration vector, and a security-focused judge (Бауыржан) will likely know to check for it.

**Add to plan:** on failed email lookup, still run a dummy `bcrypt.checkpw()` against a throwaway hash before returning the error. One line of code, big credibility boost.

---

## 🟡 WARNINGS

### 6. `slowapi` rate limiting won't work correctly in tests

`slowapi` uses client IP for rate limiting. `httpx.AsyncClient` in test mode sends from `testclient` with a fixed IP. Your "login rate limiting triggers" test will either:
- Always trigger (if all test logins share IP and you don't reset the limiter), or
- Never trigger (if test requests bypass middleware)

**Add to plan:** a fixture that resets `slowapi`'s internal storage between test runs, or mock the rate limiter in tests and test the limiter config separately.

### 7. Correlation ID middleware is over-scope

Generating and propagating correlation IDs through middleware is a distributed tracing pattern. You have one service, zero external calls, and an in-memory store. This adds development time and test surface for something no judge will inspect in request headers. If you want request tracing, just add `request.state.request_id = uuid4()` in a one-line middleware and log it. Don't build full propagation infrastructure.

### 8. `user_agent` and `ip_address` on sessions — stored but never used

The plan stores `user_agent` and `ip_address` on refresh sessions but defines no endpoint that reads or displays this data. No `GET /sessions` endpoint exists. This is dead data that adds fields to your entity, schema, and seed fixtures for zero demo benefit. Either add a `GET /api/v1/private/auth/sessions` endpoint to actually show them, or drop the fields.

### 9. `PATCH /api/v1/private/users/me` has no defined scope

The plan lists this endpoint but doesn't specify which fields are updatable. Name? Email? Password? All three? Each has different validation. Email changes might need uniqueness checks. Password changes should require the current password. Without this defined, the implementer will either:
- Guess and implement inconsistently
- Implement everything and spend too long on it

**Add to plan:** explicitly list mutable fields (probably just `name` for an MVP) and defer email/password changes.

### 10. Missing `.env.example` in the file structure

The README section mentions `cp .env.example .env` but `.env.example` isn't listed in the project structure. This is a small miss but the kind of thing that breaks the "clone and run" experience during a demo.

### 11. `alembic/` placeholder is meaningless noise

You have no real database. An empty `alembic/` directory with nothing in it signals "we intended to use a database but didn't." To a judge, this looks like unfinished work, not forward-thinking architecture. Either drop it entirely or put a single `README.md` inside it explaining the migration plan. An empty folder is the worst option.

---

## 🔵 NITS

### 12. `app/__init__.py` exporting `app` creates circular import risk

If `app/__init__.py` imports the FastAPI instance from `app/main.py`, and `main.py` imports from `app/core/`, `app/api/`, etc., you're one wrong import away from a circular dependency. Safer to keep the app factory in `main.py` and never import from `__init__.py` internally.

### 13. OpenAPI tags list is incomplete

Plan says tags are `public`, `auth`, `users`. But `GET /` and `GET /health` don't fit any of those. Add a `system` or `meta` tag, or explicitly say those endpoints are untagged.

### 14. Test list doesn't cover `PATCH /users/me`

The test coverage list includes "users/me read/update works" but this is a single bullet for two operations. Separate them — `GET` and `PATCH` have different failure modes (especially if PATCH has field validation).

### 15. `ErrorResponse { code, message, details }` — `code` is ambiguous

Is `code` the HTTP status code (redundant with the response status), an application error code (like `AUTH_001`), or a string slug (like `invalid_credentials`)? Define this. Application-level string codes are most useful for frontend consumers.

---

## Testing Strategy Gaps (TDD Perspective)

The plan lists *what* to test but not *how* to write tests. For a hackathon team, the test approach matters more than the test list. Here's what's missing:

**No test-first workflow defined.** The plan should specify: write the test → see it fail → implement the minimal code → see it pass. Without this, the team will write code first and backfill tests (which always gets cut when time runs short).

**No test layers defined.** The plan conflates integration tests (hitting the API via `httpx.AsyncClient`) with unit tests (testing service logic directly). For TDD at speed:
- **Layer 1 — Repository tests:** Test fake store CRUD directly. Fast, no HTTP overhead.
- **Layer 2 — Service tests:** Test business logic with injected fake repositories. Catches auth logic bugs.
- **Layer 3 — API tests:** Test HTTP contracts (status codes, response shapes, auth headers). Catches routing/middleware bugs.

The plan only describes Layer 3. Layers 1 and 2 are where TDD delivers the most value during rapid development.

**No negative-test-first pattern.** The plan lists "register fails with weak password" but doesn't establish the principle: always write the rejection test before the happy path. This is especially important for auth — the error paths are where security lives.

**No shared assertion helpers.** When the plan says "validation errors use the same envelope," there should be a `assert_error_response(resp, expected_code, expected_status)` helper defined in `tests/fixtures/`. Without it, every test author will write their own assertion pattern and the test suite will be inconsistent.

---

## Priority Rebalancing for Hackathon

The additions file priority order is reasonable but the merged plan drifts toward over-engineering. Here's the adjusted build order I'd recommend:

| Order | What | Time Est. | Why |
|-------|------|-----------|-----|
| 1 | Fake store + repository interfaces + clear/reset | 1h | Everything depends on this |
| 2 | Auth service + bcrypt + register/login (test-first) | 2h | Core functionality |
| 3 | JWT issue/verify + access token middleware | 1.5h | Unlocks private routes |
| 4 | Refresh token (simple `is_revoked`, no family tracking) | 1h | Good enough for demo |
| 5 | Seed script + auto-seed on startup | 30m | Demo readiness |
| 6 | All private endpoints (me, logout, logout-all, PATCH) | 1.5h | Complete the API surface |
| 7 | Rate limiting on login | 30m | Security checkbox |
| 8 | Error envelope + exception handlers | 45m | Polish |
| 9 | README + .env.example + curl examples | 30m | Demo-ability |
| 10 | Remaining tests + fixtures cleanup | 1h | Coverage |

**Total: ~10 hours** — tight but doable for a hackathon team splitting work.

**Explicitly defer:** correlation ID propagation, `hashed_jti`, `family_id`, `user_agent`/`ip_address` storage, `alembic/` placeholder.

---

## Summary

The plan is architecturally sound — the layered separation (router → service → repository → entity → store) is clean and will genuinely help when swapping in a real DB later. The API surface design is sensible and the public/private split is the right call over RBAC for an MVP.

The main problems are scope creep into production patterns (token families, hashed JTIs, correlation IDs) that eat implementation time without impressing judges, and underspecified test infrastructure that will cause problems when the team actually sits down to write code. Tighten the scope, define the test isolation strategy, fix the password validation contradiction, and this plan is ready to build from.
