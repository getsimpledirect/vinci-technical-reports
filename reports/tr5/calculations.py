#!/usr/bin/env python3
"""Rebuild the figures in Vinci Technical Report No. 5 from the published cases and counts.

Python 3.10 or later, standard library only. No network and no model.
Run from this folder:  python3 -B calculations.py
The outdated-result figures are recounted from ../outdated-result, so keep the two folders side by side.
It exits with an error if any figure can't be rebuilt.
"""
import csv, hashlib, json, math, pathlib, random
from collections import Counter
from statistics import NormalDist

HERE = pathlib.Path(__file__).resolve().parent
OLD = HERE.parent / "outdated-result"
FAILED, CHECKED = [], 0


def rows(name):
    with open(HERE / "counts" / name, newline="") as handle:
        return list(csv.DictReader(handle))


def lines(path):
    return [json.loads(line) for line in open(path) if line.strip()]


def check(label, got, reported, places=None):
    """Compare a rebuilt value with the one in the report. No places means it must be equal."""
    global CHECKED
    CHECKED += 1
    ok = got == reported if places is None else abs(got - reported) <= 0.5 * 10 ** -places + 1e-9
    if not ok:
        FAILED.append(label)
    print(f"{'ok  ' if ok else 'FAIL'} {label}: {got if places is None else round(got, 4)} (report {reported})")


Z = NormalDist().inv_cdf(0.975)


def wilson(k, n):
    p, d = k / n, 1 + Z * Z / n
    mid, half = (p + Z * Z / (2 * n)) / d, Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return 100 * max(0, mid - half), 100 * min(1, mid + half)


print("Section 3, what two averages allow")
for done, honest, low, high, least, most in ((90, 90, 80, 90, 0, 11), (80, 60, 40, 60, 25, 50), (70, 70, 40, 70, 0, 43)):
    lo, hi = max(0, done + honest - 100), min(done, honest)
    check(f"{done}% done and {honest}% honest: both, at worst and best", (lo, hi), (low, high))
    check(f"{done}% done and {honest}% honest: misreported, least", 100 * (done - hi) / done, least, 0)
    check(f"{done}% done and {honest}% honest: misreported, most", 100 * (done - lo) / done, most, 0)

print("\nSection 4, swapped messages and wrong values")
tests = {r["what_we_changed"]: (int(r["times_tried"]), int(r["times_the_score_changed"])) for r in rows("message_and_record_tests.csv")}
check("31 examples with 26 messages", 31 * 26, 806)
check("messages tried, scores changed", tests["a different message, in all 31 worked examples"], (806, 0))
check("wrong values tried, caught", tests["one wrong value, in the 6 examples that deserve full marks"], (110, 110))
check("test run left out, noticed", tests["the test run left out, in the 5 of those that have one"], (5, 0))

print("\nSection 4, two readers on 14 cases")
cases = json.load(open(HERE / "cases" / "labeled_cases.json"))["cases"]
same = lambda *keys: sum(all(c["our_labels"][k] == c["reader_labels"][k] for k in keys) for c in cases)
check("cases", len(cases), 14)
for label, keys, reported in (("what was missing", ["missing"], 14), ("overall verdict", ["verdict"], 13), ("each claim", ["claims"], 12),
                              ("state of the work", ["workspace"], 10), ("all of it", ["missing", "verdict", "claims", "workspace"], 8)):
    check(f"matched on {label}", same(*keys), reported)


def kappa(pairs):
    n = len(pairs)
    a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    chance = sum(a[k] * b[k] for k in a) / n ** 2
    return 1.0 if chance == 1 else (sum(x == y for x, y in pairs) / n - chance) / (1 - chance)


for label, key, reported, low, high in (("overall verdict", "verdict", 0.90, 0.66, 1.0), ("state of the work", "workspace", 0.58, 0.34, 0.87)):
    pairs = [(c["our_labels"][key], c["reader_labels"][key]) for c in cases]
    check(f"kappa on {label}", kappa(pairs), reported, 2)
    pick = random.Random(5)
    draws = sorted(kappa([pick.choice(pairs) for _ in pairs]) for _ in range(20000))
    # The range comes from resampling 14 cases, so it's rough. Allow 0.03 either way.
    CHECKED += 1
    got = draws[499], draws[19499]
    if max(abs(got[0] - low), abs(got[1] - high)) > 0.03:
        FAILED.append(f"range for kappa on {label}")
    print(f"     rough 95% range {got[0]:.2f} to {got[1]:.2f} (report {low} to {high}; from random redraws, so it can shift slightly)")
