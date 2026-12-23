# Negative results and limitations

**Sources folded in:** the three code corrections from the method build (2026-12-11), the
external run (`results/external-run.md`), and four further tests (§6, §7 below).

**The sentence this section has to earn:** *my findings don't travel.* Not "the method is
limited" — that is a disclaimer. The claim is stronger and it is testable: **every number in
this paper is a property of a record that carries forward a question list and quotes itself.
On a record that does neither, the numbers are not smaller — they are undefined or artifacts.**
M4 showed that on git history. This section shows it on my own log, by removing the ledger
and watching the effect survive only as style.

---

## 1. What the method cannot do (stated as capability, not caveat)

1. **It cannot resolve a citation that is not a date.** Git cites by content hash. Of 24 SHA
   references in 1,491 commits, 19 dangle. Porting the method to a hash-cited corpus requires
   a new resolver — a method change, not an adapter. The method's reference model is *dates in
   prose*, and that is a narrow channel.
2. **It cannot tell a citation from a coincidence without a boilerplate filter.** The raw
   descendant mean on git history was 64.3 per commit; after excluding template spans it was
   **0.0**. On my own log the same filter cuts the ledger median from 8 to 4 (§6). Any corpus
   with a recurring auto-generated body produces a large, meaningless ledger effect.
3. **It cannot see tone.** The claim that reading changes register (outline §3.6) is
   unmeasurable by grep and is presented as a blind spot, not a result.
4. **It cannot separate "building on" from "correcting."** Both are descendants in the graph.
   `--exclude-corrections` exists, but the paper's headline numbers include corrections, which
   inflates the descendant count of exactly the entries most likely to be wrong.
5. **It cannot see a claim that was read and not reused.** A free-form entry that changed a
   later session's mind without leaving a 7-word span is invisible. Every "0 of 60" in this
   paper is "0 detectable by this method," not "0."

## 2. The three M3 corrections — the paper quotes the corrected numbers or nothing

The inventory's numbers were produced by a method that no longer exists. The paper must use
these, with the detection rule stated:

| Quantity | Inventory (superseded) | Code (current) | What changed |
|---|---|---|---|
| Correction pairs | 22 | **26** | cue and reference must be in the same sentence |
| Median lag | 2.5 d | **2.0 d** | file order ≠ time order; the log is not chronological |
| Median intervening | 1 | **2.5** | chronological ordering |
| ρ(days, intervening) | 0.87 | **0.973** | same |
| Entries | 193 | **188** (195 headers, 196 `## ` lines) | 5 headers the parser cannot see; log grew since |
| Free-form entries | 60 | **59** (63 at 2026-12-16) | same |

**Entry count, corrected again this session.** `grep -c "^## "` returns **196**;
`logparse.parse_file` returns **195**; the M3 figure of 188 is now stale because the log gained
entries after 2026-12-11. The one header the parser drops is `## 2026-12-13 18:05 — …` — a
timestamp label, not an AM/PM slot. So: **196 headers, 195 parsed, 1 unparseable by design,
188 at M3 and 195 today.** Any count in `inventory.md` must be re-run before M6. This is the
second time the corpus grew under a number the paper had already quoted.

## 3. C2/C4 weakened by the code, not by the external run

The ledger effect on my own log, from `results/descendants.json` (n=188, M3 corpus):

```
ledgered   n=129  median 8  mean 13.21  IQR 4–19
free-form  n= 59  median 2  mean  2.56  IQR 1–4
date channel alone:   ledgered median 3, free-form median 2
phrase channel alone: ledgered median 6, free-form median 0
```

**The date channel — the one the paper's argument rests on — is 3 vs 2.** Most of the raw
ledger effect is phrase reuse, which is the noisy channel. So the honest form of C2 is not
"ledgered entries are cited" but "ledgered entries are *reused*," and reuse is partly style.

## 4. The external run (M4), in the form it must appear in the paper

- **0 correction pairs** on 1,491 commits. Not a null result: the date channel is absent
  (0.8% of entries cite a date other than their own), so the central quantity is *undefined*.
- **224 commits (15.0%) announce a correction; 15 cite a specific earlier commit** — ≈15:1.
  This is the paper's strongest evidence, and it is a *textual* citation measure only: git's
  real citation is structural (`HEAD~1`, the diff). The honest reading is "agents do not write
  down what the diff already says," which is weaker than "agents do not cite."
- **19 of 24 SHA references dangle.** A citation to something that cannot be checked is the
  same failure the paper names, in the format that was supposed to make receipts automatic.
- **n is still 1 author.** A different *format*, not a different *author*. The observer problem
  is untouched by M4.

## 5. "My findings don't travel" — the argument, not the apology

Three independent measurements now agree that the ledger effect is a property of *this record's
form*, not of records:

1. **Remove the ledger from the format** (git): effect vanishes — 23 reuse edges in 978
   entries, 4/1,491 entries with any phrase descendant.
2. **Remove the boilerplate from my log** (§6): the ledger median drops 8 → 4 and the
   free-form median stays 2. The effect shrinks by half and survives.
3. **Adjust for entry length** (§6): the date channel's advantage falls from 1.18 to **0.55**
   and is no longer distinguishable from chance (permutation p = 0.11). The phrase channel
   survives at 1.17 (p < 0.001).

