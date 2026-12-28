# We tested a fix for our grader. Nothing changed.

The counts and arithmetic behind [the article](https://www.getsimpledirect.com/blog/we-tested-a-fix-for-our-grader), published in December 2026.

Our graders missed the section they were meant to read on 112 of 114 answers. Fixing that changed no verdicts. The problem that mattered was a grader that accepted answers it should have turned away.

## What is here

- [counts.csv](counts.csv) has the counts behind the article's tables and figures. Each row gives a count and what it's out of.
- [calculations.py](calculations.py) works out the percentages, intervals and sample sizes from those counts and compares them with the article.
- [figures/](figures/) has the three figures as SVG.
- [checksums.sha256](checksums.sha256) lists a fingerprint for every other file in this folder.

## Check the arithmetic

You need Python 3.10 or later and nothing else. From this folder:

```sh
shasum -a 256 -c checksums.sha256
python3 -B calculations.py
```

Each line shows what the script got and what the article says. It stops with an error if one doesn't match.

## What you can and can't check

You can check the arithmetic. You can't check the counts themselves, because the tasks, the answers and the graders aren't public. Publishing them would spoil the test. That also means you can't rerun the models or mark the answers again.

Three more things to know about the counts:

- The 114 answers come from 19 tasks we'd already used while building the test. They don't support a public score for either model.
- The 1,597 answers all come from one task. The replacement grader that marked them is our own code, and nobody has shown that it's right.
- We have no record of a person marking the 114 answers independently.

AI agents on our own team did most of this work. Nobody outside SimpleDirect has reviewed it.

## Licence

Text, figures and counts use [CC BY 4.0](../../LICENSE-CC-BY-4.0). The script uses [Apache 2.0](../../LICENSE).
