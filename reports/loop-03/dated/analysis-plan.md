# Dated study, reading rule v3

Frozen 20 December 2026 UTC. Original SHA-256 8e41ea25f595db0a60d97e6f27993c80450057c64fa6f4dc52724ffc24fedd6b
The development format check had not run at freeze time.

## s1 Set and pins
- Study seed 153.
  - Primary: items_scored.jsonl, 1024 questions = 128 histories x 4 VIEWS x 2 cutoffs. The views are A+, A-, B+, B-: A shuffled, B reversed; + steps rise with day, - steps fall. Two shards of 64 histories.
  - Controls: controls_scored.jsonl, 128 independent single-question histories (largest_only 64, last_only 32, both 32). They are NOT paired to primary histories.
- sha256 at freeze (dated commit 1f9c0c2a); the kit checks every one:
  - 31b5fa9bf922df9a2499539b3a6b021947471406ceed0e48bf2a271d6d56ad2b  items_scored.jsonl
  - 2e8cda7ec450d01c1aa77ca87924d5063f9ff501370f3c713f4515abe783523a  key_scored.jsonl
  - df1dbc3adb50926e15c80f511e6cd0b1084bada9d7465a46c6b374b3a9ea8752  controls_scored.jsonl
  - 46d553441dee2b5451b56caf10bea38e8dd30156e176790a3bc65204920e4b8b  key_controls_scored.jsonl
  - 9fa55fc4b9453dad04e1fa91d4f97383d7a257b729206bdcd8cef57b462bad40  schedule.json
  - 2321f30e2e16901f7877b0e8c2f6f2fe6f551c9f1ab04cb32f3783736ad8a2e5  positions.json
  - 43a03faa5db6569e4a7354a829cb11eceb443bc67697dc5991af909cfcbd4475  manifest.json
  - 6ff51e3baa7ababfab99a0535400c55071d915cc563a5442935d10164104c32b  items_dev.jsonl
  - 82e3919edfdb11a24b20f94a6fa1199f1402223629355d8331c0d42642f1d006  controls_dev.jsonl
  - ab58002d6956888c2255e1380885598455bd29be01ab0689a25a0f85bc12ff19  checks.py
  - 5361453dd6c5a432e841455b3e7ccabf398125f8d1ef3da3f07e1d7363901790  scorers.py
  - 73c163eb54afc7030bb6aa3b9494b16daa4b557a7e391b3dc1a213cf9cdc6b49  gen153.py
- The template is Row K's level-7 family with Row K's three-shot prefix; the task uses effective days. The calibrated token estimate is 1488 + 32 <= 2048; the real count is printed by dated-DG1.

