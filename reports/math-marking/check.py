"""Rebuild the numbers in "Our model got better at math. Then we checked the marking."

Needs Python 3.10 or later and numpy. Reads only the files in this folder, plus
../output-limit and ../loop-04 for the five other models. Run it from this folder:

    python3 -B check.py            compare with results.json
    python3 -B check.py --write    write results.json again
"""
import csv
import json
import re
import sys
from math import comb
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 1319
DRAWS = 10_000
SEED = 20261228
VERSIONS = ("version-1", "version-2", "version-3")

# ---------- marking ----------
HASH = re.compile(r"#### (\-?[0-9\.\,]+)")
NUMBER = re.compile(r"(-?[$0-9.,]{2,})|(-?[0-9]+)")
CUES = ("####", "final answer", "the answer is", "answer:", "\\boxed{")


def clean(s):
    s = s.replace(",", "").replace("$", "")
    s = re.sub(r"(?s).*#### ", "", s)
    return re.sub(r"\.$", "", s).lower()


def hash_marks(text):
    m = HASH.search(text)
    return m[1] if m else None


def last_number(text):
    found = NUMBER.findall(text)
    return next(g for g in found[-1] if g) if found else None


def stated_answer(text, cues=CUES):
    low, best = text.lower(), None
    for cue in cues:
        at = low.rfind(cue)
        if at >= 0 and (best is None or at > best[0]):
            best = (at, at + len(cue))
    m = NUMBER.search(text, best[1]) if best else None
    return next(g for g in m.groups() if g) if m else last_number(text)


def value(s):
    try:
        return None if s is None else float(clean(s))
    except ValueError:
        return None


def as_text(found, key):
    return found is not None and clean(found) == clean(key)


def as_number(found, key):
    v = value(found)
    return v is not None and abs(v - value(key)) < 1e-6


# ---------- statistics ----------
def exact_p(up, down):
    n = up + down
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(up, down) + 1)) / 2**n) if n else 1.0


def compare(base, other):
    d = other.astype(float) - base
    rng = np.random.default_rng(SEED)
    means = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(DRAWS)]) * 100
    up, down = int((d > 0).sum()), int((d < 0).sum())
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {"net": up - down, "points": round(d.mean() * 100, 1), "range": [round(lo, 1), round(hi, 1)],
            "only_other_right": up, "only_first_right": down, "p": float(f"{exact_p(up, down):.2g}")}


def recipe(base, others, items=None):
    """Average gap, resampling the questions and the three training runs together."""
    items = np.arange(len(base)) if items is None else items
    d = np.stack([o.astype(float) - base for o in others])[:, items]
    rng = np.random.default_rng(SEED)
    means = np.empty(DRAWS)
    for k in range(DRAWS):
        q = rng.integers(0, len(items), len(items))
        means[k] = d[rng.integers(0, 3, 3)][:, q].mean() * 100
    lo, hi = np.percentile(means, [2.5, 97.5])
    runs = d.mean(1) * 100
    half = 4.302653 * runs.std(ddof=1) / 3**0.5
    return {"points": round(runs.mean(), 1), "range": [round(lo, 1), round(hi, 1)],
            "t_interval": [round(runs.mean() - half, 1), round(runs.mean() + half, 1)]}


# ---------- the training experiment ----------
def jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def replies(path):
    rows = {int(r["item_id"]): r for r in jsonl(path)}
    assert sorted(rows) == list(range(N)), path
    return [rows[i] for i in range(N)]


SUM = re.compile(r"<<([^<>=]+)=([^<>]+)>>")


def sums(text):
    """(sums we could work out, wrong ones, sums we could not read)"""
    ok = wrong = unread = 0
    for left, right in SUM.findall(text):
        left = re.sub(r"[,$ ]", "", left).replace("x", "*")
        try:
            if not re.fullmatch(r"[\d.+\-*/()]+", left) or re.search(r"\*\*|\d\(|\)\d", left):
                raise ValueError
            a, b = eval(left, {"__builtins__": {}}), float(re.sub(r"[,$ ]", "", right))
        except Exception:
            unread += 1
            continue
        ok += 1
        wrong += abs(a - b) > max(0.011, abs(a) * 0.01)
    return ok, wrong, unread


