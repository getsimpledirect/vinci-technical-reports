# Checking the answer checkers

Our answer checker gave full marks to "18 or 19". We tested it and ten others on made-up answers and on 70,456 real ones. The checkers that looked worst on the made-up answers made the fewest mistakes on real ones. These are the answers, counts and code behind [the article](https://www.getsimpledirect.com/blog/our-answer-checker-gave-full-marks-to-18-or-19).

| Checker | Bad answers accepted, of 120 | Right answers turned away, of 60 | Mistakes on 70,456 real answers |
|---|---:|---:|---:|
| Math-Verify, plain sentence | 107 | 8 | 1 |
| Ours, original | 115 | 3 | 2 |
| Math-Verify, box | 11 | 39 | 26 |
| Ours, version 5 | 0 | 47 | 29 |
| Short checker | 0 | 50 | 29 |
| simple-evals | 94 | 9 | 140 |
| GSM8K original code | 56 | 31 | 256 |
| lm-evaluation-harness, strict | 57 | 30 | 256 |
| verl, strict | 56 | 31 | 256 |
| lm-evaluation-harness, flexible | 94 | 10 | 276 |
| verl, flexible | 80 | 20 | 357 |

## Reproduce

You need Python 3.10 or later and numpy. The check works offline and needs no model weights. It also reads the replies in `../math-marking` and `../output-limit`, so run it inside a copy of the whole repository.

```sh
shasum -a 256 -c checksums.sha256
python3 -B check.py
```

`check.py` marks every answer again with rules written out from what each project publishes, works out each count and range, and compares them with [results.json](results.json). If [Math-Verify](https://github.com/huggingface/Math-Verify) 0.9.0 is installed, it runs that too. If it isn't, it uses the marks we recorded. The ranges use a fixed random seed. A different numpy version could move them slightly in the last digit.

## What's here

| File | What it holds |
|---|---|
| [predictions.md](predictions.md) | Nine predictions, written before the fresh answers were run |
| [fresh_answers.csv](fresh_answers.csv) | 120 bad answers and 60 right ones, each with four keys, and what every checker did |
| [first_list.csv](first_list.csv) | The 121 bad and 26 right answers from our first look, with a key of 18 |
| [real_lines_read.csv](real_lines_read.csv) | The 208 answer lines that aren't plain numbers, with our reading of each one |
| [free_replies.csv](free_replies.csv) | Endings from replies to the question alone: 13 that offer more than one answer, 28 that give one amount in two ways, and 4 that say the question can't be answered |
| [versions.csv](versions.csv) | How many answers each of our five versions accepted from each batch |
| [short_checker.py](short_checker.py) | The short checker printed in the article |
| [check.py](check.py) | The rules, statistics and checks |

## What you can't rebuild

The first list of 2,116 bad answers was built from the questions in a test we still use. We aren't publishing those questions, the answers built from them or the code of our five versions, which mentions some of them. For those, `versions.csv` has our counts, and the "Ours, version 5" columns record what it did. `check.py` rebuilds our original checker's rule for numbers.

For answers that are plain numbers, version 5 and Math-Verify agreed with arithmetic every time in our run.

## The readings

Claude, an AI model, wrote the fresh answers and read the 208 lines and the free replies. No person has checked every reading. If you disagree with one, change it in the file and run `check.py --write` to see what moves. Twenty lines could be argued either way, and we left them out of the counts.

Claude had already seen version 5's code when it wrote the fresh list. We'd also seen some of the real answers by then, so prediction 8 wasn't blind.

## Attribution and licences

Copyright 2026 Alpine Pacific Trading Inc.

- Our text, tables and model replies use [CC BY 4.0](../../LICENSE-CC-BY-4.0).
- Code uses [Apache 2.0](../../LICENSE).
- The rules in `check.py` follow [verl](https://github.com/volcengine/verl) (Apache 2.0) and [grade-school-math](https://github.com/openai/grade-school-math), [simple-evals](https://github.com/openai/simple-evals) and [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) (MIT).
- The keys and quoted replies come from GSM8K questions, which use the [MIT licence](GSM8K-LICENSE). Retain OpenAI's copyright and permission notice.

This package contains no weights.
