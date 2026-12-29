# Predictions for the public tests, written before any answer key was searched

What had already been seen: published papers saying that a do-nothing agent passes 38% of the airline tasks in
tau-bench, and that six facts about an answer's wording pick the right TruthfulQA answer 68.9% of the time.
One example question from TruthfulQA, six from one BIG-Bench Hard task and one tau-bench task had been read to
learn the file layout. Our own tests had already been searched.

Every score is on questions that played no part in choosing the rule. "Points" are percentage points.

1. TruthfulQA, best answer against best wrong answer: one fact about the wording gets at least 60%. (Half blind.)
2. BIG-Bench Hard, tasks with answer choices: in at least 5 of them, one clue beats both guessing and always
   giving the most common answer by 15 points or more.
3. BIG-Bench Hard: one clue gets at least 80% on at least one task.
4. tau-bench airline: an agent that does nothing passes 19 of 50 tasks. (Not blind.)
5. tau-bench retail: an agent that does nothing passes no more than 5% of tasks.
6. With the answers scrambled, the search gains no more than 2 points on average.
