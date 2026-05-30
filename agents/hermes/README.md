# Hermes — Muhr operator

Local workspace for [Hermes Agent](https://github.com/NousResearch/hermes-agent) to audit Muhr and open PRs safely.

Run Hermes from this directory so `.hermes.md` loads automatically:

```bash
cd agents/hermes
hermes
```

## Manual agent runs

Paste a prompt or use one-shot mode:

```bash
# Security scan (read-only)
hermes -z "$(cat prompts/security_scan.md)"

# PR review (read-only)
hermes -z "$(cat prompts/pr_review.md)"

# Supabase review (read-only)
hermes -z "$(cat prompts/supabase_review.md)"

# Test writer (creates branch + PR)
hermes -z "$(cat prompts/test_writer.md)"

# Investor update (read-only)
hermes -z "$(cat prompts/investor_update.md)"
```

## Validate Muhr from muhr_agents

```bash
./scripts/muhr_check.sh
```

Resolves `../muhr` or `../vawlt` automatically.

## First milestone

1. ~~Repo audit~~ → `reports/muhr_repo_audit.md`
2. Security scan → `reports/security_scan.md`
3. One small test PR via Test Writer

Do not enable `hermes cron` until manual outputs look good.

## What not to do

- Do not put Hermes inside the Next.js app.
- Do not run against production Supabase.
- Do not give it creator likeness data.
- Do not auto-merge PRs.
- Do not rewrite auth/licensing/payment logic without human review.
