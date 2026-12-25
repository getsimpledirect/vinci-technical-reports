# Same model, same seed, different text

We ran the same questions twice with the randomness turned off, and counted how often the wording, the final answer and the mark changed. This folder has the replies and a script that recounts the numbers in [the article](https://www.getsimpledirect.com/blog/same-model-same-seed-different-text).

## Check the numbers

You need Python 3.10 or later and the [output-limit folder](../output-limit/) from this repository, which already holds the back-to-back replies. There's nothing to install and no model to run.

```sh
shasum -a 256 -c checksums.sha256
python3 -B check.py
```

The last line should be "Every number matches the article."

## What's here

| File | What it holds |
|---|---|
| `questions.jsonl` | The 1,319 GSM8K test questions and their answer keys |
| `back-to-back.json` | SHA-256 of the eight reply files we use from `../output-limit`. P is the first run and P2 is the second |
| `restart/<model>/s1234.jsonl.gz` | Replies from the first run |
| `restart/<model>/restart.jsonl.gz` | Replies from the same prompts after restarting the server |
| `restart/<model>/s5678.jsonl.gz`, `s9012.jsonl.gz` | Replies with different worked examples in the prompt |
| `restart/prompts_*.jsonl.gz` | The exact prompts. All four models got the same ones, and the restart run reused the s1234 set |
| `seed-split/examples<seed>_server<seed>.jsonl.gz` | Granite 4.1 8B with the two kinds of seed changed one at a time. The prompts are the ones in `restart/prompts_*.jsonl.gz` |
| `short-series/replies/<series>/<pass>.jsonl` | Every reply in the 120-question series |
| `short-series/passes.csv`, `pairs.csv` | One row per run and one row per comparison. `check.py` recounts each comparison from the replies |
| `short-series/servers.csv` | What each server logged about its version, caching and startup files |
| `short-series/cache-readings.csv` | How much stored prompt work each server had reused so far, about every 10 seconds |
| `short-series/printouts/` | What our comparison script printed at the time |
| `check.py` | Recounts everything and compares it with the article |

The model folders are g41 (Granite 4.1 8B), g42 (Granite 4.2 8B), g30 (Granite 4.1 30B) and q38 (Qwen3.8-27B). Match rows by `doc`, not by line number.

In the restart and seed-split files, `text` is the whole reply and `right` is the mark the grader gave at the time. `check.py` marks every restart reply again and fails if it disagrees.

In the short series, `finish` is the reason the reply ended. For ARC-Challenge we give the SHA-256 of each reply and not its text, because replies can repeat the question and that test has its own licence.

## How we count

- **Wording** changed if any character is different.
- **Final answer** is the first number after `####`. We drop commas, dollar signs and a final period, as the grader does. No number counts as no answer.
- **Mark** changed if one reply was right and the other was wrong.
- **Cut off** means the saved finish reason wasn't a normal stop. The restart and seed-split files don't have a finish reason, so we can't count cut-offs there.
- **Similar length** splits each model's questions into five equal groups by the length of the two replies. The ranges come from 1,000 resamples of the questions with a fixed seed.

## Settings

| | Back to back | Restart | Short series |
|---|---|---|---|
| Questions | All 1,319 | All 1,319 | First 120. One later check used ARC-Challenge |
| Temperature | 0 | 0 | 0 |
| Seed | 1234 | 1234 for the server and the examples | 0 |
| Requests at once | 48 | 48 by our notes. The launch script wasn't saved | 1 or 48, in `passes.csv` |
| Prefix cache | Off | vLLM's default. Our other logs show that was on for Granite and off for Qwen | On or off, in `servers.csv` |
| Length limit | 256 tokens | Not saved. The tool's default is 256 | 256 tokens |
| Prompt | One per model, in `../output-limit/<model>/prompts.jsonl` | Five worked examples | The question alone, in chat format |

All runs used vLLM with 16-bit weights (bf16) on November 1 and 2, 2026 (UTC). The short series and the restart test used version 0.27.1. The seed-split runs used the restart settings.

For the back-to-back runs, the cache setting is what we asked for. For the short series, it's what the server logged. The first Qwen server was started with vLLM's default, and its log shows caching off.

Model versions: `ibm-granite/granite-4.1-8b` at `1504002f`, `ibm-granite/granite-4.2-8b` at `f8de16cd`, `ibm-granite/granite-4.1-30b` at `4fae6278` and `Qwen/Qwen3.8-27B` at `1d4bf0f2`.

In `passes.csv`, the pass named d1 put "Please: " in front of every question.

## What isn't here

- The replies behind one short passage in the article, the ARC-Challenge repeats (2, 6 and 2 changed replies out of 1,172). Those counts come from our run reports.
- The full server logs. We took out the readings the article uses.
- A controlled test of load or hardware. Nothing here separates the two.

The restart and seed-split files are trimmed. We kept the full reply and the mark, and dropped repeated copies of the question and prompt.

## Licences

Copyright 2026 Alpine Pacific Trading Inc.

- GSM8K questions, keys and worked examples use the [MIT licence](GSM8K-LICENSE). Keep OpenAI's copyright and permission notice.
- Our text, tables and the model replies use [CC BY 4.0](../../LICENSE-CC-BY-4.0).
- Code uses [Apache 2.0](../../LICENSE).
