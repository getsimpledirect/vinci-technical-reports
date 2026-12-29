"""Rebuild the numbers in "The same AI scored 76% or 62%. We only changed the examples."

    python3 -B check.py            compare with results.json
    python3 -B check.py --write    write results.json again

Needs Python 3.10 or later and numpy. It also reads ../same-seed and ../output-limit, so run it inside a copy of the
whole repository. It takes about a minute.
"""
import csv
import gzip
import json
import random
import re
import sys
from collections import Counter
from decimal import Decimal, InvalidOperation
from itertools import combinations
from math import ceil, comb, log, sqrt
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODELS = {"g41": "Granite 4.1 8B", "g30": "Granite 4.1 30B", "g42": "Granite 4.2 8B", "q38": "Qwen3.8-27B"}
RUNS, EARLIER, N = list(range(101, 125)), [1234, 5678, 9012], 1319
# correct answers per run, 101 to 124, as recorded in November
RECORDED = {
    "g30": [1190, 1189, 1192, 1197, 1190, 1182, 1195, 1183, 1188, 1179, 1184, 1181, 1182, 1189, 1188, 1188, 1176, 1185, 1192, 1183, 1188, 1179, 1192, 1176],
    "q38": [949, 920, 948, 907, 925, 929, 913, 901, 927, 931, 918, 934, 913, 916, 921, 934, 937, 928, 921, 926, 926, 907, 916, 911],
    "g41": [1179, 1191, 1183, 1188, 1177, 1172, 1184, 1183, 1176, 1189, 1185, 1180, 1174, 1179, 1177, 1178, 1174, 1185, 1181, 1187, 1189, 1187, 1176, 1172],
    "g42": [1081, 1085, 1084, 1090, 1095, 1079, 1090, 1122, 1101, 1092, 1110, 1086, 1092, 1099, 1089, 1099, 1088, 1097, 1079, 1085, 1087, 1074, 1078, 1093]}


def lines(path):
    with (gzip.open(path, "rt", encoding="utf-8") if path.suffix == ".gz" else open(path, encoding="utf-8")) as f:
        return [json.loads(x) for x in f]


QUESTIONS = {q["doc"]: q for q in lines(HERE / "../same-seed/questions.jsonl")}
PRACTICE = lines(HERE / "practice.jsonl.gz")
ANSWER_LENGTH = np.array([len(p["answer"]) for p in PRACTICE])
QUESTION_LENGTH = np.array([len(p["question"]) for p in PRACTICE])
STEPS = np.array([p["answer"].count("\n") for p in PRACTICE])


# ---------- the prompts ----------
def draw(run):
    """The five practice problems each question got. The run number is the starting point."""
    r = random.Random(run)
    return [r.sample(range(len(PRACTICE)), 5) for _ in range(N)]


def prompt(five, question):
    shown = "".join(f"Question: {PRACTICE[i]['question']}\nAnswer: {PRACTICE[i]['answer']}\n\n" for i in five)
    return shown + f"Question: {question}\nAnswer:"


# ---------- the marks ----------
AFTER_HASH = re.compile(r"#### (\-?[0-9\.\,]+)")
AFTER_HASH_LOOSE = re.compile(r"####\s*\**\s*\\?\$?\s*(-?\s?\\?\$?\s?\d[\d,]*(?:\.\d+)?|-?\.\d+)")
NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?|-?\.\d+")


def tidy(s):
    return re.sub(r"\.$", "", s.replace(",", "").replace("$", ""))


def number(s):
    try:
        return Decimal(re.sub(r"[\s,$\\]", "", s))
    except InvalidOperation:
        return None


def standard(text, key):
    m = AFTER_HASH.search(text)
    return bool(m) and tidy(m[1]) == tidy(key)


def softer(text, key):
    """Right or wrong, and whether there was a number after the hash marks."""
    m = AFTER_HASH_LOOSE.search(text)
    found = NUMBER.findall(text)
    value = number(m[1]) if m else number(found[-1]) if found else None
    return value is not None and value == number(key), bool(m)


# ---------- measuring ----------
W = np.array([np.bincount(r, minlength=N) for r in np.random.default_rng(0).integers(0, N, (2000, N))])


def r1(x):
    return round(float(x), 1)


def ends(values):
    return [r1(100 * v) for v in np.percentile(values, [2.5, 97.5])]


