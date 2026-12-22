# Output limits on GSM8K

On the 676 scored questions, raising the limit from 256 to 1,024 increased strict correct counts by 8, 20, 17 and 47 respectively. The two generations often diverged before the shorter answer ended. An exact repeat at 256 also changed which questions were right. These comparisons describe four saved runs on previously used questions.

- **P** is a greedy answer with a 256-token limit.
- **P2** repeats the same request at 256 tokens with the same seed.
- **PL** uses the same greedy settings as P with a 1,024-token limit.
- **S1 to S9** are nine sampled answers for voting, each with a 256-token limit, temperature 0.7 and a different seed.

| Model | P right | PL right | Fixed | Broken | P cut off | PL cut off |
|---|---:|---:|---:|---:|---:|---:|
| g41 · Granite 4.1 8B | 607 | 615 | 10 | 2 | 18 | 1 |
| g42 · Granite 4.2 8B | 590 | 610 | 23 | 3 | 47 | 23 |
| g30 · Granite 4.1 30B | 607 | 624 | 18 | 1 | 19 | 0 |
| q38 · Qwen3.8 27B | 604 | 651 | 47 | 0 | 57 | 5 |

## Reproduce

From this folder run the following with Python 3.10 or later. The default check works offline with the standard library and needs no model weights.

```sh
shasum -a 256 -c checksums.sha256
python3 -B calculations.py
```

The program verifies coverage and the six reference counts per model from the 2 November 2026 report before rebuilding and comparing all three tables byte for byte. Use `--write` in a working copy to regenerate the tables. The [manifest](manifest.csv) covers the payload. Checksums cover the payload and manifest. The tables were built on 22 December 2026.

## Reading the results

[summary.csv](summary.csv) contains one row per model for scored (676), practice (643) and all (1,319). All combines those two groups. [accuracy.csv](accuracy.csv) gives counts and percentages at 31 lengths per row. These are descriptive comparisons. See the [cleaned plan](plan.md) for the original controller question, settings and limits. The direct paired P to PL comparison was added after results were seen.

| Analysis | How to read it | Status in the original plan |
|---|---|---|
| 1. Fixed and broken | Fixed means wrong on P and right on PL. Broken is the reverse. The suffixes cut and finished refer to P's recorded finish reason. | Length reporting planned. The paired breakdown came later. |
| 2. Exact continuation | For P length finishes only, prefix_yes means the entire P text is a literal prefix of PL, including whitespace. No trimming or normalization. | Added here |
| 3. Repeat | P2 repeats P at 256. Count changed texts separately from wrong-to-right and right-to-wrong changes. | Repeat and all-question text differences planned. Directional scores added here. |
| 4. Length curve | Truncate PL every 32 tokens starting at 64. Score each visible prefix strictly, even if it ends inside a number. Compare against real P on the same questions. Prefix_only and P_only count correct answers unique to each side. | Added here |
| 5. Last number | Keep the strict scores and also score the last signed integer or decimal, allowing grouped thousands. Use the same string normalization for both. This can reward intermediate numbers. It does not evaluate expressions or convert units. | Strict extraction planned. Last-number check added here. |
| 6. Voting attempts | S1 through S9 count length finishes by draw. Votes_cut counts attempts across all nine. All_nine_cut counts questions. P is excluded. | Nine draws and length reporting planned. Joint cutoff and these split tables added here. |

The [grader](grader.py) takes the first strict match after four hash marks and a space. It removes commas, dollar signs and one trailing period from extracted values and keys. It does not require a normal stop. Cutoff always means the saved finish reason was length.

## Follow-up on the 676 scored questions

The [scored table](scored.md) compares the repeat, the longer run and a plain nine-way vote. The original plan included the vote. These breakdowns were added after the results were known.

The first block follows every P cutoff, including answers already right on P. A fix requires a wrong P answer and a right PL answer. The continuation and length rows use only fixes after a P cutoff. Both thresholds are inclusive and cumulative. Lengths use reported completion tokens. The median includes all P answers.

The vote drops missing or blank strict answers from S1 through S9 and takes the most frequent remaining answer. The first seen wins a tie. If none remains the question counts as wrong. Gains are differences in correct counts on the same questions. For PL versus P2, a fix means P2 was wrong and PL was right. Finished accuracy uses only normal stops in each respective pass.

## Evidence and token boundaries

[questions.jsonl](questions.jsonl) has the original question and key by document ID. Each model directory has the exact prompts and stop strings from the selected strict-match sample records, plus twelve original JSONL files from the voting and retry study. Join on doc, never file position. Text is the returned completion. Toks is reported completion usage, lp is summed log probability and nlp counts the values summed.

The server saved text and usage counts without token IDs. The curve uses the recorded tokenizer revision to encode visible PL text with no added special tokens. Each offsets file stores the visible count and the character end positions at successive limits below that count. Later limits use the full answer. A partial Unicode character at the boundary is omitted. Every full answer decodes back to its original text.

Visible_matches_usage counts exact agreement with reported PL usage. Visible_matches_length restricts that count to PL length finishes. Stop strings or end tokens may be absent from visible text, and encoding it again can change segmentation. One g42 length finish re-encodes to 1,023 tokens. The curve estimates visible prefixes and cannot establish what a fresh run at each cap would produce.

To independently rebuild the offsets, use tokenizers 0.22.2 and the [revision and SHA-256 list](tokenizers.json). Each entry gives the model repository, revision and hash of tokenizer.json. Place those four files in a separate directory as g41.json, g42.json, g30.json and q38.json. The optional check verifies their hashes, re-encodes the text and compares every saved boundary before checking the tables.

```sh
python3 -B calculations.py --tokenizers DIRECTORY
```

## Attribution and licences

Copyright 2026 Alpine Pacific Trading Inc.

- Our text, tables and model answers use [CC BY 4.0](../../LICENSE-CC-BY-4.0).
- Code uses [Apache 2.0](../../LICENSE).
- GSM8K questions and keys use the [MIT licence](GSM8K-LICENSE). Retain OpenAI’s copyright and permission notice.

The model cards for [Granite 4.1 8B](https://huggingface.co/ibm-granite/granite-4.1-8b), [Granite 4.2 8B](https://huggingface.co/ibm-granite/granite-4.2-8b), [Granite 4.1 30B](https://huggingface.co/ibm-granite/granite-4.1-30b) and [Qwen3.8 27B](https://huggingface.co/Qwen/Qwen3.8-27B) list Apache 2.0. We found no output-sharing restriction in those licences. This package contains no weights or tokenizer files.
