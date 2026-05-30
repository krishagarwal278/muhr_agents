# Agent 2: Security Scan

Scan the Muhr app repo (`../../../vawlt` or `../../../muhr`).

Look for:

- Exposed secrets (API keys, tokens, `.env` leaks, hardcoded credentials)
- Unsafe environment variable usage (client-exposed server secrets)
- Insecure Supabase queries (missing filters, service role in browser code)
- Missing RLS assumptions (tables queried without documenting expected policies)
- Dependency risks (outdated packages, known vulnerable deps)
- Risky client-side data exposure (PII, license terms, vault metadata)

**Do not modify any files.**

Write findings to `reports/security_scan.md` with:

1. Executive summary
2. Findings table (severity, location, issue, recommendation)
3. Quick wins vs needs-human-review items

Do not include actual secret values in the report — redact them.
