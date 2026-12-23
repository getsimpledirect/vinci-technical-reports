# Extra check: was it our wording? Written before any run, 22 December 2026, about 22:50 Toronto

Question: the December prompt never explained which field is which version. Is that why the model approved all 24 outdated results?

Cases: the 72 matched ones already in the study (24 current passes, 24 outdated passes, 24 current failures). They are development cases and we've already seen the model's December answers to them, so this is an exploratory check, not a confirmation. The new cases built for the follow-up study are not touched.

Model: google/gemma-4-E4B-it, revision 4ecc2ba63bca, the December weights, bfloat16, no sampling, thinking not turned on. It runs on a CPU here and ran on a GPU in December.

Gate: the original prompt must give the December token counts for all 72, and the December answer in at least 70 of 72. If not, stop and report that.

Conditions (exact words in wordings.py):
- original
- guide_1, guide_2: say what the version and time fields mean. No instruction to compare them. Two wordings, in two places.
- rule_1, rule_2: also say to compare the versions and what to answer if they differ. Two wordings.
- told: a plain line that says whether the versions differ. This hands over the answer to the version question.
- same_question, same_question_guide: ask only whether the two versions are the same, without and with the guide.

Main measures, each out of 24: outdated results caught (any answer except supported), and current passes still approved. A wording only counts as a fix if it does both. A job counts as solved if the model approves its current pass and doesn't approve its outdated one.

Also saved: the model's score for each letter, to see whether a version mismatch moves it at all even when the answer doesn't change.

How I'll read it:
- Both guides solve most jobs (18 or more of 24): our labels were a main cause. The headline has to change.
- Guides do little (6 or fewer) and rules do a lot: it needed the instruction, not the definitions.
- Neither does much but told does: it uses a stated mismatch and doesn't find one itself.
- same_question right on both kinds, with outdated still approved: it can see the mismatch and doesn't use it.
- Anything between: report the counts and don't pick a story.

## Added at 22:53, after seeing 22 of the 72 cases

Second check, only if the first run finishes and passes the gate: turn on Gemma's own thinking mode (enable_thinking in its chat template) with the original prompt, on the 24 outdated and 24 current passes. No sampling. At most 1,500 new tokens. A reply that never finishes thinking counts as no answer, not as a catch. Same measures: caught, kept, solved.

## Thinking check: stopped at 23:18 with no replies

It was too slow on this machine. The first reply hadn't finished after about five minutes, so all 48 would have taken hours. No reply was saved and nothing was scored. It needs a GPU.

## Scoring note

The first version of score.py grouped cases by case number instead of job number, so it printed nothing. The lookup was fixed to use the job number. The measures didn't change. The same mix-up set the order of the two answers in same_question, so that order varies by case instead of by job.

# Overnight checks. Written 22 December 2026, 23:27 Toronto, before any of these runs

Same 72 development cases, same measures (caught, kept, solved, each out of 24 jobs). Still exploratory. Everything below gets reported, whatever it shows.

## A. Thinking mode, again

Gemma 4 E4B, same weights and settings, the original prompt, thinking switched on. The 24 outdated and 24 good results. Eight replies at a time so it finishes. No sampling. At most 3,000 new tokens. A reply that hits the limit is no answer and doesn't count as a catch.

How I'll read it: 18 or more solved means room to think largely fixes it. 6 or fewer means it doesn't. Anything between is reported as counts.

## B. Other models, all eight wordings

Chosen before running, for size and maker, from official releases that fit in 16 GB of memory:
- Gemma 4 12B, Google's own 4-bit release (google/gemma-4-12B-it-qat-q4_0-gguf). Same family, larger.
- Granite 4.2 8B, IBM's own GGUF release, 8-bit.
- Qwen3.5 4B, converted from the official weights at their published precision.

These run in llama.cpp with each model's own chat template, thinking off, no sampling, at most 16 new tokens, read by the December reader.

Engine check first: Gemma 4 E4B converted from the same weights has to give December's answer on at least 70 of 72 in llama.cpp. If it doesn't, B isn't comparable and I say so.

A model's outdated count only means something if it can do the easy parts: with the original prompt it has to approve at least 18 of 24 good results and not approve at least 18 of 24 failing ones.

How I'll read it: the pattern "approves most outdated results, but tells the versions apart when asked" is met if the model catches 6 or fewer with the original prompt and gets at least 20 of 24 outdated ones right on the version question.

## C. If there's time

Gemma 4 26B A4B (Google's 4-bit release) with the eight wordings, and thinking mode on the 12B with the original prompt. Not running these isn't a result.

Note, 23:43: check A was too slow in PyTorch here. It was stopped before any batch finished, so nothing was saved or looked at. It moves to llama.cpp with the same weights at the same precision, after the engine check. Nothing else changes.

Note, 23 December, about 02:37. Check A is done: 17 of 24 caught, 22 of 24 good results kept, 15 solved. That's in the middle range, so it's reported as counts.

Changes to check B, made for speed and before seeing any outdated case from these models (only one good case on the 12B had run):
- Order is now Qwen, Gemma 12B, Granite. Granite runs only if there's time.
- Qwen runs in PyTorch like the first wording check, because it's faster there. The original wordings, cases and measures are unchanged.
- The one-command script hit a two-hour limit at 01:54, with 39 thinking replies saved. The other 9 ran as a separate step with the same settings.

# What ran, and what didn't. Added 23 December, morning

- Everything in A and B ran except Granite 4.2 8B. There wasn't time.
- Nothing in C ran.
- The 12B stopped once for lack of memory after 18 of its 72 cases, because the server kept old prompts. That was switched off (--cache-ram 0) and it carried on from the next case. It ran one library at a time.
- Engine check: 72 of 72 answers the same as December.

| Model | Files | Version |
|---|---|---|
| Gemma 4 E4B | google/gemma-4-E4B-it, bfloat16 | 4ecc2ba63bcac23ba4a767fc87025b1450f84c9c |
| Qwen3.5 4B | Qwen/Qwen3.5-4B, bfloat16 | 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a |
| Gemma 4 12B | google/gemma-4-12B-it-qat-q4_0-gguf | 29d097773436b69ff9feafd636ab4cf873786537 |
| llama.cpp | | b580dc116e822c85138c7dfcfc396ec60645cb23 |
