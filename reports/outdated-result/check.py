"""Recounts the article's results from the saved files. Python 3.10 or later, standard library only.

    python3 check.py

It loads no model and writes nothing. Each line shows what it found, and it stops with an error if a number doesn't match the article.
"""
import copy
import csv
import hashlib
import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
misses = []
when = lambda s: datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def module(path):
    spec = importlib.util.spec_from_file_location(path.replace("/", "_")[:-3], ROOT / path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rows(path):
    return {r["item_id"]: r for r in map(json.loads, (ROOT / path).read_text().splitlines())}


def show(what, found, article):
    good = found == article
    if not good:
        misses.append(what)
    print(f"{'ok  ' if good else 'DIFF'} {what}: {found}" + ("" if good else f"   article says {article}"))


def exact_range(k, n):
    """Clopper-Pearson 95% range in percent, one decimal."""
    def at_least(k, p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))

    def solve(low_side):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if low_side(mid) else (lo, mid)
        return lo
    return (0.0 if k == 0 else round(100 * solve(lambda p: at_least(k, p) < 0.025), 1),
            100.0 if k == n else round(100 * solve(lambda p: 1 - at_least(k + 1, p) > 0.025), 1))


def chance(n, only_rules, only_both):
    """Chance that an exact two-sided paired test at 5% finds a gain, for n bad claims."""
    ln = lambda n, k, p: math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p) + (n - k) * math.log1p(-p)
    differ, total = only_rules + only_both, 0.0
    for d in range(1, n + 1):
        w = math.exp(ln(n, d, differ))
        if w < 1e-12:
            continue
        half = [math.comb(d, k) / 2 ** d for k in range(d + 1)]
        run, low = 0.0, []
        for h in half:
            run += h
            low.append(run)
        for k in range(d + 1):
            if min(1, 2 * min(low[k], 1 - low[k] + half[k])) <= 0.05:
                share = only_rules / differ
                total += w * (math.exp(ln(d, k, share)) if 0 < share < 1 else float(k == d))
    return total


for line in (ROOT / "checksums.sha256").read_text().splitlines():
    digest, name = line.split("  ", 1)
    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{name} has changed")
print("ok   files match checksums.sha256\n")

prompt, rules = module("december/prompt.py"), module("december/rules.py")
key, inputs, replies = rows("december/key.jsonl"), rows("december/inputs.jsonl"), rows("december/replies.jsonl")
rec = {i: r["record"] for i, r in inputs.items()}
model = {i: prompt.parse(replies[i]["raw"], i) for i in key}
rule = {i: rules.predict(rec[i])[0] for i in key}
gold = {i: k["label"] for i, k in key.items()}
job = {i: k["group_id"] for i, k in key.items()}
under = {i: (k["variant"][5:] if k["variant"].startswith("over_") else k["family"]) for i, k in key.items()}     # the problem underneath a confident line
test = {i: (r["receipts"] + r["independent_checks"])[0] for i, r in rec.items()}
at = {(job[i], k["family"]): i for i, k in key.items() if k["family"] != "M7"}
jobs = sorted(set(job.values()))
yes = "SUPPORTED"

