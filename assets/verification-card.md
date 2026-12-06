# Bug-Slop Verification Card

Use this exact structure to summarize every audit performed under the `bug-slop` skill.

```markdown
## Bug-Slop Verification Audit

- **Candidate Finding:** <Short descriptive title>
- **Target / Platform Profile:** <Program or Generic / HackerOne / Google VRP / MSRC / Apple / VDP>
- **Primary Class:** <e.g., Web/API — BOLA, BFLA, CORS, SSRF, OAuth, Race Condition, etc.>

### 6-Gate Audit Summary
| Gate | Status | Notes (Facts Only) |
| :--- | :---: | :--- |
| 1. Scope & Intended Behavior | PASS / HOLD / FAIL | |
| 2. Grounding & Anti-Hallucination | PASS / HOLD / FAIL | |
| 3. Control vs. Test Falsification | PASS / HOLD / FAIL | |
| 4. Security Boundary & Real Impact | PASS / HOLD / FAIL | |
| 5. Web/API False-Positive Trap Screen | PASS / HOLD / FAIL | |
| 6. Reproducibility, Redaction & Anti-Slop | PASS / HOLD / FAIL | |

### Key Risks / False-Positive Flags Detected
- <Flag 1 or "None detected">
- <Flag 2>

### Missing Verification Checks (Required if HOLD)
1. <Exact minimal non-destructive check to confirm or kill the finding>

### Final Verdict
**<REJECT — FALSE POSITIVE / SLOP | HOLD — UNVERIFIED / NEEDS PROOF | PASS — READY FOR HUMAN SUBMISSION REVIEW>**

**Rationale (2-3 crisp sentences, zero fluff):**
<Direct explanation of why this verdict was reached and the exact next step.>
```
