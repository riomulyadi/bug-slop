<div align="center">

# `bug-slop`

**Adversarial False-Positive & Anti-AI-Slop Verification Skill for AI Coding & Security Agents**

[![Agent Skills](https://img.shields.io/badge/Agent_Skills-agentskills.io-111827?style=for-the-badge)](https://agentskills.io)
[![Compatibility](https://img.shields.io/badge/Works_With-Claude_%7C_Codex_%7C_Hermes_%7C_Cursor-2563EB?style=for-the-badge)](#universal-installation)
[![Python](https://img.shields.io/badge/Python-3.8%2B_(Zero_Deps)-10B981?style=for-the-badge)](#cli-static-pre-check)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)](./LICENSE)

**English** · [Bahasa Indonesia](./README.id.md)

*Flip your AI agent from a sycophantic bug cheerleader into a skeptical Senior Triager.*  
*Built from 7+ years of real-world Web & API bug bounty hunting (2019–2026) across HackerOne, Google VRP, Apple Security Bounty, and Microsoft MSRC.*

</div>

---

## Why `bug-slop` Exists

Between 2025 and 2026, bug bounty programs hit an **AI Slop crisis**: automated LLM wrappers flooded triage queues with polished, hallucinated, and unverified reports — forcing `curl` to shut down its HackerOne cash bounty, Google OSS VRP to tighten/pause intake, and platforms like HackerOne and Apple to enforce strict submission rate limits and signal penalties.

By default, AI agents suffer from **confirmation bias**:
- They agree a finding is `Critical` from a single `200 OK` without reading the JSON error body.
- They flag static code sinks without checking upstream auth middleware or framework sanitization.
- They report textbook non-bugs (`ACAO: *`, blind external webhook pings, public IDORs, missing headers, GraphQL introspection) wrapped in dramatic LLM prose.

**`bug-slop` solves this at the agent layer.** It installs cleanly into any `agentskills.io`-compatible AI agent and enforces a strict **"Guilty Until Proven Valid"** verification pipeline before you ever touch the Submit button.

---

## Without `bug-slop` vs. With `bug-slop`

| Behavior | Default AI Agent | AI Agent + `bug-slop` |
| :--- | :--- | :--- |
| **Default Stance** | Tries to prove your hypothesis is a high-severity bug | Assumes false positive / intended behavior until falsified |
| **HTTP `200 OK` Check** | Treats `200 OK` as confirmed exploitation | Inspects verbatim body, flags soft-200 JSON errors & ignored params |
| **BOLA / IDOR Proof** | Accepts single-account ID swap | Enforces **Two-Account Rule** (Account A vs. Account B control) |
| **CORS / SSRF Noise** | Flags `ACAO: *` or external webhook ping | Kills non-credentialed CORS & intended external fetches immediately |
| **Report Hygiene** | Adds melodramatic LLM fluff & leaks live JWTs | Strips AI-slop prose & flags unredacted tokens/cookies via CLI |
| **Output** | Vague encouragement | Strict 3-state verdict: **`REJECT`**, **`HOLD`**, or **`PASS`** |

---

## The 6-Gate Falsification Protocol

Every candidate finding must survive all six sequential gates before receiving a `PASS` verdict:

```mermaid
flowchart LR
    IN["Candidate Finding / Draft"] --> G1["Gate 1<br/>Scope & Intended<br/>Behavior"]
    G1 --> G2["Gate 2<br/>Anti-Hallucination<br/>& Verbatim Evidence"]
    G2 --> G3["Gate 3<br/>Control vs. Test<br/>(Two-Account / Diff)"]
    G3 --> G4["Gate 4<br/>Security Boundary<br/>& Real Impact"]
    G4 --> G5["Gate 5<br/>Web/API FP Traps<br/>& VRP Rules"]
    G5 --> G6["Gate 6<br/>Repro, Redaction<br/>& Anti-Slop CLI"]

    G6 --> V1["REJECT<br/>False Positive / Slop"]
    G6 --> V2["HOLD<br/>Needs Specific Proof"]
    G6 --> V3["PASS<br/>Ready for Human Review"]

    style V1 fill:#7f1d1d,color:#ffffff,stroke:#ef4444
    style V2 fill:#78350f,color:#ffffff,stroke:#f59e0b
    style V3 fill:#064e3b,color:#ffffff,stroke:#10b981
```

---

## Universal Installation

`bug-slop` follows the open **[Agent Skills (`agentskills.io`)](https://agentskills.io)** specification with **progressive disclosure** (`SKILL.md` is ~1.7k tokens; deep reference files load only when needed).

### Option 1: One-Command Install (`npx skills`)

```bash
npx skills add riomulyadi/bug-slop
```

### Option 2: Direct Clone / Copy per AI Agent

| AI Agent / Runtime | Global Skill Directory | Project-Scoped Directory |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/skills/bug-slop` | `.claude/skills/bug-slop` |
| **OpenAI Codex / Antigravity / OpenCode** | `~/.agents/skills/bug-slop` | `.agents/skills/bug-slop` |
| **Hermes Agent** | `~/.hermes/skills/bug-slop` | *(Hermes skills directory)* |
| **Cursor** | `~/.cursor/skills/bug-slop` | `.agents/skills/bug-slop` |

<details>
<summary><b>Linux / macOS install commands</b></summary>

```bash
git clone https://github.com/riomulyadi/bug-slop.git

# OpenAI Codex / Antigravity / Universal .agents
cp -r bug-slop ~/.agents/skills/bug-slop

# Claude Code (invocable as /bug-slop)
cp -r bug-slop ~/.claude/skills/bug-slop

# Hermes Agent
cp -r bug-slop ~/.hermes/skills/bug-slop
```

</details>

<details>
<summary><b>Windows PowerShell install commands</b></summary>

```powershell
git clone https://github.com/riomulyadi/bug-slop.git

# OpenAI Codex / Antigravity / Universal .agents
Copy-Item -Recurse .\bug-slop "$HOME\.agents\skills\bug-slop"

# Claude Code
Copy-Item -Recurse .\bug-slop "$HOME\.claude\skills\bug-slop"

# Hermes Agent
Copy-Item -Recurse .\bug-slop "$HOME\.hermes\skills\bug-slop"
```

</details>

---

## Usage

### 1. Inside Any AI Agent (Claude, Codex, Hermes, Cursor, Antigravity)

Invoke the skill whenever you want to challenge a candidate finding, review raw HTTP logs, or audit a draft report before submission:

```text
Use bug-slop to audit this Web API BOLA finding against HackerOne rules.
Challenge every assumption and tell me if it is a false positive or what proof is missing.
```

*(Works in Bahasa Indonesia as well — `bug-slop` automatically responds in your language!)*

```text
Gunakan skill bug-slop untuk menguji temuan endpoint GET /api/v2/invoices/{id} ini.
Cek apakah valid atau false positive untuk target Google VRP / MSRC.
```

### 2. CLI Static Pre-Check (`scripts/check_slop.py`)

Run the bundled zero-dependency Python 3.8+ auditor standalone or inside agent workflows:

```bash
# Test against the bundled AI-slop example
python scripts/check_slop.py examples/sample-slop-report.md --platform hackerone

# Test against the clean Two-Account BOLA example
python scripts/check_slop.py examples/sample-clean-bola.md --platform msrc

# Machine-readable JSON output for agents & pipelines
python scripts/check_slop.py draft.md --platform google --json

# Pipe directly from stdin
cat draft.md | python scripts/check_slop.py --stdin --platform apple
```

#### Example CLI Output

```markdown
## bug-slop Static Pre-Check (hackerone)
**Verdict:** `REJECT_SLOP`

| Severity | Code | Finding | Evidence |
| :--- | :--- | :--- | :--- |
| **BLOCKER** | `FP_SOFT_200_ERROR` | HTTP 200 OK appears alongside a JSON error/denial payload; verify the backend did not actually reject the request. | `"success": false` |
| **BLOCKER** | `FP_CORS_WILDCARD_NO_CREDS` | CORS claim shows `Access-Control-Allow-Origin: *` without credentials; wildcard CORS on public endpoints is not a vulnerability. | - |
| **HIGH** | `NOISE_HEADERS_ONLY` | Missing security headers alone are almost universally out-of-scope / Informative unless chained into a demonstrated exploit. | `Missing Security Headers` |
| **REDACTION** | `SECRET_JWT` | Unredacted JWT token detected. Redact before sharing drafts or submitting unless explicitly required. | `eyJhbGciOiJIUzI1Ni...[REDACTED_BY_CHECKER]` |
```

| Exit Code | Verdict | Meaning |
| :---: | :--- | :--- |
| `0` | `READY_FOR_HUMAN_REVIEW` | Cleared static anti-slop heuristics; proceed to final human scope & duplicate review |
| `1` | `NEEDS_VERIFICATION` | Missing control proof, unredacted credentials, or verification gaps detected |
| `2` | `REJECT_SLOP` | High-confidence false-positive or AI-slop blockers detected — do NOT submit |

---

## What's Inside

```text
bug-slop/
├── SKILL.md                              # Core 6-Gate Falsification Protocol (agentskills.io entry point)
├── README.md                             # Documentation (English)
├── README.id.md                          # Dokumentasi (Bahasa Indonesia)
├── LICENSE                               # MIT License
├── references/
│   ├── web-api-fp-catalog.md             # 10+ Web & API false-positive trap categories & falsification tests
│   ├── vrp-boundaries.md                 # Security boundaries: HackerOne, Google VRP, MSRC, Apple, Indonesia VDP
│   └── evidence-and-redaction.md         # Two-Account proof, before/after state diffing, secret redaction hygiene
├── scripts/
│   └── check_slop.py                     # Zero-dependency Python 3.8+ static pre-submission & secret auditor
├── assets/
│   ├── verification-card.md              # Standardized 6-Gate audit output template
│   └── verified-report-skeleton.md       # Clean, triager-friendly anti-slop report template
└── examples/
    ├── sample-slop-report.md             # Sample invalid/slop report to test REJECT_SLOP
    └── sample-clean-bola.md              # Sample verified Two-Account BOLA report to test READY_FOR_HUMAN_REVIEW
```

### Supported `--platform` Profiles

| Flag | Target Ecosystem Focus |
| :--- | :--- |
| `generic` | General Web/API verification & false-positive screening |
| `hackerone` | Strict policy exclusions, Agentic Triage (*Hai*) readiness, signal preservation |
| `google` | Google VRP reproducibility bar, trust boundaries, 6-month acquisition blackout reminder |
| `msrc` | Microsoft Security Servicing Criteria & explicit Security Boundary check |
| `apple` | Apple Security Bounty latest build/version authenticity & strict portal discipline |
| `vdp-id` | Indonesian VDP & enterprise programs (minimal non-destructive proof, Bahasa Indonesia support) |

---

## Scope, Ethics & Disclaimer

- `bug-slop` is strictly a **defensive quality-assurance and triage-verification skill** built to eliminate false positives and protect triage teams from AI-generated noise.
- Always test only within explicitly authorized program scope and follow responsible/coordinated disclosure and NDA rules.
- `bug-slop` is an independent open-source project and is not affiliated with or endorsed by HackerOne, Google, Apple, or Microsoft.

---

## Companion Tools & Resources

- **APIScope (Free 100% Client-Side Web App):** Parse OpenAPI/Swagger, Postman & HAR locally to map BOLA/BFLA/Multi-Tenant priorities and interactive Role Matrices — [riomulyadi.github.io/apiscope](https://riomulyadi.github.io/apiscope/) ([GitHub](https://github.com/riomulyadi/apiscope))
- **ReportCraft (Free 100% Client-Side Web App):** Sanitize Burp HTTP traffic, audit drafts in the browser, and generate 5-platform Markdown reports — [riomulyadi.github.io/reportcraft](https://riomulyadi.github.io/reportcraft/) ([GitHub](https://github.com/riomulyadi/reportcraft))
- **Field Checklist (Free), Pro Report/Triage Kit & Flagship Field Manual (Notion OS + PDF):** 12 sanitized Web/API case patterns, Role Matrix OS, 5 Notion report templates, and 10 triage scripts — [lynk.id/rioncool22](https://lynk.id/rioncool22)

---

## Author

Created by **Rio Mulyadi Pulungan** ([@riomulyadi](https://github.com/riomulyadi)) — Web & API Bug Bounty Hunter since 2019.

If `bug-slop` saved your researcher signal from an `N/A` closure, consider starring the repository!
