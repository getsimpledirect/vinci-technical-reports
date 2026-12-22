# Dated plans for the six comparisons

These are transcriptions of the decisions relevant to the article. The source records were private. Times below are on the December 2026 run clock in Coordinated Universal Time. The first log time is the earliest timestamp in a scored shard. The result time is the later recorded decision. [Source fingerprints](plans.csv) cover the original plan and result exports, including their headers. They permit comparison by someone with those exports. This is a retrospective extract, with no independent public timestamp.

| Row | Plan recorded | First scored log | Decision recorded | Primary limit |
|---|---|---|---|---|
| loop1e | Dec 12 07:31:54 | Dec 12 10:01:39 | Dec 12 10:54:02 | 5 percentage points |
| loop1f | Dec 12 10:55:07 | Dec 12 13:08:54 | Dec 12 16:22:57 | 3 percentage points |
| loop1g | Dec 12 16:28:44 | Dec 12 18:17:24 | Dec 12 20:44:49 | 3 percentage points |
| loop1h | Dec 12 18:16:40 | Dec 13 01:52:17 | Dec 13 11:08:34 | 3 percentage points |
| loop1i | Dec 13 11:11:15 | Dec 13 12:43:46 | Dec 13 14:39:54 | 3 percentage points |
| loop1j | Dec 15 17:29:09 | Dec 15 18:31:44 | Dec 16 02:14:42 | 3 percentage points |

All six plans compare shared accuracy minus full accuracy. Pool the paired outcomes from the complete shards for each run and use the unrounded Tango 95% interval. The threshold is −0.05 for loop1e and −0.03 for the remaining rows. If its upper end is below the threshold, the loss exceeds the limit. If its lower end is above the threshold and the upper end is negative, the loss is within the limit. If the lower end is above the threshold and the upper end reaches or exceeds zero, the label is “no loss shown”. All other cases remain undecided. The limit applies to accuracy. Memory and timing are descriptive.

- **loop1e** uses Huginn at 16 passes with 200 mathematics questions in a single run. The December 12 plan specifies five points. The 07:32:24 amendment sets four mutually exclusive labels and retains that limit.
- **loop1f** uses Huginn at 16 passes on the remaining 1,119 questions across four shards. Its plan fixes three points before the first scored shard starts. The 200 earlier questions stay outside the primary comparison.
- **loop1g** uses Huginn with four repeating core slots on the same 1,119 mathematics items as loop1f. The 200 earlier items stay separate. The December 12 amendment removed an unrelated listing check.
- **loop1h** switches to recurrent OLMo-2 with six repeating core slots on the same mathematics items. December 12 amendments clarified the full-cache accuracy floor, the four-layer offset, licensing records and fixed-length repeat checks.
- **loop1i** switches Huginn to 1,172 science questions. The December 13 amendment at 11:12:06 fixes grading at the first answer tag before a new question.
- **loop1j** uses the loop1i science comparison with the loop1h model and corrected offset. Its plan explicitly assigns the two- and five-point limits to descriptive checks.

The December 16 extraction checks and December 22 first-answer rule are secondary analyses. Their counts do not replace the planned scores.
