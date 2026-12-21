# Analysis plan excerpts

Private staging copy. These are excerpts of the frozen methods and contrasts, with internal identifiers removed. Hashes identify the unedited originals. Forecasts and design estimates in these excerpts are prospective. Use the CSVs for observed results. The excerpts omit operational sections and are not the complete registration.

## Study design and contrasts

19 December 2026. Original SHA-256 `5a9ffbc518595810384ca7def34742c319937f280a541c1dc892955690e27439`

## 2. What is fixed

- **Model, engine, greedy decoding, template and 3-shot prefix (PREFIX_SHA 4d92f873):** as ROW B r4. Depths 3 and 8 only. No EXT, no depth above 8.
- **Items: new, I4.** One builder generates them with the kit family's I4 generator in a new namespace, e.g. rowi-upd-eval with ids ie-*. They are disjoint from the r4, ROW E and ROW F sets by passage and item id, with no repeated (passage, query) pair.
  - **EVAL:** CORE n = 1000 and I0 n = 100 per arm, in 8 shards, index mod 8 (125 CORE + 12 or 13 I0 per shard).
  - **Smoke set:** separate, 100 I4 + 13 I0 per arm, sharing no id with the EVAL.
  - The PREP prints the pins and the per-file shas for both arms, fixed before the audit runs.
- **Pairing (new; a generator check):** for every item, arm B's passage must equal arm A's with the 24-line filler block moved from after the locker lines to after the header, and nothing else changed: same id, key, codes, gold_line, stale and question. Any mismatch is a generator **STOP**.
- **Shortcut audit (required, before the EVAL).** Run on exactly the EVAL and smoke files of both arms, with the ROW B r4 / ROW F checks:
  - **Key-free baselines** ("some key's latest tag": the last code in the passage, and review G1): chance 1/K = .167.
  - **Any-code baselines** (first code, a random passage code, the most frequent leading letter, cross-item key memory): chance as printed by the PREP (1/96 at this code space).
  - **References, printed but not gates:** the order-blind reference (1/U = .0625) and the position-prior reference.
  - **Generator checks:** the first-tag check reads 0; the pairing check above passes.
  - **Planted controls,** each of which must be flagged while its clean copy is not:
    - P1, the gold derivable from the key (leaky copy);
    - P2, ROW B's draft ccf6a983 order (gold held to lines 25-72): G1 must FAIL;
    - **P3 (new), "gold last":** the queried key is the owner of the last locker line, so the last code in the passage is the gold. The last-code baseline must FAIL, on its arm B copy.
  - **The r3 rule, verbatim:** a baseline FAILS if its Wilson 95% lower bound is above chance + 5 pp. Any FAIL, a generator stop, or a plant not flagged means **STOP, ROW I NOT MEASURED**, recorded as "shortcut at I4 gold-near" ("audit invalid" for a plant not flagged). There is no regeneration under this rule.
- **How the audit could STOP this row, and how likely each way is:**
  1. **A last-code or G1 FAIL on a sound generator.** Moving the filler block leaves the locker order unchanged, so every key-free baseline reads the same in both arms: 1/K by the free shuffle, whatever T and wherever the filler sits. At n = 1000 a FAIL needs ≥ 243 of 1000 against chance .167, which has probability 4.7e-10 [C]. On 20,000 scratch items, last code read .1676 and G1 .1702 [C].
  2. **A generator fault:** for example, arm B built by re-shuffling instead of by moving the block. The pairing check, or G1 and the first-tag check, catch it, and the row STOPs.
  3. **A plant not flagged:** the audit is invalid, and the row STOPs.
  4. **A model using nearness to the question, which no audit can catch.** review concern was that a last-code shortcut could answer the item when the gold is last. A rule that reads no key scores 1/K in both arms. A model that answers "the last code" alone would score .167 raw, far below I4's r = 3 .580. So nearness cannot pass the audit as a shortcut. Its effect inside the model is what Q1 measures. The other-locker bin (r4 §3) prints how often a wrong answer is another key's tag; the M3 rule keeps its one sentence beside "higher" or "lower" only.
