# muhr_agents

Worker and agent services for [Muhr](https://github.com/krishagarwal278/muhr) ([muhr.app](https://muhr.app/)). Each agent lives in its own folder under **`agents/`**.

## Recommended architecture (now)

| Layer | Where |
|--------|--------|
| Website, auth, short APIs | **Vercel** — [muhr](https://github.com/krishagarwal278/muhr) Next.js app |
| Database, Realtime, Storage | **Supabase** — shared with workers via **service role** on the server only |
| Long jobs, scraping, face match, queues | **Railway / Render / Fly.io / Modal / Trigger.dev / Inngest** — not Vercel serverless for heavy work |

**Flow:** Muhr (or a small Vercel API route) enqueues work → worker writes **`agent_events`** (and later results) → dashboard subscribes with Supabase Realtime.

**Env:** workers get `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` from the host’s secret manager. Never put the service role key in client-side code. Local dev: keep `.env` at **`muhr_agents/`** repo root; the likeness agent loads it automatically. **`GET /health`** on the worker reports whether Supabase credentials are visible to the process.

## Repo layout

- `agents/<name>/` — `Dockerfile`, `requirements.txt`, `app/`, optional `render.yaml`
- `supabase/migrations/` — SQL you can apply to the **same** Supabase project as Muhr
- `agents/*/k8s/` — **optional** Kubernetes manifests if you revisit K8s later

## First agent

See **`agents/likeness-monitor-agent/README.md`**. Migration: `supabase/migrations/20260514120000_agent_events.sql`.

## Hermes operator (Muhr audits + PRs)

**`agents/hermes/`** — prompts, reports, and `.hermes.md` operating rules for [Hermes Agent](https://github.com/NousResearch/hermes-agent). Run from that directory:

```bash
cd agents/hermes && hermes
```

Validate the Muhr app (Next.js repo at `../vawlt` or `../muhr`):

```bash
./scripts/muhr_check.sh
```

See **`agents/hermes/README.md`** for sub-agent prompts (PR review, security scan, Supabase review, test writer, investor update). Keep runs manual until you trust the outputs; cron can come later.

## Optional: Kubernetes / Kagenti

Defer until you need fleet scale, GPU pools, or hard isolation. If you experiment, use Helm 3, stable Docker, and the upstream [Kagenti Kind installer](https://github.com/kagenti/kagenti/blob/main/docs/install.md). A local clone may live in `third_party/kagenti/` (gitignored). Common issues: Docker not running, `istiod` ambient upgrade timeouts, port **8080** on localhost taken by another app instead of Kind’s ingress mapping.
