# 24 sets of worked examples, one math test: plan and predictions

Written before marking any reply. Already seen: the recorded strict totals for all 96 runs, one reply, and our published
three-set comparison. Known from an earlier note: many Qwen3.8-27B replies never give an answer in the asked-for form.

Data: 4 models x 24 runs x 1,319 GSM8K questions, 256-token limit, temperature 0. Each run draws a different set of five
worked examples. The run number also sets the server seed.

Marking
- Strict (as recorded): the first number after "####", commas, "$" and a final full stop removed, compared as text.
- Fair (main): the number after the first "####" if there is one, otherwise the last number in the reply. Compared as numbers.
- Reply types: empty; has "#### number"; no "#### number".
- Check the fair rule by reading 120 random replies with no "#### number", without seeing the model, run or key.

Measures: range and SD of the 24 totals; share of questions always right, never right, or moving; SD expected if every question
moved on its own, sqrt(sum p(1-p)*24/23); correlation of totals between models across the 24 sets; gap between two runs of one model (276 pairs).

Predictions
1. The strict recount matches the record on all 96 runs.
2. Fair marking cuts Qwen's 48-question range by more than half.
3. Fair marking cuts Granite 4.2's 48-question range by less than half.
4. Granite 4.1 8B and 30B ranges change by 5 questions or fewer.
5. Strict SD is 0.7 to 1.4 times the "every question on its own" SD for all four models.
6. No pair of models has a correlation above 0.5 in size across the 24 sets.
7. More than 75% of questions are always right for Granite 4.1 8B and 30B, under strict marking.
8. Qwen's average rises by at least 10 points under fair marking.
9. Under fair marking, Qwen's average passes Granite 4.2's.
