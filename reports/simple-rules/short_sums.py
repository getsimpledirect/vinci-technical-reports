"""Forty quick sums on the numbers in a GSM8K question. None of them reads the words.

The best sum is picked on the first 659 questions and scored on the other 660.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path


def sums(v):
    a = {"first": v[0], "last": v[-1], "largest": max(v), "smallest": min(v), "sum of all": sum(v), "count of numbers": len(v)}
    p = 1
    for x in v:
        p *= x
    a["product of all"] = p
    if len(v) > 1:
        named = {"first two": (v[0], v[1]), "last two": (v[-2], v[-1]), "first and last": (v[0], v[-1]),
                 "largest two": tuple(sorted(v)[-1:-3:-1]), "smallest two": tuple(sorted(v)[:2])}
        for n, (x, y) in named.items():
            a[f"{n}, added"] = x + y
            a[f"{n}, multiplied"] = x * y
            a[f"{n}, difference"] = abs(x - y)
            if y:
                a[f"{n}, first over second"] = x / y
            if x:
                a[f"{n}, second over first"] = y / x
        a["largest minus the rest"] = 2 * max(v) - sum(v)
        a["product of all but last, plus last"] = p / v[-1] + v[-1] if v[-1] else None
        a["sum of all but last, times last"] = (sum(v) - v[-1]) * v[-1]
    if len(v) > 2:
        a["first times second, plus third"] = v[0] * v[1] + v[2]
        a["first times second, minus third"] = v[0] * v[1] - v[2]
        a["first minus second, times third"] = (v[0] - v[1]) * v[2]
        a["first plus second, times third"] = (v[0] + v[1]) * v[2]
        a["first minus second minus third"] = v[0] - v[1] - v[2]
    return a


def run(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        q = json.loads(line)
        key = float(str(q["key"]).replace(",", ""))
        v = [float(x) for x in re.findall(r"\d[\d,]*\.?\d*", q["question"].replace(",", ""))]
        rows.append({k: x is not None and abs(x - key) < 1e-6 for k, x in sums(v).items()} if v else {})
    half = len(rows) // 2
    right = Counter(k for r in rows[:half] for k, ok in r.items() if ok)
    best = max(sorted(right), key=lambda k: right[k])
    return {"rule": best, "chosen_on": [right[best], half],
            "scored_on": [sum(r.get(best, False) for r in rows[half:]), len(rows) - half],
            "rules": len({k for r in rows for k in r})}


if __name__ == "__main__":
    print(run(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent / "../math-marking/questions.jsonl"))
