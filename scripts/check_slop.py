#!/usr/bin/env python3
"""
bug-slop static auditor (scripts/check_slop.py)

Zero-dependency Python 3.8+ deterministic pre-submission checker for bug bounty
findings and vulnerability report drafts. Detects:
  1. AI-slop prose tells and inflated/theoretical language
  2. Common Web & API false-positive signatures
  3. Missing mandatory proof artifacts (steps, HTTP/PoC, control/two-account proof)
  4. Unredacted credentials/tokens accidentally left in drafts

Exit codes:
  0 -> READY_FOR_HUMAN_REVIEW (passes automated static heuristics; human audit still required)
  1 -> NEEDS_VERIFICATION     (plausible draft, missing proof or redaction items)
  2 -> REJECT_SLOP            (high-confidence false-positive or AI-slop blockers detected)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Tuple


@dataclass
class Alert:
    severity: str  # BLOCKER | HIGH | MEDIUM | REDACTION
    code: str
    message: str
    evidence: str = ""


AI_SLOP_PHRASES: List[Tuple[str, str]] = [
    (
        r"\b(in today'?s (digital|modern|evolving) landscape|foundational (integrity|security posture)|catastrophic compromise|devastating (flaw|vulnerability|impact))\b",
        "Melodramatic AI-slop phrasing detected; replace with concise factual impact.",
    ),
    (
        r"\b(crucially|moreover|furthermore|it is imperative that|delve into|robust security posture|holistic remediation)\b",
        "Generic LLM prose filler detected; strip fluff to avoid triager AI-slop fatigue.",
    ),
    (
        r"\b(malicious (threat )?actors? could potentially|could theoretically allow an attacker|in theory,? an attacker)\b",
        "Speculative/theoretical impact phrasing detected; state only directly demonstrated behavior.",
    ),
    (
        r"\b(compromis(e|ing) the (entire )?(CIA triad|confidentiality,? integrity,? and availability))\b",
        "Textbook CIA-triad boilerplate detected; describe the exact concrete asset/action affected.",
    ),
]

LOW_SIGNAL_NOISE_PATTERNS: List[Tuple[str, str, str]] = [
    (
        "NOISE_HEADERS_ONLY",
        r"\b(missing (security )?headers?|missing (csp|hsts|x-frame-options|x-content-type-options)|strict-transport-security (is )?missing)\b",
        "Missing security headers alone are almost universally out-of-scope / Informative unless chained into a demonstrated exploit.",
    ),
    (
        "NOISE_SELF_XSS",
        r"\bself[- ]?xss\b",
        "Self-XSS mentioned; unless chained with a verified delivery vector (CSRF/stored cross-user), triagers close as N/A.",
    ),
    (
        "NOISE_INTROSPECTION_ONLY",
        r"\bgraphql introspection (is )?(enabled|exposed|accessible)\b",
        "GraphQL introspection alone is typically Informative unless used to prove an actual authz/data-leak flaw.",
    ),
    (
        "NOISE_BANNER_DISCLOSURE",
        r"\b(server (header|banner|version) disclosure|outdated (jquery|library|nginx|apache) version)\b",
        "Version/banner disclosure alone without a demonstrated reachable exploit is typically Informative/N/A.",
    ),
    (
        "NOISE_CLICKJACKING_GENERIC",
        r"\b(clickjacking|ui redressing)\b",
        "Clickjacking is frequently excluded unless demonstrated against a high-impact state-changing action.",
    ),
    (
        "NOISE_EMAIL_DNS_CONFIG",
        r"\b(missing (spf|dmarc|dkim)|email spoofing due to (missing )?(spf|dmarc))\b",
        "SPF/DKIM/DMARC issues are excluded by nearly all modern VRP/HackerOne policies.",
    ),
]

SECRET_PATTERNS: List[Tuple[str, str, str]] = [
    (
        "SECRET_JWT",
        r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b",
        "Unredacted JWT token detected. Redact before sharing drafts or submitting unless explicitly required.",
    ),
    (
        "SECRET_BEARER",
        r"(?i)authorization\s*:\s*bearer\s+(?!<|\[|REDACTED|TOKEN|EXAMPLE|YOUR_)[A-Za-z0-9._\-]{20,}",
        "Unredacted Authorization Bearer token detected.",
    ),
    (
        "SECRET_COOKIE",
        r"(?i)^cookie\s*:\s*.*(?:session|sid|token|auth|jwt|connect\.sid)=[A-Za-z0-9%._\-]{16,}",
        "Potentially live session Cookie header detected. Replace value with <ACCOUNT_B_SESSION>.",
    ),
    (
        "SECRET_AWS_KEY",
        r"\bAKIA[0-9A-Z]{16}\b",
        "Unredacted AWS Access Key ID detected.",
    ),
    (
        "SECRET_GENERIC_KEY",
        r"\b(?:sk_live_[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,})\b",
        "Unredacted API key/token detected.",
    ),
]


def _snippet(match: re.Match[str], text: str, max_len: int = 90) -> str:
    raw = match.group(0).strip().replace("\n", " ")
    if len(raw) > max_len:
        raw = raw[: max_len - 3] + "..."
    return raw


def check_ai_slop(text: str) -> List[Alert]:
    alerts: List[Alert] = []
    slop_hits = 0
    for pattern, msg in AI_SLOP_PHRASES:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            slop_hits += 1
            alerts.append(Alert("MEDIUM", "AI_SLOP_PROSE", msg, _snippet(m, text)))
    if slop_hits >= 3:
        alerts.append(
            Alert(
                "HIGH",
                "AI_SLOP_DENSITY",
                f"Detected {slop_hits} distinct AI-slop prose patterns; rewrite in terse, factual engineering style.",
            )
        )
    return alerts


def check_secrets(text: str) -> List[Alert]:
    alerts: List[Alert] = []
    for code, pattern, msg in SECRET_PATTERNS:
        m = re.search(pattern, text, re.MULTILINE)
        if m:
            # Mask snippet so we don't echo full secrets back to logs
            found = m.group(0).strip()
            masked = found[:18] + "...[REDACTED_BY_CHECKER]" if len(found) > 22 else "[MATCHED]"
            alerts.append(Alert("REDACTION", code, msg, masked))
    return alerts


def check_evidence_completeness(text: str) -> List[Alert]:
    alerts: List[Alert] = []
    lower = text.lower()

    has_repro = bool(
        re.search(r"(steps to reproduce|reproduction|poc|proof of concept|langkah reproduksi)", lower)
    )
    if not has_repro:
        alerts.append(
            Alert(
                "BLOCKER",
                "MISSING_REPRO_SECTION",
                "No clear Steps to Reproduce / PoC section detected.",
            )
        )

    has_http_or_cmd = bool(
        re.search(
            r"(\b(GET|POST|PUT|PATCH|DELETE|OPTIONS)\s+/[^\s]*|\bcurl\s+-|HTTP/[12](?:\.[01])?\s+[1-5]\d\d)",
            text,
        )
    )
    if not has_http_or_cmd:
        alerts.append(
            Alert(
                "HIGH",
                "MISSING_RAW_HTTP_OR_POC",
                "No raw HTTP request/response or deterministic curl command detected; verify verbatim observed evidence is included.",
            )
        )

    has_impact = bool(re.search(r"(impact|dampak|security boundary|batas keamanan)", lower))
    if not has_impact:
        alerts.append(
            Alert(
                "MEDIUM",
                "MISSING_IMPACT_SECTION",
                "No explicit Security Impact section detected.",
            )
        )

    # Check soft-200 JSON error trap
    if re.search(r"HTTP/[12](?:\.[01])?\s+200|\b200\s+OK\b", text, re.IGNORECASE):
        soft_err = re.search(
            r'("\s*(error|err|message|status)\s*"\s*:\s*"[^"]*(unauthori[sz]ed|forbidden|denied|invalid|failed)[^"]*"|"\s*(success|ok|authorized)\s*"\s*:\s*false)',
            text,
            re.IGNORECASE,
        )
        if soft_err:
            alerts.append(
                Alert(
                    "BLOCKER",
                    "FP_SOFT_200_ERROR",
                    "HTTP 200 OK appears alongside a JSON error/denial payload; verify the backend did not actually reject the request.",
                    _snippet(soft_err, text),
                )
            )

    return alerts


def check_web_api_fp_traps(text: str, platform: str) -> List[Alert]:
    alerts: List[Alert] = []
    lower = text.lower()

    # 1. Generic low-signal noise patterns
    for code, pattern, msg in LOW_SIGNAL_NOISE_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            has_chain = bool(re.search(r"(chain(ed|ing)?|combined with|account takeover|steal|exfiltrat)", lower))
            sev = "MEDIUM" if has_chain else "HIGH"
            alerts.append(Alert(sev, code, msg, _snippet(m, text)))

    # 2. BOLA / IDOR Two-Account Rule check
    if re.search(r"\b(bola|idor|broken object level|insecure direct object)\b", lower):
        two_account = bool(
            re.search(
                r"(account\s*[ab12]|user\s*[ab12]|victim|second account|akun\s*[ab12]|dua akun|tenant\s*[ab12])",
                lower,
            )
        )
        if not two_account:
            alerts.append(
                Alert(
                    "BLOCKER",
                    "FP_BOLA_SINGLE_ACCOUNT",
                    "BOLA/IDOR claim without Two-Account proof (Account A vs Account B / cross-tenant baseline). Triagers frequently reject single-account tests.",
                )
            )

    # 3. CORS traps
    if re.search(r"\b(cors|cross-origin resource sharing|access-control-allow-origin)\b", lower):
        has_wildcard = bool(re.search(r"access-control-allow-origin\s*:\s*\*", lower))
        has_acac_true = bool(re.search(r"access-control-allow-credentials\s*:\s*true", lower))
        if has_wildcard and not has_acac_true:
            alerts.append(
                Alert(
                    "BLOCKER",
                    "FP_CORS_WILDCARD_NO_CREDS",
                    "CORS claim shows `Access-Control-Allow-Origin: *` without credentials; wildcard CORS on public endpoints is not a vulnerability.",
                )
            )
        elif has_wildcard and has_acac_true:
            alerts.append(
                Alert(
                    "BLOCKER",
                    "FP_CORS_WILDCARD_WITH_CREDS_SPEC",
                    "Browsers block `ACAO: *` combined with `ACAC: true` per Fetch specification; confirm whether a reflected Origin actually occurs.",
                )
            )
        elif not has_acac_true:
            alerts.append(
                Alert(
                    "HIGH",
                    "FP_CORS_MISSING_ACAC",
                    "CORS report does not show `Access-Control-Allow-Credentials: true`; without ambient credentials, authenticated data cannot be read cross-origin.",
                )
            )

    # 4. SSRF traps
    if re.search(r"\b(ssrf|server-side request forgery)\b", lower):
        has_external_ping = bool(
            re.search(r"(burp collaborator|interactsh|webhook\.site|oast\.|requestbin|dns (ping|callback|lookup))", lower)
        )
        has_internal_proof = bool(
            re.search(
                r"(169\.254\.169\.254|127\.0\.0\.1|localhost|internal|metadata\.google|10\.\d+\.\d+\.\d+|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|allowlist bypass|whitelist bypass)",
                lower,
            )
        )
        if has_external_ping and not has_internal_proof:
            alerts.append(
                Alert(
                    "HIGH",
                    "FP_SSRF_BLIND_EXTERNAL_ONLY",
                    "SSRF mentions external OOB pingback without demonstrating internal network/metadata reachability or allowlist bypass; often closed as Intended Behavior.",
                )
            )

    # 5. Mass Assignment / Race Condition state-verification check
    if re.search(r"\b(mass assignment|race condition|toctou)\b", lower):
        has_state_diff = bool(
            re.search(r"(before.*after|sebelum.*sesudah|persisted|balance|quota|applied twice|duplicate|subsequent get|state changed)", lower, re.DOTALL)
        )
        if not has_state_diff:
            alerts.append(
                Alert(
                    "HIGH",
                    "FP_UNVERIFIED_STATE_MUTATION",
                    "Mass Assignment / Race Condition claim without explicit before-and-after state verification confirming server-side persistence/corruption.",
                )
            )

    # 6. Rate limiting without high-value abuse target
    if re.search(r"\b(missing rate limit|no rate limit|lack of rate limit|rate[- ]limiting)\b", lower):
        has_high_value = bool(re.search(r"\b(otp|2fa|mfa|pin|verification code|password reset token|coupon|voucher)\b", lower))
        if not has_high_value:
            alerts.append(
                Alert(
                    "HIGH",
                    "FP_RATELIMIT_LOW_IMPACT",
                    "Rate-limiting issue without a clearly demonstrated high-impact abuse target (e.g., short OTP/MFA/reset bypass) is commonly closed as Informative.",
                )
            )

    # 7. Platform-specific reminders
    if platform == "msrc" and not re.search(r"(security boundary|elevation of privilege|cross-tenant|rce|remote code execution|servicing)", lower):
        alerts.append(
            Alert(
                "MEDIUM",
                "PLATFORM_MSRC_BOUNDARY",
                "MSRC requires a clear Microsoft Security Boundary violation; state explicitly which security boundary is crossed.",
            )
        )
    elif platform == "google" and re.search(r"\b(acquired|acquisition)\b", lower):
        alerts.append(
            Alert(
                "MEDIUM",
                "PLATFORM_GOOGLE_BLACKOUT",
                "Double-check Google VRP's 6-month acquisition blackout policy for recently acquired properties.",
            )
        )
    elif platform == "apple" and not re.search(r"(ios|ipados|macos|safari|icloud|version|build|latest)", lower):
        alerts.append(
            Alert(
                "MEDIUM",
                "PLATFORM_APPLE_BUILD_STATE",
                "Apple Security Bounty expects exact target build/version authenticity on latest releases.",
            )
        )

    # 8. Unjustified Critical/CVSS inflation check
    if re.search(r"\b(cvss\s*:?\s*(9\.\d|10\.0)|severity\s*:?\s*critical)\b", lower):
        has_critical_class = bool(
            re.search(r"(rce|remote code execution|account takeover|ato|sql injection|sqli|cross-tenant|admin takeover|arbitrary file read|full compromise)", lower)
        )
        if not has_critical_class:
            alerts.append(
                Alert(
                    "MEDIUM",
                    "SEVERITY_INFLATION_RISK",
                    "Draft claims Critical / CVSS 9.0+ without a corresponding critical impact class; verify severity is not inflated.",
                )
            )

    return alerts


def decide_verdict(alerts: List[Alert]) -> Tuple[str, int]:
    blockers = [a for a in alerts if a.severity == "BLOCKER"]
    highs = [a for a in alerts if a.severity == "HIGH"]
    redactions = [a for a in alerts if a.severity == "REDACTION"]
    mediums = [a for a in alerts if a.severity == "MEDIUM"]

    if blockers or len(highs) >= 2:
        return "REJECT_SLOP", 2
    if highs or redactions or len(mediums) >= 2:
        return "NEEDS_VERIFICATION", 1
    return "READY_FOR_HUMAN_REVIEW", 0


def format_markdown(verdict: str, platform: str, alerts: List[Alert]) -> str:
    lines = [
        f"## bug-slop Static Pre-Check ({platform})",
        f"**Verdict:** `{verdict}`",
        "",
    ]
    if not alerts:
        lines.append("- No automated false-positive, AI-slop, or secret-leak flags triggered.")
        lines.append("- Proceed with full 6-Gate manual verification before submission.")
        return "\n".join(lines)

    lines.append("| Severity | Code | Finding | Evidence |")
    lines.append("| :--- | :--- | :--- | :--- |")
    for a in alerts:
        ev = a.evidence.replace("|", "\\|") if a.evidence else "-"
        msg = a.message.replace("|", "\\|")
        lines.append(f"| **{a.severity}** | `{a.code}` | {msg} | `{ev}` |" if ev != "-" else f"| **{a.severity}** | `{a.code}` | {msg} | - |")

    lines.append("")
    if verdict == "REJECT_SLOP":
        lines.append("> **Action:** Do NOT submit. Resolve blocker/false-positive signals or drop the finding.")
    elif verdict == "NEEDS_VERIFICATION":
        lines.append("> **Action:** Hold submission. Add missing control proof, redact live secrets, and re-run audit.")
    else:
        lines.append("> **Action:** Automated static screen passed. Complete human verification of scope, duplicates, and impact before submitting.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="bug-slop: Deterministic anti-false-positive & anti-AI-slop pre-submission auditor."
    )
    parser.add_argument("file", nargs="?", help="Path to draft report or finding note (.md/.txt)")
    parser.add_argument("--stdin", action="store_true", help="Read draft content from stdin")
    parser.add_argument(
        "--platform",
        default="generic",
        choices=["generic", "hackerone", "google", "msrc", "apple", "vdp-id"],
        help="Target VRP/platform profile for boundary checks",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output for AI agents")
    args = parser.parse_args()

    if args.stdin:
        text = sys.stdin.read()
    elif args.file:
        path = Path(args.file)
        if not path.is_file():
            print(f"Error: File not found: {path}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        parser.print_help(sys.stderr)
        return 2

    if not text.strip():
        print("Error: Input draft is empty.", file=sys.stderr)
        return 2

    alerts: List[Alert] = []
    alerts.extend(check_evidence_completeness(text))
    alerts.extend(check_web_api_fp_traps(text, args.platform))
    alerts.extend(check_ai_slop(text))
    alerts.extend(check_secrets(text))

    verdict, exit_code = decide_verdict(alerts)

    if args.as_json:
        payload = {
            "verdict": verdict,
            "platform": args.platform,
            "alert_count": len(alerts),
            "alerts": [asdict(a) for a in alerts],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(verdict, args.platform, alerts))

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
