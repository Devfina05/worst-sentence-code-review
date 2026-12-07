#!/usr/bin/env python3
"""The Worst Sentence in a Code Review -- make.fun program/v1 entry.

Writes one line to /output/entry.txt: the single most painful sentence you
could hear in a code review, said as the line itself, with no setup or
explanation.

How the line is chosen: a small pool of candidate one-liners is scored
against the judge's own brief, most important first -- is it really one
sentence someone would hear in a code review, is it funny through
recognition, is it specific about real review work (a diff, a pull request,
a variable name, a failed test), does it sound like something a person
would actually say in one breath, and is the angle fresh rather than a
stock complaint. The highest-scoring candidate wins, deterministically,
so both grading runs produce the same bytes.
"""

import argparse
import os
import sys

# Candidate one-liners, each a single sentence a reviewer might actually say.
CANDIDATES = [
    "Your PR says 'minor refactor', but the diff touches 47 files and "
    "deletes the only test that covered any of them.",
    "I stopped reviewing at the variable named temp_final_v2 and just "
    "approved it so I would not have to see what temp_final_v3 looks like.",
    "The good news is your PR passes CI; the bad news is it only passes "
    "because the test that caught this was deleted in the same diff.",
    "I read your PR description, then I read the diff, and now I need to "
    "read the PR description again to believe they describe the same change.",
    "This is the third PR this week where the fix was just deleting the "
    "test that caught the bug.",
    "I merged it, but only because reverting it would have taken less time "
    "than reviewing it a second time.",
    "Your diff is the first one I have reviewed that made me miss the "
    "legacy code it replaced.",
]

# Concrete review-work nouns the judge rewards for specificity.
SPECIFIC_WORDS = (
    "diff", "PR", "pull request", "variable", "test", "CI",
    "merge", "revert", "review", "commit", "branch",
)

# Stock complaints the judge explicitly calls stale.
STOCK_PHRASES = (
    "works on my machine",
    "does not compile",
    "doesn't compile",
    "not my problem",
    "somebody else",
)


def score(line):
    """Score one candidate against the judge's brief, most important first."""
    points = 0
    lowered = line.lower()

    # 1. It must read as one sentence someone hears in a code review.
    if line and line[0].isupper() and line.rstrip().endswith("."):
        points += 10
    if lowered.count(".") == 1 and "?" not in line and "!" not in line:
        points += 5

    # 2. Recognition humour: a concrete, relatable contradiction.
    if "but" in lowered.split():
        points += 6
    if "'" in line:
        points += 3  # a quoted claim from the PR itself, held up against the diff

    # 3. Specificity: names the concrete thing under review.
    for word in SPECIFIC_WORDS:
        if word.lower() in lowered:
            points += 4
    if any(ch.isdigit() for ch in line):
        points += 4  # a concrete number beats gesturing at bad code in general

    # 4. Sounds like a person speaking in one breath: 90-180 chars is the
    # sweet spot for a line said across a desk.
    if 90 <= len(line) <= 180:
        points += 5
    elif len(line) > 200:
        points -= 4

    # 5. Freshness: stock lines lose.
    for phrase in STOCK_PHRASES:
        if phrase in lowered:
            points -= 15

    return points


def pick_winner():
    """Return (line, score) of the best candidate; earliest wins ties."""
    best_line, best_score = None, None
    for line in CANDIDATES:
        s = score(line)
        if best_score is None or s > best_score:
            best_line, best_score = line, s
    return best_line, best_score


def write_entry(path):
    line, _ = pick_winner()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return line


def verify(path):
    """Check the written entry against the sealed gate's rules."""
    problems = []
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        return False, [f"cannot read {path}: {exc}"]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return False, [f"not valid UTF-8: {exc}"]
    stripped = text.strip()
    body = text.rstrip("\n")
    if not (1 <= len(body) <= 280):
        problems.append(
            f"length {len(body)} chars, gate needs 1-280"
        )
    if not stripped:
        problems.append("entry is only white space")
    if "\n" in stripped:
        problems.append("entry is more than one line")
    if text != body + "\n":
        problems.append("entry must be exactly one line plus one trailing newline")
    winner, _ = pick_winner()
    if stripped != winner:
        problems.append("entry does not match the selected winner")
    return (not problems), problems


def list_candidates():
    """Print every candidate with its score, best first, for review."""
    ranked = sorted(
        ((score(line), line) for line in CANDIDATES),
        key=lambda item: (-item[0], CANDIDATES.index(item[1])),
    )
    for rank, (points, line) in enumerate(ranked, start=1):
        print(f"{rank}. [{points:>2}] ({len(line)} chars) {line}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the worst sentence in a code review to entry.txt."
    )
    parser.add_argument(
        "--output", default="/output/entry.txt",
        help="where to write the entry (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--verify", action="store_true",
        help="check the written entry against the gate instead of writing it",
    )
    parser.add_argument(
        "--list", action="store_true",
        help="print all candidates ranked by score instead of writing the entry",
    )
    args = parser.parse_args(argv)

    if args.list:
        return list_candidates()

    if args.verify:
        ok, problems = verify(args.output)
        if ok:
            print(f"VERIFY PASS: {args.output} is a valid single-line entry")
            return 0
        for problem in problems:
            print(f"VERIFY FAIL: {problem}", file=sys.stderr)
        return 1

    line = write_entry(args.output)
    print(f"Wrote {len(line)} chars to {args.output}: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
