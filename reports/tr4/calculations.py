#!/usr/bin/env python3
"""Rebuild the figures in Vinci Technical Report No. 4 from the published counts.

Python 3.10 or later, standard library only. No network, model or GPU.
Run from this folder:  python3 -B calculations.py
It exits with an error if any figure in the report can't be rebuilt.
"""
import csv, hashlib, math, pathlib
from statistics import NormalDist

HERE = pathlib.Path(__file__).resolve().parent
FAILED, CHECKED = [], 0


def rows(name):
    with open(HERE / "counts" / name, newline="") as handle:
        return list(csv.DictReader(handle))


def check(label, got, reported, places):
    """Compare a rebuilt value with the value printed in the report."""
    global CHECKED
    CHECKED += 1
    # Half of the last printed digit, plus a sliver for binary rounding.
    ok = abs(got - reported) <= 0.5 * 10 ** -places + 1e-9
    if not ok:
        FAILED.append(label)
    print(f"{'ok  ' if ok else 'FAIL'} {label}: {got:.4f} (report {reported})")


def z_for(level):
    return NormalDist().inv_cdf(0.5 + level / 2)


def tango(fixed, broken, n, level):
    """Tango (1998) score interval for a paired difference, in points."""
    z = z_for(level)

    def score(delta):
        a = 2 * n
        b = -fixed - broken + (2 * n - fixed + broken) * delta
        c = -broken * delta * (1 - delta)
        q = (math.sqrt(max(b * b - 4 * a * c, 0)) - b) / (2 * a)
        variance = n * (2 * q + delta * (1 - delta))
        top = fixed - broken - n * delta
        return top / math.sqrt(variance) if variance > 0 else math.copysign(1e9, top)

    def solve(target, low, high):
        for _ in range(200):
            mid = (low + high) / 2
            low, high = (mid, high) if score(mid) > target else (low, mid)
        return (low + high) / 2

    point = (fixed - broken) / n
    return 100 * solve(z, -1 + 1e-12, point), 100 * solve(-z, point, 1 - 1e-12)


def wilson(k, n, z):
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


def newcombe(k1, n1, k2, n2, level):
    """Newcombe (1998) hybrid score interval for two separate groups, in points."""
    z = z_for(level)
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1, z)
    l2, u2 = wilson(k2, n2, z)
    d = p1 - p2
    return (100 * (d - math.hypot(p1 - l1, u2 - p2)), 100 * (d + math.hypot(u1 - p1, p2 - l2)))


def t_quantile(p, df):
    """Student t quantile by bisection on a numerically integrated density."""
    k = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    density = lambda x: k * (1 + x * x / df) ** (-(df + 1) / 2)

    def cdf(x, steps=2000):
        h = x / steps
        total = density(0) + density(x)
        total += sum((4 if i % 2 else 2) * density(i * h) for i in range(1, steps))
        return 0.5 + total * h / 3

    low, high = 0.0, 20.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if cdf(mid) < p else (low, mid)
    return (low + high) / 2


depth = {(r["test"], int(r["passes"])): r for r in rows("accuracy_by_depth.csv")}
pairs = {(r["test"], int(r["passes_from"]), int(r["passes_to"])): r for r in rows("paired_counts.csv")}
right = lambda t, p: int(depth[t, p]["right"])
size = lambda t, p=3: int(depth[t, p]["questions"])
acc = lambda t, p: 100 * right(t, p) / size(t, p)
LAYOUTS = ("6x16", "4x24", "3x32")

print("Internal checks")
for (t, a, b), r in pairs.items():
    both, fixed, broken, neither = (int(r[k]) for k in ("both_right", "fixed", "broken", "both_wrong"))
    assert both + broken == right(t, a) and both + fixed == right(t, b), (t, a, b)
    assert both + fixed + broken + neither == size(t, a), (t, a, b)
for (t, p), r in depth.items():
    if r["old_tag_right_locker"]:
        assert sum(int(r[k]) for k in ("right", "old_tag_right_locker", "tag_of_another_locker", "code_not_in_text", "no_answer_or_other_form")) == int(r["questions"]), (t, p)
