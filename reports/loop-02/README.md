# LOOP 02 | The right key, the wrong value: what extra loops buy when recency and position disagree

George Pu · SimpleDirect · Vinci Research · Experiment dated 19 December 2026

The original generation files and per-shard results were retrieved privately from retained run storage. Across both studies, 88 source files matched digests recorded at run time; the 8 LOOP 01 run-metadata files had no recorded digest and matched a second, separate retrieval. `collect.py` regraded the generations and every table matched. A second reviewer repeated the retrieval and reran the checks separately, producing byte-identical output and the same figures. Raw outputs are in raw/. The per-shard run-metadata files there are sanitised derivatives; raw/SANITISED.md lists what was removed.

Fresh histories have not been tested. These results describe these 1,000 histories.

Of 1,000 shuffled histories, 875 have a later-displayed tag for the same locker. The model gained 88 and lost 26 in this subset. All 388 remaining eight-pass errors were coded as stale. Among them, 145 were the last displayed tag for that locker and 262 were the runner-up by step. These groups overlap. The 145 count does not measure the size of a preference spread over later lines.

| Article | File under tables/ | Observation |
|---|---|---|
| Table 1 | table-1.csv | O8 reached 986/1,000, above the 95% ceiling. Report as context. The last two rows partition X. |
| Figure 1 | figure-1.csv | Positions count only the requested locker. All 1,000 histories contribute. |
| Table 2 and A1 | table-2.csv | Paired gain on the 875 histories. |
| Table 3 and A2–A3 | table-3.csv, shortcut.csv, baselines.csv | Exact expected score from visible steps. A draw from all eight when none qualify contributes 1/8. The combined row weights 53 groups of four and 16 groups of five. |
| Table 4 and A4 | table-4.csv | Each grouping reuses the 875 histories. Distances count all subsequent updates, excluding the 24 checks. |
| A5 and methods | stale.csv, controls.csv, intervals.csv | The two stale shares use exact binomial intervals. The primary gain uses a paired t interval. |
| Claims table | Rows above | Similar average scores cannot establish equivalent behaviour. |

The rule qualifies steps 37–48 and never ranks them. Its expected accuracy is 54.8562% versus the observed 55.6571%. Coverage of the answer and selection of the correct tag are different quantities. The accuracy interval in the last row is descriptive.

A gain of 7.1 points is inside what a stronger preference for high step numbers would leave open, so it does not show more step comparison. The interval for eight-pass accuracy on shuffled histories with a later-displayed tag, 487/875 [51.6%, 59.7%], includes the high-step rule's 54.9%. These results do not separate step comparison from a preference for high step numbers.

## Run on a CPU

Use Python 3.12 and the standard library. Run these in this folder. The export directory must be new.

```sh
python3 -B calculations.py --check
python3 -B test_evidence.py
python3 -B shortcut_audit_rowb.py
python3 -B calculations.py --check --export ../../recomputed-02
python3 -B rowb_items.py ../../regenerated-02
```

The first command verifies file coverage, rebuilds 18 sets, checks their bytes against the pins, matches 16 evaluation files to the pool log and derives answers and groups from prompt text. It reads the recorded pool and recount extracts for model outcomes. The audit reruns input-only baselines and deliberately flawed controls. The two smoke sets are covered by generator pins. Only the 16 evaluation sets appear in the evaluation pool.

## Evidence boundaries

O shows 48 stamped updates in step order. X shuffles the same stamped updates. The target is the greatest step for the queried locker. Both versions end with 24 checks. The number following an arm letter gives the pass count. Run order was O3, O8, X3, X8, X3replay. Each shard has 125 main histories plus 12 or 13 copy controls. The replay uses the first 50 main items of each shard at three passes. All four loads scored 100/100 copy controls and no replay output changed in the logs.

The paired history is the unit of analysis. The three primary tests use Bonferroni-adjusted 98.333% intervals. The CSVs express intervals as percentages for levels and percentage points for differences. Group breakdowns are descriptive, including groups specified in advance. There is no test of real-world documents here.

- `pool.txt` and `recount.txt` contain selected result lines from two readings of the same run. No output has been reconstructed from an aggregate.
- A separate reproduction from the retained outputs matched every figure in the frozen readout. It was not blind because the reader saw the published totals first.
- `provenance.json` identifies the full source files by SHA-256. The packaged code extracts are adapted for standalone use. The original cross-study overlap sweep is outside this reduced generator.
- `analysis-plan.md` preserves selected frozen rules and original hashes. Prospective examples and power calculations are separate from observations.
- `example-prompt.txt` contains the exact smoke prompt ks-I7-00000 for locker 5960. Its answer is ACY042. The prefix file ends in two line feeds. Preserve both when concatenating. Item metadata and answer keys are never fed to the model.
- To check the raw outputs, run `python3 -B calculations.py --check --raw raw` from this folder. It verifies bytes, reads the run metadata, grades text against the pinned items, checks replay token IDs, and requires exact agreement with the aggregate counts. `expected-outputs.json` lists the 48 original SHA-256 values; the generation files in raw/ match them, and the run-metadata files there are sanitised derivatives listed in raw/SANITISED.json. `--raw DIR` also accepts another directory with the same layout. The same check was run once against the retained original files and passed (`calculations.py --check --raw`, exit status 0).

## Model and reuse

[Thinking Machines Lab checkpoint](https://huggingface.co/thinkingmachines/TML-d24-varloop-research/tree/422ff4f8301c1e26ffbc3ec999a16f4bb450e78c). Vinci Research ran these experiments. Eight passes exceed the training range of one to five. The release contains no model weights. See `runtime.md`.

The three examples in the prefix are from [SQuAD](https://aclanthology.org/D16-1264/), Rajpurkar, Zhang, Lopyrev and Liang (2016), with passages drawn from Wikipedia. They are arranged here as worked examples before synthetic questions. Preserve [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) attribution and the original sources.

## Licensing

Copyright 2026 Alpine Pacific Trading Inc., except the SQuAD examples, which keep their authors' copyright under CC BY-SA 4.0.

| Material | Licence |
|---|---|
| Text, figures and tables | [CC BY 4.0](../../LICENSE-CC-BY-4.0) |
| Code (every `.py` file in this folder) | [Apache 2.0](../../LICENSE) |
| Item files, the SQuAD prefix (`squad-3shot-prefix.txt`, `example-prompt.txt`), raw model outputs (`raw/gen-*.jsonl`) and run metadata (`raw/shard*/results.json` derivatives) | [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0) |
| Model checkpoint | Not redistributed; governed by its own licence |

Every prompt embeds the SQuAD prefix, so the item files and the outputs generated from them are released under CC BY-SA 4.0. Credit SQuAD (Rajpurkar, Zhang, Lopyrev and Liang, 2016) and Wikipedia when reusing them.
