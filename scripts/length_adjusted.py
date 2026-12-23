"""length_adjusted.py — Design A: the length-adjusted regression, shipped so it can be re-run.

M5 §6.2 reported a regression of descendant count on ledgered status with a linear
length term, and a permutation p over the label shuffle. That number was computed in a
session and never shipped as code, so a reviewer could not re-derive it (Ruth, M7 round 1,
B-1). This script is that code.

Model
-----
    descendants_i = a + b * ledgered_i + c * words_i + e_i

`b` is the ledger effect *adjusted for length in the mean*. `raw` is the same model with
`c` forced to zero (the unadjusted difference in means), reported alongside so the
adjustment can be seen doing its work.

The permutation test shuffles the ledgered/free-form labels, refits, and counts how often
the shuffled |b| is at least the observed |b|. It is a test of the label, not of the
length term.

Design A's known weakness (stated in the paper, not hidden here): a single linear term
assumes the length effect is linear in the mean. The free-form length distribution is
right-skewed, so this is the assumption Design B (`length_matched.py`) avoids.

Usage
-----
    python3 scripts/length_adjusted.py --log LOG
    python3 scripts/length_adjusted.py --log LOG --json
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys

from length_matched import body_words, descendant_counts
from logparse import parse_file

CHANNELS = {0: "union", 1: "date", 2: "phrase"}


def ols_two_predictors(y, x1, x2):
    """Least squares for y = a + b*x1 + c*x2. Returns (a, b, c).

    Closed form via the 2x2 normal equations on centred variables. No numpy dependency:
    the repo's other scripts are stdlib-only and a reviewer should be able to run this
    with a stock python3.
    """
    n = len(y)
    if n < 3:
        return 0.0, 0.0, 0.0
    my = statistics.mean(y)
    m1 = statistics.mean(x1)
    m2 = statistics.mean(x2)
    s11 = sum((v - m1) ** 2 for v in x1)
    s22 = sum((v - m2) ** 2 for v in x2)
    s12 = sum((a - m1) * (b - m2) for a, b in zip(x1, x2))
    s1y = sum((a - m1) * (b - my) for a, b in zip(x1, y))
    s2y = sum((a - m2) * (b - my) for a, b in zip(x2, y))
    det = s11 * s22 - s12 * s12
    if abs(det) < 1e-12:
        return my, 0.0, 0.0
    b = (s1y * s22 - s2y * s12) / det
    c = (s2y * s11 - s1y * s12) / det
    a = my - b * m1 - c * m2
    return a, b, c


def fit(entries, counts, channel: int, adjust: bool = True):
    y = [counts[e.index][channel] for e in entries]
    x1 = [1.0 if e.ledgered else 0.0 for e in entries]
    x2 = [float(body_words(e)) for e in entries]
    if adjust:
        _, b, c = ols_two_predictors(y, x1, x2)
        return b, c
    # unadjusted: difference in means
    led = [v for v, l in zip(y, x1) if l == 1.0]
    fre = [v for v, l in zip(y, x1) if l == 0.0]
    if not led or not fre:
        return 0.0, 0.0
    return statistics.mean(led) - statistics.mean(fre), 0.0


def permutation_p(entries, counts, channel: int, observed: float, n_perm: int = 5000,
                  seed: int = 20261221) -> float:
    rng = random.Random(seed)
    y = [counts[e.index][channel] for e in entries]
    x1 = [1.0 if e.ledgered else 0.0 for e in entries]
    x2 = [float(body_words(e)) for e in entries]
    hits = 0
    for _ in range(n_perm):
        perm = x1[:]
        rng.shuffle(perm)
        _, b, _ = ols_two_predictors(y, perm, x2)
        if abs(b) >= abs(observed):
            hits += 1
    return (hits + 1) / (n_perm + 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--log", required=True)
    ap.add_argument("--ledger-marker", default="Open questions carried forward")
    ap.add_argument("--min-words", type=int, default=7)
    ap.add_argument("--n-perm", type=int, default=5000)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    entries = parse_file(args.log, ledger_marker=args.ledger_marker)
    raw = descendant_counts(entries, min_words=args.min_words, exclude_templates=False)
    filt = descendant_counts(entries, min_words=args.min_words, exclude_templates=True)

    report = {
        "corpus": len(entries),
        "ledgered": sum(1 for e in entries if e.ledgered),
        "free_form": sum(1 for e in entries if not e.ledgered),
        "n_perm": args.n_perm,
        "channels": {},
    }

    for label, counts in (("templates_in", raw), ("templates_excluded", filt)):
        for ch, name in CHANNELS.items():
            raw_b, _ = fit(entries, counts, ch, adjust=False)
            adj_b, length_c = fit(entries, counts, ch, adjust=True)
            p = permutation_p(entries, counts, ch, adj_b, n_perm=args.n_perm)
            report["channels"][f"{label}/{name}"] = {
                "raw_diff": round(raw_b, 3),
                "adjusted_coef": round(adj_b, 3),
                "length_coef": round(length_c, 5),
                "permutation_p": round(p, 4),
            }

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print(f"corpus: {report['corpus']} entries "
          f"({report['ledgered']} ledgered, {report['free_form']} free-form)")
    print(f"{'channel':<34}{'raw':>8}{'adjusted':>10}{'len coef':>11}{'perm p':>9}")
    for k, v in report["channels"].items():
        print(f"{k:<34}{v['raw_diff']:>8.2f}{v['adjusted_coef']:>10.2f}"
              f"{v['length_coef']:>11.5f}{v['permutation_p']:>9.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
