Muhr repository audit

1) Architecture summary

- Frontend: Next.js (App Router) application written in TypeScript + React (app/ directory present). Uses server and client components; app organizes routes and API handlers under app/api and app/(app).
- Backend: Supabase as primary backend/data store. SQL migrations live under supabase/migrations/ (multiple numbered migrations, brand/ subfolder present). Uses @supabase/supabase-js and server-side helpers (@supabase/ssr).
- Business domains visible: vault (encrypted assets), licensing & license requests, profiles, enforcement/cases, brand integrations. There are server routes and API endpoints implementing profile, avatar, licensing workflows.
- Data & security: Vault encryption, face embeddings, licensing contract logic, and enforcement workflows are implemented in DB migrations and server code (sensitive areas).
- Testing: Unit tests use Vitest + happy-dom and React Testing Library; test files exist across lib/, components/, and app/api routes.
- Tooling: TypeScript, ESLint, Tailwind CSS, Husky pre-commit hooks. Build artifacts under .next.

Top-level layout (representative):
- app/ (Next app router pages + api routes)
- components/
- lib/ (domain logic, utilities)
- supabase/ (migrations)
- docs/ (CONTRIBUTING.md found)
- .next/, node_modules/, .git/, package.json, tsconfig, .env.local (present)

2) Frameworks and dependencies

From package.json (/Users/krishagarwal/vawlt/package.json):
- Runtime / frameworks:
  - next 16.2.6 (Next.js)
  - react 19.2.4, react-dom 19.2.4
  - @supabase/supabase-js, @supabase/ssr
  - zod for schema validation
  - tiptap rich-text editor stack (@tiptap/*)
- Utilities & features:
  - date-fns, class-variance-authority
  - pdf/docx related: jspdf, html2canvas, docx
  - workflow and server-only helper packages
- Dev & testing:
  - typescript, eslint, eslint-config-next
  - vitest, @testing-library/react, @testing-library/user-event, happy-dom
  - tailwindcss, @tailwindcss/postcss
  - husky for git hooks
- Notable overrides: postcss, undici, devalue pinned in overrides

3) Current scripts (package.json)
- dev: PATH=/usr/local/bin:$PATH next dev
- build: PATH=/usr/local/bin:$PATH next build
- start: PATH=/usr/local/bin:$PATH next start
- lint: PATH=/usr/local/bin:$PATH eslint .
- typecheck: PATH=/usr/local/bin:$PATH tsc --noEmit
- test: PATH=/usr/local/bin:$PATH vitest run
- check: npm run lint && npm run typecheck && npm run test
- db:print-license-contract-sql: node -e "process.stdout.write(require('fs').readFileSync('supabase/migrations/005_license_contract.sql','utf8'))"
- prepare: husky

4) Security-sensitive areas (high priority)

- Supabase migrations and DB schema
  - supabase/migrations includes: vault encryption (008_vault_encryption.sql), face embeddings, license contract (005_license_contract.sql), KYC (003_profiles_kyc.sql), enforcement/consent rules. These implement data policies and encryption — changes can directly affect user data confidentiality or business logic.
  - Brand-related migrations in supabase/migrations/brand/ include license request workflows and RLS rules.
- Secrets & credentials
  - .env.local exists in repo root (likely not committed but present locally). It commonly contains SUPABASE_URL, SUPABASE_ANON_KEY, and potentially service_role keys — never expose or commit these.
  - .vault-password exists in repo root (sensitive). Confirm its purpose — may be used for vault encryption. Treat as secret.
  - Never expose Supabase service-role keys or other production secrets. Follow AGENT_CONTEXT.md rules.
- Auth, payments, licensing enforcement code paths
  - Files and routes implementing auth, license requests, enforcement, and payments (search for auth/*, license/*, enforcement/*) are critical; changes require explicit approval.
- PII or biometric data
  - Face embeddings migration indicates biometric-derived data handling — extra caution and compliance required.
- Git history
  - Ensure secrets have not been committed historically (.git history). Run a repo-wide secret scan before any CI or publishing.

5) Recommended first 10 agent tasks (safe, low-risk, high-value)

1. Repo quick health checks: run npm install, then npm run lint, npm run typecheck, npm run test locally in an isolated branch to surface current failures or flaky tests.
   - Why: baseline health and reproducibility.
2. Dependency & vulnerability audit: run `npm audit` / `npm audit --json` and list high/critical findings; propose fixes or upgrades.
   - Why: keep deps safe and up-to-date.
3. Secret scan: run a repo-wide scan for accidentally committed secrets (detect .env values, private keys, long base64 strings). Produce a findings report.
   - Why: prevent leaks and remove historical secrets if any.
4. Supabase migrations review: statically analyze supabase/migrations for RLS, service-role usage, and destructive operations; flag risky migrations (e.g., ones modifying RLS or deleting columns with PII).
   - Why: DB schema changes are high-risk.
5. Vault encryption audit: inspect vault encryption implementation and related migration (008_vault_encryption.sql and .vault-password) to understand encryption key management and where secrets live.
   - Why: core to confidentiality.
6. Test coverage and flaky test detection: run vitest with coverage and report untested critical modules (auth, vault, licensing). Propose tests to add.
   - Why: increase confidence before changes.
7. Build & runtime smoke test: run next build and a production-like start in a sandbox to ensure SSR and server routes start correctly (no secrets required). Capture build errors/warnings.
   - Why: CI-like verification.
8. Create an automated PR template and risk checklist for agent-driven PRs (branch, run checks, list affected domains, describe risk and rollout plan).
   - Why: governance and reproducible safe changes.
9. Dependency pinning & CI gating: inspect current CI (if present) and add/verify steps to run `npm run check` on PRs. If CI absent, propose pipeline config (GitHub Actions) to run check.
   - Why: enforce pre-merge gates.
10. Documentation & onboarding: create or update README(s) summarizing local dev setup, environment variables required (do NOT include values), and tests to run.
   - Why: reduces onboarding friction and accidental mistakes.

6) What I need approval for before changing

- Any change that touches authentication, authorization, payments, licensing enforcement, or legal/business logic.
- Any migration or SQL change in supabase/migrations that runs against production or modifies RLS, triggers, or encryption schemes.
- Accessing or modifying production secrets (service_role keys, vault passwords) or creating files that contain credentials.
- Direct commits to main or merging branches into production without PR and approvals (per AGENT_CONTEXT.md: always create branch and open PR).
- Changes that alter vault encryption, key rotation, or PII/biometric data handling (face embeddings).
- Deployments, CI/CD pipeline modifications, or configuration of production monitoring/alerting.
- Any publish/upgrade that could break backwards compatibility for licenses or billing flows.

---
Notes & references captured during scan:
- Found package.json at /Users/krishagarwal/vawlt/package.json (scripts, dependencies listed).
- Supabase migrations located at /Users/krishagarwal/vawlt/supabase/migrations/*.sql (multiple numbered files + brand/ subfolder).
- Contributing guidance at /Users/krishagarwal/vawlt/docs/CONTRIBUTING.md (pre-commit checks, skip guidelines).
- Tests present across lib/, components/, and app/api (vitest + testing-library + happy-dom used).
- Local files detected: /Users/krishagarwal/vawlt/.env.local and /Users/krishagarwal/vawlt/.vault-password — treat as secrets and do not commit.

If you want, I can now run the recommended low-risk tasks (1–3) and produce runnable outputs (lint/typecheck/test run summary, npm audit, secret-scan findings). I will not change files or commit anything without your approval.
