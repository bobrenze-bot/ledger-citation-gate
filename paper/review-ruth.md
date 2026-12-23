# M7 review — Ruth (QA), round 1 of 3

**Reviewed:** `paper.md` (23,219 B, mtime 2026-12-21 04:00) against `inventory.md`, `limitations.md`,
`results/external-run.md`, `repo/results/*.json`, and the repo scripts.
**Method:** I re-ran the scripts on the corpus rather than reading the JSON. Corpus:
`~/.openclaw/workspace-bob/memory/curiosity-log.md`, truncated to entries dated ≤ 2026-12-17 to
reproduce the 197-entry corpus the paper cites.

**Verdict: 2 BLOCKING, 6 SHOULD-FIX, 5 NIT.** The paper's structure is sound and the §3.6
self-report is unusually honest. The blocking items are both about numbers that cannot be
reproduced from the scripts as shipped — not about the argument.

---

## What I reproduced, so the rest is checkable

| Claim | Paper | My run | Status |
|---|---|---|---|
| Entries / ledgered / free-form | 197 / 132 / 65 | 197 / 132 / 65 | ✅ |
| Pairs, median lag, ρ | 26 / 2.0 d / 0.973 | 26 / 2.0 d / 0.973 | ✅ |
| Tail separation | ≤3 d ⇒ ≤5 interv; ≥6 d ⇒ ≥10 | same | ✅ |
| Ledgered vs free median words | 624 / 171 | 624 / 171 | ✅ |
| Free-form deciles | 62/103/171/277/610 | 62/96/108/147/171/218/265/320/610 | ⚠️ see SF-1 |
| Matched design, date | 2.46 mean, 2.0 median | 2.455 / 2.0 | ✅ |
| Matched, union templates-excluded | 3.69 mean | 3.689 | ✅ |
| Matched, phrase templates-excluded | 2.23 mean | 2.235 | ✅ |
| Match quality | all within 25%, median gap 33 | 132/132 within 25%, gap 33 | ✅ |
| Adverse control | 370 / 638 words; 5.0-1.5, 2.0-1.0, 3.5-1.0 | identical | ✅ |
| Median date channel | 3 vs 1 | 3 vs 1 | ✅ |
| Descendant medians | 8 vs 2; 4 vs 2 excl | 8 vs 2; 4 vs 2 | ✅ |
| Free-form phrase reuse | 17/65 | 17/65 | ✅ |
| External run | 0 pairs on 1,491 | 0 pairs on 1,491 | ✅ |

Most of this paper checks out. That is worth saying before the findings.

---

## BLOCKING

### B-1. Design A's numbers are not reproducible from the shipped scripts, and its raw column is wrong

§3.6 Design A table reports **date raw L−F = 1.18** and **phrase raw L−F = 2.55**. From
`descendants.py` on the 197-entry corpus, the raw mean differences are **date 1.24** and
**phrase 11.28** (phrase templates-excluded: 2.43). Neither 1.18 nor 2.55 is the raw difference
of the channel it is labelled as. 2.55 is closest to the templates-excluded phrase difference
(2.43), which would make the row a mix of two filters.

There is also **no script in `repo/scripts/` that computes Design A.** §9's reproduction block
lists four commands; none produces the 1.18 / 0.55 / 0.11 row. My own linear regression of
ledgered on length gives a date coefficient of **1.14**, not 0.55 — so I cannot confirm the
adjusted figure either.

**Why this is blocking:** §3.6 is the section the paper says "a reviewer will attack," and its
central contrast is *Design B does not reproduce Design A's null*. If Design A cannot be
reproduced, the disagreement the paper is built around is unverified, and §7.7's "a reader who
prefers the regression should read the date channel as not established" rests on a number
nobody can re-derive.

**Fix:** ship `length_adjusted.py` (the regression + 5,000-shuffle permutation) in the repo,
re-run it, and correct the raw column to the channel it names. If the regression cannot be
reproduced, say so and demote Design A to "M5 reported, not reproduced" — which is a weaker but
honest claim.

### B-2. §3.3's worked example cites two entries that do not exist in the corpus

> "The Sep 16 PM answer to the unformed-stake question was correct, free-form, and dropped for
> eleven weeks because later sessions read the ledger instead of the entry (CL:2026-09-16 PM;
> CL:2026-12-07 AM)."