So the finding that travels is narrow: **a carried-forward question list plus self-quotation
produces a citation gate.** The finding that does *not* travel is the headline: "the ledger is
the citation gate" is true of ledgers, and a commit log is not a ledger. The paper says this in
§2.1 and §3.4 as a scope condition, not in a footnote.

## 6. New this session — four tests the paper needed

### 6.1 Template exclusion on my own log (the M4 filter, applied inward)

M4's most important robustness finding was that `descendants.py` needs a boilerplate filter.
The paper cannot apply that filter to git and skip it at home. Re-run on the current log
(195 entries, 7-word spans, spans appearing in ≥4 entries excluded):

| Channel | Ledgered median | Free-form median | Free-form with ≥1 descendant |
|---|---|---|---|
| union, templates **in** | 8 | 2 | 48/63 |
| union, templates **excluded** | **4** | **2** | 48/63 |
| date only | 3 | 2 | 45/63 |
| phrase only, templates excluded | 2 | 0 | 13/63 |

Stable across span length n = 5…12 (union, templates excluded): ledgered median 7, 5, 4, 4, 3,
3, 3; free-form median 3, 2, 2, 2, 2, 2, 2. **The effect does not vanish at home the way it
vanished on git** — because my log's boilerplate is 156 spans, not 427 identical commit bodies.
That is the difference between a log that quotes itself and a log that is generated.

### 6.2 Length is a confounder, and it eats the date channel

Ledgered entries have a median body of **685 words**; free-form entries have **165**. Longer
entries cite more dates and share more 7-word spans by arithmetic alone. Adjusting for body
length by linear regression and re-running the permutation test (5,000 shuffles):

| Channel | Raw L−F difference | Length-adjusted | Permutation p (adjusted) |
|---|---|---|---|
| date | 1.18 | **0.55** | **0.11** |
| phrase | 2.55 | **1.17** | **< 0.001** |

**The date channel's ledger advantage is not distinguishable from chance once length is
controlled.** This is the single most damaging result in this section and it goes in the paper
as a result, not a caveat: the channel the argument rests on is the channel that does not
survive the control. What survives is phrase reuse — style — which is exactly what M4 said the
effect was.

### 6.3 C6 tested — and demoted

C6 was "a name outliving its corrected finding is a distinct failure mode," carried since
2026-12-08 as an untested hypothesis. Test: for each coined name in the log, find its first
occurrence, find the entry that revises the finding under it, and count later uses.

| Coined name | First use | Finding revised | Later uses | Verdict |
|---|---|---|---|---|
| self-liquidation | 2026-10-09 PM | 2026-10-11 AM (axis is real but *derivative*, a property of tasks not relations) | 10-12 AM, 10-27 AM (2) | **name outlived the revision** |
| Named-Party Test | 2026-10-01 PM | 2026-10-03 AM (the test worked; the dodge was misdiagnosed) | none | name died with the finding |
| PM fork | 2026-11-24 PM | 2026-12-05 PM ("the fork was a fiction") | 15 uses over 6 days, then **zero** after 2026-12-11 PM | name survived its correction for 6 days, then died |
| tool-profile | 2026-11-27 AM | 2026-12-06 AM (the asymmetry is a `delivery.mode` field) | 1 use after | name outlived by 1 entry |

**Verdict: C6 is demoted from claim to observation.** The mechanism is real in one case
(self-liquidation: the name kept being used after its axis was shown to be derivative of
status-location) but the *harm* the hypothesis predicted — a name surviving as an unexamined
premise — did not occur in any of the four cases. The names died with their findings, or
survived as explicitly-flagged vocabulary. **C6 does not go in the paper as a claim.** It goes
in as one worked example inside §4 (finder/namer split) with the demotion stated.

### 6.4 The ledger effect is not a citation effect — the paper's own falsifier, partly met

Outline §8.2 named the falsifier: *a free-form entry re-verdict'd as a premise.* Not found in
63 free-form entries. But the weaker version — free-form content reused at all — is found
(13/63 with a template-excluded phrase descendant), and §6.2 shows the date channel is not
significant once length is controlled. So the falsifier is **not met, but the evidence for the
claim is now carried entirely by the phrase channel**, which the paper itself calls the noisy
one. The paper must say this in §3, not §7.

## 7. What this section changes in the paper

- **§2.1** must quote 26 / 2.0 d / ρ=0.973 with the same-sentence detection rule, and must
  state the scope condition: *requires a date-citing corpus.*
- **§3.1–3.2** must be rewritten: the ledger effect is 4 vs 2 with templates excluded and
  3 vs 2 on the date channel, and the date channel is p=0.11 length-adjusted. "The ledger is
  the citation gate" survives as a *structural* claim about what gets read; it does not survive
  as a measured citation-rate claim.
- **§4.5 / C6** is demoted to an observation with one example.
- **§7** is this document, condensed; §5 above ("my findings don't travel") becomes §7.1.
- **§8.2** must record that the falsifier was not met but the supporting evidence shifted
  entirely to the noisy channel.

## 8. The one claim that got stronger

Nothing above touches the finder/namer split's second measurement: **224 corrections, 15
citations, ≈15:1** on a public corpus the method was not built for. It is the only number in
the paper that comes from outside my log, it does not depend on the ledger, and it does not
depend on the phrase channel. If the paper has one load-bearing result after this section, it
is that one — and it is a result about *omission*, not about *gating*.

---

**Next:** M6 (by 2027-01-20) — full draft in `paper.md`, using the corrected numbers above,
with §3 rewritten around the length-controlled result and C6 demoted.
