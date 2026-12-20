# THE LAST ALIBI — PLAYER ACCOUNTS, CASE HISTORY, SCORING & LEADERBOARD REPORT

**Date:** 2026-12-20  
**Persistence:** MongoDB (`the_last_alibi`) with explicit `persistence_mode` reporting (`"mongodb"` vs `"in_memory_fallback"`)  
**Authentication:** Argon2 (`argon2-cffi`) password hashing + signed `itsdangerous` HTTP-only cookies + double-submit `X-CSRF-Token`

---

## 1. Architecture Changes

### Backend Modules (`backend/accounts/`)
- `backend/accounts/auth_service.py`:
  - Argon2 password hashing (`hash_password`, `verify_password`). Plaintext passwords and hashes are never returned in API responses.
  - Signed expiring auth tokens (`AUTH_TOKEN_TTL_SECONDS`, default 7 days) with automatic cookie refresh when nearing expiry (`TOKEN_REFRESH_THRESHOLD_SECONDS`, default 24 hours).
  - HTTP-only `tla_auth_token` cookie (`SameSite=Lax`, `Secure` on HTTPS/proxy) + `tla_csrf_token` double-submit CSRF verification on state-changing requests.
  - Sliding-window rate limiter on `/api/auth/register` (`12/min`) and `/api/auth/login` (`8/min` per IP + identifier).
- `backend/accounts/scoring_engine.py`:
  - Deterministic server-side scoring formula:
    - Correct murderer ID: **40 pts**
    - Important (critical) evidence discovered: **up to 25 pts**
    - Correct motive ID: **15 pts**
    - Correct timeline explanation (cites genuine timeline times/anchors): **10 pts**
    - No hints bonus: **10 pts**
    - Base maximum: **100 pts**
    - Hint penalty: **5 pts/hint** (max **15 pts** deduction)
    - Difficulty multipliers: `easy: 1.0`, `medium: 1.5`, `hard: 2.0`
    - Incorrect accusation: **0 pts** (failed attempt recorded)
    - `Final Score = max(0, Base Score - Hint Penalty) × Difficulty Multiplier`
- `backend/accounts/player_service.py`:
  - Manages `users`, `player_profiles`, `case_attempts`, and `player_case_scores`.
  - **Idempotent finalization:** atomic `status: "in_progress" -> "solved" | "failed"` guard prevents duplicate completion requests from awarding points twice.
  - **Replay exploit prevention:** only the **best valid score** per `(user_id, case_id)` counts toward leaderboard points. Replays replace the previous best only when higher — scores are never summed.
  - **Global leaderboard:** computed strictly from legitimate completed records (no fake sample players), supporting `all_time`, `monthly`, and `weekly` filters, username search, pagination, and tie-breakers (`total_points` desc → `solved_cases` desc → `average_score` desc → `earliest_achieved_at` asc).

### Database Schema & Indexes (`backend/db/mongo_store.py`)
Added 4 MongoDB collections alongside existing collections:
- `users`: unique `user_id`, unique `email_lower`, unique `username_lower`
- `player_profiles`: unique `user_id`
- `case_attempts`: unique `attempt_id`, `(user_id, completed_at DESC)`, `(user_id, session_id)`
- `player_case_scores`: unique `(user_id, case_id)`

### Proxy & API Client (`server.ts`, `src/api.js`)
- `server.ts` forwards `Cookie`, `Authorization`, and `X-CSRF-Token` headers and relays `Set-Cookie` and `X-CSRF-Token` responses from Flask.
- `src/api.js` uses `credentials: "include"` and attaches `X-CSRF-Token` automatically from cookie.

### Frontend (`src/`)
- `src/components/AuthModal.jsx`: Login & Registration modal (username, email, password, confirm password, badge avatar selector).
- `src/components/PlayerHubModal.jsx`: 1938 noir Bureau Records hub with **Dashboard**, **My Profile**, **My Cases** (full history & score breakdown drilldown), and **Leaderboard** (top-3 podium, ranked table, current player highlight, search, pagination, time filters, honest empty state).
- `src/components/EndingScreen.jsx`: Shows final score, multiplier, replay previous best / delta points, and **Detective Dashboard** button.
- `src/components/Header.jsx`, `src/components/LandingScreen.jsx`, `src/App.jsx`: Added Sign In / username / Leaderboard navigation.

---

## 2. API Endpoints

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| `POST` | `/api/auth/register` | Public (rate-limited) | Register user (Argon2 hash) & set cookies |
| `POST` | `/api/auth/login` | Public (rate-limited) | Login with username/email & set cookies |
| `POST` | `/api/auth/logout` | Public | Clear auth & CSRF cookies |
| `GET` | `/api/auth/me` | Optional | Return current user, profile, rank & refresh cookie |
| `GET` | `/api/player/profile` | Required | Return server-computed profile stats |
| `PATCH` | `/api/player/profile` | Required + CSRF | Update allowed fields (`avatar`); ignores forged stats |
| `GET` | `/api/player/stats` | Required | Return authoritative detective stats |
| `GET` | `/api/player/cases` | Required | Return authenticated player's case history |
| `GET` | `/api/player/cases/<attempt_id>` | Required (owner only) | Return attempt summary & score breakdown |
| `POST` | `/api/player/cases/<attempt_id>/complete` | Required + CSRF (owner only) | Idempotent server-side completion & scoring |
| `GET` | `/api/leaderboard` | Public | Global leaderboard (`timeframe`, `search`, `page`, `limit`) |
| `GET` | `/api/leaderboard/me` | Required | Current player's standing for timeframe |

---

## 3. Verification & Test Results

- `python -m pytest tests/test_accounts_and_leaderboard.py tests/test_full_system.py -v` — verifies Argon2 hashing, duplicate email/username rejection, CSRF enforcement (`403`), unauthenticated rejection (`401`), ownership isolation (`403`), forged score/stats ignoring, exact scoring formula, replay best-score-only replacement, duplicate completion idempotency, login brute-force rate limiting (`429`), logout/login persistence, and leaderboard time/search filters.
- `python -m unittest test_dynamic_cases.py -v` — verifies all existing gameplay/AI endpoints remain intact.
- `npm run lint` & `npm run build` — passed with `0` errors.

---

## 4. Known Limitations
- **Cross-restart token signing:** Set a persistent `AUTH_SECRET_KEY` in `backend/.env` for production so signed cookies remain valid across backend restarts (otherwise an ephemeral CSPRNG secret is generated per process).
- **Local Deployment:** Currently running locally (`http://localhost:3000` + `http://127.0.0.1:5000`); not yet deployed to a cloud host.
- **Test Cleanup:** Automated tests clean up their temporary users from MongoDB at teardown so the live leaderboard contains zero synthetic/mock accounts.
