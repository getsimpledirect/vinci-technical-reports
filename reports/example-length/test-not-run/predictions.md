# Predictions for the example-length test

Written before any of these requests were run.

`shortest` and `longest` are each question's prompts with the shortest and longest total worked answers among its 24 November prompts.
`fixed01` to `fixed08` are eight random sets of five practice problems, each used for all 1,319 questions.
Marking is the standard strict rule: the first number after "####", compared with the key as text.

20. At 256 tokens, `shortest` beats `longest` by 15 to 21 points. These same prompts gave 18.0 points in November, so this part is a repeat
    and checks that the setup matches. It isn't new evidence.
21. At 1,024 tokens, the gap between them is under 3 points.
22. At 1,024 tokens, Qwen gets at least 88% on both.
23. At 256 tokens, the best and worst of the eight fixed sets are at least 8 points apart.
24. Among the eight fixed sets, longer worked answers go with lower scores (rank correlation below zero).

If 21 fails and the gap stays open, longer examples hurt Qwen here for a reason other than running out of room.
