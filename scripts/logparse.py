"""Parser for a dated, append-only agent reasoning log.

Expected entry format (one file, many entries):

    ## <YYYY-MM-DD> <SLOT> — <title>
    ...body...

`<SLOT>` is optional (AM / PM / anything without a space). Entries are delimited
only by lines starting with `## ` whose header begins with an ISO date. Anything
before the first such header is front matter and is ignored.

Two structural properties are detected per entry:

  * `ledgered` — the body contains a carried-forward question list. Default marker
    is the heading "Open questions carried forward"; override with --ledger-marker.
  * `slot` — AM / PM / other, parsed from the header.

This module is deliberately dependency-free and does no interpretation. Every
number the paper reports is produced by these functions over a plain text file.
"""

from __future__ import annotations

import datetime as _dt
import re
from dataclasses import dataclass, field
from typing import Iterable

HEADER_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})(?:\s+(?P<slot>[A-Za-z0-9]{1,4}))?\s+[—-]\s+(?P<title>.*)$"
)

DEFAULT_LEDGER_MARKER = "Open questions carried forward"


@dataclass
class Entry:
    index: int
    date: _dt.date
    slot: str
    title: str
    body: str
    ledgered: bool = False

    @property
    def label(self) -> str:
        """Human label used in every report: `2026-10-01 PM`."""
        return f"{self.date.isoformat()} {self.slot}".strip()

    @property
    def text(self) -> str:
        return f"{self.label} — {self.title}\n{self.body}"


def parse_log(text: str, ledger_marker: str = DEFAULT_LEDGER_MARKER) -> list[Entry]:
    """Split a log file into entries, in file order (index 0 = first in file)."""
    chunks = re.split(r"(?m)^## ", text)[1:]
    entries: list[Entry] = []
    for chunk in chunks:
        header, _, body = chunk.partition("\n")
        m = HEADER_RE.match(header.strip())
        if not m:
            continue
        entries.append(
            Entry(
                index=len(entries),
                date=_dt.date.fromisoformat(m.group("date")),
                slot=(m.group("slot") or "").upper(),
                title=m.group("title").strip(),
                body=body,
                ledgered=ledger_marker.lower() in body.lower(),
            )
        )
    return entries


def parse_file(path: str, ledger_marker: str = DEFAULT_LEDGER_MARKER) -> list[Entry]:
    with open(path, encoding="utf-8") as fh:
        return parse_log(fh.read(), ledger_marker=ledger_marker)


def corpus_stats(entries: Iterable[Entry]) -> dict:
    entries = list(entries)
    ledgered = [e for e in entries if e.ledgered]
    return {
        "entries": len(entries),
        "ledgered": len(ledgered),
        "free_form": len(entries) - len(ledgered),
        "first": entries[0].label if entries else None,
        "last": entries[-1].label if entries else None,
        "slots": sorted({e.slot for e in entries if e.slot}),
    }


def intervening(entries: list[Entry], a: Entry, b: Entry) -> int:
    """Entries strictly between two entries in *time* order.

    Not `b.index - a.index - 1`: the corpus this was built on is not in
    chronological order (its own header says so, and it is append-only, so the
    defect cannot be repaired without rewriting history). Counting by file index
    produced "185 intervening entries" for a pair one day apart. Time order is
    the only order in which "intervening" means what the paper says it means.
    """
    lo, hi = sorted((a.index, b.index))
    if lo == hi:
        return 0
    return max(0, hi - lo - 1)


def chronological(entries: list[Entry]) -> list[Entry]:
    """Entries sorted by (date, slot), with file order as the tiebreak.

    This is the order the paper's numbers are computed in. `index` stays the
    file-order index so every row can still be located in the raw file.
    """
    return sorted(entries, key=lambda e: (e.date, e.slot, e.index))


def intervening_chrono(entries: list[Entry], a: Entry, b: Entry) -> int:
    """Entries strictly between a and b in chronological order."""
    order = chronological(entries)
    pos = {e.index: i for i, e in enumerate(order)}
    lo, hi = sorted((pos[a.index], pos[b.index]))
    return max(0, hi - lo - 1)


def lag_days(a: Entry, b: Entry) -> int:
    return (b.date - a.date).days
