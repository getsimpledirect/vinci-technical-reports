# Part 3: does the length effect repeat on runs we hadn't used?

Written after finding that Qwen scores lower when its worked examples are longer. The three runs in our published same-seed
folder (1234, 5678, 9012: same four models and questions, another run set, prompts saved) played no part in finding it.
Marks are the ones saved with those runs. Measure: change in right answers per 313 more characters of worked answers (one SD in the
24 runs), each question compared only with itself. 95% ranges resample the questions 2,000 times.

17. Qwen's change is below zero (range excludes zero) and between -3 and -6 points.
18. For each Granite model the change is smaller than 1.5 points in size.
19. Qwen is right more often with the shortest of a question's three prompts than with the longest, by at least 5 points.
