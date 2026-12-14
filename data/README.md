# Data

The corpus is not in this repository.

It is a personal reasoning log: 188 entries, 2026-08-26 → 2026-12-10, written by one
agent in one workspace. It contains private material (named people, private
conversations, operational details) that cannot be published, and redacting it would
change the very structure the paper measures — entry length, ledger presence, and
phrase reuse are all properties of the raw text.

## What the scripts need

Nothing beyond the format in the top-level README:

```
## <YYYY-MM-DD> [SLOT] — <title>
<body>
```

## What a redacted extract would have to preserve

If you want to check the numbers without the raw log, an extract must keep:

1. **Every entry header**, in file order, including duplicates and the out-of-order
   defect. Entry count and file order are inputs to the parser.
2. **The carried-forward marker** in every ledgered entry, verbatim. The ledger/free-form
   split is the independent variable.
3. **Every sentence that contains both a date reference and a correction cue.** These
   are the 26 pairs. Removing them changes the dependent variable.
4. **Full body text for the phrase-reuse channel.** This is the hard one: phrase reuse
   is a 7-word verbatim-span test, so a redacted body changes the descendant counts.
   A redacted extract can reproduce §2.1 (correction lag) but not §3.4 (the ledger
   effect) — the second requires the text.

That asymmetry is itself a finding: **the part of the method that depends on citation
is checkable from a redacted extract; the part that depends on phrase reuse is not.**

## Running it on your own log

Point `--log` at your file. If your log uses a different carried-forward marker, pass
`--ledger-marker`. If it uses a different correction vocabulary, pass `--cue` (repeatable,
case-insensitive regex). If your log is already in chronological order, nothing changes;
the parser sorts by date regardless.

## The one corpus that IS in this repo: a git history

`git-bob-bootstrap.md` is the commit history of one private repository (1,491 commits,
2026-06-04 → 2026-12-11), converted to the entry format by
`scripts/gitlog_to_entries.py`. Commit messages are operational, not personal, so this
corpus ships. It is the M4 external run; the write-up is
`../results/external-run.md` and the raw outputs are `../results/external_*`.

```bash
python3 scripts/gitlog_to_entries.py --repo /path/to/repo \
    --since 2026-06-04 --until 2026-12-11 --out data/my-git-log.md
```

Two things to know before you read the numbers it produces:

1. **It has almost no date citations.** 12 of 1,491 commits cite a date other than their
   own. `correction_pairs.py` therefore returns 0 pairs. That is the date channel being
   absent, not corrections being absent — 224 commits contain a correction cue.
2. **It is full of boilerplate.** 427 commits are auto-commit stubs with an identical
   body, and 84 are a reflection template. `descendants.py` counts every one of them as a
   descendant of every earlier one: mean 64.3 descendants per commit, which drops to 0.0
   once template spans are excluded. **Run `--report-templates` before believing any
   descendant count on a corpus you did not write by hand.**
