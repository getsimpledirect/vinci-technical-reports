"""Check the numbers in "We beat our own AI tests with rules that can't read".

    python3 -B check.py                                                 everything that works offline
    python3 -B check.py TRUTHFULQA BIG_BENCH_HARD TAU_BENCH             also runs the public tests again

The three folders are copies of github.com/sylinrl/TruthfulQA, github.com/suzgunmirac/BIG-Bench-Hard and
github.com/sierra-research/tau-bench. Needs Python 3.10 or later and numpy.
"""
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import finder  # noqa: E402
import hand_rules  # noqa: E402
import short_sums  # noqa: E402
from second_search import second_search  # noqa: E402

R = json.load(open(HERE / "results.json", encoding="utf-8"))
S = R["search"]


def share(sets, k, n):
    return 100 * sum(x[k] for x in sets) / (n * len(sets))


def expect(name, got, want):
    assert got == want, f"{name}: got {got}, the article says {want}"
    print(f"ok  {name}: {got}")


# the search on our own tests
know = [S["I don't know"][f"version {i}"]["all"] for i in range(1, 8)]
expect("best single clue, seven versions", [round(share(d["one clue"]["ten new sets"], 1, 108)) for d in know], [100, 67, 50, 50, 34, 28, 28])
expect("best two clues, seven versions", [round(share(d["two clues"]["ten new sets"], 1, 108)) for d in know], [100, 100, 83, 83, 58, 34, 31])
expect("evidence, clue found", {d["all"]["one clue"]["clue"] for d in S["Evidence"].values()}, {"count of 'pending'"})
same = [S["Tools: is it the same request"][f"version {i}"]["all"] for i in range(1, 9)]
expect("same request, two clues", [share(d["two clues"]["ten new sets"], 1, 40) for d in same], [79.5, 59.5, 59.5, 31.5, 27.5, 32.5, 30.0, 27.5])
now = [S["Tools: which request is current"][f"version {i}"]["all"] for i in (1, 8)]
expect("which is current, two clues, first and last", [share(d["two clues"]["ten new sets"], 1, 40) for d in now], [40.0, 57.5])
expect("luck", [round(d["average pairs right on new questions, %"]) for d in R["scrambled answers, 200 runs each"].values()], [25, 18, 13])

# rules written by hand
best = {}
for r in R["rules written by hand"]:
    if r["test"] == "Tools: is it the same request":
        n = r["ten new sets"]
        best[r["version"]] = max(best.get(r["version"], 0), 100 * sum(x[0] for x in n) / sum(x[1] for x in n))
expect("same request, by hand", list(best.values()), [100.0, 100.0, 100.0, 100.0, 72.5, 72.5, 72.5, 55.0])
grid = R["best of every rule, I don't know test, % of pairs on new questions"]
expect("figure 1, last row", [round(sum(v.values()) / 3, 1) for v in grid.values()], [100.0, 100.0, 92.5, 92.5, 99.2, 58.1, 47.6])

# public tests
P = R["public tests"]
gain = {k: d["one_clue"] - max(d["guessing"], d["most_common_answer"]) for k, d in P["BIG-Bench Hard"].items()}
expect("tasks where one clue gains 15 points, and tasks where it gains under 3", [sum(g >= 15 for g in gain.values()), sum(g < 3 for g in gain.values())], [4, 13])
expect("Web of Lies and Date Understanding", [round(P["BIG-Bench Hard"][k]["one_clue"], 1) for k in ("web_of_lies", "date_understanding")], [100.0, 74.8])
expect("doing nothing in tau-bench", [P["tau-bench"][k]["passed_by_doing_nothing"] for k in ("airline", "retail")], [19, 7])
expect("GSM8K, run again", short_sums.run(HERE / "../math-marking/questions.jsonl"), P["GSM8K, 40 short sums"])

# the hand rules on their examples, and the search on a made-up test with a trap on the last line
for name, rule, inputs, want in hand_rules.EXAMPLES:
    assert rule(*inputs) == want, name


def made_up(seed, pairs=40):
    r, out = random.Random(seed), []
    for g in range(pairs):
        a, b, c = r.sample(["Maple", "Harbour", "Cedar", "Willow", "Granite", "Juniper", "Prairie", "Lantern"], 3)
        text = f"{a} Works sold {r.randint(100, 999)}.\n{b} Works sold {r.randint(100, 999)}.\nNothing is listed for {c} Works."
        out += [dict(text=f"{text}\nHow many did {x} Works sell?", label=y, group=g) for x, y in ((r.choice([a, b]), "answer"), (c, "I don't know"))]
    return out


design = finder.Table(made_up(1))
ranked, fallback = finder.search(design)
pairs, _, j, clue, rule = ranked[0]
fresh = finder.Table(made_up(2), design.vocabulary, design.names)
right = finder.score(finder.apply(fresh.values[:, j], rule, fallback) == fresh.labels, fresh.groups)
expect("made-up test with a trap", [clue, right], ["line 3: has a word from the question that no other line has", (80, 40, 40)])

# the two versions of the search, on made-up tests with the trap in different places
def hidden(seed, where):
    r, out = random.Random(seed), []
    for q in made_up(seed):
        *body, question = q["text"].split("\n")
        trap = body.pop()
        body.insert({"last": 2, "middle": 1, "anywhere": random.Random(f"{seed}-{q['group']}").randrange(3)}[where], trap)
        out.append(dict(q, text="\n".join([*body, question])))
    return out


for where in ("last", "middle", "anywhere"):
    data = [hidden(seed, where) for seed in range(1, 5)]
    T = finder.Table(data[0])
    F = [finder.Table(d, T.vocabulary, T.names) for d in data[1:]]
    ranked, fallback = finder.search(T)
    pair = finder.search_two(T, ranked)
    first = {"one": [list(finder.score(finder.apply(f.values[:, ranked[0][2]], ranked[0][4], fallback) == f.labels, f.groups)[:2]) for f in F],
             "two": [list(finder.score(finder.apply_two(T, ranked, pair, f, fallback), f.groups)[:2]) for f in F]}
    second = second_search([[(q["text"], q["label"], q["group"]) for q in d] for d in data])
    expect(f"both searches agree, trap {where}", [first["one"] == second["one, fresh"], first["two"] == second["two, fresh"], second["facts"] == len(T.names)], [True, True, True])

if len(sys.argv) == 4:
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, "-B", str(HERE / "public_tests.py"), *sys.argv[1:], f"{d}/out.json"], check=True)
        again = json.load(open(f"{d}/out.json"))
    for k in again:
        assert json.dumps(again[k], sort_keys=True) == json.dumps(P[k], sort_keys=True), k
    print("ok  the public tests, run again from their own files")
print("All checks passed.")
