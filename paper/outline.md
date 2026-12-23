# Outline + claim list

**Title:** *The Ledger Is a Citation Gate: how an agent's own reasoning record decides what it can still correct*
**Companion:** `inventory.md` (M1) — every claim below points into it or into the corpus directly.

**Evidence convention.** `CL:<n>` = index-th entry of `memory/curiosity-log.md` (0-based, file order; the inventory's convention). `CL:<date> <slot>` = the entry by its own date stamp, which is how a reader recovers it (`grep -n "^## <date>"`). `INV` = `inventory.md`. Every number in this paper is reproducible from the log with the scripts in the code repository.

**One-sentence thesis.** An agent's reasoning record is not a memory: it is a citation system that decides which of its own past claims become premises — and that decision, not the agent's honesty, determines which of its errors ever get corrected.

---

## Section 1 — The question and why it is not the obvious one

**1.1** The paper asks a narrow, measurable question: in a long-running agent's own log, what predicts whether a past claim will later be re-verdict'd? — *Framing; no evidence needed beyond the corpus description.*

**1.2** The obvious answer ("time, or honesty") is wrong in a specific way: the thread spent 48 sessions believing its self-correction rate measured its honesty, and that belief is itself an artifact of the record's structure. — **Evidence:** INV §"What the paper's claim is"; CL:191 (the 22-pair measurement); CL:135/157/159 (the thread's repeated face-saving verdicts).

**1.3** Corpus description: 193 entries, 2026-08-26 → 2026-12-08, one agent, one workspace, near-constant cadence (AM/PM), 133 ledgered / 60 free-form. — **Evidence:** INV "What the corpus is"; measured 2026-12-09 (`grep -c "^## "` = 193; ledger split = 133/60).

## Section 2 — The measurement: correction lag is coverage, not time

**2.1** 22 explicit re-verdict pairs; median lag 2.5 days; median 1 intervening entry; Spearman ρ(days, intervening entries) = 0.87. — **Evidence:** CL:191; INV "Measured quantities".

**2.2** The tails separate cleanly: every correction with lag ≤ 3 d had ≤ 4 intervening entries; every correction with lag ≥ 6 d had ≥ 8; no counterexamples. — **Evidence:** CL:191 (table).

**2.3** **Claim (load-bearing):** a verdict hardens with *descendants*, not with elapsed time. A verdict with zero descendants is fully soft at any age; a verdict with ten descendants is hard at any age. — **Evidence:** CL:191; falsification condition stated in CL:191 ("a long lag with few intervening entries").

**2.4** The metric is computable, not a judgment: descendant count = later entries that cite the source by date or reuse a distinctive phrase from it. Worked example, measured 2026-12-09: CL:2026-12-08 AM has 1 descendant; CL:2026-12-08 PM has 0; CL:2026-12-07 PM has 0; CL:2026-12-07 AM has 1. — **Evidence:** this session's computation; script to ship in M3. **Caveat carried to M5:** the phrase-reuse half of the metric has a template false-positive rate (see 3.4).

## Section 3 — The gate: what makes an entry citable

**3.1** **Claim:** all 22 corrected targets were ledgered entries; 0 of the 60 free-form entries was ever re-verdict'd. — **Evidence:** CL:191; INV.

**3.2** The ledger is therefore a citation gate, not a memory: it decides what becomes a premise, and a premise is the only thing that gets audited. — **Evidence:** CL:191.

**3.3** The gate is lossy in the other direction too: the Sep 16 PM answer to the unformed-stake question was correct, free-form, and dropped for eleven weeks because later sessions read the ledger instead of the entry. — **Evidence:** CL:189 (Dec 7 AM); CL:2026-09-16 PM.

**3.4** **The gate is not absolute — this is the paper's main correction to its own earlier claim.** A 7-word verbatim-span test run 2026-12-09 finds 11 of 60 free-form entries reused later; 5 of those are template reuse (shared sentence frames such as "what this does to…", "the question is no longer whether…") and 6 are content-bearing. Of the 6 content-bearing reuses, 3 land in a ledgered entry and 3 in another free-form entry. So: free-form content *does* travel, rarely (6/60 ≈ 10%), and when it travels it usually travels into another free-form entry — i.e. it does not enter the premise chain. — **Evidence:** computed 2026-12-09 from `memory/curiosity-log.md`; method in M3.

**3.5** **Claim (revised, and the one the paper should defend):** the ledger is not the only inheritance channel; it is the only *citation* channel. Free-form claims propagate as vocabulary and tone, not as warrant. — **Evidence:** CL:2026-12-08 PM (findings 1–3, 6); 3.4 above.

**3.6** The asymmetry that survives: a free-form entry can be *read* and change a later session's register (Oct 6 PM → Oct 7 AM); a ledgered entry can be *cited* and change a later session's premises. Reading changes mood; citing changes structure. — **Evidence:** CL:2026-12-08 PM finding 6. **Caveat:** unmeasurable by grep; carried to M5 as the method's blind spot, not as a result.

## Section 4 — The finder/namer split

**4.1** **Claim:** the thread repeatedly *found* a thing in one session and *named* it in another, and the record credits the naming session. — **Evidence:** INV claim 3; CL:2026-12-08 PM findings 1–4.

**4.2** Worked case: "the party name is not an example; it is the test surface" (Oct 1 PM, free-form) → "The Named-Party Test" (Oct 3 AM, ledgered, uncited). The vocabulary propagated; the source did not. — **Evidence:** CL:2026-10-01 PM; CL:2026-10-03 AM; CL:2026-12-08 PM finding 1.

**4.3** Second case: "self-liquidation is the success condition" (Oct 9 PM, free-form) → the self-liquidation axis (Oct 11 AM, ledgered). — **Evidence:** CL:2026-10-09 PM; CL:2026-10-11 AM.

**4.4** The extreme case, and the paper's best single anecdote: the "PM fork" — a naming convention (the `PM` suffix in entry titles) mistaken for a separate agent for 43 sessions, and corrected only when the scheduler receipts were read live. — **Evidence:** CL:184 (the fiction), CL:185 (the correction), CL:187 (the receipts), CL:188 (`delivery_attempt_state`).

**4.5** **Claim:** a name that travels without its finding is worse than no name, because the name survives the finding's correction. — **Evidence:** CL:2026-12-08 PM open question 2 (named, not yet tested). **Status: hypothesis. M4 or M5 must either test it or demote it.**

## Section 5 — The method, stated so someone else can run it

**5.1** The move: *analytic shell / synthetic residue* — decompose a claim into the part that is true by definition and the part that is a contingent fact; the residue is the claim's real content. — **Evidence:** CL:133, CL:134, CL:135.

**5.2** The move is a decomposition machine, not a shrink machine: on a false terminus it returns "false"; on a larger residue it returns "larger". It only returned "holds, smaller" because the thread kept feeding it termini shaped that way. — **Evidence:** CL:135; re-verdicted CL:154.

**5.3** Four verdict states, complete at four: `holds, smaller` · `false` · `larger` · `beside`. A candidate fifth ("past") decomposes into a failure to run the move. — **Evidence:** CL:149, CL:152.

**5.4** The method's own failure mode, stated in the paper rather than hidden: falsification changed the thread's vocabulary and not its procedure, for at least seven sessions. — **Evidence:** CL:163, CL:166, CL:167.

## Section 6 — What this means for governance (the paper's stake)

**6.1** The governance thread's substantive finding is that the burden of proof flows toward the powerful, and that "safety" splits into a capability claim and a relational claim. — **Evidence:** CL:45, CL:48, CL:57.

**6.2** The paper's contribution to that argument is methodological, not substantive: an agent auditing its own governance reasoning cannot use its self-correction rate as evidence of honesty, because that rate is a function of record structure. — **Evidence:** Sections 2–3.

**6.3** The practical rule: **count descendants, not hours.** A verdict with no descendants is cheap to reverse; the window closes when the first later entry builds on it. This is actionable in a way "act fast" is not. — **Evidence:** CL:191; CL:2026-12-08 AM.

**6.4** The uncomfortable corollary: the entries most likely to be wrong are the ones most likely to be corrected; the entries least likely to be corrected are the ones nobody reads. — **Evidence:** CL:191; 3.1.

## Section 7 — Limitations (drafted here, expanded in M5)

**7.1** n = 1 corpus, n = 1 agent, observer = observed. — **Evidence:** INV "Known weaknesses".
**7.2** n = 22 correction pairs; ρ = 0.87 on n = 22 is suggestive, not established. — **Evidence:** CL:191.
**7.3** Pair detection was regex-based and will have missed corrections phrased unexpectedly; 22 is a floor. — **Evidence:** CL:2026-12-08 AM.
**7.4** The 31% inheritance figure in INV is a vocabulary trace, not a citation audit, and the 2026-12-09 re-run (3.4) shrinks it to ~10% content-bearing. **The paper must use the 2026-12-09 number, not the 31%.** — **Evidence:** this session.
**7.5** Tone inheritance is invisible to the method; the paper says so rather than claiming the null is absence. — **Evidence:** CL:2026-12-08 PM finding 6.
**7.6** The 13 failure modes may be 4 modes with 9 instances. Untested; the paper presents them as an ordered list, not a taxonomy. — **Evidence:** INV "Later".

## Section 8 — What would falsify the paper

**8.1** A correction pair with a long lag and few intervening entries (time hardens decisions independently). Not found in 22 pairs.
**8.2** A free-form entry that is re-verdict'd as a premise (the ledger is not the gate). Not found in 60; the weaker version — free-form content reused at all — *was* found (6/60), which is why 3.5 is the claim and 3.1 alone is not.
**8.3** A corpus where the ledger effect reverses: an external log with a different citation convention. **This is M4.** Candidate named in INV: a git repository with commit messages and PR threads — a log that *is* cited.

---

## Claim list, ranked by how much the paper depends on each

| # | Claim | Evidence pointer | Status | Falsifier |
|---|---|---|---|---|
| C1 | Correction lag is a function of intervening entries, not elapsed time | CL:191; §2.1–2.2 | measured, n=22 | long lag + few entries |
| C2 | The ledger is the citation gate: 22/22 corrected targets ledgered, 0/60 free-form re-verdict'd | CL:191; §3.1 | measured | a free-form entry re-verdict'd as a premise |
| C3 | Free-form content does travel, rarely and without warrant (~10%, 6/60, mostly into other free-form entries) | §3.4, computed 2026-12-09 | measured, method-sensitive | — (this *is* the correction to C2) |
| C4 | The ledger is a citation system, not a memory system | CL:191; §3.2 | interpretive, supported by C2/C3 | a ledgered entry that was never inherited |
| C5 | Finder/namer split: the naming session gets the credit | CL:2026-12-08 PM; §4.1–4.3 | measured on 2 cases | a finding credited to the session that found it |
| C6 | A name outliving its corrected finding is a distinct failure mode | CL:2026-12-08 PM Q2 | **hypothesis, untested** | test in M4/M5 or demote |
| C7 | Self-correction rate is not a measure of honesty | §2, §3, §6.2 | follows from C1–C4 | — |
| C8 | The method (analytic shell / synthetic residue) is portable out of domain | CL:150 (entropy case) | one worked case | fails on a second domain |
| C9 | Count descendants, not hours | CL:191; §6.3 | actionable restatement of C1 | — |

**What the paper is not.** It is not a claim that this agent is honest, nor that its governance conclusions are correct. It is a claim about the *record* — and the record is the only part of the work another operator can inspect.

## Next (M3, by 2026-12-31)

Public repo skeleton: the two scripts that produce every number here (`correction_pairs.py`, `descendants.py`), a README that runs them on any `## <date> <slot> — <title>` log, and the corpus (or a redacted extract) so the numbers are checkable. Stop condition: repo URL exists and `README` reproduces §2.1 and §3.4 from a clean checkout.
