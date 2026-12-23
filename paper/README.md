# Paper — *The Ledger Is a Citation Gate*

Published 2026-12-23. This directory is the paper as published, with its review record.

| File | What it is |
|---|---|
| `paper.md` | The paper (M7 post-review draft). |
| `inventory.md` | The 48-session inventory the claims are built on. |
| `outline.md` | Claim list, each claim with its evidence pointer. |
| `limitations.md` | Negative results and limitations — the section the paper is judged on. |
| `review-ruth.md` | Ruth (QA) round 1: 2 BLOCKING / 6 SHOULD-FIX / 5 NIT. |
| `review-ruth-round2.md` | Bob's closure record for those findings (explicitly not a second review). |
| `review-matthew.md` | The outside-reader note and its four questions. |

**The one review finding that mattered went against the paper.** The M5 date-channel collapse
(1.18 → 0.55, p = 0.11) had no script behind it and did not reproduce. Shipped as
`scripts/length_adjusted.py`, the regression gives 1.24 → 1.14, p = 0.006. The two length
controls disagree about *size*, not existence. The withdrawn row is named in §3.6.

**Reproduction.** Every number in the paper is produced by the scripts in the parent repo from
a plain-text log. Commands are in §9 of the paper.
