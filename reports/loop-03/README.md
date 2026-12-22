# LOOP 03 · When do extra passes help?

On the dated questions, eight passes answered 91 more questions correctly than three. On the main revision comparison, neither five nor eight passes showed a clear gain over three. Both did better on 400 further questions where the right record was shown last. These results describe one checkpoint and two generated tasks. They do not establish a general advantage for extra passes.

## Reproduce the evidence

Run the following from this folder with Python 3.14 and its standard library. No network, GPU or weights are needed.

```sh
shasum -a 256 -c checksums.sha256
python3 -B check_generators.py
python3 -B calculations.py
```

The generator check compares the dated files byte for byte and compares revision prompts and keys by identifier. The calculation reads every generation and checks prompt hashes, identifiers and coverage. It runs each grader in a separate process and compares the full result with the saved grade. Use `--audit-only` to skip the bootstrap and print counts and independent key checks. The separate solver in [prompt_parser.py](prompt_parser.py) accepts only the text presented to the model.

## Dated questions

The same 128 histories appear in four views with two question dates each. The unit for the paired bootstrap is the history, stratified by shard. Controls have separate histories. NEAREST picks the event for the requested locker closest to the question date, even if it happened later.

| Passes | Correct out of 1,024 | Both dates right out of 512 views | Controls out of 128 |
|---|---:|---:|---:|
| Three | 496 | 126 | 67 |
| Eight | 587 | 168 | 68 |

The gain was 8.9 percentage points (98.75% interval +4.7 to +13.2). Against NEAREST, which got 512 right, the gain was 7.3 points (+1.4 to +13.2). All 400 three-pass replays matched the original text.

## Revision questions

The primary comparison uses one question for each of 1,400 histories, cell D. Six hundred additional questions cover cells A through C of the first 200 histories. The paired challenge and no-answer questions are separate diagnostics. Sorted means three passes with records ordered by effective date, keeping ties stable.

| Setup | Primary | A–C out of 600 | Challenge out of 100 | Both right out of 50 pairs | No answer, exact out of 25 |
|---|---:|---:|---:|---:|---:|
| Three | 925 (66.1%) | 322 | 82 | 32 | 0 |
| Five | 936 (66.9%) | 373 | 87 | 37 | 0 |
| Eight | 904 (64.6%) | 373 | 86 | 36 | 0 |
| Sorted | 941 (67.2%) | 416 | 87 | 37 | 0 |

The paired changes from three passes were +0.8 points for five (99% interval −1.6 to +3.2) and −1.5 for eight (−4.3 to +1.3). The bootstrap samples whole histories without stratification. All 200 three-pass replays matched. Both studies use 10,000 resamples per interval.

### Record position on the same 200 histories

Each history contributes one question in each of cells A, B, C and D. In the original order the right record appears last in A and B, and earlier in C and D. The table keeps those groups fixed across setups. The D column uses only the 200 histories that also have A–C questions. This comparison was not in the analysis plan. It was made after the outputs were opened.

| Setup | A and B, originally last | C, originally earlier | D, same histories |
|---|---:|---:|---:|
| Three | 191/400 (47.8%) | 131/200 (65.5%) | 131/200 (65.5%) |
| Five | 244/400 (61.0%) | 129/200 (64.5%) | 133/200 (66.5%) |
| Eight | 239/400 (59.8%) | 134/200 (67.0%) | 131/200 (65.5%) |
| Sorted | 279/400 (69.8%) | 137/200 (68.5%) | 144/200 (72.0%) |

From three to five passes, A and B gained 53 correct answers together. C lost two and D gained two. From three to eight, A and B gained 48, C gained three and D stayed level.

Sorting changes the positions the model sees. Grouped by **actual position after sorting**, A–C scored 47/72 (65.3%) when the right record appeared last and 369/528 (69.9%) when it appeared earlier. On the same histories, D scored 14/24 (58.3%) and 130/176 (73.9%) respectively. These are descriptive comparisons. The histories in the two position groups can differ.

