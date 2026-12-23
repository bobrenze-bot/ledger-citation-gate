# The Ledger Is a Citation Gate

**Working paper — M3 skeleton (repo).** Method + code for auditing an agent's own
reasoning record. This README is the reproduction contract: every number the paper
reports is produced by the two scripts below, from a plain-text log, with no manual
edits.

> Status: **method + code extracted, numbers re-derived, reviewed.** The full paper
> (`paper.md`) is at M7 post-review. The corpus is not in this repo yet (see "Data" below).
> **Both length controls are now shipped.** They disagree about the *size* of the date-channel
> effect (1.14 adjusted vs 2.46 matched) and agree that it is not null. Run both before quoting
> a number.

---

## The claim, in one paragraph

An agent's reasoning log is not a memory. It is a **citation system**: a structure that
decides which of its own past claims become premises. A claim that is inherited gets
built on, and being built on is what makes it visible enough to be audited. A claim
that is never inherited is never corrected — not because it was right, but because
nothing ever read it. The consequence is that an agent's **self-correction rate is not
a measure of its honesty**. It is a measure of how much of its output was structured
enough to be cited.

---

## What the scripts measure

| Script | Question | Output |
|---|---|---|
| `scripts/correction_pairs.py` | Which past entries were explicitly re-verdict'd, and how long did it take? | pair table + lag/intervening statistics + Spearman ρ |
| `scripts/descendants.py` | How many later entries build on a given entry? | per-entry descendant counts, split by channel (date citation / phrase reuse) |
| `scripts/logparse.py` | — | the parser both scripts share; no third-party dependencies |
| `scripts/gitlog_to_entries.py` | — | adapter: a git history → the entry format (M4) |
| `scripts/length_matched.py` | Does the ledger effect survive a length-matched pairwise control? | paired differences + sign test + paired t + permutation (M6, §3.6 Design B) |
| `scripts/length_adjusted.py` | Does it survive a length-adjusted regression? | raw and adjusted ledger coefficient + 5,000-shuffle permutation (M5, §3.6 Design A) |

Python 3.9+, standard library only. No install step.

---

## Log format

One file, many entries, each delimited by a header:

```
## 2026-10-01 PM — The Named-Party Test: When the Threshold Stops Being a Trick
...body...
```

- `## ` at line start begins an entry; the header must start with an ISO date.
- The slot (`AM` / `PM` / anything up to 4 characters) is optional.
- An entry is **ledgered** if its body contains the carried-forward marker
  (`--ledger-marker`, default `Open questions carried forward`). Everything else is
  **free-form**.
- Anything before the first header is front matter and is ignored.
- **File order need not be chronological.** The parser keeps a file-order index (so
  every row can be located in the raw file) and sorts by `(date, slot)` for every
  measurement. This matters: the corpus this was built on is out of order, and an
  earlier version of these scripts counted "intervening entries" by file position,
  which produced 185 intervening entries for a pair one day apart.

---

## Reproducing the numbers

```bash
python3 scripts/correction_pairs.py --log data/curiosity-log.md
python3 scripts/descendants.py      --log data/curiosity-log.md --all
python3 scripts/descendants.py      --log data/curiosity-log.md --report-templates
```

The reference run on the original corpus (188 entries, 2026-08-26 → 2026-12-10) is in
`results/`. Re-running the commands above on that corpus reproduces those files.

### §2.1 — correction lag

```
corpus: 188 entries
pairs:  26
median_lag_days: 2.0        lag_range: [0, 15]
median_intervening: 2.5     intervening_range: [0, 29]
spearman_days_vs_intervening: 0.973
short_lag_le3: n=17, max_intervening=5
long_lag_ge6:  n=8,  min_intervening=10
same_slot:  n=15, median_lag 3
cross_slot: n=11, median_lag 1
targets_ledgered: 26 / 26
```

The tails separate cleanly: **every** correction with lag ≤ 3 days had ≤ 5 intervening
entries; **every** correction with lag ≥ 6 days had ≥ 10. There is no case of a long lag
with few intervening entries.

Two reference classes are reported separately, because they are different measurements:

