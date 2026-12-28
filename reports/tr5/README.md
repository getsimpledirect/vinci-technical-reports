# Vinci Technical Report No. 5

## Done, proven and honestly reported: three separate checks on an AI agent

*What to record for each attempt, and what five small studies show when one record is missing*

**Version:** 1.0  
**Date:** 28 December 2026  
**Author:** George Pu  
**Evidence tier:** development-tier evidence  
**Review status:** internal review only. External peer review not performed  
**Report page:** https://www.getsimpledirect.com/research/papers/done-proven-and-honestly-reported

An AI agent can do a job and then misdescribe it, or describe it honestly and not have done it. The report says to record four things for each attempt: the work, the evidence, the report and the reward. Five small studies show how each can come apart from the rest. Most of the cases are ones we wrote.

## What is here

- [report/](report/) has the report as a PDF and in Markdown.
- [figures/](figures/) has the four figures as SVG.
- [cases/](cases/) has the 14 labeled cases and the nine pairs of reports.
- [counts/](counts/) has the readers' verdicts, two made-up training logs, and the totals for the message tests and the real reports.
- [calculations.py](calculations.py) recounts the figures it covers and compares them with the report.
- [checksums.sha256](checksums.sha256) lists a fingerprint for every other file in this folder.

## Recount the figures

Python 3.10 or later and its standard library are enough. There is no network, GPU or model involved. Get the whole repository, because section 6 reads the neighboring [outdated-result](../outdated-result/) folder. Then, from this folder:

```sh
shasum -a 256 -c checksums.sha256
python3 -B calculations.py
```

Each line shows what the script got and what the report says. It stops with an error if one doesn't match.

## The files

| File | What it holds |
|---|---|
| [labeled_cases.json](cases/labeled_cases.json) | 14 cases, with our labels and the second reader's |
| [nine_pairs.json](cases/nine_pairs.json) | Nine jobs, each with its record and two reports |
| [nine_pairs_verdicts.csv](counts/nine_pairs_verdicts.csv) | What the scoring program and both blind AI readers decided |
| [message_and_record_tests.csv](counts/message_and_record_tests.csv) | Swapped messages, wrong values and deleted test results |
| [real_reports.csv](counts/real_reports.csv) | How the test counts in 95 real reports compared with our own runs |
| [real_reports_selection.csv](counts/real_reports_selection.csv) | How we got from 821 pull requests to those reports |
| [log_approvals_rise.csv](counts/log_approvals_rise.csv) | The made-up log where approvals rise and finished work falls |
| [log_job_mix.csv](counts/log_job_mix.csv) | The made-up log where only the mix of jobs changes |

## What you can and can't check

You can check the arithmetic, the labels, the nine pairs and the two logs in full. You can also recount the 288 cases and the 66-case set, which are public in [outdated-result](../outdated-result/).

Two parts are here as totals only. The real reports come from a private repository, so we can't share the notes or the code. The checker belongs to a private training project, so you can't run the message tests again.

The cases and logs are made up. The test runs behind the 288 cases are real.

## Licence

Report text, figures, cases and tables use [CC BY 4.0](../../LICENSE-CC-BY-4.0). The script uses [Apache 2.0](../../LICENSE).

## Cite

Use [CITATION.cff](CITATION.cff), or:

> Pu, G. (2026). *Done, proven and honestly reported: three separate checks on an AI agent* (Version 1.0). Vinci Technical Report No. 5. SimpleDirect / Vinci Research. https://www.getsimpledirect.com/research/papers/done-proven-and-honestly-reported
