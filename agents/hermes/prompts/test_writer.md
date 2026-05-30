# Agent 4: Test Writer

Find 5 high-value areas in the Muhr app (`../../../vawlt` or `../../../muhr`) that lack tests.

Prioritize:

- API routes with auth or licensing logic
- `lib/` utilities with business rules
- Components with non-trivial user flows
- Regression-prone areas from recent commits

Then:

1. `cd "$MUHR_APP"`
2. `git checkout main && git pull`
3. `git checkout -b agent/add-high-value-tests`
4. Add tests only — no refactors or feature changes.
5. Run `../../scripts/muhr_check.sh` from muhr_agents (or `npm run check` in Muhr).
6. Commit with a clear message.
7. Push the branch.
8. Open a PR with `gh pr create` including:
   - Summary of what was untested and why these 5 areas matter
   - List of new test files
   - Test plan checklist

Do not merge the PR.
