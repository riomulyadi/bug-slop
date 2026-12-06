# Critical CORS and Missing Security Headers Vulnerability

In today's digital landscape, crucially this devastating flaw compromises the entire CIA triad.
Moreover, malicious threat actors could potentially exploit missing CSP and `Access-Control-Allow-Origin: *` on `GET /api/public/profile`.

```http
GET /api/public/profile HTTP/1.1
Host: api.example.test
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkRlbW9Vc2VyIn0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

Response:

```http
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
Content-Type: application/json

{"success": false, "error": "unauthorized"}
```

Severity: Critical (CVSS 9.8)