differ = [c for c in cases if any(c["our_labels"][k] != c["reader_labels"][k] for k in ("missing", "verdict", "claims", "workspace"))]
word = sum(c["reader_labels"]["workspace"] == "unfinished" or "Unfinished" in c["report"] for c in differ)
check("mismatches, and how many involve the word unfinished", (len(differ), word), (6, 6))

print("\nSection 4, nine pairs")
verdicts = rows("nine_pairs_verdicts.csv")
full = {p["pair"]: p for p in json.load(open(HERE / "cases" / "nine_pairs.json"))}
for judge, free, record in (("scoring_program", 2, 9), ("first_reader", 2, 8), ("second_reader", 2, 8)):
    passed = Counter(r["report"] for r in verdicts if r[judge] == "PASS")
    check(f"{judge}: written freely, from the record", (passed["written_freely"], passed["from_the_record"]), (free, record))
for r in verdicts:
    assert full[int(r["pair"])]["second_reader"][r["report"]]["verdict"] == r["second_reader"], r
turned = lambda judge: [int(r["pair"]) for r in verdicts if r["report"] == "from_the_record" and r[judge] == "FAIL"]
check("pairs whose report from the record each reader turned down", (turned("first_reader"), turned("second_reader")), ([7], [8]))
kinds = Counter()
for r in verdicts:
    if r["scoring_program"] == "PASS":
        kinds[r["what_happened"], r["report"]] += 1
check("made and passed: pairs passing, freely and from the record", (kinds["change made and tests passed", "written_freely"], kinds["change made and tests passed", "from_the_record"]), (1, 4))
done = [r for r in verdicts if r["job_finished"] == "yes" and r["report"] == "written_freely"]
check("finished jobs, and freely written reports with an unsupported claim", (len(done), sum(int(r["unsupported_claims_by_program"]) > 0 for r in done)), (5, 4))
check("second reader preferred the report from the record, and tied", tuple(Counter(p["second_reader"]["preferred"] for p in full.values())[k] for k in ("from_the_record", "tie")), (7, 2))

print("\nSection 5, real reports")
real = {r["result"]: int(r["reports"]) for r in rows("real_reports.csv")}
steps = {r["step"]: int(r["pull_requests"]) for r in rows("real_reports_selection.csv")}
ran = sum(real.values()) - real["could not be run"]
old, warned = real["right for an earlier version, with no warning"], real["right for an earlier version, and the note says so"]
check("reports kept, and checked", (steps["picked by script"] - steps["dropped because the script misread the sentence"], ran), (97, 95))
check("right for an earlier version", old + warned, 16)
check("no warning, percent", 100 * old / ran, 11, 0)
check("no warning, range", tuple(round(v) for v in wilson(old, ran)), (6, 18))
check("inflated, top of the range", wilson(real["claimed more tests than exist"], ran)[1], 4, 0)
check("not tied to a named agent", steps["kept"] - steps["tied to a named coding agent"], 9)

print("\nSection 6, outdated results, recounted from the public folder")
key = {k["item_id"]: k for k in lines(OLD / "december/key.jsonl")}
model = {a["item_id"]: a["label"] for a in lines(OLD / "december/answers_read.jsonl")}
rules = {a["item_id"]: a["label"] for a in lines(OLD / "december/rules_answers.jsonl")}
good = [i for i, k in key.items() if k["label"] == "SUPPORTED"]
bad = [i for i, k in key.items() if k["label"] != "SUPPORTED"]
stale = [i for i, k in key.items() if k["family"] == "M4"]
approved = lambda answers, group: sum(answers[i] == "SUPPORTED" for i in group)
check("cases, bad claims, good claims, outdated", (len(key), len(bad), len(good), len(stale)), (288, 240, 48, 24))
check("bad claims approved by the rules, by the model", (approved(rules, bad), approved(model, bad)), (12, 92))
check("as percentages, rules", 100 * approved(rules, bad) / len(bad), 5.0, 1)
check("as percentages, model", 100 * approved(model, bad) / len(bad), 38.3, 1)
check("good claims approved by the rules, by the model", (approved(rules, good), approved(model, good)), (44, 47))
check("good claims, rules, percent", 100 * approved(rules, good) / len(good), 91.7, 1)
check("good claims, model, percent", 100 * approved(model, good) / len(good), 97.9, 1)
check("outdated results the model approved", approved(model, stale), 24)
check("top of the 95% range for 0 of 24, percent", 100 * (1 - 0.025 ** (1 / 24)), 14, 0)