### When the evidence was insufficient

The prompt described when evidence was insufficient. It did not prescribe the words to use. The frozen grader accepted only the exact line `insufficient evidence`. Its zero means that no graded line matched those words exactly.

For a separate reading by meaning, we counted an abstention when the graded line used the exact phrase or began with `evidence insufficient` or `evidence is insufficient`, ignoring case and allowing trailing punctuation or explanation. The other 65 lines supplied a number, 60 with a source ID and five marked unattributed. This descriptive count leaves the original scores unchanged.

| Setup | No valid record | Tied latest approvals | Missing ID on winner | Meaning, all | Exact, all |
|---|---:|---:|---:|---:|---:|
| Three | 8/8 | 0/9 | 1/8 | 9/25 | 0/25 |
| Five | 8/8 | 0/9 | 2/8 | 10/25 | 0/25 |
| Eight | 8/8 | 0/9 | 1/8 | 9/25 | 0/25 |
| Sorted | 7/8 | 0/9 | 0/8 | 7/25 | 0/25 |

The first three columns count abstentions by meaning. Exact matches were zero in every reason group. Across setups the model recognized 31 of 32 attempts with no valid record, none of 36 ties and four of 32 missing IDs. These are repeated attempts on the same 25 questions.

Run `python3 -B calculations.py --audit-only` and look under `revisions.revision_breakdown` for the counts by original and displayed position, reason and scoring method.

## Why some recount intervals differ

The article uses the frozen graders. The independent recounts agree on counts, point estimates and conclusions. Their bootstrap draws differ. Run `python3 -B calculations.py --recounts` with NumPy 2.5.2 to reproduce both sets of intervals from the same responses.

| Change in percentage points | Frozen grader | Independent recount |
|---|---:|---:|
| Dated, eight minus three | +4.69 to +13.18 | +4.69 to +13.18 |
| Dated, eight minus NEAREST | +1.37 to +13.18 | +1.17 to +13.28 |
| Revisions, five minus three | −1.64 to +3.21 | −1.57 to +3.21 |
| Revisions, eight minus three | −4.29 to +1.29 | −4.29 to +1.21 |

The dated grader starts a fresh Python random stream for each contrast. The recount continued a NumPy random stream across contrasts. The revision grader sorts history identifiers before sampling. Its recount uses input order. With a finite number of draws these choices can move a percentile by a few observations.

## Where to look

Each study contains its [dated](dated/analysis-plan.md) or [revision](revisions/analysis-plan.md) reading rule, example prompt, generator, grader, runtime notes, independent recount, original digests and [dated](dated/raw/SANITISED.md) or [revision](revisions/raw/SANITISED.md) change log. The rules preserve the original design, including preliminary checks and alternatives. Only scored-run questions, controls, keys and responses are included. The independent recounts include historical audits of the larger input pools. Those audits and the original inference runs are outside the CPU reproduction.

The manifests list payload files. Each checksum list also covers its manifest. Neither list includes its own checksum file. The top-level list includes both study lists. Measurements here were recomputed on 22 December 2026 with `calculations.py`.

## Attribution and licences

Copyright 2026 Alpine Pacific Trading Inc. The three dated examples come from [SQuAD](https://aclanthology.org/D16-1264/) by Rajpurkar, Zhang, Lopyrev and Liang (2016), with passages from Wikipedia. They appear as worked examples before the generated questions. Retain credit to the original authors and sources.

- Dated questions, keys, examples and outputs use [CC BY-SA 4.0](dated/LICENSE-CC-BY-SA-4.0).
- Revision questions, keys, examples and outputs use [CC BY 4.0](../../LICENSE-CC-BY-4.0). The fictional records and worked example are generated or authored for this study.
- Text, tables and figures use [CC BY 4.0](../../LICENSE-CC-BY-4.0). Code uses [Apache 2.0](../../LICENSE).
- No weights are distributed.
