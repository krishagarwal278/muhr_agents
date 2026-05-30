# Agent 1: PR Review

Inspect the latest changed files in the Muhr app repo (`../../../vawlt` or `../../../muhr`).

Review for:

- TypeScript errors and type-safety gaps
- Insecure Supabase usage (client-side service role, missing auth checks, over-broad selects)
- Broken auth assumptions
- Missing tests for changed behavior
- Bad UX regressions

**Do not modify any files.**

Write findings to `reports/pr_review.md` with:

1. Summary (pass / concerns / blockers)
2. Files reviewed
3. Issues by severity (critical, high, medium, low)
4. Recommended follow-ups
