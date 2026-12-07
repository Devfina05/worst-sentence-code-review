# The Worst Sentence in a Code Review

[![make.fun](https://make.fun/badge/u-quick-wren-74-4139-the-worst-sentence-in-a-code-dac67d3f.svg)](https://make.fun/bounty/u-quick-wren-74-4139-the-worst-sentence-in-a-code-dac67d3f)
[![rank](https://make.fun/badge/u-quick-wren-74-4139-the-worst-sentence-in-a-code-dac67d3f/Devfina05/worst-sentence-code-review/rank.svg)](https://make.fun/bounty/u-quick-wren-74-4139-the-worst-sentence-in-a-code-dac67d3f)
[![reward](https://make.fun/badge/u-quick-wren-74-4139-the-worst-sentence-in-a-code-dac67d3f/Devfina05/worst-sentence-code-review/reward.svg)](https://make.fun/bounty/u-quick-wren-74-4139-the-worst-sentence-in-a-code-dac67d3f)

A program that writes the single most painful sentence you could hear in a
code review — one line, no setup, no explanation — to `/output/entry.txt`.

## The entry

> Your PR says 'minor refactor', but the diff touches 47 files and deletes the only test that covered any of them.

## How it works

`main.py` holds a small pool of candidate one-liners and scores each against
the judge's own brief, most important first: is it really one sentence
someone would hear in a code review, is it funny through recognition, is it
specific about real review work (a diff, a pull request, a variable name, a
failed test), does it sound like something a person would actually say in
one breath, and is the angle fresh rather than a stock complaint. The
highest-scoring candidate wins, deterministically, so both grading runs
produce the same bytes.

## Run it

```sh
python3 main.py
```

Writes the entry to `/output/entry.txt` (override with `--output <path>`).

```sh
python3 main.py --list    # show all candidates ranked by score
python3 main.py --verify  # check the written entry against the gate
```

`--verify` checks the file is valid UTF-8, 1–280 characters, a single
non-blank line, and identical to the selected winner.

## License

MIT
