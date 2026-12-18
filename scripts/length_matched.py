"""length_matched.py — the length-matched pairwise control for the ledger effect.

The regression in limitations.md §6.2 controls for entry length *in the mean*. A
reviewer's objection is that a regression can hide a nonlinearity: if the ledger
effect exists only among long entries, a linear term will smear it into "not
significant" while a matched-pair design would find it. This script answers that
objection directly.

Design
------
For each ledgered entry, find the free-form entry with the nearest body length
(word count, after provenance lines are stripped — the same text descendants.py
measures). That is one matched pair. Report the paired difference in descendant
count (union / date / phrase), a sign test, a paired t-test, and a permutation
test over the pairing itself.

This is a *control*, not a new result: it either supports the regression or it
kills the measured ledger effect. Both outcomes are reportable.

Usage
-----
    python3 scripts/length_matched.py --log LOG
    python3 scripts/length_matched.py --log LOG --json
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys

from descendants import _strip_breadcrumbs, _tokens, descendant_map
from logparse import parse_file

TEMPLATE_MIN_ENTRIES = 4


def body_words(entry) -> int:
    return len(_tokens(_strip_breadcrumbs(entry.body)))


def template_gram_set(entries, min_words: int = 7, min_entries: int = 4) -> set[tuple]:
    from collections import Counter

    seen: Counter = Counter()
    for e in entries:
        toks = _tokens(_strip_breadcrumbs(e.body))
        for i in range(len(toks) - min_words + 1):
            seen[tuple(toks[i : i + min_words])] += 1
    return {g for g, c in seen.items() if c >= min_entries}


def descendant_counts(entries, min_words: int = 7, exclude_templates: bool = False):
    """Per-entry (union, date, phrase) descendant counts, optionally template-filtered."""
    dmap = descendant_map(entries, min_words=min_words)
    if not exclude_templates:
        return {i: (v["count"], len(v["date"]), len(v["phrase"])) for i, v in dmap.items()}

    tset = template_gram_set(entries, min_words=min_words, min_entries=TEMPLATE_MIN_ENTRIES)
    grams = {}
    for e in entries:
        toks = _tokens(_strip_breadcrumbs(e.body))
        grams[e.index] = {
            tuple(toks[i : i + min_words]) for i in range(len(toks) - min_words + 1)
        } - tset
    out = {}
    for i, v in dmap.items():
        # recompute phrase channel with template spans removed
        phrase = 0
        for j in v["phrase"]:
            if grams[i] & grams[j]:
                phrase += 1
        out[i] = (len(set(v["date"]) | {j for j in v["phrase"] if grams[i] & grams[j]}),
                  len(v["date"]), phrase)
    return out


def matched_pairs(entries, counts, channel: int):
    ledgered = [e for e in entries if e.ledgered]
    free = [e for e in entries if not e.ledgered]
    if not free:
        return []
    pairs = []
    for e in ledgered:
        n = body_words(e)
        best = min(free, key=lambda f: (abs(body_words(f) - n), f.index))
        pairs.append((e, best, counts[e.index][channel], counts[best.index][channel]))
    return pairs


def sign_test(diffs) -> float:
    """Two-sided exact sign test p-value, ties dropped."""
    nz = [d for d in diffs if d != 0]
    n = len(nz)
    if n == 0:
        return 1.0
    k = sum(1 for d in nz if d > 0)
    # exact two-sided binomial with p=0.5
    from math import comb

    tail = sum(comb(n, i) for i in range(0, min(k, n - k) + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def paired_t(diffs) -> tuple[float, float]:
    nz = [d for d in diffs]
    n = len(nz)
    if n < 2:
        return 0.0, 1.0
    m = statistics.mean(nz)
    sd = statistics.pstdev(nz) * (n / (n - 1)) ** 0.5
    if sd == 0:
        return 0.0, 1.0
    t = m / (sd / n ** 0.5)
    # normal approximation for the p-value; n is large enough here
    from math import erf, sqrt

    p = 2 * (1 - 0.5 * (1 + erf(abs(t) / sqrt(2))))
    return t, p


def permutation_p(entries, counts, channel: int, observed: float, n_perm: int = 5000,
                  seed: int = 20261218) -> float:
    """Shuffle ledgered/free-form labels, keep the matched design, recompute the mean diff."""
    rng = random.Random(seed)
    labels = [e.ledgered for e in entries]
    vals = [counts[e.index][channel] for e in entries]
    words = [body_words(e) for e in entries]
    hits = 0
    for _ in range(n_perm):
        perm = labels[:]
        rng.shuffle(perm)
        led = [i for i in range(len(entries)) if perm[i]]
        fre = [i for i in range(len(entries)) if not perm[i]]
        if not fre or not led:
            continue
        diffs = []
        for i in led:
            best = min(fre, key=lambda f: (abs(words[f] - words[i]), f))
            diffs.append(vals[i] - vals[best])
        if statistics.mean(diffs) >= observed:
            hits += 1
    return (hits + 1) / (n_perm + 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--log", required=True)
    ap.add_argument("--ledger-marker", default="Open questions carried forward")
    ap.add_argument("--min-words", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    entries = parse_file(args.log, ledger_marker=args.ledger_marker)
    raw = descendant_counts(entries, min_words=args.min_words, exclude_templates=False)
    filt = descendant_counts(entries, min_words=args.min_words, exclude_templates=True)

    report = {"corpus": len(entries),
              "ledgered": sum(1 for e in entries if e.ledgered),
              "free_form": sum(1 for e in entries if not e.ledgered),
              "channels": {}}

    names = {0: "union", 1: "date", 2: "phrase"}
    for label, counts in (("templates_in", raw), ("templates_excluded", filt)):
        for ch, name in names.items():
            pairs = matched_pairs(entries, counts, ch)
            diffs = [p[2] - p[3] for p in pairs]
            mean_diff = statistics.mean(diffs) if diffs else 0.0
            t, p_t = paired_t(diffs)
            report["channels"][f"{label}/{name}"] = {
                "n_pairs": len(pairs),
                "mean_diff": round(mean_diff, 3),
                "median_diff": statistics.median(diffs) if diffs else 0,
                "ledgered_wins": sum(1 for d in diffs if d > 0),
                "free_wins": sum(1 for d in diffs if d < 0),
                "ties": sum(1 for d in diffs if d == 0),
                "sign_test_p": round(sign_test(diffs), 4),
                "paired_t": round(t, 3),
                "paired_t_p": round(p_t, 4),
                "permutation_p": round(permutation_p(entries, counts, ch, mean_diff), 4),
            }

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print(f"corpus: {report['corpus']} entries "
          f"({report['ledgered']} ledgered, {report['free_form']} free-form)")
    print(f"{'channel':<34}{'n':>4}{'mean':>8}{'med':>6}{'L>F':>5}{'F>L':>5}{'tie':>5}"
          f"{'sign p':>9}{'t p':>8}{'perm p':>8}")
    for k, v in report["channels"].items():
        print(f"{k:<34}{v['n_pairs']:>4}{v['mean_diff']:>8.2f}{v['median_diff']:>6}"
              f"{v['ledgered_wins']:>5}{v['free_wins']:>5}{v['ties']:>5}"
              f"{v['sign_test_p']:>9.4f}{v['paired_t_p']:>8.4f}{v['permutation_p']:>8.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