print("ok   every paired table adds up to its totals, and every answer has one type\n")

print("Section 4, gains from three to eight passes")
for t, base, deep, gain, low, high, removed in (
    ("6x16", 58.0, 73.4, 15.4, 12.2, 18.6, 37), ("4x24", 60.5, 82.7, 22.2, 19.2, 25.3, 56), ("3x32", 56.8, 89.8, 33.0, 29.9, 36.2, 76)):
    r = pairs[t, 3, 8]
    lo, hi = tango(int(r["fixed"]), int(r["broken"]), size(t), 0.95)
    check(f"{t} three passes", acc(t, 3), base, 1)
    check(f"{t} eight passes", acc(t, 8), deep, 1)
    check(f"{t} gain", acc(t, 8) - acc(t, 3), gain, 1)
    check(f"{t} interval low", lo, low, 1)
    check(f"{t} interval high", hi, high, 1)
    check(f"{t} mistakes removed", 100 * (acc(t, 8) - acc(t, 3)) / (100 - acc(t, 3)), removed, 0)
for t in LAYOUTS:
    for p in (1, 2, 4, 5, 6, 7, 8):
        r = pairs[t, 3, p]
        lo, hi = tango(int(r["fixed"]), int(r["broken"]), size(t), 1 - 0.05 / 7)
        CHECKED += 1
        assert (hi < 0) if p < 3 else (lo > 0), (t, p)
print("ok   all 21 planned comparisons are clear at 99.29%")
for t, p4, p5, p68, share in (("6x16", 11.4, 3.4, 0.2, 96), ("4x24", 13.0, 5.9, 1.1, 85), ("3x32", 21.1, 7.7, 1.4, 87)):
    check(f"{t} points for pass 4", acc(t, 4) - acc(t, 3), p4, 1)
    check(f"{t} points for pass 5", acc(t, 5) - acc(t, 4), p5, 1)
    check(f"{t} points per pass, 6 to 8", (acc(t, 8) - acc(t, 5)) / 3, p68, 1)
    check(f"{t} share of the gain by pass 5", 100 * (acc(t, 5) - acc(t, 3)) / (acc(t, 8) - acc(t, 3)), share, 0)
check("6x16 points per pass, 9 to 16", (acc("6x16", 16) - acc("6x16", 8)) / 8, 0.1, 1)
check("4x24 points per pass, 9 to 16", (acc("4x24", 16) - acc("4x24", 8)) / 8, 0.6, 1)

print("\nSection 4, past eight passes")
for p, value in ((9, 74.1), (10, 74.9), (12, 74.9), (16, 74.3)):
    check(f"6x16 at {p}", acc("6x16", p), value, 1)
ends = [tango(int(pairs["6x16", 8, p]["fixed"]), int(pairs["6x16", 8, p]["broken"]), 1000, 1 - 0.05 / 9) for p in (9, 10, 12, 16)]
check("6x16 lowest end", min(e[0] for e in ends), -2.4, 1)
check("6x16 highest end", max(e[1] for e in ends), 4.5, 1)
for p, a, g, lo, hi in ((12, 86.4, 3.7, 1.7, 5.9), (16, 87.6, 4.9, 2.6, 7.4)):
    r = pairs["4x24", 8, p]
    e = tango(int(r["fixed"]), int(r["broken"]), 1000, 1 - 0.05 / 3)
    check(f"4x24 at {p}", acc("4x24", p), a, 1)
    check(f"4x24 gain, eight to {p}", acc("4x24", p) - acc("4x24", 8), g, 1)
    check(f"4x24 interval low, eight to {p}", e[0], lo, 1)
    check(f"4x24 interval high, eight to {p}", e[1], hi, 1)
r = pairs["4x24", 12, 16]
e = tango(int(r["fixed"]), int(r["broken"]), 1000, 0.95)
check("4x24 sixteen against twelve", acc("4x24", 16) - acc("4x24", 12), 1.2, 1)
check("4x24 sixteen against twelve, low", e[0], -0.2, 1)
check("4x24 sixteen against twelve, high", e[1], 2.7, 1)

