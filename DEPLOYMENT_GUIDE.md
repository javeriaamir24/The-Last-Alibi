# The Last Alibi — Live Deployment Guide (Render + MongoDB Atlas)

## 1. Production Architecture
**The Last Alibi** deploys as two coordinated Render Web Services from `https://github.com/javeriaamir24/The-Last-Alibi` (`final` branch) backed by MongoDB Atlas:

1. **Main Web Service (`the-last-alibi-web`, Root: `/`)**
   - Serves the compiled React + Vite SPA from `dist/`.
   - Runs Express (`tsx server.ts`) bound to `0.0.0.0:$PORT`.
   - Proxies all `/api/*` requests (including cookies, `X-CSRF-Token`, `X-Session-ID`, `X-Case-ID`, `X-Admin-Key`, and `X-Forwarded-Proto`) to `FLASK_BACKEND_URL`.
   - Because browser requests hit `/api/*` on the same origin, authentication and CSRF cookies are first-party HTTPS cookies.
2. **Flask Backend Service (`the-last-alibi-api`, Root: `backend/`)**
   - Runs Gunicorn (`gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120 app:app`).
   - Hosts case generation, Groq AI storytelling/interrogation, Scikit-learn ML pattern classification, RAG retrieval, mystery validation, Argon2 authentication, scoring, and leaderboard APIs.
3. **Database (MongoDB Atlas)**
   - Connected via `MONGO_URI` and `MONGO_DB_NAME=the_last_alibi`.
   - With `REQUIRE_MONGO=true`, the backend fails fast if Atlas is unreachable instead of silently falling back to in-memory storage.

---

## 2. MongoDB Atlas Setup
1. Log in to **MongoDB Atlas** and create a free **M0** cluster.
2. Under **Database Access**, create a database user with **Read and write to any database** permissions.
3. Under **Network Access**, add `0.0.0.0/0` (required for Render dynamic outbound IPs).
4. Click **Connect -> Drivers -> Python** and copy the SRV connection string:
   ```
   mongodb+srv://<username>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
   ```
5. Set that connection string as `MONGO_URI` on the Flask Render service.

---

## 3. Render Service Configuration

### Option A: One-Click Blueprint (`render.yaml`)
The repository includes [render.yaml](file:///c:/Users/Admin/Desktop/the-last-alibi/render.yaml). In Render Dashboard:
1. Click **New -> Blueprint** and connect `javeriaamir24/The-Last-Alibi` (`final` branch).
2. Enter the prompted secret values (`MONGO_URI`, `GROQ_API_KEY`, `CORS_ORIGINS`).
3. Render automatically generates `AUTH_SECRET_KEY` and `ADMIN_API_KEY` and links `FLASK_BACKEND_URL` from `the-last-alibi-api`.

### Option B: Manual Two-Service Setup

#### Service 1: Flask Backend (`the-last-alibi-api`) — Deploy First
- **Repository:** `javeriaamir24/The-Last-Alibi`
- **Branch:** `final`
- **Root Directory:** `backend`
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120 app:app`
- **Health Check Path:** `/api/health`

#### Service 2: Main Web Application (`the-last-alibi-web`) — Deploy Second
- **Repository:** `javeriaamir24/The-Last-Alibi`
- **Branch:** `final`
- **Root Directory:** `/` (blank)
- **Runtime:** Node
- **Build Command:** `npm install && npm run build`
- **Start Command:** `npm start`
- **Health Check Path:** `/healthz`

---

## 4. Environment Variable Checklist

### Flask Backend (`the-last-alibi-api`)
| Variable | Required | Value / Notes |
|---|---|---|
| `MONGO_URI` | Yes | MongoDB Atlas SRV connection string |
| `MONGO_DB_NAME` | Yes | `the_last_alibi` |
| `REQUIRE_MONGO` | Yes | `true` (prevents silent in-memory fallback) |
| `MONGO_TIMEOUT_MS` | Recommended | `5000` |
| `AUTH_SECRET_KEY` | Yes | Random 64+ char secret (never commit) |
| `ADMIN_API_KEY` | Yes | Random 32+ char secret for `/api/admin/*` |
| `COOKIE_SECURE` | Yes | `true` (HTTPS cookies in production) |
| `GROQ_API_KEY` | Yes | Free-tier Groq API key (`https://console.groq.com`) |
| `GROQ_MODEL` | Recommended | `llama-3.3-70b-versatile` |
| `CORS_ORIGINS` | Recommended | `https://<your-web-service>.onrender.com` |

### Node / Express Web (`the-last-alibi-web`)
| Variable | Required | Value / Notes |
|---|---|---|
| `NODE_ENV` | Yes | `production` |
| `FLASK_BACKEND_URL` | Yes | Public URL of `the-last-alibi-api` (e.g. `https://the-last-alibi-api.onrender.com`) |
| `FLASK_PROXY_TIMEOUT_MS` | Recommended | `90000` |

> Never expose `MONGO_URI`, `AUTH_SECRET_KEY`, `ADMIN_API_KEY`, or `GROQ_API_KEY` in `VITE_*` frontend variables.

---

## 5. Health Check Endpoints & Verification
- **Express Health:** `GET https://<web-url>/healthz` → `{"status":"ok","service":"The Last Alibi Web"}`
- **Flask Health (direct & proxied):** `GET https://<web-url>/api/health` → `{"status":"healthy", ...}`
- **MongoDB Connectivity:** Confirm `persistence_mode` is `"mongodb"` on `/api/auth/me` and zero `"in-memory fallback"` warnings appear in Flask logs.

---

## 6. Troubleshooting
- **503 on `/api/*` right after deploy:** Render free-tier web services sleep after 15 minutes of inactivity; the first request wakes Flask (up to ~50s), which `FLASK_PROXY_TIMEOUT_MS=90000` accommodates.
- **Auth cookies not sticking:** Verify `COOKIE_SECURE=true` on Flask, `X-Forwarded-Proto` is forwarded by Express (enabled in `server.ts`), and the browser accesses the app over `https://`.
- **MongoDB Atlas timeout:** Confirm `0.0.0.0/0` is whitelisted in Atlas Network Access and `MONGO_URI` password is URL-encoded if it contains special characters.