def groups(length, k=3):
    """Rank each question's prompts from shortest to longest and cut them into groups of k."""
    return np.argsort(np.argsort(length, axis=0, kind="stable"), axis=0, kind="stable") // k


def by_group(marks, g):
    return [r1(100 * marks[g == k].mean()) for k in range(g.max() + 1)]


def gap(marks, g):
    k = (g == 0).sum(0)[0]
    d = (np.where(g == 0, marks, 0).sum(0) - np.where(g == g.max(), marks, 0).sum(0)) / k
    return [r1(100 * d.mean()), *ends(W @ d / N)]


def own(x):
    return x - x.mean(0, keepdims=True)


def slope(y, x, sd, scale=100, digits=1):
    """Change in y for one sd more of x, comparing each question only with itself."""
    y, x = own(y.astype(float)), own(x.astype(float))
    xy, xx = (x * y).sum(0), (x * x).sum(0)
    return [round(float(scale * sd * v), digits) for v in (xy.sum() / xx.sum(), *np.percentile((W @ xy) / (W @ xx), [2.5, 97.5]))]


def together(y, xs):
    """The same for several things at once, each for one sd of its own."""
    y, xs = own(y.astype(float)), [own(x.astype(float)) for x in xs]
    xs = [x / x.std() for x in xs]
    return [r1(100 * v) for v in np.linalg.solve([[(p * q).sum() for q in xs] for p in xs], [(p * y).sum() for p in xs])]


def likeness(five):
    """Highest TF-IDF cosine between a question and any of its five example questions."""
    words = lambda t: re.findall(r"[a-z]+", t.lower())
    seen = Counter(w for p in PRACTICE for w in set(words(p["question"])))

    def vector(t):
        v = {w: c * (log((1 + len(PRACTICE)) / (1 + seen[w])) + 1) for w, c in Counter(words(t)).items()}
        size = sqrt(sum(x * x for x in v.values()))
        return {w: x / size for w, x in v.items()}

    shown = [vector(p["question"]) for p in PRACTICE]
    asked = [vector(QUESTIONS[i]["question"]) for i in range(N)]
    cosine = lambda a, b: sum(x * b.get(w, 0.0) for w, x in a.items())
    return np.array([[max(cosine(asked[i], shown[j]) for j in run[i]) for i in range(N)] for run in five])