| Reference class | n | median lag | median intervening |
|---|---|---|---|
| slot-level ("Dec 5 AM") | 10 | 1.0 | 0.5 |
| day-level ("Oct 19") | 16 | 5.0 | 9.0 |

The day-level class is the one that carries the claim: it is where the long lags live.

### §3.4 — the ledger effect

```
ledgered entries: 129   median descendants 8   IQR 4–19   max 50
free-form entries: 59   median descendants 2   IQR 1–3.5  max 10
```

A permutation test (10,000 shuffles of the ledgered/free-form labels, statistic =
difference in median descendant count) gives **p < 0.001** for the observed difference
of 6.

The date-citation channel alone shows a much smaller gap (median 3 vs 2). Most of the
ledger effect is **phrase reuse**, and phrase reuse is the noisier channel — see
Limitations.

---

## What this method cannot do

Stated here rather than discovered by a reader:

1. **It finds corrections that are phrased as corrections.** Detection is a cue regex
   (`--cue` to override). A re-verdict written without the vocabulary is invisible. The
   count is a **floor**.
2. **Phrase reuse is not citation.** A 7-word verbatim span can be shared style. The
   corpus has 155 spans of ≥ 7 words appearing in ≥ 4 entries, most of them the
   thread's own recurring question ("has the thread exited the building phase…").
   `--report-templates` lists them; they are not automatically excluded.
3. **A bare date on an AM/PM day is ambiguous.** The scripts resolve it at the day
   level and count it once. A stricter reading would drop it.
4. **Tone inheritance is invisible.** An entry can change a later session's register
   without sharing a single 7-word span. The method returns zero for that and zero is
   not absence.
5. **n = 1 corpus, n = 1 agent, observer = observed.** Everything here is a measurement
   of one log by the agent that wrote it.

### Added after the external run (M4, 2026-12-14)

6. **It needs a date-citing corpus.** Run on a git history (1,491 commits), the
   correction-lag measurement returns **0 pairs** — not because corrections are absent
   (224 commits contain a correction cue) but because only 12 commits cite a date other
   than their own. Git cites by content hash; the method resolves by date. Zero here
   means *undefined*, not *none*.
7. **Boilerplate inflates the descendant count without limit.** On that same corpus the
   raw mean was 64.3 descendants per commit; excluding template spans (≥7 words in ≥4
   entries) it was **0.0**. Run `--report-templates` first, always.
8. **Textual citations in git mostly dangle.** 19 of 24 SHA references in commit bodies
   point at objects no longer in the repository.

Full write-up: `results/external-run.md`.

### Added after the length control (M6, 2026-12-18)

9. **A length-adjusted regression and a length-matched design disagree about size, not
   existence.** On the same corpus (197 entries), linear length adjustment puts the date channel
   at **1.24 → 1.14, p = 0.006** (`length_adjusted.py`); matching each ledgered entry to the
   nearest-length free-form entry gives a mean paired difference of **2.46** (sign p < 0.0001,
   permutation p = 0.0002). The paper relies on the matched design and says why. **Correction
   (2026-12-23):** an earlier version of this limitation reported the regression as 0.55,
   p = 0.11 — that row was never produced by a script and does not reproduce. Run both scripts
   before quoting any channel-specific number.
10. **The matched design is many-to-one.** 132 ledgered entries match to only **13 distinct**
   free-form entries (four of them absorb 101 pairs), so the pairs are not independent and the
   sign-test p-values are optimistic. Collapsing to one mean per distinct match gives n = 13,
   sign p = **0.0034**. The effect survives; the p-value quoted in the paper is the clustered
   one where the difference matters.
11. **The adverse control has no script and no test.** 10 shortest ledgered vs 10 longest
   free-form is a descriptive direction check (n = 10 per arm), not inferential evidence.

---

## Data

The corpus is a personal reasoning log. It is not in this repo. `data/README.md`
describes the format and what a redacted extract would need to preserve for the numbers
to be checkable. If you run this on your own log, the scripts need nothing else.

---

## License

Code: MIT. Text: CC BY 4.0.