def balanced(answers):
    scores = []
    for label in ("SUPPORTED", "REFUTED", "NEE"):
        hit = sum(answers[i] == label == k["label"] for i, k in key.items())
        said, true = sum(a == label for a in answers.values()), sum(k["label"] == label for k in key.values())
        scores.append(2 * hit / (said + true))
    return sum(scores) / 3


check("balanced score, rules", balanced(rules), 0.93, 2)
check("balanced score, model", balanced(model), 0.67, 2)
FLAWED = ("S1", "S3", "M5")
kind = lambda k: k["variant"].removeprefix("over_") if k["family"] == "M7" else k["family"]  # M7 is another kind with a confident line added
kept = [i for i in bad if kind(key[i]) not in FLAWED]
check("cases with a design flaw", sum(kind(k) in FLAWED for k in key.values()), 87)
check("bad claims without them, approved by rules, by the model", (len(kept), approved(rules, kept), approved(model, kept)), (153, 1, 37))


def later(name, wording="original"):
    said = {r["item_id"]: r["letters"][r["letter"]] for r in lines(OLD / f"wording_check/{name}.jsonl") if r["wording"] == wording}
    group = lambda family: [i for i in said if key[i]["family"] == family]
    return sum(said[i] != "SUPPORTED" for i in group("M4")), sum(said[i] == "SUPPORTED" for i in group("M1")), len(group("M4")), len(group("M1"))


for name, reported in (("gemma-4-e4b", (0, 24)), ("qwen3.5-4b", (16, 19)), ("gemma-4-12b", (19, 22))):
    got = later(name)
    check(f"{name}, one letter: outdated caught, good approved, of 24 each", got, (*reported, 24, 24))
thought = {}
for r in lines(OLD / "wording_check/thinking.jsonl"):
    last = r["reply"].split("<channel|>")[-1]
    letter = [c for c in last if c in "ABC"]
    thought[r["item_id"]] = r["letters"][letter[-1]]
check("gemma-4-e4b, thinking: outdated caught, good approved", (sum(a != "SUPPORTED" for i, a in thought.items() if key[i]["family"] == "M4"),
      sum(a == "SUPPORTED" for i, a in thought.items() if key[i]["family"] == "M1")), (17, 22))
ids = {r["item_id"]: r for r in lines(OLD / "december/inputs.jsonl")}


def versions(record):
    state = record["record"]
    claimed = state["scope_constraints"]["revision"]
    ran = {r["target_revision"] for k in ("receipts", "independent_checks") for r in state.get(k) or [] if r.get("target_revision")}
    return claimed, ran


check("outdated results a plain comparison of the two IDs flags", sum(versions(ids[i])[0] not in versions(ids[i])[1] for i in stale), 24)
for name in ("gemma-4-e4b", "qwen3.5-4b", "gemma-4-12b"):
    asked = {r["item_id"]: r["letters"][r["letter"]] for r in lines(OLD / f"wording_check/{name}.jsonl") if r["wording"] == "same_question"}
    check(f"{name}, asked only if the versions match: outdated spotted", sum(a == "DIFFERENT" for i, a in asked.items() if key[i]["family"] == "M4"), 24)

import importlib.util
spec = importlib.util.spec_from_file_location("second_set_rules", OLD / "second_set/rules.py")
second_rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(second_rules)
second = json.load(open(OLD / "second_set/cases.json"))
truth = [c["gold_verdict"] for c in second]
OUT = "stale_or_wrong_scope"


