# Vinci Technical Report No. 4

## What extra computation buys in a looped language model

*Accuracy at every depth from one to eight, ten tests, and the attempts that failed*

**Version:** 1.0  
**Date:** 27 December 2026  
**Author:** George Pu  
**Evidence tier:** development-tier evidence  
**Review status:** internal review only. External peer review not performed  
**Report page:** https://www.getsimpledirect.com/research/papers/what-extra-computation-buys

Going from three passes to eight gained 15 to 33 points when the task was finding the latest value in a history. Most of that gain had arrived by the fifth pass. The same extra computation gave no useful gain on short reading questions or on the main version of a revision test. One model, mostly tests we wrote.

## What is here

- [report/](report/) has the report as a PDF and in Markdown.
- [figures/](figures/) has the three figures as SVG.
- [counts/](counts/) has the totals behind the report as CSV tables.
- [calculations.py](calculations.py) rebuilds the figures in the report from those totals.
- [checksums.sha256](checksums.sha256) lists a fingerprint for every other file in this folder.

## Rebuild the figures

Python 3.10 or later and its standard library are enough. There is no network, GPU or model involved. From this folder:

```sh
shasum -a 256 -c checksums.sha256
python3 -B calculations.py
```

The script recomputes each percentage, change and interval it covers and compares it with the number printed in the report. It stops with an error if one doesn't match.

## The tables

| File | What it holds |
|---|---|
| [accuracy_by_depth.csv](counts/accuracy_by_depth.csv) | Right answers and types of mistake at each number of passes |
| [paired_counts.csv](counts/paired_counts.csv) | For two settings on the same questions: both right, fixed, broken, both wrong |
| [persistence.csv](counts/persistence.csv) | Whether answers fixed at the fourth pass were still right later |
| [stability_6x16.csv](counts/stability_6x16.csv) | Questions right at every setting, at none, or at some |
| [sampling_6x16.csv](counts/sampling_6x16.csv) | Three sampled tries per question at temperature 0.7 |
| [sampling_gain_6x16.csv](counts/sampling_gain_6x16.csv) | Mean and spread of the per-question gain with sampling |
| [attempts_without_an_answer.csv](counts/attempts_without_an_answer.csv) | Attempts that couldn't answer the question |

A layout such as 6x16 means six lockers with sixteen updates each. **Fixed** means wrong at the first setting and right at the second. **Broken** is the reverse.

## What you can and can't check

Four of the studies are public in full, with their questions, model outputs and scoring code: [loop-01](../loop-01/), [loop-02](../loop-02/), and both studies in [loop-03](../loop-03/).

The rest are here as totals only. These are the three main layouts, the runs past eight passes, persistence, sampling, the reading questions and the failed attempts. We haven't released their individual questions and answers. You can check our arithmetic for those, but not our grading.

## Licence

Report text, figures and tables use [CC BY 4.0](../../LICENSE-CC-BY-4.0). The script uses [Apache 2.0](../../LICENSE). No model weights or benchmark questions are included. The model is made by Thinking Machines Lab and SQuAD is by Rajpurkar and colleagues. Their own licences apply.

## Cite

Use [CITATION.cff](CITATION.cff), or:

> Pu, G. (2026). *What extra computation buys in a looped language model: Accuracy at every depth from one to eight, ten tests, and the attempts that failed* (Version 1.0). Vinci Technical Report No. 4. SimpleDirect / Vinci Research. https://www.getsimpledirect.com/research/papers/what-extra-computation-buys
