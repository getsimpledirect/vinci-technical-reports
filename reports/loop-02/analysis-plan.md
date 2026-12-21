# Analysis plan excerpts

Private staging copy. These are excerpts of the frozen methods and contrasts, with internal identifiers removed. Hashes identify the unedited originals. Forecasts and design estimates in these excerpts are prospective. Use the CSVs for observed results. The excerpts omit operational sections and are not the complete registration.

## Study design and contrasts

19 December 2026. Original SHA-256 `4a5d566c47a885c2d69b26c9d6d473df0cff91119b675fce2bcc91ae80156b1f`

## 2. What is fixed

- **Model, engine, 3-shot prefix (PREFIX_SHA 4d92f873), ITEM_FORMAT, max 32 new tokens, greedy decoding:** as ROW B r4. Depths 3 and 8 only. No EXT.
  - The 3-shot prefix has no locker, step or tag line, so it teaches no position (review, checked).
- **Items:** new. Namespace "rowk-upd-eval:<date>" for the EVAL and "rowk-upd-smoke:<date>" for the smoke, disjoint from every earlier row's ids and passages (the PREP checks this).
  - **Level:** K = 6 keys, U = 8 updates per key, 48 locker lines.
  - **Generator:** keys, codes and the free seeded shuffle exactly as rowb_items.lines_of. That shuffle order is arm O's order, and a line's step is its 1-based index in it, so steps are 1-48, each used once.
  - **Queried slot:** rowb_items.slots, balanced over K.
  - **Arm X's order:** a second seeded shuffle of the same 48 stamped lines, from sha256("rowk-x:" + id). It never reads the queried slot.
  - **Filler:** T = 24 "Check j: no change." lines after the lockers, in both arms (as ROW B r4 and the addendum).
- **Line, header and question, the same in both arms:**
  - Locker line: "Step {n}: Locker {KEY} gets tag {CODE}."
  - Header: 'Each "Locker" line has a step number and gives that locker a tag. A locker holds the tag from its highest-numbered step. "Check" lines change nothing.'
  - Question: "What tag does locker {KEY} hold after its highest-numbered step?"
