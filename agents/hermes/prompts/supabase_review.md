# Agent 3: Supabase Migration Review

Review all files under `<MUHR_APP>/supabase` (migrations, config, seeds if present).

Check:

- Schema design (normalization, indexes, constraints)
- RLS risks (policies missing, overly permissive, auth.uid() gaps)
- License contract tables (consistency with app expectations)
- User-data exposure (what anon/authenticated roles can read/write)
- Migration consistency (ordering, idempotency, destructive changes without guards)

**Do not modify any files.**

Write findings to `reports/supabase_review.md` with:

1. Schema overview
2. RLS policy assessment
3. License / enforcement table review
4. Migration risks and recommended fixes (for human review)
