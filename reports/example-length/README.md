# What the examples in a prompt did to a math score

We gave four AI models the same 1,319 math questions 24 times. Only the worked examples in the prompt changed. For one model, longer examples meant lower scores, because more of its replies ran out of room. These are the replies, predictions and code behind the article [The same AI scored 76% or 62%. We only changed the examples.](https://www.getsimpledirect.com/blog/the-same-ai-scored-76-or-62)

| Model | Lowest and highest of 24 runs | Shortest examples | Longest examples |
|---|---:|---:|---:|
| Granite 4.1 8B | 88.9% to 90.3% | 89.7% | 89.1% |
| Granite 4.1 30B | 89.2% to 90.8% | 90.5% | 89.5% |
| Granite 4.2 8B | 81.4% to 85.1% | 82.4% | 82.7% |
| Qwen3.8-27B | 68.3% to 71.9% | 76.1% | 61.6% |

When Qwen gave a final answer, it was right 97% of the time, with short examples or long ones.

## Reproduce

You need Python 3.10 or later and numpy. The check works offline and needs no model. It also reads `../same-seed` and `../output-limit`, so run it inside a copy of the whole repository.

```sh
shasum -a 256 -c checksums.sha256
python3 -B check.py
```

The last line should be "Every number matches."

## What's here

| File | What it holds |
|---|---|
| `replies/<model>.jsonl.gz` | Every reply: the run number, the question number and the text. `g41` is Granite 4.1 8B, `g30` is Granite 4.1 30B, `g42` is Granite 4.2 8B and `q38` is Qwen3.8-27B |
| `practice.jsonl.gz` | The 7,473 GSM8K practice problems, in their original order. The examples were drawn from these |
| [check.py](check.py) | Rebuilds the prompts, marks every reply and works out each number |
| [results.json](results.json) | The numbers |
| [qwen_tokens.csv](qwen_tokens.csv) | How many tokens each Qwen reply takes, counted with the Qwen3-14B tokenizer. The `published` column is for the replies in `../output-limit`, whose stop reason was saved |
| [predictions-1.md](predictions-1.md), [2](predictions-2.md), [3](predictions-3.md) | The 19 predictions, in the three batches they were written in |
| [test-not-run/](test-not-run/) | The follow-up test described in section 9 of the article, ready to run, with five more predictions |

The questions and answer keys are in [`../same-seed/questions.jsonl`](../same-seed/questions.jsonl).

## How the prompts were rebuilt

Every question gets its own five practice problems. The test tool draws them with Python's `random.Random(run).sample`, one question after another, so the run number is enough to get the same five back. `draw` and `prompt` in [check.py](check.py) do it. They rebuild the 3,957 prompts we saved with three earlier runs, character for character.

## When things were fixed

All times are Toronto time on December 28, 2026. The totals for all 96 runs were already on record from November.

| Time | What |
|---|---|
| 10:05 p.m. | `predictions-1.md` locked, before any reply was marked |
| 10:11 p.m. | `predictions-2.md` locked, before any prompt was compared with a reply |
| 10:20 p.m. | `predictions-3.md` locked, before the length effect was measured on the three earlier runs |
| 10:27 p.m. | `test-not-run/predictions.md` locked. Nobody has run that test |

`predictions-1.md` also plans a reading of 120 unfinished replies. The article doesn't use it. It relies on a token count of every unfinished Qwen reply instead, which anyone can run again.

Our first likeness score had a bug and showed a false effect for Qwen. The one in `check.py` is the corrected version. Sorting by the first example alone wasn't planned.

## Settings

GSM8K through the `gsm8k` task of [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness), version 3.0, with five examples, temperature 0 and plain-text prompts, on November 1 and 2, 2026 (UTC). The run number set both the examples and the server's seed. The length limit wasn't saved with these replies. The tool's default is 256 tokens, and Qwen's longest replies pile up around there.

The replies are trimmed. We kept the full text and dropped a second copy of each reply.

These results haven't been independently checked.

## Licences

Copyright 2026 Alpine Pacific Trading Inc.

- GSM8K questions, keys and practice problems use the [MIT licence](GSM8K-LICENSE). Keep OpenAI's copyright and permission notice.
- Our text, tables and the model replies use [CC BY 4.0](../../LICENSE-CC-BY-4.0).
- Code uses [Apache 2.0](../../LICENSE).