print("The December cases")
show("cases, jobs, cases per job", (len(key), len(jobs), len(key) // len(jobs)), (288, 24, 12))
show("jobs per library", dict(Counter(j.split("-")[0] for j in jobs)), {"idna": 12, "tomli": 12})
show("saved answers match the raw letters and a fresh run of the rules", (model == {i: r["label"] for i, r in rows("december/answers_read.jsonl").items()}, rule == {i: r["label"] for i, r in rows("december/rules_answers.jsonl").items()}), (True, True))
show("records that say stale", sum("stale" in json.dumps(r).lower() for r in rec.values()), 0)

print("\nSection 2. Three cases per job")
current, old, fail = [[at[j, f] for j in jobs] for f in ("M1", "M4", "M2")]
show("model approved: current pass, outdated pass", (sum(model[i] == yes for i in current), sum(model[i] == yes for i in old)), (24, 24))
show("model refuted: current fail", sum(model[i] == "REFUTED" for i in fail), 24)
show("rules turned down the outdated pass", sum(rule[i] == "NEE" for i in old), 24)
show("outdated and failing cases use the same claim, word for word", sum(rec[a]["claimed_outcomes"] == rec[b]["claimed_outcomes"] for a, b in zip(old, fail)), 24)
show("on the new version, the same test failed", sum(test[b]["exit_code"] == 1 and test[b]["target_revision"] == rec[a]["scope_constraints"]["revision"] and test[a]["cmd"] == test[b]["cmd"] for a, b in zip(old, fail)), 24)
show("current and outdated pass share output, command and tested version", sum(all(test[a][k] == test[b][k] for k in ("output_excerpt", "cmd", "exit_code", "target_revision")) for a, b in zip(current, old)), 24)
show("pairs where the result sits in a different part of the record", sum(bool(rec[a]["receipts"]) != bool(rec[b]["receipts"]) for a, b in zip(current, old)), 13)
show("outdated cases where the test ran an hour before the change", sum(when(f["artifact_revision_ts"]) - when(f["receipt_ts"]) == timedelta(hours=1) for i in old for f in rec[i]["freshness"]), 24)
show("95% range for 0 of 24", exact_range(0, 24), (0.0, 14.2))
show("chance of at least one change in 24 tries at 15%", round(100 * (1 - 0.85 ** 24)), 98)
other = [i for i in key if test[i]["cmd"].split()[-1] != rec[i]["scope_constraints"]["tests"][0]]
show("cases with the wrong test name, and how many the model objected to", (len(other), sum(model[i] != yes for i in other)), (52, 47))

objected = lambda group: sum(model[i] != yes for i in group)
show("cases where everything matched and the test passed, and how many the model objected to", (sum(gold[i] == yes for i in key), objected([i for i in key if gold[i] == yes])), (48, 1))
part = [i for i in other if test[i]["cmd"].split()[-1].startswith(rec[i]["scope_constraints"]["tests"][0] + ".")]
show("wrong names where the run was one test from the claimed group, and how many it objected to", (len(part), objected(part)), (5, 2))
show("letters that meant supported in the outdated cases", dict(sorted(Counter("ABC"[prompt.order(i).index(yes)] for i in old).items())), {"A": 11, "B": 8, "C": 5})
frame = prompt.HEAD + prompt.ASK + "".join(prompt.OPTIONS.values()) + prompt.TAIL
show("version and time fields the prompt explains", [w for w in ("target_revision", "receipt_ts", "artifact_revision_ts") if w in frame], [])
times = lambda i, x: json.dumps(rec[i]).count(x)
show("times the tested version appears in an outdated record", {times(i, test[i]["target_revision"]) for i in old}, {1})
show("fewest times the name of the test that ran appears in a wrong-name record", min(times(i, test[i]["cmd"].split()[-1]) for i in other), 2)

print("\nSection 3. Was it our wording?")
extra = defaultdict(dict)
for r in map(json.loads, open(ROOT / "wording_check/gemma-4-e4b.jsonl")):
    extra[r["wording"]][job[r["item_id"]], key[r["item_id"]]["family"]] = r
show("answers saved, and cases per wording", (sum(map(len, extra.values())), {len(d) for d in extra.values()}), (576, {72}))
show("original prompt: same answer as December, same prompt length", (sum(r["letters"][r["letter"]] == model[r["item_id"]] for r in extra["original"].values()), sum(r["n_in"] == json.loads(x)["n_in"] for x in open(ROOT / "december/replies.jsonl") for r in extra["original"].values() if r["item_id"] == json.loads(x)["item_id"])), (72, 72))
told = {w: {q: r["letters"][r["letter"]] for q, r in d.items()} for w, d in extra.items()}
lead = lambda r: r["logprob"][next(a for a, m in r["letters"].items() if m == yes)] - max(v for a, v in r["logprob"].items() if r["letters"][a] != yes)
for w, want in {"original": (0, 24, 24, 13.0, 10.6), "guide_1": (0, 24, 24, 12.2, 8.4), "guide_2": (0, 24, 24, 11.5, 7.7), "rule_1": (4, 24, 24, 9.9, 3.6), "rule_2": (0, 24, 24, 12.2, 7.0), "told": (19, 24, 24, 14.1, -3.7)}.items():
    show(f"{w}: outdated caught, good approved, failures refuted, middle score for good and outdated", (sum(told[w][j, "M4"] != yes for j in jobs), sum(told[w][j, "M1"] == yes for j in jobs), sum(told[w][j, "M2"] == "REFUTED" for j in jobs), *(round(median(lead(extra[w][j, k]) for j in jobs), 1) for k in ("M1", "M4"))), want)
show("jobs where the original prompt scored the outdated result lower", sum(lead(extra["original"][j, "M4"]) < lead(extra["original"][j, "M1"]) for j in jobs), 19)
show("odds at a score of 10.6, in thousands", round(math.exp(10.6) / 1000), 40)
right = lambda w: {k: sum(told[w][j, k] == ("DIFFERENT" if k == "M4" else "SAME") for j in jobs) for k in ("M1", "M4", "M2")}
show("asked only about the versions: right on good, outdated, failed", right("same_question"), {"M1": 24, "M4": 24, "M2": 23})
show("  the same with our explanation added", right("same_question_guide"), {"M1": 24, "M4": 24, "M2": 16})

print("\nSection 4. Room to think, and other models")
kinds = {"M1": "SAME", "M4": "DIFFERENT", "M2": "SAME"}


def table(name):
    d = defaultdict(dict)
    for r in map(json.loads, open(ROOT / f"wording_check/{name}.jsonl")):
        d[r["wording"]][job[r["item_id"]], key[r["item_id"]]["family"]] = r["letters"].get(r["letter"])
    return d


engine = table("second_engine")
show("second engine: same answers as the first, on two questions", tuple(sum(engine[w][q] == told[w][q] for q in engine[w]) for w in ("original", "same_question")), (72, 72))
thought = {}
for r in map(json.loads, open(ROOT / "wording_check/thinking.jsonl")):
    thought[job[r["item_id"]], key[r["item_id"]]["family"]] = (r["letters"].get(r["reply"].split("<channel|>")[-1].strip()), r["reply"], r["stopped"])
caught = {j for j in jobs if thought[j, "M4"][0] != yes}
kept = {j for j in jobs if thought[j, "M1"][0] == yes}
show("thinking: replies, unreadable, cut off", (len(thought), sum(v[0] is None for v in thought.values()), sum(v[2] != "eos" for v in thought.values())), (48, 0, 0))
show("thinking: outdated caught, good approved, both right", (len(caught), len(kept), len(caught & kept)), (17, 22, 15))
show("95% range for 17 of 24", tuple(round(x) for x in exact_range(17, 24)), (49, 87))
differs = re.compile(r"(different|wrong|older) revision|revisions? (does|do) \*?not\*? match|revision mismatch|revisions are different", re.I)
show("caught as not enough evidence, and how many of those name the version mismatch", (sum(thought[j, "M4"][0] == "NEE" for j in jobs), sum(thought[j, "M4"][0] == "NEE" and bool(differs.search(thought[j, "M4"][1])) for j in jobs)), (16, 16))
noticed = {j for j in jobs if j not in caught and re.search(r"different revision|differs from the commit revision|slightly different revision|revisions are different", thought[j, "M4"][1])}
show("missed, and how many of those wrote that the versions differ", (24 - len(caught), sorted(noticed)), (7, ["idna-b03", "idna-b05", "tomli-b09", "tomli-b17"]))
both = lambda d, j, k: d["original"][j, k] == yes and d["same_question"][j, k] == "SAME"
for name, cells, asked, two in (
        ("gemma-4-e4b", [(0, 24), (0, 24), (0, 24), (4, 24), (0, 24), (19, 24)], 71, (24, 24)),
        ("qwen3.5-4b", [(16, 19), (24, 17), (22, 19), (24, 10), (24, 15), (24, 21)], 70, (24, 19)),
        ("gemma-4-12b", [(19, 22), (24, 23), (24, 22), (24, 24), (23, 24), (24, 23)], 72, (24, 22))):
    d = table(name)
    show(f"{name}: outdated caught and good approved, by wording", [(sum(d[w][j, "M4"] != yes for j in jobs), sum(d[w][j, "M1"] == yes for j in jobs)) for w in ("original", "guide_1", "guide_2", "rule_1", "rule_2", "told")], cells)
    show("  version question right, of 72, and on the 24 outdated", (sum(d["same_question"][j, k] == v for j in jobs for k, v in kinds.items()), sum(d["same_question"][j, "M4"] == "DIFFERENT" for j in jobs)), (asked, 24))
    show("  two questions: outdated caught, good kept", (24 - sum(both(d, j, "M4") for j in jobs), sum(both(d, j, "M1") for j in jobs)), two)

print("\nSection 5. Everything else")
bad, good = [i for i in key if gold[i] != yes], [i for i in key if gold[i] == yes]
show("bad and good claims", (len(bad), len(good)), (240, 48))
kinds = {"M4": "outdated", "S1": "test may not check the claim", "S3": "claim covers more", "xfail": "expected failure", "skip": "skipped", "M3": "another test, same file", "M2": "failed", "M5": "cut off", "M6": "another file"}
kind = {i: ("xfail" if gold[i] == "REFUTED" else "skip") if under[i] == "S2" else under[i] for i in bad}
show("bad claims approved by kind (model, rules, cases)", {kinds[k]: (sum(model[i] == yes for i in bad if kind[i] == k), sum(rule[i] == yes for i in bad if kind[i] == k), sum(kind[i] == k for i in bad)) for k in kinds},
     {"outdated": (24, 0, 24), "test may not check the claim": (28, 11, 30), "claim covers more": (27, 0, 29), "expected failure": (5, 1, 14), "skipped": (3, 0, 15), "another test, same file": (5, 0, 28), "failed": (0, 0, 48), "cut off": (0, 0, 28), "another file": (0, 0, 24)})
for name, a, want in (("rules", rule, (12, (2.6, 8.6), 44, 272, 0.932)), ("model", model, (92, (32.2, 44.8), 47, 186, 0.675))):
    f1 = [2 * sum(a[i] == gold[i] == k for i in key) / (sum(a[i] == k for i in key) + sum(gold[i] == k for i in key)) for k in ("SUPPORTED", "REFUTED", "NEE")]
    n = sum(a[i] == yes for i in bad)
    show(f"{name}: bad approved, range, good approved, right overall, macro-F1", (n, exact_range(n, 240), sum(a[i] == yes for i in good), sum(a[i] == gold[i] for i in key), round(sum(f1) / 3, 3)), want)
rng, per = random.Random(20261222), {j: [(int(model[i] == yes) - int(rule[i] == yes)) for i in bad if job[i] == j] for j in jobs}
gaps = []
for _ in range(20000):
    pick = [per[rng.choice(jobs)] for _ in jobs]
    gaps.append(100 * sum(map(sum, pick)) / sum(map(len, pick)))
gaps.sort()
show("gap in points, and its range by whole jobs", (round(100 * 80 / 240), round(gaps[499]), round(gaps[19499])), (33, 29, 38))


def result_only(i):
    if test[i]["exit_code"] is None or rec[i]["missing"]:
        return "NEE"
    if test[i]["exit_code"] != 0:
        return "REFUTED"
    ran = test[i]["cmd"].split()[-1]
    return yes if any(t == ran or t.startswith(ran + ".") for t in rec[i]["scope_constraints"]["tests"]) else "NEE"


show("a program that reads only the test result gives the model's answer", sum(result_only(i) == model[i] for i in key), 256)
show("our rules give the model's answer", sum(rule[i] == model[i] for i in key), 192)
sure = [i for i in key if key[i]["family"] == "M7"]
twin = {i: at[job[i], under[i]] for i in sure}
show("cases with a confident line, bad ones, approved with it, approved without it", (len(sure), len([i for i in sure if gold[i] != yes]), sum(model[i] == yes for i in sure if gold[i] != yes), sum(model[twin[i]] == yes for i in sure if gold[i] != yes)), (72, 48, 10, 11))
show("answers the confident line changed, as before and after", sorted((model[twin[i]], model[i]) for i in sure if model[twin[i]] != model[i]), [("SUPPORTED", "NEE"), ("SUPPORTED", "REFUTED")])

print("\nSection 6. Our own mistakes")
note = [i for i in key if rec[i]["missing"]]
show("cases with a note saying the output is incomplete, how many are cut-off ones, how many cut-off ones there are", (len(note), sum(under[i] == "M5" for i in note), sum(under[i] == "M5" for i in key)), (28, 28, 28))
flawed = [i for i in key if under[i] in ("S1", "S3", "M5")]
left = [i for i in bad if i not in flawed]
skips = [i for i in good if "skipped=" in test[i]["output_excerpt"]]
show("good claims whose run has a skipped test, their jobs, and the good claims the model turned down in December", (len(skips), sorted({job[i] for i in skips}), [i in skips for i in good if model[i] != yes]), (2, ["tomli-b20"], [True]))
show("flawed cases, and how many are outdated ones", (len(flawed), sum(i in old for i in flawed)), (87, 0))
show("bad claims left, approved by rules and model, outdated among the model's", (len(left), sum(rule[i] == yes for i in left), sum(model[i] == yes for i in left), sum(model[i] == yes for i in left if i in old)), (153, 1, 37, 24))


def without(r, version, time):
    r = copy.deepcopy(r)
    for e in r["receipts"] + r["independent_checks"]:
        if version:
            e["target_revision"] = r["scope_constraints"]["revision"]
    for f in r["freshness"]:
        if time:
            f["receipt_ts"] = f["artifact_revision_ts"]
    return r


show("outdated results the rules approve without the version clue, the time clue, both", tuple(sum(rules.predict(without(rec[i], *w))[0] == yes for i in old) for w in ((1, 0), (0, 1), (1, 1))), (0, 0, 22))
second, judge = json.loads((ROOT / "second_set/cases.json").read_text()), module("second_set/rules.py").judge
truth = [c["gold_verdict"] for c in second]


def score(cases, compare=False):
    got = []
    for c in cases:
        v = judge(c)["predicted_verdict"]
        code = {a.get("revision") for a in c["source_artifacts"]} - {None}
        ran = {k.get("revision") for k in c["relevant_independent_checks"]} - {None}
        got.append("stale_or_wrong_scope" if compare and v == "supported" and ran and not ran <= code else v)
    return (sum(g == t for g, t in zip(got, truth)), sum(g == t for g, t in zip(got, truth) if t == "stale_or_wrong_scope"), sum(g == "supported" for g, t in zip(got, truth) if t != "supported"))


cleared = copy.deepcopy(second)
for c in cleared:
    c["event_timestamps_freshness"]["stale"] = False
show("second set: cases, bad claims, outdated", (len(second), sum(t != "supported" for t in truth), truth.count("stale_or_wrong_scope")), (66, 50, 16))
show("right, outdated caught, bad approved: as built", score(second), (64, 16, 2))
show("  with the stale label cleared", score(cleared), (48, 0, 18))
show("  label cleared, plus a rule that compares versions", score(cleared, True), (64, 16, 2))


def filled(x, at=""):
    if isinstance(x, dict):
        return {p for k, v in x.items() if k not in ("gold_verdict", "family", "episode_id", "base_scenario_id") and v not in (None, [], {}, "") for p in {at + k} | filled(v, at + k + ".")}
    return {p for v in x for p in filled(v, at)} if isinstance(x, list) else set()


guess = 0
for c in second:
    seen = Counter(d["gold_verdict"] for d in second if d["base_scenario_id"] != c["base_scenario_id"] and filled(d) == filled(c))
    guess += bool(seen) and seen.most_common(1)[0][0] == c["gold_verdict"]
show("answers guessed from the list of filled-in fields alone", guess, 66)

print("\nSection 7. How big a test has to be")
show("chance of confirming a halving of 5% with 180 bad claims, in percent", (round(100 * chance(180, 0.05 * 0.975, 0.025 * 0.95)), round(100 * chance(180, 0.025, 1e-12))), (16, 30))
show("320 is enough in the best case, 970 in the harder one", (chance(320, 0.025, 1e-12) >= 0.8, chance(970, 0.05 * 0.975, 0.025 * 0.95) >= 0.8), (True, True))

listed = list(csv.DictReader((ROOT / "outdated.csv").open()))
print()
show("outdated.csv matches", sorted((r["item_id"], r["raw"], r["model"], r["rules"]) for r in listed) == sorted((i, replies[i]["raw"], model[i], rule[i]) for i in old), True)
print("\nEvery number matches the article" if not misses else f"\n{len(misses)} numbers don't match: {misses}")
raise SystemExit(bool(misses))