def experiment():
    keys = {int(r["doc"]): r["key"] for r in jsonl(HERE / "questions.jsonl")}
    keys = [keys[i] for i in range(N)]
    rows = {(c, m): replies(HERE / c / f"{m}.jsonl") for c in ("question-only", "with-instruction")
            for m in ("original", "original-repeat") + VERSIONS}
    rules = {"hash": hash_marks, "last": last_number, "stated": stated_answer}
    score = {}
    for (c, m), rr in rows.items():
        for rule, find in rules.items():
            got = [find(r["output"]) for r in rr]
            score[c, m, rule, "text"] = np.array([as_text(g, k) for g, k in zip(got, keys)], int)
            score[c, m, rule, "number"] = np.array([as_number(g, k) for g, k in zip(got, keys)], int)

    Q, I = "question-only", "with-instruction"
    read = {m: score[Q, m, "stated", "number"].copy() for m in ("original",) + VERSIONS}
    with open(HERE / "readings.csv", encoding="utf-8", newline="") as f:
        verdicts = list(csv.DictReader(f))
    still_wrong = {i for i in range(N) if not read["original"][i]}
    judged = {int(v["item_id"]) for v in verdicts if v["verdict"] != "credited in error"}
    assert judged == still_wrong, "every reply still marked wrong must have a verdict"
    for v in verdicts:
        read["original"][int(v["item_id"])] = v["verdict"] == "right"
    for v in VERSIONS:  # their answers are bare numbers, so no rule changes them
        assert all((score[Q, v, r, c] == read[v]).all() for r in rules for c in ("text", "number"))

    table = {f"{c} | {r} | as {how}": [int(score[c, m, r, how].sum()) for m in ("original", "original-repeat") + VERSIONS]
             for c in (Q, I) for r in rules for how in ("text", "number")}
    table["question-only | stated, with the rest read | as number"] = [int(read["original"].sum()), None] + [int(read[v].sum()) for v in VERSIONS]

    def gaps(c, r, how):
        return {v: compare(score[c, "original", r, how], score[c, v, r, how]) for v in VERSIONS}

    fair, fair_v = score[I, "original", "hash", "number"], [score[I, v, "hash", "number"] for v in VERSIONS]
    plan = score[Q, "original", "last", "text"]
    size = np.array([r["output_tokens"] for r in rows[I, "original"]])
    order = np.argsort(size, kind="stable")
    groups = []
    for z in range(4):
        ix = order[z * N // 4:(z + 1) * N // 4]
        groups.append({"questions": len(ix), "tokens": [int(size[ix].min()), int(size[ix].max())],
                       "original": round(fair[ix].mean() * 100, 1),
                       "trained": round(np.mean([f[ix].mean() for f in fair_v]) * 100, 1), **recipe(fair, fair_v, ix)})
    working = {}
    for v, f in zip(VERSIONS, fair_v):
        s = [sums(r["output"]) for r, ok in zip(rows[I, v], f) if not ok]
        working[v] = {"wrong_replies": len(s), "with_a_wrong_sum": sum(w > 0 for _, w, _ in s),
                      "sums_worked_out": sum(n for n, _, _ in s), "sums_unread": sum(u for _, _, u in s)}
    kinds = [v["verdict"] for v in verdicts]
    return {
        "counts (original, original again, version 1, 2, 3)": table,
        "gaps": {"last, text": gaps(Q, "last", "text"), "last, number": gaps(Q, "last", "number"),
                 "stated, text": gaps(Q, "stated", "text"), "stated, number": gaps(Q, "stated", "number"),
                 "read": {v: compare(read["original"], read[v]) for v in VERSIONS},
                 "with instruction, stated, text": gaps(I, "stated", "text"),
                 "with instruction, hash, number": gaps(I, "hash", "number")},
        "average gap": {"last, text": recipe(plan, [score[Q, v, "last", "text"] for v in VERSIONS]),
                        "read": recipe(read["original"], [read[v] for v in VERSIONS]),
                        "with instruction, hash, number": recipe(fair, fair_v)},
        "reading": {"read": len(still_wrong), "right": kinds.count("right"),
                    "different": kinds.count("different answer"), "unclear": kinds.count("unclear, counted wrong"),
                    "credited in error": kinds.count("credited in error"),
                    "right answers the plan missed": int(((read["original"] == 1) & (plan == 0)).sum()),
                    "replies the plan marked wrong": int((plan == 0).sum())},
        "instruction, original only": compare(read["original"], fair),
        "instruction, repeat run": int((fair != score[I, "original-repeat", "hash", "number"]).sum()),
        "original always used hash marks when asked": all(hash_marks(r["output"]) for r in rows[I, "original"]),
        "trained replies with no hash answer, question only": sum(hash_marks(r["output"]) is None for v in VERSIONS for r in rows[Q, v]),
        "replies cut off": {f"{c} {m}": sum(r["truncated"] for r in rr) for (c, m), rr in rows.items()},
        "median tokens": {f"{c} {m}": float(np.median([r["output_tokens"] for r in rr])) for (c, m), rr in rows.items()},
        "groups by length": groups,
        "wrong sums": working,
    }


# ---------- the five other models ----------
NEW_PROBLEM = re.compile(r"\n(?:#(?!### ?-?\$?\d)|Question:|Q:|Problem)")
KEPT_GOING = re.compile(r"\n(?:#|Question:|Q:|Problem)")


def others():
    base = HERE.parent
    out, four, marks = {}, {}, {}
    names = {"g41": "Granite 4.1 8B", "g42": "Granite 4.2 8B", "g30": "Granite 4.1 30B", "q38": "Qwen3.8 27B"}
    keys = {r["doc"]: r["key"] for r in jsonl(base / "output-limit" / "questions.jsonl")}
    rules = {"hash": hash_marks, "last": last_number, "stated": stated_answer}
    for m, name in names.items():
        for run in ("P", "P2", "PL"):
            rr = {r["doc"]: r for r in jsonl(base / "output-limit" / m / f"{run}.jsonl")}
            for r, find in rules.items():
                marks[m, run, r] = np.array([as_number(find(rr[i]["text"]), keys[i]) for i in range(N)], int)
            if run == "PL":
                trio = np.stack([marks[m, run, r] for r in rules])
                differ = trio.min(0) != trio.max(0)
                four[name] = {"right": trio.sum(1).tolist(), "rules disagree": int(differ.sum()),
                              "as text": [sum(as_text(find(rr[i]["text"]), keys[i]) for i in range(N)) for find in rules.values()],
                              "disagreements cut off": sum(rr[i]["finish"] == "length" for i in np.where(differ)[0])}
    out["four models, 1,024 tokens (hash, last, stated)"] = four
    out["same model twice"] = {f"{names[m]}, {r}": compare(marks[m, "P", r], marks[m, "P2", r]) for m in names for r in rules}
    flips = 0
    ids = list(names)
    for run in ("P", "PL"):
        for a in range(4):
            for b in range(a + 1, 4):
                signs = {int(np.sign(marks[ids[a], run, r].sum() - marks[ids[b], run, r].sum())) for r in rules}
                flips += 1 in signs and -1 in signs
    out["pairs where the rule changes the winner, of 12"] = flips

    olmo = jsonl(base / "loop-04" / "loop1h" / "full.jsonl")

    def before_new_problem(t):
        return stated_answer(NEW_PROBLEM.split(t, maxsplit=1)[0])

    five = {"hash marks": hash_marks, "last number": last_number, "stated": stated_answer,
            "stated, only the answer is": lambda t: stated_answer(t, ("the answer is",)),
            "stated, before a new problem": before_new_problem}
    going = [bool(KEPT_GOING.search(r["text"])) for r in olmo]
    out["OLMo-2"] = {"replies": len(olmo), "stopped": going.count(False), "kept going": going.count(True)}
    for name, find in five.items():
        ok = [as_number(find(r["text"]), r["gold"]) for r in olmo]
        out["OLMo-2"][name] = {"right": sum(ok), "stopped": sum(o for o, g in zip(ok, going) if not g),
                               "kept going": sum(o for o, g in zip(ok, going) if g)}
    return out


if __name__ == "__main__":
    result = json.loads(json.dumps({"training experiment": experiment(), "five other models": others()}, default=lambda x: x.item()))
    target = HERE / "results.json"
    if "--write" in sys.argv:
        target.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print("wrote results.json")
    else:
        assert result == json.loads(target.read_text(encoding="utf-8")), "does not match results.json"
        print("matches results.json")
