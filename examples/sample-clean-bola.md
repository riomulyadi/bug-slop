# [BOLA] GET /api/v2/invoices/{id} allows any authenticated user to read another tenant's invoice

## Summary
The `GET /api/v2/invoices/{id}` endpoint verifies that the caller holds a valid session token, but does not enforce tenant or object ownership against the requested invoice ID. Any authenticated user can read confidential billing records belonging to other tenants.

## Affected Asset & Scope
- **Asset:** `https://api.example.test` (In-Scope)
- **Endpoint:** `GET /api/v2/invoices/{id}`

## Steps to Reproduce
1. Create two independent test accounts in separate tenants: **Account A (Victim)** and **Account B (Attacker)**.
2. As **Account A**, create a private invoice and record its identifier (`INV-99104`).
3. As **Account B**, send the following minimal request using Account B's session token:

```http
GET /api/v2/invoices/INV-99104 HTTP/1.1
Host: api.example.test
Authorization: Bearer <ACCOUNT_B_REDACTED_TOKEN>
Accept: application/json
```

4. Compare control vs. actual response:
   - **Expected (Control):** `403 Forbidden` or `404 Not Found` because Account B does not belong to Account A's tenant.
   - **Actual (Observed):** `HTTP/1.1 200 OK` returning Account A's private invoice JSON (billing address, email, and line items).

## Security Impact
Any standard authenticated user can enumerate and read private invoice records belonging to unrelated customer tenants, crossing the multi-tenant isolation security boundary.

## Recommended Fix
Enforce a server-side tenant/ownership check binding the requested invoice's `tenant_id` to the authenticated subject derived from the session token before returning the record.
