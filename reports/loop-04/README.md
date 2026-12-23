# Can a looped model use half the memory?

**Full** keeps a separate key and value cache for every pass. **Shared** reuses one set of core slots across passes, four for Huginn and six for recurrent OLMo-2 (Open Language Model 2). A **shard** is one partition of a run. The short names below identify runs, not model sizes.

| Run | Model and task | Passes |
|---|---|---:|
| loop1e, loop1f | Huginn on separate sets of Grade School Math 8K (GSM8K) questions | 16 |
| loop1g, loop1h | Huginn, then OLMo-2 on the loop1f mathematics set | 32 |
| loop1i, loop1j | Huginn, then OLMo-2 on the AI2 Reasoning Challenge (ARC-Challenge) | 32 |
| loop1k | OLMo-2 short answers on the Stanford Question Answering Dataset (SQuAD) | 32 |
| LOOP-1D-G | Huginn on another mathematics run | 32 |
| LOOP-1D-L | Huginn predicting each next token of a supplied solution | 16 and 32 |
| LOOP-1D-R | Huginn predicting supplied solutions with a second initial seed as a control | 32 |
| LOOP-1k-LONG | OLMo-2 predicting supplied longer mathematics solutions | 32 |
| Preflight | Huginn serving synthetic requests one at a time | 32 |

GB means one billion bytes. ID means question identifier. UTC is Coordinated Universal Time. SHA-256 fingerprints identify file contents. CSV tables use comma-separated values. JSONL stores one JavaScript Object Notation record per line. AI2 is the Allen Institute for Artificial Intelligence.

## Main results

December 12–18, 2026 records, checked December 22. Counts and peaks below are full / shared. A dash indicates unavailable evidence. All supplied question counts, original scores and paired counts agree with [the recount](accuracy.csv).

| Row | Questions | Original right | Strict right | Lenient right | Peak allocated GB |
|---|---:|---:|---:|---:|---:|
| loop1g | 1,119 | 403 / 416 | — | — | 14.4383 / 7.8758 |
| loop1h | 1,119 | 592 / 585 | 418 / 424 | 420 / 420 | 7.3548 / 3.6726 |
| loop1i | 1,172 | 533 / 536 | 533 / 536 | 533 / 536 | 12.7611 / 7.7315 |
| loop1j | 1,172 | 603 / 614 | 590 / 602 | 592 / 607 | 5.9900 / 3.4164 |

The shared peak was about half of full for loop1h. For the other three rows it was 55%, 61% and 57% of full respectively. These figures cover the model and other live tensors at batch size one. They cannot establish the memory required for a production server.

| Row | Both right | Full only | Shared only | Neither |
|---|---:|---:|---:|---:|
| loop1f | 309 | 68 | 86 | 656 |
| loop1g | 365 | 38 | 51 | 665 |

## Answer agreement

An identical answer means the full and shared decoded strings match exactly, including whitespace. Each version carries the same `same_text` flag for a question. Count the pair once. The comparison used the original answers before removing the text.

| Row | Identical | Different | Questions |
|---|---:|---:|---:|
| loop1i | 975 | 197 | 1,172 |
| loop1j | 868 | 304 | 1,172 |
| loop1k | 1,938 | 29 | 1,967 |

## Reproduce

From this directory run `python3 -B calculations.py` with Python 3.10 or later. It checks file hashes, joins paired answers by ID, verifies original shard totals, regrades available mathematics answers and checks both generated tables. Use `--rebuild` to write [accuracy.csv](accuracy.csv) and [summary.csv](summary.csv). No model or network is needed.

The offline check uses saved flags for ARC and SQuAD. These rows omit model answers, questions and reference keys. If you have the original private generation files, you can independently verify the scores and text agreement. Keep those files outside this repository. Supply all eight original generation files per row, in any order. The script identifies each by its SHA-256 hash and reads it in memory.

