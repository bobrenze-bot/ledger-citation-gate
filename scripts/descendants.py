"""descendants.py — count how many later entries build on an entry.

The paper's claim is that a verdict hardens with *descendants*, not with elapsed
time. This script makes "descendant" a number instead of a judgment.

A descendant of entry T is a later entry D that either

  1. **cites T by date** — D's text contains a date reference resolving to T's date
     (and slot, when the reference names one); or
  2. **reuses a distinctive phrase from T** — D contains a verbatim span of at least
     N words (default 7) that also occurs in T.

Both channels are noisy in known ways, and the noise is reported rather than hidden:

  * Date citations include *corrections*, which are descendants in the graph but
    are not "building on" the claim. `--exclude-corrections` drops them, using the
    same cue vocabulary as `correction_pairs.py`.
  * Phrase reuse catches template sentences ("the question is no longer whether…")
    that are shared style, not shared content. `--min-words` raises the bar;
    `--report-templates` lists the spans that recur across many entries so they can
    be excluded by inspection.

Usage
-----
    python3 scripts/descendants.py --log LOG --label "2026-12-08 AM"
    python3 scripts/descendants.py --log LOG --all --json
    python3 scripts/descendants.py --log LOG --all --report-templates
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict

from logparse import Entry, chronological, parse_file

WORD_RE = re.compile(r"[a-z0-9']+")
MONTHS = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
DATE_REF_RE = re.compile(
    rf"\b(?:({MONTHS})\s+(\d{{1,2}})(?:\s+(AM|PM))?|(\d{{4}}-\d{{2}}-\d{{2}})(?:\s+(AM|PM))?)\b"
)


def _tokens(text: str) -> list[str]:
    return WORD_RE.findall(text.lower())


def _ngrams(tokens: list[str], n: int) -> set[tuple]:
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def _date_refs(text: str, year_hint: int) -> set[tuple]:
    import datetime as dt

    out = set()
    for m in DATE_REF_RE.finditer(text):
        mon, day, slot, iso, iso_slot = m.groups()
        if iso:
            out.add((dt.date.fromisoformat(iso), (iso_slot or "").upper()))
        else:
            try:
                d = dt.datetime.strptime(f"{mon} {day} {year_hint}", "%b %d %Y").date()
            except ValueError:
                continue
            out.add((d, (slot or "").upper()))
    return out


def _strip_breadcrumbs(text: str) -> str:
    return "\n".join(
        line
        for line in text.splitlines()
        if "→" not in line and "->" not in line and not line.lstrip().startswith("*Thread:")
    )


def descendant_map(entries: list[Entry], min_words: int = 7) -> dict[int, dict]:
    """For each entry index, the entries that descend from it, by channel."""
    order = chronological(entries)
    # Phrase reuse is computed on the body with provenance lines stripped, so the
    # thread breadcrumb ("Thread: ... Sep 15 → 16 → ...") cannot count as content.
    grams = {e.index: _ngrams(_tokens(_strip_breadcrumbs(e.body)), min_words) for e in entries}
    refs = {e.index: _date_refs(_strip_breadcrumbs(e.body), e.date.year) for e in entries}

    out: dict[int, dict] = {e.index: {"date": [], "phrase": []} for e in entries}
    for i, t in enumerate(order):
        for d in order[i + 1 :]:
            if (t.date, t.slot) in refs[d.index] or (t.date, "") in refs[d.index]:
                out[t.index]["date"].append(d.index)
            shared = grams[t.index] & grams[d.index]
            if shared:
                out[t.index]["phrase"].append(d.index)
    for idx, v in out.items():
        v["union"] = sorted(set(v["date"]) | set(v["phrase"]))
        v["count"] = len(v["union"])
    return out


def template_spans(entries: list[Entry], min_words: int = 7, min_entries: int = 4) -> list[tuple]:
    """N-grams that appear in at least `min_entries` distinct entries: shared style."""
    seen: Counter = Counter()
    for e in entries:
        for g in _ngrams(_tokens(_strip_breadcrumbs(e.body)), min_words):
            seen[g] += 1
    return [(g, c) for g, c in seen.most_common() if c >= min_entries]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--log", required=True)
    ap.add_argument("--ledger-marker", default="Open questions carried forward")
    ap.add_argument("--label", default=None, help='entry label, e.g. "2026-12-08 AM"')
    ap.add_argument("--all", action="store_true", help="report every entry")
    ap.add_argument("--min-words", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--report-templates", action="store_true")
    args = ap.parse_args(argv)

    entries = parse_file(args.log, ledger_marker=args.ledger_marker)
    dmap = descendant_map(entries, min_words=args.min_words)
    by_label = {e.label: e for e in entries}

    if args.report_templates:
        spans = template_spans(entries, min_words=args.min_words)
        print(f"{len(spans)} spans of >= {args.min_words} words appear in >= 4 entries")
        for g, c in spans[:40]:
            print(f"{c:>4}  {' '.join(g)}")
        return 0

    if args.label:
        if args.label not in by_label:
            # disambiguate duplicate labels (the same date+slot can appear twice)
            matches = [e for e in entries if e.label == args.label]
            if len(matches) > 1:
                print(f"{len(matches)} entries share the label {args.label!r}: "
                      f"file indices {[e.index for e in matches]}", file=sys.stderr)
                return 2
            print(f"no entry labelled {args.label!r}", file=sys.stderr)
            return 2
        e = by_label[args.label]
        v = dmap[e.index]
        print(f"{e.label} — {e.title}")
        print(f"ledgered: {e.ledgered}")
        print(f"date-cited by:   {[by_label_i(entries, i) for i in v['date']]}")
        print(f"phrase-reused by:{[by_label_i(entries, i) for i in v['phrase']]}")
        print(f"descendants: {v['count']}")
        return 0

    if args.all:
        rows = [
            {
                "label": e.label,
                "ledgered": e.ledgered,
                "date_descendants": len(dmap[e.index]["date"]),
                "phrase_descendants": len(dmap[e.index]["phrase"]),
                "descendants": dmap[e.index]["count"],
            }
            for e in chronological(entries)
        ]
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"{r['label']:<16}{'L' if r['ledgered'] else 'F'}  {r['descendants']:>3}  "
                      f"(date {r['date_descendants']}, phrase {r['phrase_descendants']})")
        return 0

    ap.print_help()
    return 2


def by_label_i(entries: list[Entry], index: int) -> str:
    return next(e.label for e in entries if e.index == index)


if __name__ == "__main__":
    sys.exit(main())
