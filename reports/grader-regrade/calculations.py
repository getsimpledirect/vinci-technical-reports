#!/usr/bin/env python3
"""Work out the figures in "We tested a fix for our grader. Nothing changed." from counts.csv.

Python 3.10 or later, standard library only:  python3 -B calculations.py
"""
import csv
import hashlib
import math
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "counts.csv", newline="")))
count = {(r["section"], r["what"]): (int(r["count"]), int(r["of"])) for r in rows}
z = NormalDist().inv_cdf
FAILED = CHECKED = 0


def check(name, got, reported, places=0):
    global FAILED, CHECKED
    CHECKED += 1
    ok = got == reported if isinstance(reported, tuple) else math.floor(got * 10 ** places + 0.5) / 10 ** places == reported
    FAILED += not ok
    print(("ok  " if ok else "FAIL"), f"{name}: {got if isinstance(got, (int, tuple)) else round(got, 4)} (article {reported})")


def at(section, what):
    return count[section, what]


def share(section, what):
    k, n = at(section, what)
    return 100 * k / n


def exact_range(k, n):
    """Clopper-Pearson 95% interval, by bisection on the binomial tail."""
    tail = lambda p, a, b: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(a, b + 1))
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return 100 * lo
    return (0.0 if k == 0 else solve(lambda p: tail(p, k, n) < 0.025)), solve(lambda p: tail(p, 0, k) > 0.025)


def fisher(a, n1, b, n2):
    p = lambda x: math.comb(n1, x) * math.comb(n2, a + b - x) / math.comb(n1 + n2, a + b)
    return sum(p(x) for x in range(max(0, a + b - n2), min(n1, a + b) + 1) if p(x) <= p(a) * (1 + 1e-9))


RUN = "run"
gpt, dev = at(RUN, "gpt-oss-20b passed"), at(RUN, "Devstral Small 2 24B passed")
print("The run")
check("gpt-oss-20b pass rate", 100 * gpt[0] / gpt[1], 3.5, 1)
check("Devstral pass rate", 100 * dev[0] / dev[1], 1.8, 1)
check("answers in the wrong part, of 114", 114 - at(RUN, "answers where the original found its section")[0], 112)
check("  as a percentage", 100 * 112 / 114, 98)
check("sections the repaired version found", 2 + 40, 42)
check("2 + 40 + 72", 2 + 40 + 72, 114)
check("answers whose text didn't change", 114 - 95, 19)
finished = at(RUN, "gpt-oss-20b finished normally")[0] + at(RUN, "Devstral Small 2 24B finished normally")[0]
check("attempts that finished", finished, 93)
check("attempts that ended early", 114 - finished, 21)
check("  8 + 6 + 6 + 1", sum(k for (s, w), (k, n) in count.items() if w.startswith("ended early")), 21)
check("GPU time of the regrade against the run, percent", 100 * 0.02 / 0.67, 3)

print("\nHow much zero can tell you")
for n, reported in ((114, 2.6), (95, 3.1), (93, 3.2), (40, 7.2), (19, 14.6)):
    check(f"highest flip rate that fits none in {n}", 100 * (1 - 0.05 ** (1 / n)), reported, 1)

print("\nCan the test rank the two models?")
for (k, n), low, high, places in ((gpt, 0.4, 12.1, 1), (dev, 0.04, 9.4, 2)):
    a, b = exact_range(k, n)
    check(f"range for {k} of {n}, low", a, low, places)
    check(f"range for {k} of {n}, high", b, high, 1)
check("Fisher's exact test, this run", fisher(*gpt, *dev), 1.0, 1)
POOL = "older runs pooled with this one"
g, d = at(POOL, "gpt-oss-20b passed"), at(POOL, "Devstral Small 2 24B passed")
p1, p2 = g[0] / g[1], d[0] / d[1]
check("pooled gpt-oss-20b", 100 * p1, 7.4, 1)
check("pooled Devstral", 100 * p2, 5.7, 1)
pooled = (g[0] + d[0]) / (g[1] + d[1])
stat = (p1 - p2) / math.sqrt(pooled * (1 - pooled) * (1 / g[1] + 1 / d[1]))
check("p-value for the pooled gap", 2 * (1 - NormalDist().cdf(abs(stat))), 0.30, 2)
mean = (p1 + p2) / 2
need = (z(0.975) * math.sqrt(2 * mean * (1 - mean)) + z(0.80) * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2
check("attempts per model, to the nearest 100", 100 * round(need / 100), 3300)
se = math.sqrt(2 * mean * (1 - mean) / 57)
se1 = math.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / 57)
power = 1 - NormalDist().cdf((z(0.975) * se - (p1 - p2)) / se1) + NormalDist().cdf((-z(0.975) * se - (p1 - p2)) / se1)
check("chance a run of 57 catches it, percent", 100 * power, 7)
for rho, reported in ((0.25, 4900), (0.5, 6600), (1, 9800)):
    check(f"attempts if tries agree at {rho}", 100 * round(need * (1 + 2 * rho) / 100), reported)

print("\nThe generous grader")
ONE = "one task marked again"
old, new, lost = (at(ONE, w)[0] for w in ("passed by the original grader", "passed by the replacement", "went from pass to fail"))
total = at(ONE, "passed by the original grader")[1]
check("original pass rate", 100 * old / total, 56.9, 1)
check("replacement pass rate", 100 * new / total, 10.7, 1)
check("failed by each", (total - old, total - new), (688, 1426))
check("went from fail to pass", new - (old - lost), 2)
check("wrong answers passed, going by the replacement, percent", 100 * lost / (total - new), 52)
check("passes deserved, going by the replacement, percent", 100 * (old - lost) / old, 19)
q = old / total
for f, reported in ((0.10, 92), (0.30, 68), (0.50, 24)):
    check(f"passes deserved if {f:.0%} of wrong answers pass", 100 * ((q - f) / (1 - f)) / q, reported)
S = "stricter checks"
check("gpt-oss and Devstral passed", share(S, "gpt-oss-20b and Devstral answers the original grader passed"), 79)
check("  of those, named the problem", share(S, "of those passes that named the real problem"), 95)
check("Qwen passed", share(S, "Qwen answers the original grader passed"), 47)
check("Qwen answers that named the problem", share(S, "Qwen answers that named the real problem"), 14)
first = 39 / 52
check("first group that named the problem, at least, percent", 100 * first, 75)
check("times as good, by the grader", (41 / 52) / (210 / 446), 1.7, 1)
check("times as good, by the question, whole number", int(first / (61 / 446)), 5)
check("answers in both groups", 52 + 446, 498)

sums = {name: digest for digest, name in (line.split("  ") for line in (HERE / "checksums.sha256").read_text().splitlines())}
for name, digest in sums.items():
    assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, f"{name} has changed"
print(f"\n{CHECKED} checks, {FAILED} failed. {len(sums)} files match their checksums.")
raise SystemExit(1 if FAILED else 0)
