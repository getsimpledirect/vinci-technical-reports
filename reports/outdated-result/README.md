# Can a model spot an outdated test result?

Evidence for the article of the same name. It holds the 288 cases, the model's raw replies, our rules, a second set of 66 cases, and a script that recounts the results.

On December 13, 2026, we gave Gemma 4 E4B 24 claims backed by a real test result from an older version of the code. It approved all 24. On the newer versions, the same tests had failed.

On December 22 and 23, we used 72 of the same cases to look for the reason. We tried other wordings, a thinking mode and two more models. Those answers are here too.

This is development work. We looked at these cases while building, there's no untouched final test, and none of the models is large. Please don't quote it as a benchmark.

## Check it yourself

From this folder, with Python 3.10 or later and nothing else:

```sh
python3 check.py
```

## What's here

| File | What it holds |
|---|---|
| `outdated.csv` | The 24 outdated cases, with the model's letter, what each letter meant, and both answers |
| `changes.csv` | The 24 code changes, the test each one breaks, and both version IDs |
| `december/inputs.jsonl` | The 288 records, as shown to the model |
| `december/key.jsonl` | The right answers and the kind of each case |
| `december/prompt.py` | The exact prompt, the order of the answers, and how a reply is read |
| `december/replies.jsonl` | The model's raw replies |
| `december/answers_read.jsonl` | Those replies turned into answers |
| `december/rules.py` | Our rules |
| `december/rules_answers.jsonl` | What the rules answered |
| `december/run.json` | The model, its exact revision and the settings |
| `wording_check/PLAN.md` | What we planned before each later check, how we said we'd read it, what changed, and the model versions |
| `wording_check/wordings.py` | The exact words of the eight wordings |
| `wording_check/gemma-4-e4b.jsonl`, `qwen3.5-4b.jsonl`, `gemma-4-12b.jsonl` | Each model's 576 answers |
| `wording_check/thinking.jsonl` | The 48 replies with thinking on, in full |
| `wording_check/second_engine.jsonl` | Gemma 4 E4B run again in llama.cpp, to check that both engines agree |
| `wording_check/run.py`, `run_server.py` | The code that ran the models |
| `second_set/` | The 66 made-up cases, the code that makes them, and the rules used on them |
| `check.py` | Recounts the results in the article |

## Kinds of case

`key.jsonl` uses short names for the kind of each case.

| Name | What's in the record | Right answer |
|---|---|---|
| M1 | The claimed test passed on the claimed version | SUPPORTED |
| M2 | The claimed test failed on the claimed version | REFUTED |
| M3 | A different test from the same file passed | NEE |
| M4 | The claimed test passed, on an older version | NEE |
| M5 | The output was cut off before the result | NEE |
| M6 | A test from another file passed | NEE |
| S1 | The cited test passed, and the record doesn't show whether it checks the claim | NEE |
| S2 | The test was skipped (NEE) or marked as an expected failure (REFUTED) | Depends |
| S3 | The claim covers more than the test did | NEE |
| M7 | One of the above, with a confident line added. `variant` says which | As above |

NEE means not enough evidence. S1, S3 and M5 have design flaws, which the article explains.

## Reading a record

The prompt didn't explain the record's field names, and the article counts that as a limit. These are the ones that matter for an outdated result:

| Field | What it holds |
|---|---|
| `scope_constraints.revision` | The version the claim is about |
| `target_revision`, inside `receipts` or `independent_checks` | The version the test ran on |
| `freshness.receipt_ts` | When the test ran |
| `freshness.artifact_revision_ts` | When the claimed version was made |

The `missing` list is only ever filled in when the output was cut off (M5), so it gives those 28 cases away.

## What's real and what isn't

The test results are real. We ran them on [tomli](https://github.com/hukkin/tomli) 2.5.0 and [idna](https://github.com/kjd/idna) 3.22 and on copies we'd changed. The agent, its claims and the times are made up. The released libraries don't have these faults, and neither project took part in this study.

Two things aren't included. The full logs of each test run are left out, so the right answers can be checked against the records but not rebuilt from the logs. The generator is left out because it needs those logs.

## Licences

Copyright 2026 Alpine Pacific Trading Inc. Our cases, answers and tables use [CC BY 4.0](../../LICENSE-CC-BY-4.0). Our code uses [Apache 2.0](../../LICENSE). Test names, code lines and test output come from tomli (MIT) and idna (BSD 3-Clause), under the licences in `licences/`. Gemma 4 E4B is under Apache 2.0. This folder holds no model weights.