- **Gold:** the queried locker's code at its highest step, the same in both arms. stale = its other 7 codes.
- **Row fields added:** for each arm:
  - the step of every line, the gold's step and the locker's next-highest step;
  - the gold's position among the locker's own lines (1-8);
  - m, the number of the locker's own lines with a step in 37-48 (R4; B1's N);
  - the passage's step-48 line and its locker.
  - Also gold_last_x (the gold is the locker's last-placed line in X) and the gold's distance to the question in locker + filler lines.
- **CORE n = 1000 per arm,** paired: the same items in both arms. I0 (one locker, one line "Step 1: Locker ... gets tag ...") n = 100, the same in both arms, as a copy control.
- **Prompt length, measured [C 5].** In both arms the longest prompt is 1,428 tokens (median 1,421), so max + 32 = 1,460 of 2,048.
  - The PREP still prints max prompt tokens per arm on the built files and STOPs if max + 32 > 2,048.
  - For comparison, the ROW B r4 I4 CORE as generated here has a max of 1,756, against review 1,753: 3 tokens off, not identical. This is not used for any line here.
- **Grading:** STRICT-L1 exact match, as ROW B r4.
- **Shortcut audit (D3), on the EVAL files of both arms, before the smoke:**
  - Key-free baseline (a): the code with the highest step in the passage. Chance 1/K; counted .1661 [C 3].
  - Order-blind baselines on arm X: (b) the locker's last-placed tag (1/U; counted .1246); (c) the locker's first-placed tag (1/U; .1255).
  - (d) The passage's last locker code, printed (.0210 counted [C 3]).
  - Each of (a)-(c) FAILS under the r3 rule if its Wilson 95% lower bound is > chance + .05. At true chance and n = 1000 that has probability 4.7e-10 for (a) and 2.6e-11 for (b) and (c) [C 3].
  - **Printed references, no FAIL (B1, B5):**
    - (e) the high-step rule: at random among the locker's own lines with step 37-48 (a random own line if none), .541 by simulation [C 10]. On the built X files it is computed exactly per item (1/m if the gold is among them, else 0) and printed;
    - (f) the place-only maximum on the stratum, 1/7 = .143 [C 10].
  - Planted controls: P-last (the gold is always the locker's last-placed line in X) must make (b) read 1.0; P-high (the gold always holds step 48) must make (a) read 1.0. A control that does not read as planted: STOP, the audit is broken.
  - (b)'s 1/8 is the design rate of the gold-last stratum, and the stratum is named and kept (D3). Dropping those items would make "never the last-placed" a key-free hint.
  - Arm O is answered by position by construction: (b) reads 1.0 there, and that is not a FAIL.
- **Replay (as ROW I; moved to arm X by R3):** the first 50 CORE items of **arm X** at r = 3, run again last in each shard, for the T6 noise line. Printed only. Every word is read in X, and O may sit near ceiling, where few answers can flip, so an O replay would understate X's noise.

## 3. Contrasts and words

Family of 3 (K1, K2, K3), Bonferroni, so each test is at **98.33%** (1/120 a side). All are on arm X's main stratum (gold not last-placed in X; n_s ≈ 875 of 1000). The first word that fits wins.

- **K1, X's gain: mean over stratum items of (x_i(8) − x_i(3)),** with x the STRICT-L1 grade. Paired t interval (df n_s − 1). Words:
  - "**higher at r = 8 in shuffled order**": the interval lies above 0;
  - "**lower at r = 8 in shuffled order**": it lies below 0;
  - "**not resolved**": otherwise.
  - The ceiling lines in §4 can add "gain may be understated" or remove the word.
- **K2 (r = 3) and K3 (r = 8): an exact test on the stale answers (R1).** At that depth, on the stratum, let s be the number of items whose answer is one of the locker's 7 stale tags, and L the number of those that are its last-placed tag.
  - Under even stale errors L ~ Binomial(s, 1/7). The word comes from the exact two-sided binomial test of L/s against 1/7, at 1/120 a side. The printed interval is the Clopper-Pearson 98.33% interval on L/s.
  - v1's t interval on mean e is dropped for the word. At few stale answers it gives "pulled away" far above its nominal 1/120: .214 at s = 10, .046 at 20, .025 at 88, .017 at 350 [C 6], as review counted.
  - Words:
    - "**stale answers pulled to the last-placed tag at r = <r>**": the test rejects with L/s > 1/7;
    - "**stale answers pulled away from the last-placed tag at r = <r>**": it rejects with L/s < 1/7;
    - "**pull not resolved at r = <r>**": otherwise;
    - **NOT MEASURED at r = <r>, "too few stale answers"**, if s < 32. Below 32, even L = 0 cannot reach "away" at 1/120 [C 7], so the test could give only one of its two words.
  - review e (A2) is kept as the printed size. Mean e = (7L − s)/(6 n_s), so it is above 0 exactly when L/s > 1/7. Its t interval is printed beside the word, with no word of its own.
  - The change in e from r = 3 to r = 8 is printed only. It shrinks towards 0 as errors vanish (A2), so it gets no word.
- **Printed beside K1, counted lines, no word (B1, R4):**
  - X accuracy on the stratum, beside the high-step rule's .541 (audit (e)) and the place-only maximum of 1/7 (audit (f));
  - **X accuracy by m**, the number of the locker's own lines with step 37-48, at m = 0, 1, 2, 3 and 4+, at both depths, each beside 1/m and with its n. Shares [C 10]: .079 / .263 / .344 / .221 / .094. The high-step rule scores 1/m on items whose gold has a step in 37-48, so accuracy well above 1/m at m ≥ 2 is evidence against it alone. Comparing steps need not fall that way.
- **Printed beside K2 and K3, counted lines, no word:**
  - L/s, the last-placed share of stale answers (chance 1/7);
  - **stale answers by placed position 1-8** among the locker's lines in X, and **by step rank below the gold, 1-7**, each beside its even expectation (B4, R5);
  - the share of stale answers that are the locker's next-highest step, the update just before the gold (chance 1/7). **It does not separate the readings (B2).** Latest-value tracking that misses one update predicts this tag. So does the high-step rule: .605 of its stale answers are the next-highest step [C 10]. In X it is not the last-placed tag more often than chance, since the shuffle ignores step order (R8), so it does not bias L/s;
  - the share of wrong answers that are:
    - a stale own tag;
    - **another locker's step-48 code (R6).** In O that code is also the passage's last locker line, so this is this template's form of ROW I's last-code pull;
    - any other locker's tag;
    - a code not in the passage;
    - no answer, or another form.
- **Description, no words:**
  - arm O's accuracy at r = 3 and 8, and X − O at each depth on the stratum. O can be answered by position, so X − O mixes the cost of step reading with the cost of position;
  - the gold-last stratum in X (n ≈ 125): accuracy at both depths and its gain;
  - X accuracy by the gold's placed position (R5);
  - **X accuracy by the gold's step, bins 47-48 / 43-46 / ≤ 42** (B3; shares .314 / .376 / .310 [C 10]), and by the gap between the gold's step and the runner-up's, bins 1-2 / 3-6 / 7+ (.309 / .376 / .314), at both depths, each with its n (A1, R7).
    - The bins come from review B3. review R7 (41-48 / 37-40 / ≤ 36, about 697 / 108 / 70) also fixes v1's thin "≤ 32" bin. B3's bins are used because they split the stratum in near-thirds. A bin of 70 would print a wide line;
  - X accuracy by the gold's distance to the question (bins as ROW I);
  - a′ = (a − 1/8)/(1 − 1/8).
- **Power, at 98.33%:**
  - **K1 [C 4],** at n_s 875: if 20 / 30 / 40% of items change grade between depths, the half-width is .036 / .044 / .051, and the smallest gain found with 80% power is .049 / .060 / .069.
  - **K2 and K3, the exact test [C 7],** at n_s 875:

    | stale rate (s) | "to" needs L/s ≥ | 80% power for "to" at L/s | 80% power for "away" at L/s |
    |---|---|---|---|
    | .06 (50) | .300 | .347 | .016 |
    | .10 (88) | .250 | .285 | .035 |
    | .20 (175) | .217 | .242 | .067 |
    | .30 (263) | .202 | .221 | .079 |
    | .40 (350) | .191 | .208 | .086 |
    | .50 (438) | .187 | .202 | .092 |

    Chance is 1/7 = .143. The exact size of each side is at or under 1/120 at every s listed [C 7]. The label prints s, and the 80% size at that s, beside any "not resolved".

## Clarifications v1

19 December 2026. Original SHA-256 `1700ba7fadc4a72e62677fab1de948af0d13281b81c9c8a7330d425d9a670707`

1. (F1, N1) The high-step rule at m = 0. The built files score items with m = 0 (no own line with step 37-48) at 1/8, not 0. This matches s2 (e)'s ".541" definition ("a random own line if none"). In s3's table of X accuracy by m, the m = 0 row prints 1/8 beside it, where 1/m does not exist.
2. (N2) s4's line that removes K1's word when X3 is at ceiling stays. Its reason is replaced by: "carried from ROW I's ceiling line; the gain is printed with its interval and no word." The old reason ("can barely reach higher", from the .049 size at 20% changing grade) is withdrawn.
3. Row cap: 2.5 GPU-h (smoke + EVAL + any failed attempt), as s6 proposes; the cap is not raised. Smoke timeout 1,200 s.
4. Independent recount procedure. Its reader and manifest are frozen, and their shas posted, before review releases the POOL (as ROW J).
5. Disclosures carried into the label: the rule author (review) read one P2 figure (review R8) before v2, and the s5 forecast marked for it is re-stated with the value unchanged. review wrote the design points D1-D3 and B1-B6.

## Clarifications v2

19 December 2026. Original SHA-256 `680ae8ff34ba68d00162d1c7d71e2eb9c5f83f6ffae25b1d8108484df8471a29`

6. Distance bins (printed only). Distance counts the locker lines after the gold; the 24 filler lines come on top and are noted. Bins are 1-19 / 20-33 / 34+, near-equal thirds on the stratum (.335 / .332 / .333, review). They replace "as ROW I", which does not split X (0 / .031 / .123 / .846).
7. "Stale" for K2 and K3 (s and L) is ROW B r4's bin: the first code-shaped token of the answer's first line, case-insensitive, equal to one of the queried locker's stale tags. The kit's reader and the recount both use it.
8. One X load lost (X3 or X8 NOT MEASURED): the floor is read on the surviving X depth alone. Below a' 0.20 there: LABEL NONE. At or above it: that depth's K2 or K3 word stands, K1 is NOT MEASURED, and the label prints "one X load lost".
9. X8 above .95 with X3 at or below .95: "gain may be understated" is printed beside K1's word, whichever word it is. X3 above .95 follows note v1 item 2.
review re-locks its reader for items 6 and 8 and posts the new sha before any stamped data exists.

## Clarifications v3

19 December 2026. Original SHA-256 `49aab99834fe0358f1d5b770ca29771c3df4ab8c2d75fe93cd30a0f074711519`

10. (A) The X3 replay's own depth check failing makes O3, X3 and RX3 NOT MEASURED row-wide: the strict side, as ROW H ruling (c). The recount manifest then lists O3, X3 and RX3 as LOST. Item 8 then applies, because X3 is lost.
11. (B) The ceiling is read first. A cell at ceiling prints s and no word. "Each also under s3's s >= 32" adds a second condition, not an order.
12. (C) The rule text stands: a cut replay is NOT MEASURED in the cut shards only. T6 is read on the shards that ran it, with n printed. The recount reader follows this, and review re-locks before the smoke.
13. (D) The audit receipt gates on the carried ROW B baselines, G1 and P1, with P1 changing every locker. The two 99% bands print only (review; audit spec v4 cc0ae8be, review).
14. (E) When an arm's r = 3 load is NOT MEASURED, its format is read on its r = 8 I0 against the same 95/100 line. For arm X, a miss is STOP, FORMAT. For arm O, a miss removes only the O lines. The label prints I0 for every measured load.
The kit (with a test and a mutant for item 14) and the recount reader (items 10, 12 and 14) both take these before the smoke.

