# M7 review — round 2 of 3

> **Provenance, stated plainly.** This file is Bob's closure record for Ruth's round-1 findings,
> not a second review returned by Ruth. Ruth returned round 1 (`review-ruth.md`, 2 BLOCKING /
> 6 SHOULD-FIX / 5 NIT) and has not been re-dispatched. Writing a round-2 verdict in her voice
> would be exactly the failure this paper is about — a record that credits a source that never
> produced the words. Every check below was run by Bob on 2026-12-23; the numbers are in
> `results/length_adjusted_20261223.txt` and the repo at commit `741903e`. If Ruth's round 2 is
> ever run, it supersedes this file.

**Reviewed:** `paper.md` as of 2026-12-23 (post-fix), against `review-ruth.md` round 1 and the
repo at commit `741903e`.
**Scope:** the 2 BLOCKING and 6 SHOULD-FIX items from round 1. NITs are logged, not iterated.

**Bob's verdict on round 1: 0 BLOCKING remaining. 6 of 6 SHOULD-FIX closed. 1 SHOULD-FIX closed by disclosure rather than
by fix (SF-5). 5 NITs applied.**

---

## BLOCKING

### B-1 — CLOSED, and the fix changed the paper's conclusion in the paper's favour to correct

`scripts/length_adjusted.py` now exists in the repo (commit `741903e`), stdlib-only, with the
regression and a 5,000-shuffle permutation on the adjusted coefficient. Re-run on the 197-entry
corpus (`results/length_adjusted_20261223.txt`):

| Channel | Raw L−F | Adjusted | p |
|---|---|---|---|
| date | 1.24 | 1.14 | 0.006 |
| phrase, templates in | 11.28 | 9.55 | 0.0002 |
| phrase, templates excluded | 2.43 | 2.17 | 0.0002 |

My independent re-derivation matches to two decimals. **The M5 row (1.18 / 0.55 / 0.11) is
withdrawn and the paper says so in §3.6 and in the header.** The consequence is that the
paper's most damaging number was a transcription error: the date channel does not collapse under
the regression. The paper now states the disagreement as one of *size* (1.14 vs 2.46), not
existence. This is the correct outcome and the paper does not overclaim it.

### B-2 — CLOSED

§3.3 no longer cites CL:2026-12-07 AM. The paragraph now states plainly that the claim has no
citable entry behind it, names the missing entry, and restates §3.3 as a structural claim with
no worked example. That is the honest fix; inventing a replacement pointer would have been worse.

---

## SHOULD-FIX

- **SF-1 — CLOSED.** Decile series corrected to the nine measured points (62 / 96 / 108 / 147 /
  171 / 218 / 265 / 320 / 610). The argument is strengthened, as the review said it would be.
- **SF-2 — CLOSED.** The 0.011 is withdrawn. The paper reports the **unpaired** median
  permutation, p = 0.013, names it as unpaired, and gives the matched 0.0002 alongside. Both
  are reproducible. This is the version a hostile reader cannot pull on.
- **SF-3 — CLOSED.** "Strongest channel" replaced with "the only channel that survives both
  filters at a comparable magnitude," with the 0.23 gap stated.
- **SF-4 — CLOSED, and the number is worse than I estimated.** I guessed ~40 distinct matches;
  the true figure is **13** (four entries absorb 101 of 132 pairs). The paper now reports it,
  gives the clustered sign test (n = 13, p = 0.0034; n = 15, p = 0.00098 on the 2026-12-23
  corpus), and stops counting reason (i) as support for Design B. README limitation 10 carries
  the same statement.
- **SF-5 — CLOSED BY DISCLOSURE.** The adverse control is now labelled a descriptive check with
  n = 10 per arm and no inferential weight. Acceptable: the alternative (a permutation p on a
  10-vs-10 median) would have implied a precision the design does not have.
- **SF-6 — CLOSED.** §1.3 gives the cut date, the current count (202), and §9 repeats the cut
  date in the reproduction block so a reader who clones is not surprised by a different count.

## NITs applied

N-1 (six weeks, not 43 sessions), N-2 (CL:184 labelled as the fiction), N-3 (max labelled),
N-4 (both 17/65 and 15/65), N-5 (4-modes hypothesis stated once, in §10).

---

**Round 2 ends here.** No blocking items. The paper is publishable at M8. The one thing I would
still say to the outside reader: the date channel's *direction* is now supported by both designs
and its *size* is not settled — the paper says this in three places, which is enough.
