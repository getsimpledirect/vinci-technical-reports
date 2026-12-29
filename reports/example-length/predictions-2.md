# Part 2: what did the examples do? Plan and predictions

Written after part 1 (totals, share of moving questions, reply types) and after rebuilding the prompts, before relating any
prompt to any reply. In this test every question gets its own five examples, drawn at random from 7,473, so part 1's comparison of
totals across models says little about whether some examples are unlucky for everyone. Part 2 asks that question by question.
The same run number gives the same prompt to all four models.

All measures compare a question only with itself across its 24 prompts (question averages removed). 95% ranges come from
resampling the 1,319 questions 2,000 times. Shuffle check: the 24 prompts are shuffled within each question 1,000 times.

A. Shared luck. Correlation between two models' marks (strict), after removing each question's average.
B. Example length. Characters in the five worked answers against reply length, no answer in the asked form, and right (strict).
C. Likeness. Highest TF-IDF cosine between the test question and any of its five example questions, against right (strict).
D. Thinking out loud (Qwen, reply contains a think tag): share with no answer in the asked form, with and without it, same questions.

Predictions
10. All six shared-luck correlations are between 0 and 0.10.
11. The highest of the six is Granite 4.1 8B with Granite 4.1 30B.
12. Longer worked answers go with longer replies for all four models (95% range above zero).
13. Longer worked answers go with more unfinished replies for all four models (95% range above zero).
14. One SD more example length changes the chance of being right by less than 1 point for all four models.
15. One SD more likeness changes the chance of being right by less than 1 point for all four models.
16. Qwen gives no answer in the asked form at least 70% of the time when it thinks out loud, and at most 15% when it doesn't.