print("\nSection 4, steps between layouts (a rough check made afterward)")
def gain_variance(t):
    r = pairs[t, 3, 8]
    f, b, n = int(r["fixed"]), int(r["broken"]), size(t)
    return (f + b - (f - b) ** 2 / n) / n ** 2
for a, b, step, lo, hi in (("6x16", "4x24", 6.8, 2.4, 11.2), ("4x24", "3x32", 10.8, 6.4, 15.2)):
    d = (acc(b, 8) - acc(b, 3)) - (acc(a, 8) - acc(a, 3))
    half = 100 * 1.959964 * math.sqrt(gain_variance(a) + gain_variance(b))
    check(f"{a} to {b}", d, step, 1)
    check(f"{a} to {b}, low", d - half, lo, 1)
    check(f"{a} to {b}, high", d + half, hi, 1)

print("\nSection 5, kinds of mistake")
for t, p, ok, old, other in (("6x16", 1, 170, 827, 3), ("6x16", 3, 580, 419, 1), ("6x16", 8, 734, 266, 0), ("4x24", 1, 109, 888, 3), ("4x24", 3, 605, 395, 0),
                             ("4x24", 8, 827, 173, 0), ("3x32", 1, 65, 887, 8), ("3x32", 3, 545, 414, 1), ("3x32", 8, 862, 98, 0)):
    r = depth[t, p]
    check(f"{t} at {p}, right", right(t, p), ok, 0)
    check(f"{t} at {p}, old tag", int(r["old_tag_right_locker"]), old, 0)
    check(f"{t} at {p}, other", size(t, p) - right(t, p) - int(r["old_tag_right_locker"]), other, 0)
old = lambda p: int(depth["6x16", p]["old_tag_right_locker"]) / 10
check("6x16 points from fewer old tags", old(3) - old(8), 15.3, 1)
check("6x16 points from the rest", (acc("6x16", 8) - acc("6x16", 3)) - (old(3) - old(8)), 0.1, 1)

print("\nSection 6, do the gains last")
for a, b, f, k in ((3, 4, 127, 13), (4, 5, 56, 22), (5, 6, 40, 45), (6, 7, 37, 31), (7, 8, 31, 26), (8, 16, 73, 64)):
    r = pairs["6x16", a, b]
    check(f"{a} to {b} fixed", int(r["fixed"]), f, 0)
    check(f"{a} to {b} broken", int(r["broken"]), k, 0)
last = next(r for r in rows("persistence.csv") if r["test"] == "6x16" and r["passes"] == "16")
k1, n1, k2, n2 = (int(last[k]) for k in ("fixed_at_four_still_right", "fixed_at_four", "missed_at_four_now_right", "missed_at_four"))
e = newcombe(k1, n1, k2, n2, 1 - 0.05 / 8)
check("early repairs still right at sixteen", 100 * k1 / n1, 83, 0)
check("missed at four, right at sixteen", 100 * k2 / n2, 49, 0)
check("gap", 100 * (k1 / n1 - k2 / n2), 34, 0)
check("gap, low", e[0], 21, 0)
check("gap, high", e[1], 45, 0)
same = rows("stability_6x16.csv")[0]
assert sum(map(int, same.values())) == 1000
for r in rows("persistence.csv"):
    t, p = r["test"], int(r["passes"])
    assert int(r["fixed_at_four_still_right"]) + int(r["missed_at_four_now_right"]) == int(pairs[t, 3, p]["fixed"]) if (t, 3, p) in pairs else True
    level = 1 - 0.05 / (8 if t == "6x16" else 4)
    lo, _ = newcombe(*(int(r[k]) for k in ("fixed_at_four_still_right", "fixed_at_four", "missed_at_four_now_right", "missed_at_four")), level)
    CHECKED += 1
    assert lo > 0, (t, p)
print("ok   early repairs stay ahead at every depth, on all three layouts")

