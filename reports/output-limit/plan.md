# GSM8K plan for the voting and retry study

This is a cleaned extract of the 1 November 2026 task record. It preserves the GSM8K design and decision rule. The separate multiple-choice task, operational details and internal identifiers are omitted.

## Question and inputs

How much can a simple controller improve on the same prompted model at a matched generation budget, without training?

Use all 1,319 GSM8K questions from the previously used R set for each model. Preserve the selected prompt, stop strings and answer limit. The prompt arms are g41 a3_format, g42 a6_all, g30 a1_accuracy and q38 a4_template. Thinking is off for a4 and a6. The q38 arm mostly changes the answer format. Prompt selection is not repeated here. The questions have been used before, so even the scored subset provides development evidence.

Use vLLM, bf16, a 4,096-token context, server seed 1234 and concurrency 48. Prefix caching was to be disabled. No metric independently confirmed the flag. Run g41 first as a rehearsal and retain it as a full result. A failed pass invalidates the model and task combination. Do not rerun it.

## Passes

- P uses greedy decoding with seed 1234 and a 256-token limit.
- P2 repeats the same request. Report the number of texts that differ first. Greedy decoding had already shown instability under concurrency.
- PL uses greedy decoding with the same seed and four times the limit.
- S1 through S9 use temperature 0.7, top-p 1, seeds 1001 through 1009, logprobs 1 and the P limit. Record completion usage for every request.

## Selection and scoring

Use the first byte of SHA-256 of the UTF-8 string `cb:<doc_id>`. Even selects practice and odd selects scored. Keep the models separate. Use the strict answer extractor. Compare P accuracy with the earlier selected arm on the same questions. A difference exceeding the corresponding floor invalidates interpretation of the cell. Carry forward any earlier failure to repeat a prompt result.

The controllers have no access to the keys. At k of 3, 5 and 9, MAJ votes across the first k samples and MAJG includes P in place of the last sample. Drop abstentions and break ties by first occurrence. RANK selects the highest mean token log probability among samples with answers. ESC3 starts with P and tries up to three samples until an answer is present and the finish is a normal stop. ADAPT3-9 uses three samples if unanimous and otherwise votes across nine. Count tokens actually drawn per question.

Set caps at 1.5, 3.5, 6 and 10 times mean P usage on practice. Select the most accurate eligible controller on practice, preferring fewer tokens on a tie. Compare with P or, if eligible and better on practice, PL. Freeze each selection before scoring. Report practice results, usage ratios, empty outputs, length finishes and P versus P2 text differences.

For each cap use scored paired controller gain in percentage points with a 95% bootstrap interval over questions, 10,000 draws and seed 20261101. The lower bound must exceed the model floor in percentage points (g41 1.668, g42 3.336, g30 2.123, q38 2.729). Report the floor plus the distance from the estimate to its lower bound. No multiplicity correction across caps. No pooling or inference about trained models.

## Added after all four results were read

Compare PL directly with P on the scored questions using the same paired bootstrap. Report separately without the controller threshold or verdict. This comparison was absent from the original decision rule. The present package reproduces its counts and adds descriptive analyses. It does not rerun the controller selection or bootstrap.