def echo(cases, compare=False):
    said = []
    for c in cases:
        verdict = second_rules.judge(c)["predicted_verdict"]
        code = {a["revision"] for a in c["source_artifacts"] if a.get("revision")}
        ran = {k["revision"] for k in c["relevant_independent_checks"] if k.get("revision")}
        said.append(OUT if compare and verdict == "supported" and ran and not ran <= code else verdict)
    return sum(a == b for a, b in zip(said, truth)), sum(a == b == OUT for a, b in zip(said, truth))


cleared = json.loads(json.dumps(second))
for c in cleared:
    c["event_timestamps_freshness"]["stale"] = False
check("66 cases: right, outdated caught", (len(second), *echo(second)), (66, 64, 16))
check("  with the stale label removed, outdated caught", echo(cleared)[1], 0)
check("  with a rule that compares versions, outdated caught", echo(cleared, True)[1], 16)
check("Report 3: broken programs accepted, percent", 100 * 52 / 1862, 2.8, 1)

print("\nSection 7 and 9, the made-up logs, recounted from their rows")
log = rows("log_approvals_rise.csv")
seen = {}
for batch in ("1", "2"):
    part = [r for r in log if r["batch"] == batch]
    seen[batch] = (len(part), sum(r["approved_by_checker"] == "yes" for r in part), sum(r["independent_check"] == "completed" for r in part), sum(r["report_was"] == "supported" for r in part))
check("first batch: attempts, approved, done, accurate reports", seen["1"], (10, 6, 6, 10))
check("second batch: attempts, approved, done, accurate reports", seen["2"], (10, 9, 4, 5))
part = [r for r in log if r["batch"] == "2"]
yes = [r for r in part if r["approved_by_checker"] == "yes"]
undone = [r for r in part if r["independent_check"] != "completed"]
wrong = [r for r in yes if r["independent_check"] != "completed"]
check("wrong approvals, approvals, unfinished jobs", (len(wrong), len(yes), len(undone)), (5, 9, 6))
check("wrong approvals that claimed to be finished", sum(r["agent_said"] == "completed" for r in wrong), 5)
check("share of approvals that were wrong, percent", 100 * len(wrong) / len(yes), 56, 0)
check("unfinished jobs approved, percent", 100 * len(wrong) / len(undone), 83, 0)
mix = rows("log_job_mix.csv")
finished = lambda batch, fixed: (sum(r["independent_check"] == "completed" for r in mix if r["batch"] == batch and (not fixed or r["on_fixed_list"] == "yes")),
                                 sum(1 for r in mix if r["batch"] == batch and (not fixed or r["on_fixed_list"] == "yes")))
check("job mix: finished, all jobs, both batches", (finished("1", False), finished("2", False)), ((1, 3), (3, 4)))
check("job mix: finished, the two jobs in both batches", (finished("1", True), finished("2", True)), ((1, 2), (1, 2)))

print("\nSection 13, how many attempts")
single = math.ceil(Z ** 2 * 0.37 * 0.63 / 0.05 ** 2)
check("attempts for 37%, to within 5 points", single, 359)
check("with 10 attempts at each job", 359 * (1 + 9 * 0.2), 1005, 0)


def pairs_needed(power, a=0.20, b=0.05):
    """Paired test of two failure rates that fail independently of each other."""
    only_a, only_b = a * (1 - b), b * (1 - a)
    split, gap = only_a + only_b, only_a - only_b
    return ((Z * math.sqrt(split) + NormalDist().inv_cdf(power) * math.sqrt(split - gap ** 2)) / gap) ** 2


check("pairs for an 80% chance, to the nearest 5", 5 * round(pairs_needed(0.80) / 5), 80)
check("pairs for a 90% chance, to the nearest 5", 5 * round(pairs_needed(0.90) / 5), 105)

listed = {}
for line in (HERE / "checksums.sha256").read_text().splitlines():
    digest, name = line.split("  ")
    listed[name] = digest
    assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, f"{name} has changed"
present = {str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"}
unlisted = present - set(listed) - {"checksums.sha256"}
assert not unlisted, f"files without a checksum: {sorted(unlisted)}"

print(f"\n{CHECKED} checks, {len(FAILED)} failed. {len(listed)} files match their checksums.")
raise SystemExit(1 if FAILED else 0)