print("\nSection 8, sampling")
s = {int(r["passes"]): r for r in rows("sampling_6x16.csv")}
sampled = lambda p: 100 * int(s[p]["right"]) / int(s[p]["answers"])
check("sampled at three", sampled(3), 44.5, 1)
check("sampled at eight", sampled(8), 66.2, 1)
g = {r["measure"]: r for r in rows("sampling_gain_6x16.csv")}
for name, mean, lo, hi in (("sampled gain three to eight", 21.7, 18.9, 24.5), ("sampled gain minus single-answer gain", 6.3, 3.8, 8.8)):
    r = g[name]
    m, sd, n = 100 * float(r["mean"]), 100 * float(r["standard_deviation"]), int(r["questions"])
    half = t_quantile(0.5 + float(r["interval_level"]) / 2, n - 1) * sd / math.sqrt(n)
    check(name, m, mean, 1)
    check(name + ", low", m - half, lo, 1)
    check(name + ", high", m + half, hi, 1)
check("sampled gain agrees with the totals", sampled(8) - sampled(3), 21.7, 1)
check("shortfall at three", acc("6x16", 3) - sampled(3), 13.5, 1)
check("shortfall at eight", acc("6x16", 8) - sampled(8), 7.2, 1)
check("mistakes removed, sampled", 100 * (sampled(8) - sampled(3)) / (100 - sampled(3)), 39, 0)

print("\nSection 9, short reading questions")
check("three passes", acc("squad", 3), 83.5, 1)
check("eight passes", acc("squad", 8), 84.1, 1)
for a, b, d, lo, hi, level, t in ((3, 8, 0.6, -0.5, 1.6, 0.95, "squad"), (3, 1, -1.1, -2.4, 0.3, 0.99, "squad-near")):
    r = pairs[t, a, b]
    e = tango(int(r["fixed"]), int(r["broken"]), 1967, level)
    check(f"{t} {b} against {a}", acc(t, b) - acc(t, a), d, 1)
    check(f"{t} {b} against {a}, low", e[0], lo, 1)
    check(f"{t} {b} against {a}, high", e[1], hi, 1)
check("one pass, exact wording", acc("squad", 1) - acc("squad", 3), -3.2, 1)
for p in (4, 5, 6, 7, 8):
    r = pairs["squad", 3, p]
    e = tango(int(r["fixed"]), int(r["broken"]), 1967, 0.99)
    CHECKED += 1
    assert e[0] < 0 < e[1], p
print("ok   no setting from four to eight is clear of three at 99%")

print("\nSection 15, the planned test")
check("J with no double success in 200 pairs", 100 * (1 - 0.025 ** (1 / 200)), 1.8, 1)
for disagree, pairs_needed in ((0.15, 470), (0.25, 780)):
    need = (1.959964 * math.sqrt(disagree) + 0.841621 * math.sqrt(disagree - 0.05 ** 2)) ** 2 / 0.05 ** 2
    check(f"pairs needed at {disagree:.0%} disagreement", need, pairs_needed, -1)

print("\nAppendix A")
TABLE = {1: (17.0, 11.5, 10.9, 7.0, 6.8, 3.8, 80.3), 2: (34.7, 30.3, 28.5, 25.4, 24.5, 22.0, 83.4), 3: (58.0, 55.2, 60.5, 58.8, 56.8, 55.4, 83.5),
         4: (69.4, 67.4, 73.5, 72.3, 77.9, 77.2, 84.0), 5: (72.8, 71.0, 79.4, 78.5, 85.6, 85.2, 84.1), 6: (72.3, 70.5, 82.3, 81.5, 88.9, 88.5, 84.4),
         7: (72.9, 71.1, 82.8, 82.1, 89.9, 89.6, 84.0), 8: (73.4, 71.6, 82.7, 81.9, 89.8, 89.5, 84.1)}
for p, line in TABLE.items():
    for i, (t, tags) in enumerate((("6x16", 16), ("4x24", 24), ("3x32", 32))):
        check(f"{t} at {p}", acc(t, p), line[2 * i], 1)
        check(f"{t} at {p}, adjusted", 100 * (acc(t, p) / 100 - 1 / tags) / (1 - 1 / tags), line[2 * i + 1], 1)
    check(f"reading at {p}", acc("squad", p), line[6], 1)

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