- **I0 copy control:** n = 100 per arm at r = 3 and 8. **Replay:** 50 CORE items of arm A per shard at r = 3, as its own last load (400 in all).

## 3. Contrasts and words

All three contrasts are paired on the same items and read on CORE n (1000, unless §4.3(e) lowered it). The family is Bonferroni over 3, so each interval is at **98.33%**.

**Word order:** the words are taken in the order listed, and the first that fits wins. An interval that excludes 0 and also lies inside the margin takes the higher/lower word, with "(inside ±<margin>)" printed beside it.

- **C1 (r = 3) and C2 (r = 8): B − A in raw accuracy.** Tango paired interval, as the earlier rows. Words:
  - "**higher with the filler before the lockers**" or "**lower with the filler before the lockers**": the interval excludes 0.
  - "**within ±0.03**": the interval lies inside [−0.03, +0.03]. The margin is frozen here, before data.
  - "**not resolved**": neither of the above. "Not resolved" is never read as "no change", "the same" or "flat".
- **C3: the gain difference, (B8 − B3) − (A8 − A3).**
  - Read on the per-item score d_i = (b8_i − b3_i) − (a8_i − a3_i), d_i ∈ {−2..2}, with a t interval on the mean of d_i (n = 1000, df 999). The label also prints a seeded paired bootstrap (10,000 resamples, seed 20261219) beside it, as description.
  - Words:
    - "**larger gain with the filler before the lockers**" or "**smaller gain with the filler before the lockers**": the interval excludes 0.
    - "**gain within ±0.05**": the interval lies inside [−0.05, +0.05]. The margin is frozen here.
    - "**gain difference not resolved**": otherwise, never read as "the same gain".
- **Description, no words:**
  - each arm's gain r = 3 → 8, raw and a′ = (a − 1/U)/(1 − 1/U) with 1/U = .0625, with its Tango 95% interval;
  - arm A's r = 3 and r = 8 beside ROW B r4's I4 (.580 raw / .552 a′ at r = 3; gain .164 a′). These are different items, with no test across rows.
- **Descriptive extras (review I4), both arms, I0 out (M4):**
  - accuracy in bins of the gold's distance to the question in arm B (0, 1-4, 5-11, 12+ lines; in arm A the same items sit 24 lines further), printed for arm A, arm B and B − A on the same items. The bins are set by the gold's locker line, so they mix distance with line position; no words.
  - per arm and depth, the share of wrong answers that are the passage's last code. The gold is the last locker line in 16.8% of items, so a partial pull to the last code could raise arm B without any key-free baseline failing. This line shows it.
  - the ROW B r4 position histogram, as r4 §3.
- **Power (review I3; rowi_power_v2.txt [C], normal approximation, n = 1000, 98.33%).** "Not resolved" is a likely outcome by design. The label prints, beside each "not resolved", the smallest true difference found with 80% power at the measured discordant share (or sd).

| C1/C2 items flipping between arms | half-width | P(within ±0.03) if the true difference is 0 | smallest difference at 80% power |
|---|---|---|---|
| 8% | .021 | .66 | .029 |
| 10% | .024 | .46 | .032 |
| 12% | .026 | .27 | .035 |
| 15% | .029 | .04 | .040 |
| 20% | .034 | .00 | .046 |

| C3 sd(d_i) | half-width | P(within ±0.05) if the true difference is 0 | smallest difference at 80% power |
|---|---|---|---|
| .45 | .034 | .74 | .046 |
| .55 | .042 | .37 | .056 |
| .65 | .049 | .03 | .067 |
| .75 | .057 | .00 | .077 |

  The margins stay as frozen above. The flipping share and sd(d_i) are not known before data.
- **C3 is on the raw scale (review I5).** If arm B is higher at r = 3, it has less room to gain, so "smaller gain" can follow from C1 alone. The label prints "raw scale; a higher r = 3 leaves less room" beside C3's word, and both arms' a′ gains beside it.

