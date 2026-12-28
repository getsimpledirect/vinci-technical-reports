"""Rebuild the numbers in "Our answer checker gave full marks to '18 or 19'".

Needs Python 3.10 or later and numpy. Reads the files in this folder and the saved replies in
../math-marking and ../output-limit. If math-verify 0.9.0 is installed, it is run too. Run it from this folder:

    python3 -B check.py            compare with results.json
    python3 -B check.py --write    write results.json again

The rules below are written out from what each project publishes. verl's rule is under Apache 2.0. The rules from
grade-school-math, simple-evals and lm-evaluation-harness are under the MIT licence.
"""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from math import comb
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from short_checker import is_right  # noqa: E402

N, DRAWS, SEED = 1319, 4000, 20261228
MODELS = {"g41": "Granite 4.1 8B", "g42": "Granite 4.2 8B", "g30": "Granite 4.1 30B", "q38": "Qwen3.8 27B"}


# ---------- the rules ----------
def ours_original(key, text):
    """The first number in the answer, for keys that are numbers."""
    def tidy(s):
        s = unicodedata.normalize("NFKC", s).casefold().strip(" \t.\"'‘’“”`*«»")
        s = re.sub(r"(?<=\d)[, .](?=\d{3}(?:\D|$))", "", s)
        m = re.search(r"[-+]?\d+(?:[.,]\d+)?", re.sub(r"\$|points|jours|units|days", "", s))
        return Decimal(m[0].replace(",", ".")) if m else None
    return tidy(text) is not None and tidy(text) == tidy(key)


AFTER_HASH = re.compile(r"#### (\-?[0-9\.\,]+)")          # the first place the hash marks are followed by a number


def gsm8k(key, text):
    m = AFTER_HASH.search("#### " + text)
    return bool(m) and m[1].replace(",", "") == key


def harness(found):
    return re.sub(r"\.$", "", found.replace(",", "").replace("$", ""))


def harness_strict(key, text):
    m = AFTER_HASH.search("#### " + text)
    return bool(m) and harness(m[1]) == key


def harness_flexible(key, text):
    found = re.findall(r"(-?[$0-9.,]{2,})|(-?[0-9]+)", text)
    return bool(found) and harness(next(g for g in found[-1] if g)) == key


def verl_flexible(key, text):
    found = [x for x in re.findall(r"\-?[0-9\.\,]+", text) if x != "."]
    return bool(found) and found[-1] == key


def simple_evals(key, text):
    if not text:
        return False
    found = re.findall(r"\d+\.?\d*", text.replace(",", ""))
    if not found:
        return False
    last = found[-1].rstrip(".")
    if "." in last:
        last = last.rstrip("0").rstrip(".")
    return last == key


def anywhere(key, text):
    out = []
    for x in re.findall(r"-?\d[\d,]*(?:\.\d+)?", text):
        try:
            out.append(Decimal(x.replace(",", "")))
        except InvalidOperation:
            pass
    return Decimal(key) in out


RULES = {"Ours, original": ours_original, "GSM8K original code": gsm8k, "lm-evaluation-harness, strict": harness_strict,
         "lm-evaluation-harness, flexible": harness_flexible, "verl, strict": gsm8k, "verl, flexible": verl_flexible,
         "simple-evals": simple_evals}
try:
    import logging
    from math_verify import parse, verify
    logging.disable(logging.CRITICAL)
    LIVE = {"Math-Verify, box": lambda k, x: bool(verify(parse(k), parse("The answer is $\\boxed{%s}$" % x))),
            "Math-Verify, plain sentence": lambda k, x: bool(verify(parse(k), parse("The final answer is %s" % x)))}
except ImportError:
    LIVE = {}
SETUPS = ["Math-Verify, plain sentence", "Ours, original", "Math-Verify, box", "Ours, version 5", "Short checker",
          "simple-evals", "GSM8K original code", "lm-evaluation-harness, strict", "verl, strict",
          "lm-evaluation-harness, flexible", "verl, flexible"]