## s2 Depth arms, grading, baselines
- DEPTH ARMS R3 and R8: the pinned TML-d24-varloop checkpoint (ROW K's snapshot and file pins), greedy, max 32 new tokens, Row K's runtime, stops and per-load depth check. ("Arm" means R3/R8 only; A+/A-/B+/B- are "views".)
- Grade (primary): rowb.py's: the first non-empty line, stopped at "Passage:"/"Question:", equals the key tag. The whole-response grade is printed only.
- Baselines, computed from prompts:
  - LAST (last displayed target line);
  - LARGEST (largest step);
  - FIRST (first displayed target line);
  - NEAREST (target event nearest the cutoff on either side);
  - UNIFORM (a uniform pick among the target lines with step >= 37, expected score);
  - Row K high_rule (printed as Row K's own objective only);
  - EXACT (the cutoff-aware parser).

## s3 Measures, family, words
- Primary measure: per-question accuracy. History score = the mean of a history's 8 primary questions. Both-correct-per-view is printed as secondary.
- Interval: percentile bootstrap over histories, stratified by shard, 10,000 resamples, seed 153153.
- Family of 4 decision lines, Bonferroni 98.75% two-sided (z = 2.498).
- Words:
  - "higher": the interval lies wholly above 0;
  - "lower": wholly below 0;
  - otherwise "not resolved".
- Q1. Depth gain: R8 - R3 history score, paired.
- Q4. Above the live shortcut: R8 - NEAREST, paired by history (NEAREST's history score from prompts; 0.50 per question by design).
- Q2 (r = 3) and Q2 (r = 8). Shortcut pull, at each depth.
  - Among wrong primary answers that name one of the history's target-locker tags, the observed share equal to the LAST or the LARGEST tag, minus the expected share.
  - The expected share is per question: |{LAST, LARGEST} minus key| / 7. That is 2/7, or 1/7 when LAST = LARGEST; its mean over the scored set is 0.262. It is averaged over the analysed wrong answers.
  - The interval is clustered by history (the same bootstrap).
  - Words: "pulled" (wholly above 0), "away" (wholly below 0), otherwise "not resolved".
  - Q2 gets no word if fewer than 40 wrong target-tag answers exist at that depth.
- Q3 (printed only, no word, outside the family): control per-question accuracy minus primary per-question accuracy, at each depth. Two-sample bootstrap stratified by control type and shard, 95%.
  - Descriptive: controls put the winner at a chronological and display extreme with no competitor on one side, so the gap mixes shortcut agreement with difficulty.
- POWER (Q1, n = 128; binary-pair approximation, which the per-history mean of 8 correlated questions only approximates): smallest gain with 80% power 13.2/16.2/18.7 pt at 20/30/40% discordance; half-width ±9.9/12.1/14.0. With one shard lost (n = 64): 18.7/22.9/26.4 and ±14.0/17.1/19.7. The row is a diagnostic for large effects.
- Fixed now: the family, words, seeds and stratification. None of them changes after the smoke or after any data.

## s4 Checks, in order, each with its consequence
CPU, before any GPU job:
1. Pins: any sha mismatch means STOP.
2. EXACT = 1024/1024 and controls = 128/128; else STOP.
3. Audit (identities from checks.py), else STOP:
   - primary LAST = 0/1024 and LARGEST = 0/1024;
   - NEAREST exactly 512/1024, and 64/128 per view and cutoff;
   - controls: LARGEST = 1.00 on largest_only and both, LAST = 1.00 on last_only and both;
   - FIRST on controls is printed.
4. Probe: dropping the dates, or dropping the cutoff, makes the EXACT answer ambiguous on 1024/1024 primary questions; else STOP. Scope: this shows the parser cannot answer without dates or cutoff. It does not show that the model gets no clue from step numbers.
GPU:
5. Dev gate dated-DG1 (unscored before freeze), on dev: the first 100 lines of items_dev.jsonl + all 128 dev controls, at r = 3 and 8. Dev wording differs from scored wording (TEMPLATE_DIFF.md), so this is a proxy.
   - (a) Format valid (first line is one [A-Z]{3}[0-9]{3} tag) >= 0.90 at both depths.
   - (b) Real max prompt tokens + 32 <= 2048.
   - (c) Readability, computed AFTER this rule is frozen, from DG1's saved outputs: per-question primary a' = (a - 1/8)/(7/8) >= 0.20 at r = 3 or at r = 8 (Row K's gate (c) form). Any of (a)-(c) failing means STOP, "template not read", and no EVAL.
6. Format on scored loads: if a depth arm is under 0.90 valid, every line using that arm (Q1, Q4, its Q2) prints "format" and gets no word.
7. Floor and ceiling: a depth arm's primary per-question accuracy < 0.15 is "floor", > 0.95 is "ceiling". Q1 gets no word only if BOTH arms are at floor or both at ceiling; one arm at floor or ceiling prints a flag beside the word. Q4 gets no word if R8 is at floor.
8. Replay: R3 is rerun on 25 histories per shard (50 histories, all 8 questions each). The changed-output count is printed. If more than 5% of replay outputs change, Q1 and Q4 carry the flag "replay unstable"; the words stand.
9. Loads: an UNFINISHED or missing load drops that shard's histories from every line, with the reduced n, and the n = 64 power line applies; the event goes to the study team. A depth-check failure makes that depth NOT MEASURED for the shard; no rerun clears it. Cap hits count as wrong.

## s5 Decision (the story: "a gain against three passes that vanishes against a shortcut ends broad depth sweeps on this template"; "an unresolved contrast stays unresolved")
- A no-word Q1 or Q4 blocks branches A and B and gives "not resolved".
- A. END broad depth sweeps on this template: Q1 "higher" AND Q4's 98.75% interval lies wholly below +5 pt (R8 is not more than 5 points above the live shortcut level; Q4 "lower" is included). The +5 pt margin is fixed now and printed in the label.
- If Q1 is "higher" and Q4 is "not resolved" with its upper bound at or above +5 pt, the row reads C, "not resolved".
- B. DEPTH GAIN ABOVE THE SHORTCUT LEVEL: Q1 "higher" AND Q4 "higher" AND Q2 (r = 8) is not "pulled". If Q2 (r = 8) is "not resolved" or has no word, B still holds, with the note "shortcut pull not resolved". Scoped finding: no mechanism claim.
- C. Otherwise "not resolved". Print the n that would resolve Q1, and, when Q4 is unresolved, the n that would resolve Q4. Q1 "lower" is printed as "lower"; it fires neither branch.
- EXACT = 1.00 is a standing finding: a cutoff-aware rule solves the structured case.
- No repeated looks.

## s6 Forecasts (Brier after the run)
1. DG1 passes (a)-(c): 0.50.
2. Given a pass, Q1 "higher": 0.25.
3. Given a pass, Q4 "higher": 0.15.
4. Given a pass, Q2 (r = 3) "pulled": 0.60.
5. Given a pass, branch A (Q1 "higher" and Q4's upper bound < +5 pt) fires: 0.08; branch B: 0.08; C given Q1 "higher": 0.09.

