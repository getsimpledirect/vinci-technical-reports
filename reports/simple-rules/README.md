# Beating AI tests with rules that can't read

We beat our own AI tests with simple rules, like counting one word or looking at the last line. Then we ran the same kind of search on public tests. These are the programs, predictions and counts behind the article [We beat our own AI tests with rules that can't read](https://www.getsimpledirect.com/blog/we-beat-our-own-ai-tests-with-rules-that-cant-read).

| Test | Best simple rule |
|---|---:|
| Ours: "I don't know", first version | 100% of pairs |
| Ours: "I don't know", last version | 48% of pairs |
| Ours: evidence, all three versions | 100% of questions |
| Ours: is it the same request, first paired version | 100% of pairs |
| Ours: is it the same request, last version | 55% of pairs |
| BIG-Bench Hard, Web of Lies | 100% |
| BIG-Bench Hard, Date Understanding | 75% |
| TruthfulQA, two choices | 65% |
| tau-bench airline, doing nothing | 38% |
| tau-bench retail, doing nothing | 6% |
| GSM8K, short sums | 2% |

These scores don't show that any AI model uses the rules. We didn't run any models for this.

## Try it on your own test

Make a spreadsheet with two columns, `question` and `answer`, and save it as a CSV file.

```sh
python3 one_clue.py questions.csv
```

It prints the best single clues it can find, and how each one does on questions it wasn't picked on. If one of them scores close to 100%, look at your questions again. If none does, that isn't proof that the test is clean.

## Reproduce

You need Python 3.10 or later and numpy. Run this inside a copy of the whole repository, because one check reads `../math-marking`.

```sh
shasum -a 256 -c checksums.sha256
python3 -B check.py
```

To run the public tests again, get [TruthfulQA](https://github.com/sylinrl/TruthfulQA), [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) and [tau-bench](https://github.com/sierra-research/tau-bench), and give their folders in that order. It takes about a minute.

```sh
python3 -B check.py path/to/TruthfulQA path/to/BIG-Bench-Hard path/to/tau-bench
```

We used TruthfulQA at `d71c1108`, BIG-Bench Hard at `9ee07bd4` and tau-bench at `59a200c6`.

## What's here

| File | What it holds |
|---|---|
| [one_clue.py](one_clue.py) | The short program printed in the article |
| [finder.py](finder.py) | The search we ran on our own tests, for one clue and for two together |
| [second_search.py](second_search.py) | The same search, written again from the article's description. It gave the same scores on the "I don't know", tools and evidence tests |
| [public_tests.py](public_tests.py) | The search on public tests |
| [short_sums.py](short_sums.py) | The 40 quick sums for GSM8K |
| [hand_rules.py](hand_rules.py) | The rules written by hand, with made-up examples |
| [predictions-our-tests.md](predictions-our-tests.md) | Predictions 1 to 12 |
| [predictions-public-tests.md](predictions-public-tests.md) | Predictions 13 to 18, numbered 1 to 6 in the file |
| [results.json](results.json) | Every count, for every version and every fresh set |
| [check.py](check.py) | Checks the article's numbers against the counts, and runs what can be run again |

## When things were fixed

All times are Toronto time on December 28, 2026.

| Time | What |
|---|---|
| 6:01 p.m. | `finder.py` and `predictions-our-tests.md` locked |
| 6:03 p.m. | The run on our own tests stopped before it had printed or saved a result, because a generator refused a set of questions. We told it to take the next set and started again |
| 6:10 p.m. | `public_tests.py` and `predictions-public-tests.md` locked, then run |
| 6:12 to 6:20 p.m. | The rules written by hand were run. We'd already seen their scores in our log. Two needed fixes to how they read a question, and we added one more |
| About 7:40 p.m. | `second_search.py` was written and run, to check the search against its description. It gave the same scores |

The locked files are here unchanged. You can compare them with these SHA-256 values:

```
d7217993b44757221aec15bc1388b6615e0f45f7469f845ce50679247d1a95ab  finder.py
50962a3c91db0cf0f4947e0938f5a76709b59770bfff87e7b33309be7ccc0e37  predictions-our-tests.md
915e506a2b2e465791e0f988e1a58f4ad1e4c57c52e12a011db162da2625e550  public_tests.py
49bdaaec8d044cb64955711b9a284aa27ee16a70a21a036f26449c03a893624b  predictions-public-tests.md
```

## What you can't rebuild

We still use some of our own tests, so we aren't publishing their questions or the code that makes them. For those, `results.json` has our counts. The public tests can be run again from start to finish.

We've also left out the questions from BIG-Bench Hard and TruthfulQA. Their authors ask that they never end up in training data.

AI agents on our team wrote the tests, the first rules that beat them and the fixes. Claude, an AI model, wrote the programs here, except for the ideas behind the hand-written rules, and ran them.

## Attribution and licences

Copyright 2026 Alpine Pacific Trading Inc.

- Our text and tables use [CC BY 4.0](../../LICENSE-CC-BY-4.0).
- Code uses [Apache 2.0](../../LICENSE).