- For both ARC rows, supply `--arc ARC-V1-Feb2018.zip --generations FILE ...` with the original AI2 archive and all 16 files.
- For SQuAD, supply `--squad validation.parquet --generations FILE ...` with the [validation split](https://huggingface.co/datasets/rajpurkar/squad/resolve/7b6d24c440a36b6815f21b70d25016731768db1f/plain_text/validation-00000-of-00001.parquet), the DuckDB Python package and eight files.

Both optional checks passed. The data files alone cannot reconstruct what the models wrote.

Each generation directory has `full.jsonl` and `shared.jsonl`. Mathematics IDs are zero-based test row numbers, with a test prefix for the long OLMo-2 run. Science and reading IDs come from their datasets. Gold is the numeric reference. Null means unavailable, never wrong or zero. [The shard manifest](manifest.csv) records the source fingerprints, execution position, measurements and totals. The two sets of eight supplied log hash prefixes and both preflight file prefixes matched. The other source fingerprints are provided for future comparisons. Answer hashes refer to the original shard files before splitting versions, adding scores and removing text. In the manifest, `right` counts flags in the shard and `recorded_right` reflects the final scoring rule. The difference affects loop1k.

## What the records support

- For loop1e through loop1g the logs retained one correctness bit per question and version. Joining them to the frozen item order recovers paired scores. The individual answers, generated token counts and stops were missing from the recovered files. Strict and lenient totals for loop1g cannot be reconstructed from correctness alone.
- For loop1h through loop1j the original files retained decoded text without per-answer token counts or explicit stops. Only loop1h retains text here. A visible new-question marker identified a text stop in the source. Otherwise the 256-token limit and an end token cannot reliably be distinguished. The longest combined prompt and answer is unavailable for **each of loop1g, loop1h, loop1i and loop1j**. The logs provide totals or lengths for individual checks, with no maximum across all questions.
- For loop1k the item records include counts. Stops were inferred from visible markers and the 32-token limit. LOOP-1D-G includes raw and trimmed text, recorded counts, stops and the version run first. Across 168 questions its answers averaged 115.65 tokens with full and 112.22 with shared.
- [Repeat checks](repeats.csv) found zero changes in 13 pairs of 32-token sequences. These exercised the first input in short preliminary checks for loop1h, loop1j and loop1k, plus the shared version on each loop1k shard. They disabled normal stopping. No complete repeated main evaluation was found. Three interrupted loop1f shards were restarted without paired complete outputs to compare.
- The two Huginn loss files contain ordered per-step losses and version order. The script averages shared minus full loss over positions 2 through 128 or the solution end, then equally over items. The second full seed is a separate control. LOOP-1k-LONG retains 200 IDs and [four pooled step ranges](loss-bins.csv). The underlying step file was unavailable. These forced predictions have no generated answers or generation stops.

## Run settings

The runs used NVIDIA H200 graphics cards with 16-bit brain floating point (bfloat16) model parameters. The Huginn runners for loop1e, loop1f, loop1g and loop1i set a seed without requesting deterministic algorithms. The serving preflight also did not request deterministic mode. The OLMo-2 runs (loop1h, loop1j, loop1k and LOOP-1k-LONG) enabled PyTorch deterministic algorithms in warning mode and selected the math attention implementation. The Huginn LOOP-1D runs also enabled deterministic algorithms and math attention.

At load time the OLMo-2 runner rebuilt the rotary position embedding values from the model configuration. It refreshed the current and original inverse frequencies and attention scaling using a frequency base of 500,000, then checked the position tables. Both cache versions used the same correction.

## Measurement and order

On each shard the runner synchronized the graphics processor, emptied unused cached allocations and reset PyTorch peak memory statistics before each version. It read `torch.cuda.max_memory_allocated()` after the sweep. The pooled result takes the maximum across shards separately for each version. Reserved memory is recorded separately. On loop1g the maxima came from shards 7 and 6. On loop1j both came from shard 6.

Full ran first on all 32 main shards. Decode speed divides total decode tokens by total decode seconds, including the first question and excluding prompt processing. The fixed order leaves warm-up and order effects confounded with the cache choice. The [dated plans](plan.md) set a five-percentage-point accuracy limit for loop1e and three points for loop1f through loop1j. The [two-line OLMo-2 patch](olmo.patch) preserves the four initial layers and wraps recurrent slots at indices 4 through 9. Both OLMo-2 main rows used this code.

## Checks on 12 questions

In the [single-slot checks](single-slot.csv), all recurrent layers shared one slot. Positive differences mean more loss than the full cache, measured in natural logarithm units (nats) per token over steps 2 through 128 where available.

| Model | Mean increase | 95% interval |
|---|---:|---:|
| Huginn | +3.7356 | +3.5267 to +3.9446 |
| OLMo-2 | +4.9797 | +4.5674 to +5.3919 |

The [Huginn batching check](batching.csv) compared generated token sequences with batch size one. Each batch drew from the same 12-question set. Mismatch counts include repeated inputs.

The runner tested the full cache first at batch sizes 1, 4, 8, 12 and 16, then repeated that sequence with the shared cache. Before each batch size and cache version, it synchronized the graphics card, released unused cached memory and called `torch.cuda.reset_peak_memory_stats()`. After each batch, it recorded `torch.cuda.max_memory_allocated()` as `peak_bytes`. This peak includes the model and all other live tensors allocated by PyTorch. The `total_bytes` column gives the card’s memory capacity reported by PyTorch, 150,109,880,320 bytes (150.11 GB) for every measurement.

| Batch size | Distinct questions tested | Full mismatches | Shared mismatches | Distinct questions changed | Full peak (GB) | Shared peak (GB) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 4 | 2 | 0 | 2 | 35.69 | 9.97 |
| 8 | 8 | 1 | 1 | 2 | 64.18 | 12.77 |
| 12 | 12 | 2 | 1 | 3 | 92.69 | 15.57 |
| 16 | 12 | 3 | 0 | 2 | 121.19 | 18.36 |

Batch 16 repeated four inputs. All eight full-cache mismatch records involved a tie for first place in the single-question run. The shared-cache differences at 8 and 12 involved the same question, with gaps of 0.375 and 0.125 between the two highest single-question scores. Every tested batch size changed at least one sequence, so the evaluation used batch size one.

## Serving preflight

Full ran first. Its 102.41 seconds included 11.38 seconds of model loading. The shared run started with the model already loaded and took 63.86 seconds. The two times cover different work.

[Cache measurements](cache.csv) sum key and value tensor sizes after each single request and retain the maximum. Full used 2,868,687,360 bytes (2.87 GB) and shared used 173,859,840 (0.17 GB). Both maxima correspond to 1,029 positions, a 1,024-token prompt and five cached output tokens. The sixth token was emitted without another forward pass. Each position stores 132 full or 8 shared slots × two tensors × 55 heads × 96 values × two bytes.

[Requests](preflight.csv) cover 160 arrivals per version, with 54 prompts of length 256, 53 of length 512 and 53 of length 1,024. Full began decoding 66 and shared 81. The other requests were rejected or expired before service. These peaks measure one live cache. The benchmark totals above include other allocations.

## Scoring

[The grader](grader.py) implements the December 16 checks. For loop1h the original rule prefers the last exact answer cue, falling back to the last number. Strict uses the first number after the final answer cue or four-hash marker. Lenient uses the last number. All stop reading at a new question marker. In particular, strict read the number in a later `#### Problem N` heading as the answer. Strict removed 177 full and 166 shared correct answers, all with a subsequent problem heading, and recovered 3 and 5. The net losses were 174 and 161. Lenient lost 172 and 165 net. These rules can disagree in either direction.

**First answer** is an exploratory score written on December 22, 2026 after seeing the results. For loop1h, cut at the first `\nQ:`, then at the first subsequent line beginning with `#`, `Question:`, `Q:` or `Problem`. Apply the original number rule to the retained prefix. This yields 625 full and 619 shared, with 604 both right, 21 full only, 15 shared only and 479 neither. The original comparison remains unchanged.

ARC originally uses the first answer tag before a new question. Strict uses the last tag and rejects an unbracketed label followed by a word. Lenient allows that label and falls back to a standalone choice. Short reading uses normalized exact match on the first line or a word-overlap F1 score of at least one half on the first nonempty line. F1 is the harmonic mean of precision and recall. LOOP-1D-G uses the first explicit answer cue or the flexible last-number rule.

**loop1k** has two strict totals. The saved item flags give 1,115 full and 1,114 shared. The original pooling rule treated all answers reaching the 32-token limit as wrong. Of 16 full and 17 shared answers at the cap, one per version had passed exact match. Applying the rule gives the recorded 1,114 full and 1,113 shared. In [accuracy.csv](accuracy.csv), `original` and `strict` preserve the per-item scores and `recorded` applies the cap.

## Attribution and licences

Copyright 2026 Alpine Pacific Trading Inc. Repository terms cover original material. Third-party terms remain applicable. No model weights, dataset questions or reading passages are included.

- The pinned [Huginn-0125 card](https://huggingface.co/tomg-group-umd/huginn-0125/blob/bb6621b65e90b6a4b9b29ef88dc83866d450470c/README.md) and [recurrent OLMo-2 card](https://huggingface.co/smcleish/Recurrent-OLMo-2-0425-train-recurrence-32/blob/e1208e9af61d9e2fe1be95857e3490efb524294f/README.md) both declare Apache 2.0. The patch changes the latter revision’s cache indexing.
- [OpenAI GSM8K](https://github.com/openai/grade-school-math/blob/3101c7d5072418e28b9008a6636bde82a006892c/LICENSE) uses the [MIT licence](GSM8K-LICENSE). The [long-run dataset revision](https://huggingface.co/datasets/openai/gsm8k/blob/740312add88f781978c0658806c59bc2815b9866/README.md) also lists MIT.
- The [AI2 archive](https://ai2-public-datasets.s3.amazonaws.com/arc/ARC-V1-Feb2018.zip) used here contains a README restricting use to noncommercial research and education, prohibiting redistribution and individual document extraction. The [current ARC card](https://huggingface.co/datasets/allenai/ai2_arc) lists Creative Commons Attribution-ShareAlike 4.0.
- [SQuAD 1.1 by Rajpurkar and colleagues](https://huggingface.co/datasets/rajpurkar/squad/blob/7b6d24c440a36b6815f21b70d25016731768db1f/README.md) lists [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

For ARC-Challenge and SQuAD, the package includes only question IDs, scores and run metadata. It omits model answers, questions and answer keys.
