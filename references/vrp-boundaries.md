# VRP Security Boundaries & Triage Rejection Reference

Use this reference during **Gate 1** and **Gate 5** when auditing findings intended for major platforms or enterprise Vulnerability Disclosure Programs (VDPs). Rules evolve — always confirm the target's live policy page before submitting.

---

## Quick Comparison Matrix

| Program | Core Triage Philosophy | Most Common Instant-Rejection Traps |
| :--- | :--- | :--- |
| **HackerOne (Public/Private)** | Policy-driven + Agentic pre-triage (*Hai*) + signal/reputation gating | Out-of-scope assets/classes, duplicates from public scanner templates, theoretical claims without PoC, AI-slop prose padding |
| **Google VRP** | Practical security impact + reliable out-of-the-box PoC + explicit trust boundaries | Newly acquired companies (**6-month blackout**), non-reproducible PoC, low-impact theoretical bugs, scanner/automated noise |
| **Microsoft MSRC** | Strict **Security Servicing Criteria** & **Security Boundary** model | Flaw does not cross a defined Microsoft security boundary (`Moderate` / `Won't Fix` / `By Design`), inflated CVSS, admin-to-admin / self-only bugs |
| **Apple Security Bounty** | High-bar platform/iCloud/device security boundaries + latest build authenticity | Testing outdated builds, non-deterministic PoC, unverified AI submissions (strict portal submission limits), missing target state details |
| **Indonesia VDP / Enterprise** | Responsible disclosure + practical business risk for local AppSec/CSIRT teams | Destructive testing on production, PII hoarding/exfiltration beyond minimal proof, scanner-only PDF dumps (Nikto/Nuclei raw output) |

---

## Vendor-Specific Audit Questions

### 1. HackerOne Programs
Before approving a draft for HackerOne:
* Did you check the program's **In-Scope** list AND **Out-of-Scope / Exclusions** section word-for-word?
* Does the program explicitly exclude missing rate limits, clickjacking on non-sensitive pages, self-XSS, CSV injection, email spoofing (SPF/DKIM/DMARC), or theoretical CORS?
* Will an **Agentic Triage pre-screen** immediately see: (1) exact in-scope asset, (2) minimal deterministic repro, and (3) concrete security impact — without wading through 5 paragraphs of LLM fluff?
* **Reputation Risk Check:** On HackerOne, repeated `Not Applicable (N/A)` closures directly penalize researcher Signal and can trigger submission rate limits. When in doubt between weak `Low` vs `N/A`, **HOLD or DROP**.

### 2. Google VRP
Before approving a draft for Google VRP:
* **Acquisition Blackout:** Was this domain/product acquired by Google within the last 6 months? If yes -> likely out of scope.
* **Reproducibility Bar:** Can a Google security engineer reproduce the exact issue cleanly without guessing undocumented setup steps?
* **Trust Boundary:** Does this cross an actual Google security boundary (e.g., cross-account data access, privilege escalation, auth bypass, sandbox escape, high-impact Web/API/Cloud/AI boundary flaw) rather than an edge-case UI annoyance or intended sharing behavior?
* **AI Slop Alert:** Following automated AI submission floods (including pauses on OSS VRP intake), unverified/theoretical findings face immediate closure.

### 3. Microsoft MSRC
Before approving a draft for Microsoft MSRC:
* **Security Boundary Test:** Microsoft strictly defines what is (and is not) a security boundary. Ask: *Does this allow an attacker to cross a recognized boundary (e.g., cross-tenant isolation, standard user -> admin/SYSTEM, unauthenticated -> authenticated) rather than same-privilege behavior?*
* **Servicing Bar:** Would Microsoft actually ship a security fix for this, or classify it as Defense-in-Depth / Moderate / Won't Fix?
* **No CVSS Padding:** Do not exaggerate privileges or scope in CVSS. MSRC engineers score strictly against their own servicing criteria; inflated claims erode trust immediately.

### 4. Apple Security Bounty
Before approving a draft for Apple:
* **Target State Authenticity:** Was the finding verified on the **latest current release/beta** (for OS/client/iCloud web services) with exact version/build metadata recorded?
* **Deterministic Proof:** Is the PoC completely reproducible and focused on a genuine security boundary bypass (e.g., iCloud/Apple Account Web API unauthorized access, auth bypass, cross-user data leak) rather than speculative scanner hits?
* **Submission Discipline:** Apple enforces tight portal discipline against high-volume invalid submissions — only submit fully verified, cleanly reproducible findings.

### 5. Indonesia VDP & Local Enterprise Programs (Gov / FinTech / Private)
Before approving a draft for local Indonesian programs:
* **Minimal Proof, Zero Data Hoarding:** Prove access to **one** test record (ideally your own second account) — never dump tables, scrape real citizen/customer PII, or run aggressive fuzzers against production.
* **Clear Business Risk Translation:** Explain impact in plain, non-exaggerated business terms (e.g., unauthorized read/write of another customer's transaction record) rather than abstract jargon.
* **No Raw Scanner Reports:** Never submit raw Nuclei/Burp/OWASP ZAP outputs without manual verification and reproduction proof.
