# Security Audit

Audit date: 2026-12-10

## Checks performed

- PIN verification and hashing
- Wake-phrase-only authentication rejection
- Secret-mode restrictions
- Guest permanent-memory rejection
- Calculator expression safety
- Tool execution approval and argument handling
- Source search for hardcoded API key/password/PIN patterns

## Findings

- PASS: PIN values are validated and hashed with scrypt.
- PASS: Wake phrase detection is not sufficient for owner or secret authentication.
- PASS: Guest permanent-memory writes are rejected.
- PASS: Calculator uses AST parsing and does not call eval or execute Python source.
- PASS: Registered tools require approval where configured and return guarded errors.
- PASS: No hardcoded project API key or password was identified in audited project source.
- LOW: Online API headers use the configured key at request time; key handling should remain environment/configuration based.
- LOW: Physical hardware, external services, and live permissions could not be security-tested.

## Recommendations

- Keep secrets in environment variables or secure configuration only.
- Continue preventing logs or reports from storing raw PINs or API keys.
- Add more integration tests for permission boundaries and tool timeout/error paths.

## Stage 4 verification addendum — 2026-12-11

- PASS: Online request failure handling was tested by mocking a network error at the HTTP client boundary; routing remained ONLINE and did not invoke the offline provider.
- PASS: Router mode choices remain limited to ONLINE and OFFLINE; no hybrid mode was added.
- No live endpoint, API key, paid request, or external connectivity probe was used. This was a targeted behavior check, not a new comprehensive security audit.