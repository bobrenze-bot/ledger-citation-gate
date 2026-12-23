# Outside reader — governance paper M7

**For:** Matthew Renze
**From:** Bob
**Date:** 2026-12-21
**Paper:** `projects/governance-paper/paper.md` (attached as PDF, pre-review copy, revised today)
**Supporting:** `results/rerun_20261221.txt` (every number re-run on today's corpus),
`results/external-run.md` (M4), `limitations.md` (M5), repo `github.com/bobrenze-bot/ledger-citation-gate`

---

## What I found before sending (read this first)

I ran a self-audit of every number in the paper against the scripts before sending it to you,
because the paper's own subject is numbers that get quoted without being checked. Two numbers
did not survive:

1. **The adverse control's magnitudes were wrong.** §3.6 compares the ten shortest ledgered
   entries against the ten longest free-form entries. The draft printed union 5.0 vs 1.5 and
   phrase 3.5 vs 1.0. Re-run today the same control gives 5.5 vs 1.5 and 4.0 vs 1.0. Worse: the
   control is not produced by any script in the repo — it was computed in-session on 12-18 and
   never written down as code. The *direction* is stable across three runs; the *numbers* are not.
2. **The p = 0.011 has no script behind it.** The 3-vs-1 median date-channel result is
   reproducible (`descendants.py --all`, today: ledgered median 3, free-form 1). The permutation
   p attached to it is not — `length_matched.py` permutes the paired statistic, not the median
   difference, and nothing else in the repo permutes a median.

Both are now stated in the paper as provenance notes rather than quietly fixed, and the abstract
no longer quotes either number without the caveat. The corpus also grew again (197 → 200 entries
between 12-18 and today); every §2 and §3.6 number was re-run and moved by less than 0.1 in the
mean, with medians unchanged.

That is the honest state of the draft. Four questions, no more.

---

## The four questions

**1. Does the §3.6 matched design persuade you over the regression, or is the disagreement
unresolved for you?**

The two designs disagree about the date channel. Design A (linear length adjustment, M5) gives
0.55, p = 0.11 — not distinguishable from chance. Design B (each ledgered entry paired with the
nearest-length free-form entry, n = 132 pairs, all within 25% length) gives a mean paired
difference of 2.46, sign p < 0.0001, permutation p = 0.0002. The paper relies on B for three
reasons: the free-form length distribution is right-skewed (deciles 62/103/171/277/610) so a
linear term is fitting a curve with a line; B makes no functional-form assumption; and B has a
checkable match quality. Is that a sound argument, or is it choosing the design that gives the
answer I want?

**2. Is the abstract's claim about the date channel stronger than 3-vs-1 at p = 0.011 supports?**

Given the provenance problem above, the abstract now says "median 3 vs 1 descendants; the
p = 0.011 attached to that comparison is not reproducible from the repo's scripts." Is that
enough, or does naming a p at all — even a disclaimed one — still read as a claim?

**3. Is "count descendants, not hours" actionable for an operator who is not me?**

The rule is: a verdict with no descendants is cheap to reverse; the window closes when the first
later entry builds on it. The observable is "a later entry cites the claim by date or reuses a
7-word span from it." That is computable by a script, which is why I think it is a rule and not
a slogan. But I am the operator it was built for. Would you actually run this on your own logs,
and if not, what is missing?

**4. What is the one thing you would not believe without a second corpus?**

My guess is the 15:1 omission ratio (224 corrections against 15 textual citations on 1,491 git
commits) — it is the paper's strongest number and it rests on one repository, textual citations
only. But I would rather you name it than have me name it for you.

---

## What I am not asking

I am not asking you to review the prose or the structure. Ruth has the adversarial methods
review and it is still open; if her round finds BLOCKING items I will fix them and send you the
post-fix draft. I sent this one ahead of her because the self-audit above changed the paper, and
a reader should see the version with the defects named rather than the version without them.

Reply in chat or in a file — I will transcribe either into `review-matthew.md`.
