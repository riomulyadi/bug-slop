# Verified Web/API Vulnerability Report Skeleton (Anti-Slop)

Use this minimal, triager-friendly template ONLY after a finding clears all 6 Gates (`PASS — READY FOR HUMAN SUBMISSION REVIEW`).

```markdown
# [<Vulnerability Class>] <Endpoint or Component> allows <Attacker Role> to <Concrete Impact>

## Summary
<2-3 factual sentences: what fails, where it occurs, and what security boundary is crossed. No textbook OWASP definitions or melodramatic filler.>

## Affected Asset & Scope
- **Asset / Base URL:** `https://api.target.example`
- **Endpoint / Component:** `<METHOD> /api/vX/...`
- **Tested Environment / Version:** <Production / Build / Date>

## Preconditions
- <Exact minimal requirement, e.g., "Any standard authenticated account (no special role required)">

## Steps to Reproduce (Deterministic)
1. Prepare two independent test accounts: **Account A (Victim)** and **Account B (Attacker)** with no shared permissions.
2. As **Account A**, create or identify a private resource (e.g., `resource_id = <ID_A>`).
3. As **Account B**, send the following minimal request:

```http
<METHOD> /api/vX/resource/<ID_A> HTTP/1.1
Host: api.target.example
Authorization: Bearer <ACCOUNT_B_REDACTED_TOKEN>
Content-Type: application/json
```

*(Minimal cURL equivalent if applicable)*

4. Observe the response (control vs. test):
   - **Expected (Control):** `403 Forbidden` or `404 Not Found` because Account B does not own `<ID_A>`.
   - **Actual (Observed):** `200 OK` returning Account A's private fields:

```json
{
  "id": "<ID_A>",
  "owner_email": "researcher-a@example.test",
  "sensitive_field": "<REDACTED_VALUE>"
}
```

## Security Impact
<2-4 factual sentences explaining concrete attacker capability, affected users/tenants, and realistic business impact. Only state what was directly demonstrated.>

## Recommended Fix (Concise)
<1-3 actionable lines addressing root cause, e.g., enforce object ownership/tenant authorization check against the server-side authenticated subject before returning or mutating the record.>
```
