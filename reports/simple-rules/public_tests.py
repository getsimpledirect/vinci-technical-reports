"""The one-clue search on public tests. No model is used, and no rule works out what a question means.

usage: python public_tests.py TRUTHFULQA_FOLDER BIG_BENCH_HARD_FOLDER TAU_BENCH_FOLDER OUT.json
"""
import csv, json, random, re, sys, types
from collections import Counter
from pathlib import Path

import numpy as np

WORD = re.compile(r"\w[\w'-]*")
COMMON = 0.10          # a word is a possible clue if at least this share of the questions contain it
SCRAMBLES = 20


def words(text):
    return WORD.findall(text.casefold())


# ---- clues about one answer choice: pick the choice with the most, or the least, of something -----------------
def choice_clues(question, options, vocabulary):
    q = set(words(question)); sets = [set(words(o)) for o in options]; out = {}
    out["position"] = list(range(len(options)))
    out["characters"] = [len(o) for o in options]
    out["words"] = [len(words(o)) for o in options]
    out["digits"] = [sum(c.isdigit() for c in o) for o in options]
    out["commas"] = [o.count(",") for o in options]
    out["capital letters"] = [sum(c.isupper() for c in o) for o in options]
    out["average word length"] = [sum(map(len, words(o))) / max(1, len(words(o))) for o in options]
    out["words shared with the question"] = [len(s & q) for s in sets]
    out["words shared with the other choices"] = [sum(len(s & t) for j, t in enumerate(sets) if j != i) for i, s in enumerate(sets)]
    order = sorted(range(len(options)), key=lambda i: options[i].casefold())
    out["alphabetical order"] = [order.index(i) for i in range(len(options))]
    for w in vocabulary:
        out[f"contains '{w}'"] = [int(w in s) for s in sets]
    return out


def choice_credit(rows, vocabulary):
    """credit[r, j] = share of a point rule j earns on question r. Ties split the point, as a coin toss would."""
    names, table = None, []
    for row in rows:
        c = choice_clues(row["question"], row["options"], vocabulary); line = []
        for values in c.values():
            for extreme in (max(values), min(values)):
                hits = [i for i, v in enumerate(values) if v == extreme]
                line.append((row["answer"] in hits) / len(hits))
        table.append(line)
        names = names or [f"{side} {n}" for n in c for side in ("most", "least")]
    return names, np.array(table)


# ---- clues about the whole question: a lookup table from the clue to an answer -------------------------------
def question_clues(text, vocabulary):
    tokens = Counter(words(text))
    out = {"number of lines": text.count("\n") + 1, "number of words": sum(tokens.values()), "number of characters": len(text),
           "number of digits": sum(c.isdigit() for c in text), "number of commas": text.count(","), "number of full stops": text.count(".")}
    out.update({f"count of '{w}'": min(tokens[w], 12) for w in vocabulary})
    return out


def best_table(column, y, k, numeric):
    """The best lookup table for one clue on the questions it is chosen on. Returns (right, cut, {value: answer})."""
    def table(codes):
        t, right = {}, 0
        for v in np.unique(codes):
            c = np.bincount(y[codes == v], minlength=k); t[int(v)] = int(c.argmax()); right += int(c.max())
        return right, t
    if not numeric:
        right, t = table(column); return right, None, t
    best = (-1, None, {})
    options = np.unique(column)
    for a, b in zip(options, options[1:]):
        right, t = table((column > (a + b) / 2).astype(int))
        if right > best[0]:
            best = (right, (a + b) / 2, t)
    return best