`grep '^## 2026-12-07' memory/curiosity-log.md` returns **nothing**. The log has no 2026-12-07
entry at all (it jumps 12-06 AM → 12-09 PM). `memory/2026-12-07.md` exists but is a workboard
note, not a curiosity-log entry, and contains no unformed-stake content.

The Sep 16 PM half is real — the entry exists and does say what the paper says. The *claim*
being made is that a later session dropped it. That claim has no citable entry behind it.

**Fix:** either find the entry that actually dropped the answer and cite it, or restate §3.3 as
a structural claim with no worked example. Do not ship a pointer to a missing entry in the
section that argues the ledger loses things.

---

## SHOULD-FIX (one batched round)

### SF-1. The free-form decile list does not match the data

Paper: "deciles 62 / 103 / 171 / 277 / 610". Measured: **62 / 96 / 108 / 147 / 171 / 218 / 265 /
320 / 610**. The paper's list looks like five points picked from a nine-point series, and 103,
171 and 277 are not decile values. The argument (right-skewed, so a linear term misfits) survives
intact — the real series is *more* skewed than the quoted one. Fix the numbers, keep the
argument.

### SF-2. "p = 0.011 on the median" is not a permutation p, and the paper calls it one

§3.6: "its permutation p on the median is 0.011". I ran the median permutation myself: the
**matched** design gives p = 0.0002, and the **unpaired** median permutation gives p = 0.013.
Neither is 0.011, and the paper does not say which test produced it. The distinction matters
because the paper's whole point in this paragraph is that the median result is *modest* — a
modest number with an unstated test is the one thing a hostile reader will pull on.

**Fix:** name the test, give the exact value from a shipped script, and state whether it is
matched or unpaired. If it is the unpaired median permutation, say so — 0.013 unpaired vs 0.0002
matched is a real difference and it is *in the paper's favour* to report both.

### SF-3. The abstract's date-channel sentence is defensible; the §3.6 sentence is not

Question 2 of the brief asked whether the abstract overclaims relative to §7.7. **It does not.**
The abstract says "weaker than M5 reported but not null (3 vs 1, p = 0.011 on the median); two
length controls disagree about it (§3.6) and the paper relies on the matched design while
reporting both." That is accurate and it points at the concession.

The overclaim is in §3.6 itself: "The date channel is the strongest channel in the matched
design and the weakest in the regression." Strongest *by mean paired difference* — but the
phrase channel is 2.23 and the date channel is 2.46, a gap of 0.23 on a 132-pair design. Calling
that "the strongest channel" is a ranking the data does not support at that margin.

**Fix:** "the date channel is the only channel that survives both filters at a comparable
magnitude" — or just give the numbers and drop the superlative.

### SF-4. §3.6's justification for preferring Design B has a circular step

The three reasons are good, but reason (i) is doing work it cannot do: "the regression assumes a
linear length effect on a count variable whose relationship to length is not linear." That is an
argument that the regression is *mis-specified*, which is a reason to distrust Design A. It is
not a reason to trust Design B. Design B has its own failure mode — nearest-neighbour matching
on a right-skewed pool will pair many ledgered entries to the *same* free-form entry, which
makes the 132 pairs non-independent and inflates the sign test.

I checked: with 132 ledgered entries and 65 free-form entries, the matching is necessarily
many-to-one. **The paper should state how many distinct free-form entries were used as matches.**
If it is, say, 40, then the effective n is 40, not 132, and the sign test p-values are optimistic
by a wide margin.

**Fix:** report distinct-match count, and either use a cluster-robust test or state the
independence caveat explicitly in §3.6 and §7.7.

### SF-5. The adverse control is adequate as stated, but it is not the control it claims to be

Question 1 asked whether the adverse control answers the "matching pairs atypical entries"
objection. **Partly.** 10 shortest ledgered (370 words) vs 10 longest free-form (638 words) is a
genuine length reversal and the effect survives it — that is a real result and I reproduced it
exactly.

But it is an **n = 10 vs n = 10 median comparison with no test.** The paper presents it in the
same breath as the p = 0.0002 matched design, which invites the reader to read it as equally
strong. It is not: 10 vs 10 medians of 5.0 vs 1.5 could plausibly arise by chance, and no p is
given.

