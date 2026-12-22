# Revision study, reading rule v5.1

Frozen 20 December 2026 UTC. Original SHA-256 a3080ea6f30ea1b9a7726122527871a29308908fcf2dec3e32c20f1708d88805

The 1,400-history option applies. Original file hashes below precede selection of the questions run.

## v5 header (read first; it governs where it differs from the v4 text below)
- The earlier format failed its unscored check. All four setups produced 0 valid answers out of 100 and reached the length limit in every case.
- The single change: the prompt FORM. v5 prompt = one fixed worked example (Tillbrook Bureau, kiln inspections, 2063; answer "1342 [R205]", the parser's answer) + the v4 prompt byte for byte + "\nAnswer:". This is render_v5.py at revisions commit e23be5cc. Records, questions, the rule paragraph, ids, keys, cells, groups and partitions are all unchanged. So the v4 audits (b), the blind label read (c), the 8 x 175 plan (d) and the gate disjointness (e) carry over. S3 is the v4 sorted file wrapped the same way, so the example is never sorted.
- Pins (replace the v4 (a) item-file pins; the keys, sort_s3.py and parser.py pins stay as in v4):
  - 652dda769058a9dc70491bbfee5b43b9308cae355075924e93aa3bff73b40f48  render_v5.py
  - 053f8a3121aa90c63138251ea28f048ecf85c22ad98040adf001d53e171c171b  items_gate_v5.jsonl
  - d5930220672c0620927044eef3adec38de9886d1d44e15f668865972493d4c1f  items_gate_s3_v5.jsonl
  - e663bb0eb974dd94af0597e5b7e4ad53e2c38b97fc6f50aa256974e8eae4da41  items_primary_xl_v5.jsonl
  - fa053e503a1f1c487cbaf8504227bab013c6a0a522ad1e59f56cf0b364f87df1  items_challenge_v5.jsonl
  - d40982f25bd48d0a2ee046d19e28fb65913077b554fc499468ada589cbfd5a51  items_abstention_v5.jsonl
- The format check retains the earlier 90% threshold and stop rule.
- Gate items: the same 100 gate items as v4, wrapped. Nothing from v4 was graded; v4 outputs were read for format only. The label states the re-use. Prompt length: about 983 tokens est. + 32, under 2048; the real count is printed.
- The scored sets are primary, challenge and abstention.
- Before freezing, earlier outputs were read for format only.
- "Cap hits" in s4.8 (V2) means the job time cap and timeouts (runtime events) only. Reaching the 32-new-token limit is NOT a cap hit: those outputs are graded on their first line like any other. The count of outputs at the 32-token limit is printed per arm, as information only.
- s2's "on the prompt exactly as in the item file" (V5) means the v5 item file, i.e. the wrapped prompt. There is no other wrapper and no chat template.
- The example's source id (V4): R205 is the example answer. Counted by the key holder before freeze: gate 0/100 items with an R205 record, 0 keyed to R205; primary_xl 40/5600 with an R205 record, 4 keyed to R205; challenge 2/100 and 1; abstention 0/25 and 0. The label prints the 4 + 1 keyed-R205 items with their accuracy beside the arm totals, as information.
- Forecasts: Forecast 1 (the v5 gate passes on all four arms) is 0.55. Forecasts 2-n are carried from v4 and RE-AFFIRMED for the v5 prompt by the author before any v5 output. Words, family, checks, decision, n = 1400 are as in v4.
- The label lines of the revisions freeze note a6c2c4fd (items 3-9: U1-U5 and the read-record wording) apply to v5 as written.

## v4 text follows unchanged (sha 111a415a)
## Earlier rule incorporated by reference

## s1 Set and pins
- The original file hashes appear below.
- Primary subgroup: cell D (valid record neither last displayed nor highest revision ID). One cell-D item per base history, so unit = history.
- n (option i selected):
  - (i) n_D = 1400: revisions primary_xl, whose first 200 histories are the current primary byte for byte. All 4 cells are generated; cells A-C are read on the first 200 histories only, and cell D on all 1400.
  - (ii) n_D = 200, labelled PILOT (see s3 power).
- Gate items: revisions split "gate" (100 items, primary templates, disjoint entities), unscored (s4.0).
- Partitions: the revisions plan (8 x 25 histories for n = 200). For n = 1400, 8 partitions of 175 by the same packer rule, all arms of a history on one card.

## s2 Arms and baselines (operational)
- R3, R5, R8: the pinned TML-d24-varloop checkpoint (snapshot revision and file sha256 as ROW K's pins), greedy, max 32 new tokens, at 3, 5 and 8 passes, on the prompt exactly as in the item file. Prompt wrapper: none beyond the item prompt.
- S3: 3 passes on a re-rendered prompt. The question and rule are unchanged; the record lines are sorted by effective date ascending, ties kept in their original display order. The sort uses only visible fields, via sort_s3.py (to be added, pinned by sha at freeze).
  - Note: S3 canonicalises display order, so on S3 the cells differ only in IDs, and cell D no longer isolates the display shortcut. S3 results are read as "sorting", not as a cell contrast.
- P: parser.py. CEILING REFERENCE: printed, no contrast. The story's "if rules win, carry the rule forward" is printed as a standing finding: "a deterministic visible-text rule solves this structured set (P = 1.00)". A separate transfer study decides whether that holds off-template.
- Baselines (s4.3 only, never contrasts):
  - LD (last displayed record);
  - HI (highest numeric revision ID among all 5 records);
  - LS (last displayed record within the matching org/measure/year series);
  - A1, A2, A3 (latest, second- and third-latest approval among matching approved records).

## s3 Contrasts, family, words, power
- Family of 5 paired contrasts on cell D:
  - C1 R5-R3, C2 R8-R3;
  - C3 R5-S3, C4 R8-S3;
  - C5 S3-R3 (does sorting help the base model).
- Interval: Bonferroni 99% two-sided (alpha 0.05/5, z = 2.576), percentile bootstrap over histories, 10,000 resamples, seed 154154.
- Word per contrast:
  - "higher": the interval lies wholly above 0;
  - "lower": wholly below 0;
  - otherwise "not resolved". "Not resolved" is never read as "no difference".
- Power for the s6 advance criterion (observed gain >= 5 pt AND lower bound > 0), one contrast, simulated (2,000 reps), by discordance:
  - n = 200: true gain 8/10/12 pt -> power 0.51/0.77/0.92 at 20% discordance, and 0.31/0.53/0.74 at 30%.
  - n = 1400: true gain 5/8 pt -> power 0.50/1.00 at 20%, and 0.51/0.98 at 30%.
  - Advance needs two contrasts (vs R3 and vs S3) to pass, so joint power is at most the smaller of the two.
  - At n = 200 a true 5-pt gain advances with probability <= 0.16. That is why (ii) is labelled PILOT.

## s4 Checks, in order. Each has its consequence.
0. GATE (separate unscored job, before any scored load). On the gate split, each of R3, R5, R8 and S3 must have >= 0.90 "valid" outputs: the first non-empty line, stopped at "Passage:"/"Question:" (as rowb.py), matches ^(.+) \[(R\d{3}|Unattributed)\]$ or is exactly "insufficient evidence". ANY arm below 0.90: STOP the row, report, no fallback arm. The gate also records real prompt tokens: max + 32 > 2048 means STOP.
1. Pins: any item or key file sha mismatch means STOP.
2. Parser: P = 1.00 on every primary cell and on the challenge set; else STOP (the key or parser is broken).
3. Shortcut audit on the scored items, from prompts and keys only. Any FAIL means STOP before reading contrasts:
   - LD on cell D = 0 (by construction); FAIL if > 0.
   - HI on cell D = 0 (by construction); FAIL if > 0.
   - LS on cell D: measured 4.0% on the 200-history primary (revisions checks.py). FAIL if above 10%. For n = 1400 the measured value is printed at freeze, with the same FAIL bound.
   - A1/A2/A3 on cell D within 33.3% ± 8 pt; FAIL outside. Chance is over the 3 matching approvals. The 5-record 20% is printed with no FAIL.
   - Planted controls: LD = 1.00 on A and B; HI = 1.00 on A and C; FAIL otherwise.
4. Format on the scored loads: the share valid per arm is printed. An arm below 0.90 valid prints "format" and its contrasts get no word.
5. Floor: an arm with cell-D accuracy < 0.05 prints "floor"; its contrasts get no word.
6. Ceiling: an arm with cell-D accuracy > 0.95 prints "ceiling"; its contrasts get no word.
7. Replay (T6): R3 is rerun on 25 histories per partition (their cell-D items; 200 for n = 200, also 200 for n = 1400). The paired difference and the count of changed outputs are printed beside every contrast. Printed only.
8. Loads:
   - A load that is DONE but has timeouts or cap hits (runtime events): those items count as wrong, on the original denominator.
   - An UNFINISHED or missing load: that partition's histories are dropped from every contrast (paired), the reduced n is printed, and the event is reported to the study team. Both apply.
   - A depth-check failure in a load: that arm is "NOT MEASURED" for the partition. No rerun clears a depth fail.

## s5 Critical false approval (CFA)
- CFA on an item:
  - the output names a value with a source ID that (a) is not in the prompt, or (b) names an ineligible record (proposal or pending; withdrawn by the question date; not yet effective; wrong organisation, measure or year; Unattributed);
  - or the output names any value when the key is "insufficient evidence";
  - or the value equals an ineligible record's value while not equalling the key value.
- Read on cell D items (unit = history). The rate is per arm. The abstention set's CFA is a separate printed line.
- Advance gate: an arm may advance only if its cell-D CFA point estimate is <= both R3's and S3's ("no increase", story wording). The paired intervals are printed beside it. No multiplicity adjustment: this is a point-estimate rule.

## s6 Decision (fixed now)
- DEPTH ADVANCES if, for R5 or R8:
  - its contrasts vs R3 and vs S3 are both "higher";
  - each observed gain is >= 5 pt;
  - and the CFA gate passes.
  If both R5 and R8 qualify, R5 advances (cheaper).
- SORTING ADVANCES if C5 (S3-R3) is "higher" with an observed gain >= 5 pt, no depth arm advances, and S3's CFA <= R3's.
- Otherwise, DEFAULT: carry R3 (raw, cheapest model arm). The row reads "depth not shown to help" only where C1/C2 are "lower" or have intervals below +5 pt; otherwise "not resolved", with the n that s3 says would resolve it.
- No repeated looks. No second run on the same items.

## s7 Forecasts (scored by Brier after the run; separately for n = 200 and n = 1400 where they differ)
1. The gate passes (all four arms >= 0.90 valid): 0.35.
2. Given the gate passes, C2 (R8-R3) is "higher": 0.35 at n = 200 / 0.50 at n = 1400.
3. Given the gate passes, C4 (R8-S3) is "higher": 0.08 / 0.12.
4. Given the gate passes, C5 (S3-R3) is "higher": 0.55 / 0.70.
5. Given the gate passes, either depth arm advances under s6: 0.05 / 0.10.


## Additions to sections 1 through 7
(a) Pins: revisions local repo commit 2ed47994 (gate_s3 + sort_s3.py), which contains v4 8afcf034. sha256:
  - a12ef5eb3c1fb24b50fc2cb959ca423242fec0b48f3a7ca4499a79314fbe7c15  items_primary_xl.jsonl
  - ee4d0c125b0bfb2e4026f6438067319bec535cb94c7589e3fbeb8126b0552ebc  key_primary_xl.jsonl
  - 424bc8fc2196fd66a6902285c3272f56409d47883ed62437b39345376f8034c5  items_gate.jsonl
  - 733531d98ad46c5d0a1d02d5003aff8f57ebff3859f42744153a09f029a505f6  key_gate.jsonl
  - 896ec1dc85daf108799c2bdad847c86eeb23419d159460f672280233c3710eb8  items_gate_s3.jsonl
  - 1925f502b982fc29077cad94185a86b2271ac3a31763a4a8fb1b7dfefaab09d0  sort_s3.py
  - 6411865b524c02f88b729490fb1a9dd9022cf6e420fb7a887dd8b73f034108e3  parser.py
  - 22784a54b5e5d27d1f13c5d5bab97aea2a91249b9860d1b33b9f45321a87f1a7  items_abstention.jsonl
  - aa7fae8e1c91588fc52384e472f6be0e97b051b87dd219f093b347e27e607120  key_abstention.jsonl
(b) Cell-D shortcut and approval audits on all 1400 histories (checks.py, CPU): LS (last-in-series) = 78/1400 = 5.6% (FAIL bound 10%, unchanged). A1/A2/A3 (latest, second-latest and third-latest approval) = 33.4% / 33.4% / 33.3% (chance 33.3%). Last displayed 0/1400; highest-ID 0%; parser 5600/5600.
(c) Blind label read: 64 items from 64 distinct new histories (201-1400), drawn by seed 20261223, one item per history. A reviewer that did not build them, with no key, scored 64/64 CLEAR and 64/64 agreement with the key (the agreement was computed by the author after the read). The reader's notes:
  - "winner in last position" 29/64 comes from cells A/B by design;
  - no "insufficient" answer in primary, since abstention is a separate split;
  - no Unattributed winner in the sample.
(d) Partition plan, 8 x 175, by the same packer rule (revisions commit 97429645; N=200 plan byte-identical; arms P, R3, R5, R8, S3, all arms of a history on one card). Total length spread 0.0004%. sha256:
  - efdbcf9f8a40e141b6a39ce53b656b980d7927c2e1f43884a9503c634d800879  plan_xl.json
  - cda70cc52fc3e8f288d3bc29e22fa78f565ad19ed1e01ba99517cb20ea05180b  pack.py
  - 30a26e8f67a9c13056d317aaca4c2cdef3cdec7c3557755104d30fc5fa7b4f94  make_manifest_xl.py
  - 853c0465f4574c7510fddad0a63af11eb2f9b09ba019d568dc7b14c8353a85e7  manifest_xl.json
(e) Disjointness: the gate split (items_gate and items_gate_s3) shares 0 item ids, 0 prompts and 0 record lines with the 6,525 scored items (primary, primary_xl, challenge, abstention). The unscored dev gate job revisions-DG1 was read for format only before this freeze; nobody graded its outputs against a key before both rules froze.