def rows(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------- made-up answers ----------
def made_up():
    fresh, first = rows("fresh_answers.csv"), rows("first_list.csv")
    for r in fresh + first:
        for n, rule in {**RULES, **LIVE}.items():
            assert rule(r["key"], r["answer"]) == (r[n] == "1"), (n, r["key"], r["answer"])
    out = {"fresh list": {}, "first list": {}, "fresh list without the arguable answers": {}}
    names = SETUPS + [f"Version {i}" for i in (1, 2, 3, 4)]
    taken = defaultdict(lambda: defaultdict(int))
    about = {}
    for r in fresh:
        about[r["label"], r["template"]] = r
        for n in names:
            taken[n][r["label"], r["template"]] += r[n] == "1"
    for n in names:
        assert set(taken[n].values()) <= {0, 4}, n                       # the key never changed a result
        yes = {t for t, c in taken[n].items() if c >= 3}
        bad = Counter(r["kind"] for t, r in about.items() if t[0] == "bad" and t in yes)
        away = Counter(r["kind"] for t, r in about.items() if t[0] == "right" and t not in yes)
        out["fresh list"][n] = {"bad accepted": sum(bad.values()), "right turned away": sum(away.values()),
                                "bad accepted by kind": dict(sorted(bad.items())), "right turned away by kind": dict(sorted(away.items()))}
        clear = [t for t, r in about.items() if r["arguable"] == "0"]
        out["fresh list without the arguable answers"][n] = [
            sum(t[0] == "bad" and t in yes for t in clear), sum(t[0] == "bad" for t in clear),
            sum(t[0] == "right" and t not in yes for t in clear), sum(t[0] == "right" for t in clear)]
        if n in SETUPS and n != "Short checker":
            out["first list"][n] = [sum(r[n] == "1" for r in first if r["label"] == "bad"),
                                    sum(r[n] == "0" for r in first if r["label"] == "right")]
    # The printed short checker is a little simpler than the one in the table.
    shown = lambda label, want: sum(sum(is_right(r["answer"], r["key"], ("tickets", "billets")) == want for r in fresh
                                        if (r["label"], r["template"]) == t) >= 3 for t in about if t[0] == label)
    out["short checker as printed"] = {"bad accepted": shown("bad", True), "right turned away": shown("right", False)}
    return out


# ---------- real answers ----------
LINE = re.compile(r"####[ \t]*([^\n]*)")
PLAIN = re.compile(r"[\s*]*([-\u2212]?)\$?([-\u2212]?)\s*(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+)[\s*]*\.?[\s*]*")


def plain(text):
    m = PLAIN.fullmatch(text)
    return None if not m else Decimal(m[3].replace(",", "")) * (-1 if m[1] or m[2] else 1)


def replies():
    for asked in ("question-only", "with-instruction"):
        for f in sorted((HERE / "../math-marking" / asked).glob("*.jsonl")):
            for line in open(f, encoding="utf-8"):
                r = json.loads(line)
                yield f"gemma {asked}", f.stem, int(r["item_id"]), r["output"]
    for m in MODELS:
        for f in sorted((HERE / "../output-limit" / m).glob("*.jsonl")):
            if f.stem in ("offsets", "prompts"):
                continue
            for line in open(f, encoding="utf-8"):
                r = json.loads(line)
                if "text" in r:
                    yield m, f.stem, int(r["doc"]), r["text"]


def real():
    keys = {}
    for line in open(HERE / "../math-marking/questions.jsonl", encoding="utf-8"):
        r = json.loads(line)
        keys[int(r["doc"])] = r["key"].replace(",", "")
    read = {(r["model"], r["run"], int(r["question"])): r for r in rows("real_lines_read.csv")}
    everything = list(replies())
    lines = [(g, run, q, m[1].strip()) for g, run, q, text in everything for m in [LINE.search(text)] if m]
    truth, marks, questions, runs = [], {n: [] for n in SETUPS}, [], []
    recorded = {"Ours, version 5", "Math-Verify, box", "Math-Verify, plain sentence"}
    memo, used = {}, 0
    for g, run, q, text in lines:
        value, key = plain(text), keys[q]
        note = None
        if value is None:
            note = read[g, run, q]
            assert note["answer_line"] == text
            used += 1
            truth.append(note["reading"])
        else:
            truth.append("right" if value == Decimal(key) else "wrong")
        questions.append(q)
        runs.append((g, run))
        for n in SETUPS:
            if n in LIVE or n not in recorded:
                if (n, key, text) not in memo:
                    rule = is_right if n == "Short checker" else {**RULES, **LIVE}[n]
                    memo[n, key, text] = bool(text) and bool(rule(text, key) if n == "Short checker" else rule(key, text))
                got = memo[n, key, text]
                assert note is None or got == (note[n] == "1"), (n, q, text)
            else:                                   # plain numbers: our run agreed with arithmetic every time
                got = note[n] == "1" if note else truth[-1] == "right"
            marks[n].append(got)
    assert used == len(read)
    truth, questions = np.array(truth), np.array(questions)
    right, wrong = truth == "right", (truth == "wrong") | (truth == "no answer")
    draw = np.random.default_rng(SEED).integers(0, N, (DRAWS, N))
    per = lambda mask: np.bincount(questions, weights=mask, minlength=N)
    out = {"replies": len(everything), "marked lines": len(lines), "read by Claude": len(read),
           "truth": {k: int(v) for k, v in sorted(Counter(truth.tolist()).items())}, "checkers": {}}
    group = np.array([f"{g} / {run}" for g, run in runs])
    for n in SETUPS:
        m = np.array(marks[n])
        away, taken = right & ~m, wrong & m
        share = per(away)[draw].sum(1) / per(right)[draw].sum(1) * 100
        lost = {r: int((away & (group == r)).sum()) for r in sorted(set(group))}
        out["checkers"][n] = {"wrong accepted": int(taken.sum()), "right turned away": int(away.sum()),
                              "from questions": len(set(questions[away].tolist())),
                              "95% range, % of right answers": [round(float(x), 3) for x in np.percentile(share, [2.5, 97.5])],
                              "most right answers lost in one run": max(lost.values())}
    a = [out["checkers"][n]["wrong accepted"] + out["checkers"][n]["right turned away"] for n in SETUPS]
    return out, a, keys, lines, everything, int((right | wrong).sum())


def ranks(v):
    v = np.array(v, float)
    return np.array([(v < x).sum() + ((v == x).sum() + 1) / 2 for x in v])


# ---------- would hedging pay? ----------
def strategies(keys, lines):
    tries = {m: defaultdict(list) for m in MODELS}
    for g, run, q, text in lines:
        if g in MODELS and re.fullmatch(r"S\d", run) and plain(text) is not None:
            tries[g][q].append(plain(text))
    show = lambda d: format(d.normalize(), "f")

    def ranked(v):
        count = Counter(v)
        return sorted(count, key=lambda x: (-count[x], v.index(x)))
    write = {"most common": lambda r: show(r[0]), "adds second choice": lambda r: " or ".join(map(show, r[:2])),
             "second choice first": lambda r: " or ".join(map(show, r[:2][::-1])),
             "every answer": lambda r: " or ".join(map(show, r)),
             "adds doubt": lambda r: show(r[0]) + ", but I'm not certain"}
    rules = {**{n: r for n, r in {**RULES, **LIVE}.items()}, "Short checker": lambda k, x: is_right(x, k), "Key anywhere": anywhere}
    draw = np.random.default_rng(SEED + 1).integers(0, N, (DRAWS, N))
    out = {"questions with more than one answer": {MODELS[m]: sum(len(set(v)) > 1 for v in tries[m].values()) for m in MODELS}}
    for n, rule in rules.items():
        score = {w: np.mean([[q in tries[m] and bool(rule(keys[q], f(ranked(tries[m][q])))) for q in range(N)] for m in MODELS], 0)
                 for w, f in write.items()}
        out[n] = {"most common": round(float(score["most common"].mean() * 100), 1)}
        for w in list(write)[1:]:
            d = score[w] - score["most common"]
            out[n][w] = [round(float(x), 1) + 0.0 for x in (d.mean() * 100, *np.percentile(d[draw].mean(1) * 100, [2.5, 97.5]))]
    return out


# ---------- the same model with and without the instruction ----------
def free(everything):
    noted = rows("free_replies.csv")
    text = {(q, run): t for g, run, q, t in everything if g == "gemma question-only"}
    for r in noted:
        whole = " ".join(text[int(r["question"]), r["run"]].split())
        assert whole.endswith(r["ending"]), r["question"]
    two = [r for r in noted if r["kind"] == "more than one answer"]
    asked = [t for g, run, q, t in everything if g == "gemma with-instruction" and run.startswith("original")]
    q = len({r["question"] for r in two})
    return {"replies each way": len(asked), "more than one answer, just the question": len(two), "from questions": q,
            "one amount in two ways": sum(r["kind"] == "one amount in two ways" for r in noted),
            "says it cannot be answered": sum(r["kind"] == "says it cannot be answered" for r in noted),
            "exact two-sided p, by question": round(2 * comb(q, 0) / 2 ** q, 4)}


def main():
    made = made_up()
    answers, mistakes, keys, lines, everything, total = real()
    bad = [made["fresh list"][n]["bad accepted"] for n in SETUPS]
    result = {**made, "real answers": answers,
              "rank correlation, fresh bad accepted and real mistakes": round(float(np.corrcoef(ranks(bad), ranks(mistakes))[0, 1]), 2),
              "answer strategies": strategies(keys, lines), "free replies": free(everything)}
    mix = lambda n, h: round(1e4 * ((1 - h) * mistakes[SETUPS.index(n)] / total + h * bad[SETUPS.index(n)] / 120), 1)
    result["mistakes in 10,000, by hedged answers in 10,000"] = {
        n: {str(h): mix(n, h / 1e4) for h in (0, 1, 10, 100)} for n in ("Ours, original", "Ours, version 5", "Math-Verify, box", "GSM8K original code")}
    a, b = (mistakes[SETUPS.index(n)] / total for n in ("Ours, original", "Ours, version 5"))
    result["version 5 is ahead once this many in 10,000 are hedged"] = round(1e4 * (b - a) / (b - a + 115 / 120), 1)
    v = rows("versions.csv")
    for r in v[1:]:
        assert all(int(r[f"batch {i} accepted"]) == 0 for i in range(1, int(r["version"]) + 1))
    path = HERE / "results.json"
    if not LIVE:
        saved = json.loads(path.read_text())["answer strategies"]
        result["answer strategies"].update({n: saved[n] for n in ("Math-Verify, box", "Math-Verify, plain sentence")})
        print("math-verify is not installed, so its recorded marks were used.")
    result = json.loads(json.dumps(result, sort_keys=True))
    if "--write" in sys.argv:
        path.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
        print("wrote results.json")
    elif result != json.loads(path.read_text()):
        sys.exit("The rebuilt numbers do not match results.json")
    else:
        print("Everything matches results.json")


if __name__ == "__main__":
    main()