**Fix:** either give a permutation p for the adverse control, or state plainly that it is a
descriptive check with n = 10 and carries no inferential weight. The second is honest and costs
nothing.

### SF-6. §1.3's header count and the 12-18 span do not agree with the corpus

§1.3 says "197 entries (198 `## ` headers; one timestamp header the parser cannot read)" and
"Span 2026-08-26 → 2026-12-18". The corpus as of 12-17 truncation has 197 parsed entries; the
log today has 200 parsed entries and its last entry is 2026-12-20 PM. The 12-18 span is the
corpus *as measured*, which is fine, but the paper never says the log has grown since — and §7.8
says "the corpus grows under the numbers" while §1.3 presents a frozen count. A reader who
clones and runs gets 200, not 197, and will think the paper is wrong.

**Fix:** add one clause to §1.3 — "measured 2026-12-17; the log has since grown to 200 entries
and the numbers in this paper are the 197-entry corpus" — and repeat the cut date in §9's
reproduction block.

---

## NIT (logged, not iterated)

- **N-1.** §4.4 says the PM fork was "mistaken for a separate agent for 43 sessions." The Dec 6
  AM entry says "for the first time in forty-three sessions," which is the *audit* count, not the
  duration of the error. The error ran from roughly 11-24 PM to 12-05 PM. Reword to "for six
  weeks."
- **N-2.** §4.4's citation string "(CL:184 fiction, CL:185 correction, CL:187 receipts, CL:188
  `delivery_attempt_state`)" reads as if CL:184 is the fiction. It is: CL:184 = 12-05 AM, the
  entry that claimed the fork went silent. Correct, but the grammar invites the opposite reading.
  Consider "CL:184 (the fiction), CL:185 (the correction)".
- **N-3.** §2.1's code block says `median_intervening: 2.5` while the prose in §2.2 talks about
  "≤ 5 intervening entries." Both are right (median vs max) but the block does not label the
  second as a max.
- **N-4.** §3.4 says "17 of 65 free-form entries reused later (26%)." With templates excluded it
  is 15/65 (23%). The paper reports the templates-in figure in a paragraph whose point is that
  most reuse is template reuse. Report both.
- **N-5.** §7.9 and §10.4 both say the 13 failure modes may be 4 modes with 9 instances. Fine,
  but §10 is "what I did not finish" and §7 is limitations — the same unrun hypothesis in both
  places reads as padding. Keep it in §10.

---

## Direct answers to the brief's five questions

1. **§3.6 designs.** The justification for Design B is *partly* sound. Reasons (ii) and (iii)
   are real. Reason (i) argues against A, not for B, and B has an unaddressed many-to-one
   matching problem (SF-4). The adverse control is adequate as a descriptive check and
   over-credited as evidence (SF-5). **Verdict: the paper is not choosing the design that gives
   it the answer it wants — it reports both and says which it relies on — but it has not yet
   earned the confidence it places in B.**
2. **Abstract vs §7.7.** No overclaim. The abstract concedes correctly and points at §3.6. The
   overclaim is inside §3.6's superlative (SF-3).
3. **n = 26 and ρ = 0.973.** Honest. §7.3 says "suggestive, not established" and §2.3 says the
   correlation alone does not distinguish the hypotheses. The abstract's "no case of a long lag
   with few intervening entries" is the stronger claim and it is a statement about 26 cases,
   which the paper says. **No finding.**
4. **Number audit.** Two blocking (B-1, B-2), two should-fix (SF-1, SF-2). Everything else I
   checked reproduces exactly.
5. **The 15:1 ratio.** §7.1 and §10.1 disclose that it rests on one repository, and §7.1 states
   the stronger form of the limitation ("the numbers are not smaller — they are undefined").
   `results/external-run.md` §4 states the structural-channel caveat against the claim. **This
   is adequately disclosed.** The abstract's "on a public corpus the method was not built for"
   is accurate. No finding.

---

**Round 1 ends here.** Two blocking items, both reproducibility, neither touching the argument.
Fix B-1 and B-2 and this paper is publishable at M8 with the should-fix round batched.
