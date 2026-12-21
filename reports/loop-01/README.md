# LOOP 01 | Moving irrelevant text changes what extra loops appear to buy

George Pu · SimpleDirect · Vinci Research · Experiment dated 19 December 2026

The original generation files and per-shard results were retrieved privately from retained run storage. Across both studies, 88 source files matched digests recorded at run time; the 8 LOOP 01 run-metadata files had no recorded digest and matched a second, separate retrieval. `collect.py` regraded the generations and every table matched. A second reviewer repeated the retrieval and reran the checks separately, producing byte-identical output and the same figures. Raw outputs are in raw/. The per-shard run-metadata files there are sanitised derivatives; raw/SANITISED.md lists what was removed.

Fresh histories have not been tested. These results describe these 1,000 histories.

At three passes, moving the checks fixed 275 answers and lost 120. At eight, the corresponding counts were 243 and 20. The difference in net gains is 68/1,000, or 6.8 percentage points. In the 91 histories with 12 or more later updates, three-pass accuracy was 56/91 with the checks after the updates and 42/91 with them before (description; these bins mix distance with line position).

| Article | File under tables/ | Observation |
|---|---|---|
| Figure 1 | figure-1.csv | Each row sums correct, stale and other-locker responses to 1,000. Wrong answers matching the final code form a subset of errors. |
| Table 1 and A1 | table-1.csv | Paired changes in correctness at fixed depth. |
| Table 2 | table-2.csv | Net reduction in stale and other-locker errors, by layout. Individual transitions require the outputs. |
| Table 3 and A2 | table-3.csv, excluding-final.csv, baselines.csv | Distances count update sentences. Logged rates at four decimals and denominators uniquely determine the integers. |
| A3 and A4 | controls.csv, intervals.csv, interaction.csv | The recount histogram of paired differences supplies the variance that marginal totals alone cannot recover. |
| Claims table | Rows above | No causal attribution to distance or to a specific mechanism. |

The two layout contrasts use Tango intervals. The interaction uses the paired t interval over 1,000 histories.

The following breakdowns are post hoc and have no intervals. On the 193 items where the last code is correct, arm B is right at both depths. These items account for 75 of the +155 gain at three passes and 31 of the +223 gain at eight. On the other 807 items, B minus A is +.099 at three passes and +.238 at eight. Excluding the 193 items narrows the three-pass contrast and slightly widens the eight-pass one.

The +68 interaction splits into -17 for stale errors and +85 for other-locker errors. The larger gain is arm B losing 85 other-locker errors between three and eight passes, an error arm A never makes. Stale errors fell less in arm B (127 vs 144). This does not show that extra depth improves tracking of the latest value.

## Run on a CPU

Use Python 3.12 and the standard library. Run these in this folder. The export directory must be new.

```sh
python3 -B calculations.py --check
python3 -B test_evidence.py
python3 -B shortcut_audit_rowb.py
python3 -B calculations.py --check --export ../../recomputed-01
python3 -B rowb_items.py ../../regenerated-01
```

The first command verifies file coverage, rebuilds 18 sets, checks their bytes against the pins, matches 16 evaluation files to the pool log and derives answers and groups from prompt text. It reads the recorded pool and recount extracts for model outcomes. The audit reruns input-only baselines and deliberately flawed controls. The two smoke sets are covered by generator pins. Only the 16 evaluation sets appear in the evaluation pool.

## Evidence boundaries

A puts 24 checks after the 96 updates. B moves them before all 96 updates. The 24 checks are filler lines that carry no locker information. The target is the final update for the queried locker. The number following an arm letter gives the pass count. Run order was A3, A8, B3, B8, r3replay. Each shard has 125 main histories plus 12 or 13 copy controls. The replay uses the first 50 main items of each shard at three passes. All four loads scored 100/100 copy controls and no replay output changed in the logs.

The paired history is the unit of analysis. The three primary tests use Bonferroni-adjusted 98.333% intervals. The CSVs express intervals as percentages for levels and percentage points for differences. Group breakdowns are descriptive, including groups specified in advance. There is no test of real-world documents here.

- `pool.txt` and `recount.txt` contain selected result lines from two readings of the same run. No output has been reconstructed from an aggregate.
- The second reading was a recount frozen after the pooled run and described as blind. Its blindness rests on the recounter's statement.
- `provenance.json` identifies the full source files by SHA-256. The packaged code extracts are adapted for standalone use. The original cross-study overlap sweep is outside this reduced generator.
- `analysis-plan.md` preserves selected frozen rules and original hashes. Prospective examples and power calculations are separate from observations.
- `example-prompt.txt` contains the exact smoke prompt is-I4-00000 for locker 9908. Its answer is NRR617. The prefix file ends in two line feeds. Preserve both when concatenating. Item metadata and answer keys are never fed to the model.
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
