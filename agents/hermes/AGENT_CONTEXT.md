# Muhr Agent Context

Hermes loads `.hermes.md` in this directory for full operating instructions. This file is a quick reference.

## Repos

| Repo | Path from `agents/hermes/` |
|------|----------------------------|
| Muhr app | `../../../vawlt` (local clone; may be `../../../muhr`) |
| muhr_agents | `../..` |

## Rules

- Never commit directly to main.
- Always create a branch: `agent/<task-name>`.
- Always run `../../scripts/muhr_check.sh` (or `npm run check` in Muhr) before pushing.
- Never touch production secrets or production Supabase.
- Never expose Supabase service-role keys.
- Never modify auth, payments, or licensing enforcement without explicit approval.
- Open PRs instead of pushing to main.
- Summarize risk before code changes.

## Allowed tasks

- Repo review → `reports/muhr_repo_audit.md`
- PR review → `reports/pr_review.md` (`prompts/pr_review.md`)
- Security scanning → `reports/security_scan.md` (`prompts/security_scan.md`)
- Supabase migration review → `reports/supabase_review.md` (`prompts/supabase_review.md`)
- Test generation → branch + PR (`prompts/test_writer.md`)
- Investor update → `reports/investor_update.md` (`prompts/investor_update.md`)
- Documentation, PR summaries, issue triage, agent workflow prototyping

## Code change workflow

```bash
cd "$MUHR_APP"   # ../../../vawlt or ../../../muhr
git checkout main && git pull
git checkout -b agent/<task-name>
# smallest change
../../scripts/muhr_check.sh
git commit && git push -u origin HEAD
gh pr create
```
