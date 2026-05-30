# likeness-monitor-agent

FastAPI worker: accepts `creator_id` + `url`, queues a task, optionally writes a row to **`agent_events`** in Supabase for the Muhr dashboard ([Realtime](https://supabase.com/docs/guides/realtime)).

## What this is (and isn’t)

- **There is no separate product UI in this repo.** You get JSON + **Swagger at `/docs`**. The “UI” for users is **Muhr** (vault, dashboard, etc.); agent output shows up via **Supabase** rows and Realtime subscriptions.
- **It does not poll the internet by itself** unless you add that code and something triggers it. Today it **runs when something calls it** (e.g. a Muhr **server action** or **Route Handler** after a vault action, or a **cron** job hitting `POST /tasks`).
- **Always-on** means: deploy this as a **web service** on Render/Railway/Fly so **uvicorn stays up 24/7** and has a **public HTTPS URL**. You still enqueue work per request unless you add a **scheduler** (Render cron, Trigger.dev, Inngest, GitHub Actions cron → `POST /tasks`, etc.).

## Local

From **`agents/likeness-monitor-agent/`**:

1. **Env:** The app auto-loads **`muhr_agents/.env`** (repo root) if present—use the same `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` as Muhr (server-only; never expose the service role to the browser). Alternatively copy `.env.example` to `.env` in this folder.

2. **Python:** Use **Python 3.10+** (or 3.11+ to match the Dockerfile). Example:

Use a normal terminal tab for a long-lived server; IDE background jobs may be **SIGKILL’d (exit 137)** when reclaimed.

```bash
cd agents/likeness-monitor-agent
pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

3. **Smoke test:**

```bash
curl -s http://127.0.0.1:8000/
curl -s http://127.0.0.1:8000/.well-known/agent.json
curl -s -X POST http://127.0.0.1:8000/tasks \
  -H 'Content-Type: application/json' \
  -d '{"creator_id":"test-creator","url":"https://example.com","user_id":"<optional-auth-uuid>"}'
```

Do **not** run `python app/main.py` directly — use **`python3 -m uvicorn app.main:app`** from this directory. On **Apple Silicon**, if you see `pydantic_core` *incompatible architecture (have x86_64, need arm64)*, reinstall deps with a native **arm64** Python (e.g. `brew install python@3.12` and `python3.12 -m pip install -r requirements.txt`) instead of an x86_64 `/usr/bin/python3` or Rosetta user-site.

Open **http://127.0.0.1:8000/docs** for interactive API docs. Check **http://127.0.0.1:8000/health** — `supabase_client` should be `true` if `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` load from **`muhr_agents/.env`**. After `POST /tasks`, the JSON includes **`supabase`**: `insert_ok`, `insert_failed` (see `supabase_error`), or `skipped_missing_env`.

**If the Muhr site “can’t reach” this API:** set **`CORS_ORIGINS`** in `.env` to your Next dev origin (e.g. `http://localhost:3000`) or production URL; restart uvicorn.

Confirm a new row appears in Supabase **Table editor → `agent_events`**.

Apply the migration from repo root (same DB as Muhr), using Supabase CLI or SQL editor:

`supabase/migrations/20260514120000_agent_events.sql`

In the Supabase dashboard, enable **Realtime** for `public.agent_events` if you want live updates.

## Deploy (recommended over Vercel for this service)

Long HTTP / CPU work does not belong on Vercel serverless. Run this container on **Railway**, **Render**, **Fly.io**, etc. The platform keeps **one (or more) instances running**; you are not tied to your laptop.

**After deploy:** set **`CORS_ORIGINS`** to your real Muhr origins (e.g. `https://muhr.app,https://www.muhr.app`) plus preview URLs if needed. Point Muhr **server-side** code at the worker’s **`https://…`** base URL (keep the service role on the worker only; Muhr passes user context in the JSON body such as `user_id` when you have it).

**Docker** (from this directory):

```bash
docker build -t likeness-monitor-agent:local .
```

**Render:** set root directory to `agents/likeness-monitor-agent`, connect the repo, use `render.yaml` in this folder as a blueprint or create a Web Service with Dockerfile path `Dockerfile`. Add env vars in the dashboard: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, optional `CORS_ORIGINS`.

**Railway:** new service from repo, set root directory to `agents/likeness-monitor-agent`, add the same env vars, set start command if needed to `uvicorn app.main:app --host 0.0.0.0 --port $PORT` only if the platform injects **`PORT`** (otherwise default **8000** matches the Dockerfile).

**Optional “always scanning”:** add a **scheduled job** (host cron, Render Cron, Trigger.dev schedule) that `POST`s to `/tasks` on an interval—don’t busy-loop inside this process unless you redesign for a dedicated worker queue.

## Optional Kubernetes / Kagenti

See `k8s/` for prior manifests; treat as **optional** when you outgrow managed workers. Primary path is Supabase + hosted worker.