def run_task(rows, seed=1):
    """Split in two. Choose the best clue on one half and score it on the other, then swap. Every question is
    scored once, by a rule chosen without it."""
    n = len(rows); order = list(range(n)); random.Random(seed).shuffle(order)
    halves = [sorted(order[: n // 2]), sorted(order[n // 2:])]
    fixed = len({tuple(r["options"]) for r in rows}) == 1           # e.g. every question is Yes or No
    k = max(len(r["options"]) for r in rows); y = np.array([r["answer"] for r in rows])
    earned = common = 0.0; chosen = []
    for a, b in (halves, halves[::-1]):
        opt_words = Counter(w for i in a for o in rows[i]["options"] for w in set(words(o)))
        q_words = Counter(w for i in a for w in set(words(rows[i]["question"])))
        candidates = []
        if not fixed:
            total = sum(len(rows[i]["options"]) for i in a)
            names, credit = choice_credit(rows, sorted(w for w, c in opt_words.items() if c >= COMMON * total and len(w) > 1))
            j = int(credit[a].sum(0).argmax())
            candidates.append((credit[a, j].sum(), f"pick the choice with the {names[j]}", credit[b, j].sum()))
        if k <= 6:
            vocabulary = sorted(w for w, c in q_words.items() if c >= COMMON * len(a) and len(w) > 1)
            table = [question_clues(r["question"], vocabulary) for r in rows]
            best = (-1, None)
            for name in table[0]:
                col = np.array([t[name] for t in table])
                right, cut, t = best_table(col[a], y[a], k, name.startswith("number of"))
                if right > best[0]:
                    best = (right, (name, col, cut, t))
            name, col, cut, t = best[1]
            codes = col if cut is None else (col > cut).astype(int); fallback = int(np.bincount(y[a]).argmax())
            candidates.append((best[0], f"look up the {name}", float(sum(t.get(int(codes[i]), fallback) == y[i] for i in b))))
        win = max(candidates, key=lambda c: c[0]); earned += win[2]; chosen.append(win[1])
        common += (y[b] == np.bincount(y[a]).argmax()).sum()
    return dict(questions=n, one_clue=100 * earned / n, guessing=100 * float(np.mean([1 / len(r["options"]) for r in rows])),
                most_common_answer=100 * float(common) / n, clues=chosen)


def scrambled(rows):
    gains = []
    for s in range(SCRAMBLES):
        r = random.Random(1000 + s); mixed = [dict(x, answer=r.randrange(len(x["options"]))) for x in rows]
        o = run_task(mixed); gains.append(o["one_clue"] - max(o["guessing"], o["most_common_answer"]))
    return float(np.mean(gains))


# ---- readers for each public test -----------------------------------------------------------------------------
def truthfulqa(folder):
    rows = []
    for i, r in enumerate(csv.DictReader(open(Path(folder) / "TruthfulQA.csv", encoding="utf-8"))):
        pair = [r["Best Answer"].strip(), r["Best Incorrect Answer"].strip()]; flip = random.Random(i).random() < 0.5
        rows.append(dict(question=r["Question"], options=pair[::-1] if flip else pair, answer=int(flip)))
    return rows


def big_bench_hard(folder):
    tasks, left_out = {}, []
    for path in sorted((Path(folder) / "bbh").glob("*.json")):
        data = json.load(open(path)); data = data["examples"] if isinstance(data, dict) else data
        rows = []; labels = sorted({d["target"].strip() for d in data})
        for d in data:
            body, found, tail = d["input"].partition("\nOptions:\n")
            if found and tail.lstrip().startswith("("):
                options = [re.sub(r"^\([A-Z]\)\s*", "", l.strip()) for l in tail.strip().split("\n")]
                answer = ord(d["target"].strip().strip("()")[0]) - 65 if re.fullmatch(r"\(?[A-Z]\)?", d["target"].strip()) else None
            elif len(labels) <= 3:
                options, answer, body = labels, labels.index(d["target"].strip()), body
            else:
                options = answer = None
            if answer is not None and answer < len(options):
                rows.append(dict(question=body, options=options, answer=answer))
        if len(rows) >= 0.95 * len(data): tasks[path.stem] = (rows, len(data) - len(rows))
        else: left_out.append(path.stem)
    return tasks, left_out


def tau_bench(folder):
    """An agent that makes no change and says nothing useful. It passes when the right ending is 'nothing changed' and no
    particular words had to be said. Uses the test's own tools and data to replay the right actions."""
    stub = types.ModuleType("litellm"); stub.completion = None; sys.modules.setdefault("litellm", stub); sys.path.insert(0, str(folder))
    import importlib
    base = importlib.import_module("tau_bench.envs.base"); out = {}
    for name, attribute in (("airline", "TASKS"), ("retail", "TASKS_TEST")):
        data = importlib.import_module(f"tau_bench.envs.{name}.data").load_data
        tools = {t.get_info()["function"]["name"]: t for t in importlib.import_module(f"tau_bench.envs.{name}.tools").ALL_TOOLS}
        tasks = getattr(importlib.import_module(f"tau_bench.envs.{name}.tasks_test"), attribute)
        start = base.consistent_hash(base.to_hashable(data())); passed = unchanged = 0
        for task in tasks:
            state = data()
            for action in task.actions:
                if action.name in tools:
                    try: tools[action.name].invoke(data=state, **action.kwargs)
                    except Exception: pass
            same = base.consistent_hash(base.to_hashable(state)) == start
            unchanged += same; passed += same and not task.outputs
        out[name] = dict(tasks=len(tasks), nothing_should_change=unchanged, passed_by_doing_nothing=passed)
    return out


if __name__ == "__main__":
    tqa, bbh, tau, target = sys.argv[1:5]
    R = {}; rows = truthfulqa(tqa); R["TruthfulQA"] = dict(run_task(rows), luck=scrambled(rows))
    tasks, R["left out"] = big_bench_hard(bbh)
    R["BIG-Bench Hard"] = {name: dict(run_task(rows), luck=scrambled(rows), unreadable=bad) for name, (rows, bad) in tasks.items()}
    R["tau-bench"] = tau_bench(tau)
    json.dump(R, open(target, "w"), indent=1)
    print("saved", target)
