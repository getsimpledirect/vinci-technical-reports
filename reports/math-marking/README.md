# Marking a math test

We trained three versions of Gemma 4 E4B on grade-school math. By our planned marking, all three beat the original by 54 to 89 answers out of 1,319. With the marking fixed, they were 125 to 161 answers behind it. These are the replies, verdicts and code behind that result.

| How the replies were marked | Original | Version 1 | Version 2 | Version 3 |
|---|---:|---:|---:|---:|
| As planned: last number, compared as text | 1,008 | 1,062 | 1,097 | 1,067 |
| Stated answer, compared as text | 1,089 | 1,062 | 1,097 | 1,067 |
| Stated answer, compared as numbers | 1,183 | 1,062 | 1,097 | 1,067 |
| The same, with the remaining replies read | 1,223 | 1,062 | 1,097 | 1,067 |
| New replies, same instruction for everyone, compared as numbers | 1,232 | 1,096 | 1,107 | 1,104 |

## Reproduce

You need Python 3.10 or later and numpy. The check works offline, needs no model weights and takes a few seconds. It also reads the replies in `../output-limit` and `../loop-04`, so run it inside a copy of the whole repository.

```sh
shasum -a 256 -c checksums.sha256
python3 -B check.py
```

`check.py` marks every reply again, works out each count, range and exact test, and compares them with [results.json](results.json). The ranges use a fixed random seed. A different numpy version could move them slightly in the last digit.

## What's here

| File | What it holds |
|---|---|
| `question-only/` | Replies to the question alone |
| `with-instruction/` | Replies to the question, a blank line, then [instruction.txt](instruction.txt) |
| [questions.jsonl](questions.jsonl) | The 1,319 GSM8K test questions and answer keys |
| [readings.csv](readings.csv) | A verdict on each reply we read |
| [training.json](training.json) | The training settings |
| [check.py](check.py) | The marking rules, statistics and checks |

Each reply folder holds `original`, `original-repeat` and `version-1` to `version-3`, with 1,319 replies in each. That's 13,190 replies. They're the files saved in November 2026, unchanged apart from their names. Match `item_id` to `doc` in the questions file, because row order can vary. The model's exact words are in `output`.

## The readings

After the first two fixes, 136 of the original's replies were still marked wrong. Claude, an AI model, read each one and compared the answer it gave with the key: 43 were right, 87 gave a different answer, and 6 were unclear and stay wrong. The last three rows are replies that had been marked right but gave a different answer. No person has checked every verdict. If you disagree with one, change it in the file and run `check.py --write` to see what moves.

## What was planned

The plan named the last number, compared as text, as the main score, with a stricter hash-mark rule beside it. The stated-answer rule and the instruction were added in November after the first scores. Comparing as numbers, reading the replies, the groups by length and the five other models were added on December 28, 2026.

## Attribution and licences

Copyright 2026 Alpine Pacific Trading Inc.

- Our text, tables and model replies use [CC BY 4.0](../../LICENSE-CC-BY-4.0).
- Code uses [Apache 2.0](../../LICENSE).
- GSM8K questions and keys use the [MIT licence](GSM8K-LICENSE). Retain OpenAI's copyright and permission notice.

The model card for [Gemma 4 E4B](https://huggingface.co/google/gemma-4-E4B-it) lists Apache 2.0. This package contains no weights.
