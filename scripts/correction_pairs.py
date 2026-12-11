"""correction_pairs.py — find explicit re-verdicts and measure their lag.

A *correction pair* is (target entry, later entry) where the later entry assigns a
different verdict to a claim the target made. The hard part is detection, and this
script is honest about it: it uses a cue-phrase regex, so it finds corrections that
are *phrased* as corrections. The count it returns is a floor, not a census.

Usage
-----
    python3 scripts/correction_pairs.py --log LOG [--json] [--csv PATH]

    # reproduce the paper's §2.1 table
    python3 scripts/correction_pairs.py --log data/curiosity-log.md

Output: one row per pair (target label, correcting label, lag in days, intervening
entries, same-slot?) plus the summary statistics the paper quotes:
median lag, median intervening, Spearman rho between the two, and the tail split.

Why the cue phrases are what they are
-------------------------------------
The corpus this was built on re-verdicts with a small, stable vocabulary:
"was a face-saving verdict", "the X was a fiction", "the X was a logging gap",
"the X was a false completion", "the X was a mislabel", "corrects the X",
"re-verdict", "superseded by". That vocabulary is the thread's own; on another
corpus you must supply your own cues with --cue (repeatable). A method that only
works with its author's vocabulary is a method with a known portability limit —
that limit is a finding, not a bug to hide.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys

from logparse import Entry, intervening_chrono, lag_days, parse_file

DEFAULT_CUES = [
    r"face-saving verdict",
    r"was a fiction",
    r"was a logging gap",
    r"was a false completion",
    r"false completion",
    r"was a mislabel",
    r"mislabel",
    r"re-verdict",
    r"reverdict",
    r"superseded",
    r"corrects the",
    r"corrected the",
    r"was wrong",
    r"does not hold",
    r"no longer holds",
    r"not supported by the receipts",
]

# A target reference: a date, optionally with a slot, e.g. "Oct 19", "2026-10-19",
# "Dec 1 AM", "the Oct 24 vindication".
#
# Two guards, both learned by watching this regex fail on the real corpus:
#   1. A bare "Sep 15" in a thread breadcrumb ("Sep 15 → 16 → 17 → ...") is a
#      provenance chain, not a citation. Breadcrumbs are stripped before matching.
#   2. A month-day pair must not be followed by "→" or "->" (same reason), and a
#      bare year-month-day must not be the *current* entry's own date.
MONTHS = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
REF_RE = re.compile(
    rf"\b(?:({MONTHS})\s+(\d{{1,2}})(?:\s+(AM|PM))?(?!\s*(?:→|->))|(\d{{4}}-\d{{2}}-\d{{2}})(?:\s+(AM|PM))?)\b"
)

# Lines that are provenance, not prose: thread breadcrumbs and the "Thread:" line.
BREADCRUMB_RE = re.compile(r"(?m)^\*?Thread:.*$|→|->")


def _strip_breadcrumbs(text: str) -> str:
    """Remove provenance chains so they cannot be mistaken for citations."""
    out = []
    for line in text.splitlines():
        if "→" in line or "->" in line or line.lstrip().startswith("*Thread:"):
            continue
        out.append(line)
    return "\n".join(out)


def _refs(text: str, year_hint: int) -> list[tuple]:
    """Return (date, slot) references found in text, resolved against year_hint."""
    out = []
    for m in REF_RE.finditer(text):
        mon, day, slot, iso, iso_slot = m.groups()
        if iso:
            import datetime as dt

            out.append((dt.date.fromisoformat(iso), (iso_slot or "").upper()))
        else:
            import datetime as dt

            try:
                d = dt.datetime.strptime(f"{mon} {day} {year_hint}", "%b %d %Y").date()
            except ValueError:
                continue
            out.append((d, (slot or "").upper()))
    return out


def _cue_hits(text: str, cues: list[str]) -> list[str]:
    hits = []
    low = text.lower()
    for c in cues:
        if re.search(c, low):
            hits.append(c)
    return hits


def _sentences(text: str) -> list[str]:
    """Crude sentence split — good enough for cue/reference co-location."""
    return re.split(r"(?<=[.!?])\s+|\n+", text)


def find_pairs(entries: list[Entry], cues: list[str]) -> list[dict]:
    """Find (target, corrector) pairs.

    Co-location rule: a cue phrase and a date reference must appear in the SAME
    sentence (or bullet). Without this rule, a single cue anywhere in a long entry
    pairs with every date the entry mentions — which produced 233 "pairs" on the
    first run of this script, most of them artifacts. The rule is the difference
    between counting corrections and counting co-occurrences.
    """
    pairs = []
    seen = set()
    ambiguous = 0
    for e in entries:
        body = _strip_breadcrumbs(e.body)
        for sent in _sentences(body):
            hits = _cue_hits(sent, cues)
            if not hits:
                continue
            for date, slot in _refs(sent, e.date.year):
                # an entry does not cite itself
                if date == e.date and (not slot or slot == e.slot):
                    continue
                # Candidate targets: entries on that date (optionally that slot)
                # that are EARLIER IN TIME than the corrector. Not earlier in file
                # order — this corpus is not in chronological order, so a file-index
                # test silently drops every correction whose target was appended
                # later in the file than its corrector.
                #
                # Slot resolution: if the cue sentence names a slot ("Dec 5 AM"),
                # only that slot is a candidate. If it names only a date and the
                # date has more than one entry, the reference is AMBIGUOUS and is
                # recorded as such rather than paired with every entry that day —
                # otherwise one sentence produces two "pairs" and inflates n.
                same_day = [t for t in entries if t.date == date]
                if slot:
                    cands = [t for t in same_day if t.slot == slot]
                elif len(same_day) == 1:
                    cands = same_day
                elif len(same_day) == 2 and {t.slot for t in same_day} == {"AM", "PM"}:
                    # A bare date on an AM/PM day: the log's own convention is that
                    # the correction names the day, not the slot. Count it once, at
                    # the day level, rather than twice at the slot level.
                    cands = [min(same_day, key=lambda t: (t.slot, t.index))]
                else:
                    ambiguous += 1
                    continue
                cands = [
                    t
                    for t in cands
                    if (t.date, t.slot, t.index) < (e.date, e.slot, e.index)
                ]
                # A bare-date reference on an AM/PM day resolves to the day, not to
                # a slot; if both slots of that day are targets, the day is one
                # target. Keep the earlier slot as its representative.
                if not slot and len(cands) > 1:
                    cands = [min(cands, key=lambda t: (t.slot, t.index))]
                for t in cands:
                    key = (t.index, e.index)
                    if key in seen:
                        continue
                    seen.add(key)
                    pairs.append(
                        {
                            "target": t.label,
                            "target_index": t.index,
                            "target_ledgered": t.ledgered,
                            "corrector": e.label,
                            "corrector_index": e.index,
                            "lag_days": lag_days(t, e),
                            "intervening": intervening_chrono(entries, t, e),
                            "same_slot": t.slot == e.slot,
                            "cue": hits[0],
                            "ref_kind": "slot" if slot else "day",
                            "sentence": sent.strip()[:200],
                        }
                    )
    # Slot-level and day-level references are different measurements. Report them
    # separately; the paper's headline number uses the slot-level set, which is
    # the stricter one.
    pairs.sort(key=lambda p: (p["lag_days"], p["intervening"]))
    find_pairs.ambiguous_refs = ambiguous
    return pairs


def spearman(xs: list[float], ys: list[float]) -> float:
    """Spearman rho with average ranks (no scipy dependency)."""
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r

    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    if n < 2:
        return float("nan")
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


def summarise(pairs: list[dict]) -> dict:
    if not pairs:
        return {"pairs": 0}
    lags = [p["lag_days"] for p in pairs]
    inter = [p["intervening"] for p in pairs]
    short = [p for p in pairs if p["lag_days"] <= 3]
    long_ = [p for p in pairs if p["lag_days"] >= 6]
    same = [p for p in pairs if p["same_slot"]]
    cross = [p for p in pairs if not p["same_slot"]]
    return {
        "pairs": len(pairs),
        "median_lag_days": statistics.median(lags),
        "lag_range": [min(lags), max(lags)],
        "median_intervening": statistics.median(inter),
        "intervening_range": [min(inter), max(inter)],
        "spearman_days_vs_intervening": round(spearman(lags, inter), 3),
        "short_lag_le3": {
            "n": len(short),
            "max_intervening": max((p["intervening"] for p in short), default=None),
        },
        "long_lag_ge6": {
            "n": len(long_),
            "min_intervening": min((p["intervening"] for p in long_), default=None),
        },
        "same_slot": {
            "n": len(same),
            "median_lag": statistics.median([p["lag_days"] for p in same]) if same else None,
        },
        "cross_slot": {
            "n": len(cross),
            "median_lag": statistics.median([p["lag_days"] for p in cross]) if cross else None,
        },
        "targets_ledgered": sum(1 for p in pairs if p["target_ledgered"]),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--log", required=True)
    ap.add_argument("--ledger-marker", default="Open questions carried forward")
    ap.add_argument("--cue", action="append", default=None,
                    help="override the default cue regexes (repeatable)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--csv", default=None)
    args = ap.parse_args(argv)

    entries = parse_file(args.log, ledger_marker=args.ledger_marker)
    cues = args.cue or DEFAULT_CUES
    pairs = find_pairs(entries, cues)
    summary = summarise(pairs)

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(pairs[0].keys()) if pairs else ["target"])
            w.writeheader()
            w.writerows(pairs)

    if args.json:
        print(json.dumps({"summary": summary, "pairs": pairs}, indent=2))
        return 0

    print(f"corpus: {len(entries)} entries")
    print(f"pairs:  {summary['pairs']}")
    if not pairs:
        return 0
    print()
    print(f"{'target':<16}{'corrector':<16}{'lag_d':>6}{'interv':>8}  {'slot':<6}cue")
    for p in pairs:
        print(
            f"{p['target']:<16}{p['corrector']:<16}{p['lag_days']:>6}{p['intervening']:>8}  "
            f"{'same' if p['same_slot'] else 'cross':<6}{p['cue']}"
        )
    print()
    for k, v in summary.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