def main():
    out = {}
    # the prompts we published in December, rebuilt from the run number
    same = 0
    for run in EARLIER:
        five = draw(run)
        same += sum(prompt(five[p["doc"]], QUESTIONS[p["doc"]]["question"]) == p["prompt"] for p in lines(HERE / f"../same-seed/restart/prompts_s{run}.jsonl.gz"))
    out["prompts rebuilt exactly, of 3,957"] = same

    five = np.array([draw(run) for run in RUNS])
    length = ANSWER_LENGTH[five].sum(2)
    sd = float(own(length).std())
    g = groups(length)
    out["practice problems used at least once"] = len(np.unique(five))
    out["one standard deviation of worked-answer length, characters"] = round(sd)
    out["average worked-answer length by group"] = [round(float(length[g == k].mean())) for k in range(8)]

    text, right, soft, stated = {}, {}, {}, {}
    for m in MODELS:
        a = np.empty((24, N), object)
        for x in lines(HERE / f"replies/{m}.jsonl.gz"):
            a[RUNS.index(x["run"]), x["doc"]] = x["text"]
        text[m] = a
        right[m] = np.array([[standard(a[b, i], QUESTIONS[i]["key"]) for i in range(N)] for b in range(24)])
        both = np.array([[softer(a[b, i], QUESTIONS[i]["key"]) for i in range(N)] for b in range(24)])
        soft[m], stated[m] = both[:, :, 0], both[:, :, 1]
    out["replies"] = sum(a.size for a in text.values())
    out["runs that match the recorded total, of 96"] = sum(int(right[m][b].sum()) == RECORDED[m][b] for m in MODELS for b in range(24))

    like = likeness(five)
    for m, name in MODELS.items():
        y, s = right[m], right[m].sum(1)
        p, x = y.mean(0), np.sort(s) / N * 100
        spread, chance = s.std(ddof=1), sqrt((p * (1 - p)).sum() * 24 / 23)
        one = x.std(ddof=1)
        avg = x.mean() / 100
        pairs = list(combinations(range(24), 2))
        replies = np.array([[len(t) for t in row] for row in text[m]])
        wrong_run = [np.roll(length, k, 0) for k in range(1, 24)]     # every way to pair replies with another run's examples
        out[name] = {
            "lowest, average, highest": [r1(x[0]), r1(x.mean()), r1(x[-1])], "gap": r1(np.ptp(x)),
            "softer rule: average and gap": [r1(soft[m].mean() * 100), r1(np.ptp(soft[m].sum(1)) / N * 100)],
            "typical gap across three runs": r1(np.median([np.ptp(x[list(c)]) for c in combinations(range(24), 3)])),
            "always right, sometimes, never": [r1(100 * v) for v in ((p == 1).mean(), ((p > 0) & (p < 1)).mean(), (p == 0).mean())],
            "marks that differ between two runs, average": round(float(np.mean([(y[i] != y[j]).sum() for i, j in pairs]))),
            "typical difference between two totals, points": round(float(np.median([abs(x[i] - x[j]) for i, j in pairs])), 2),
            "spread seen, from chance, ratio": [r1(spread), r1(chance), round(spread / chance, 2)],
            "one run's spread, points": r1(one), "1-in-20 gap, points": r1(1.96 * sqrt(2) * one),
            "runs each side for a 1-point gain": ceil(2 * ((1.96 + 0.84) * one) ** 2),
            "lift from keeping the best of 10, points": r1(sum(v * comb(i, 9) for i, v in enumerate(x)) / comb(24, 10) - x.mean()),
            "ordinary margin of error, points": r1(196 * sqrt(avg * (1 - avg) / N)),
            "share of that variance from running again, %": round((p * (1 - p)).mean() * 24 / 23 / (avg * (1 - avg)) * 100),
            "right by length group": by_group(y, g), "shortest minus longest": gap(y, g), "shortest minus longest, softer rule": gap(soft[m], g),
            "final answer given, by length group": by_group(stated[m], g),
            "right when a final answer was given": r1(y[stated[m]].mean() * 100),
            "per sd: reply characters": slope(replies, length, sd, 1, 0), "per sd: no final answer": slope(~stated[m], length, sd),
            "per sd: right": slope(y, length, sd),
            "all 23 wrong pairings: right, lowest and highest": [f([slope(y, w, sd)[0] for w in wrong_run]) for f in (min, max)],
            "all 23 wrong pairings: reply characters, lowest and highest": [f([slope(replies, w, sd, 1)[0] for w in wrong_run]) for f in (min, max)],
            "per sd of likeness: right": slope(y, like, float(own(like).std()))}
    link = {}
    for a, b in combinations(MODELS, 2):
        u, v = own(right[a].astype(float)), own(right[b].astype(float))
        link[f"{MODELS[a]} and {MODELS[b]}"] = [round(float((u * v).sum() / sqrt((u * u).sum() * (v * v).sum())), 3),
                                                round(float(np.corrcoef(right[a].sum(1), right[b].sum(1))[0, 1]), 2)]
    out["shared luck on the same prompt, and between totals"] = link
    out["30B behind the 8B, % of pairings"] = round(float((right["g30"].sum(1)[:, None] < right["g41"].sum(1)[None]).mean() * 100))

    # Qwen
    q, t = right["q38"], text["q38"]
    aloud = np.array([["<think" in x or "</think" in x for x in row] for row in t])
    empty = np.array([[not x.strip() for x in row] for row in t])
    no = ~stated["q38"]
    first = groups(ANSWER_LENGTH[five[:, :, 0]])
    a, b = RUNS.index(120), RUNS.index(121)
    solved = 0
    for i, j in zip(*np.where(no & ~empty)):
        if "</think>" in t[i, j]:
            found = NUMBER.findall(t[i, j].split("</think>")[0])
            solved += bool(found) and number(found[-1]) == number(QUESTIONS[j]["key"])
    with open(HERE / "qwen_tokens.csv", newline="") as f:
        table = np.array([[int(v) for v in row[1:]] for row in list(csv.reader(f))[1:]])
    published = {x["doc"]: x["finish"] == "length" for x in lines(HERE / "../output-limit/q38/P.jsonl")}
    cut = np.array([published[i] for i in range(N)])
    flagged, reached = table[:, 0] >= 242, table[:, 1:].T >= 242
    size = len(PRACTICE)
    one_set = ANSWER_LENGTH.std() * sqrt(5 * (size - 5) / (size - 1))     # spread of the total length of five drawn without repeats
    out["Qwen"] = {
        "runs 120 and 121: totals and marks that differ": [int(q[a].sum()), int(q[b].sum()), int((q[a] != q[b]).sum())],
        "right when a final answer was given, by length group": [r1(q[(g == k) & ~no].mean() * 100) for k in range(8)],
        "wrong final answer, by length group": [r1((~no & ~q)[g == k].mean() * 100) for k in range(8)],
        "no final answer, by length group": [r1(no[g == k].mean() * 100) for k in range(8)],
        "thinks out loud, shortest and longest": [r1(aloud[g == k].mean() * 100) for k in (0, 7)],
        "no final answer when it thinks out loud, and when it doesn't": [r1(no[aloud].mean() * 100), r1(no[~aloud].mean() * 100)],
        "empty replies per run": round(float(empty.sum() / 24)),
        "right answer already in its thinking, then no final answer, per run": round(solved / 24),
        "replies that reached the limit, %: unfinished, finished": [r1(reached[no & ~empty].mean() * 100), r1(reached[~no].mean() * 100)],
        "unfinished replies that stop without closing punctuation, %": round(100 * np.mean([not re.search(r"[.!?)\]>]$", x.strip()) for x in t[no & ~empty]])),
        "per sd: right, first 12 runs and last 12": [slope(q[h], length[h], sd)[0] for h in (slice(0, 12), slice(12, 24))],
        "shortest minus longest, by length of the question: shortest third, middle, longest": [
            r1(100 * (q[:, third][g[:, third] == 0].mean() - q[:, third][g[:, third] == 7].mean()))
            for third in np.array_split(np.argsort([len(QUESTIONS[i]["question"]) for i in range(N)], kind="stable"), 3)],
        "questions where short did better, the same, worse": [int((f(np.where(g == 0, q, 0).sum(0) - np.where(g == 7, q, 0).sum(0))).sum()) for f in (lambda d: d > 0, lambda d: d == 0, lambda d: d < 0)],
        "cut-off rule on published replies: caught, of, wrongly flagged, of": [int((flagged & cut).sum()), int(cut.sum()), int((flagged & ~cut).sum()), int((~cut).sum())],
        "answer length, steps, question length together": together(q, [length, STEPS[five].sum(2), QUESTION_LENGTH[five].sum(2)]),
        "by the first example alone: shortest, longest": [by_group(q, first)[k] for k in (0, 7)],
        "score spread if one set were used for every question, points (a guess)": r1(abs(slope(q, length, sd, digits=3)[0]) * one_set / sd),
        "the pencil question, runs 117 and 112: length and mark, then times right": [[int(length[RUNS.index(r), 717]), bool(q[RUNS.index(r), 717])] for r in (117, 112)] + [int(q[:, 717].sum())]}

    # three earlier runs
    old = np.array([ANSWER_LENGTH[np.array(draw(run))].sum(1) for run in EARLIER])
    out["earlier runs"] = {}
    for m, name in MODELS.items():
        y = np.zeros((3, N))
        for k, run in enumerate(EARLIER):
            for x in lines(HERE / f"../same-seed/restart/{m}/s{run}.jsonl.gz"):
                y[k, x["doc"]] = x["right"]
        h = groups(old, 1)
        out["earlier runs"][name] = {"per sd: right": slope(y, old, sd), "shortest, longest": [by_group(y, h)[k] for k in (0, 2)], "shortest minus longest": gap(y, h)}

    single = groups(length, 1)
    out["Qwen, each question's one shortest prompt minus its one longest, points"] = gap(q, single)[0]
    out["marks that change when the same prompts are run again after a restart"] = {
        name: sum(x["right"] != y["right"] for x, y in zip(*(sorted(lines(HERE / f"../same-seed/restart/{m}/{r}.jsonl.gz"), key=lambda d: d["doc"]) for r in ("s1234", "restart"))))
        for m, name in MODELS.items()}

    return json.loads(json.dumps(out))


if __name__ == "__main__":
    got, path = main(), HERE / "results.json"
    if "--write" in sys.argv:
        path.write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("results.json written")
    else:
        want = json.loads(path.read_text(encoding="utf-8"))
        bad = [k for k in sorted({*got, *want}) if got.get(k) != want.get(k)]
        for k in bad:
            print("different:", k, "\n  now ", got.get(k), "\n  file", want.get(k))
        if bad:
            sys.exit("The numbers don't match.")
        print("Every number matches.")
