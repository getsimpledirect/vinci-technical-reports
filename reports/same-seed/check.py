#!/usr/bin/env python3
"""Recount the numbers in "Same model, same seed, different text".

Run it from this folder with Python 3.10 or later. It needs no packages, no
network and no model weights. The back-to-back replies are already public in
../output-limit, so they aren't copied here. Use --output-limit PATH if that
folder is somewhere else.
"""
import argparse, csv, gzip, hashlib, json, math, pathlib, random, re, sys

HERE = pathlib.Path(__file__).resolve().parent
MODELS = {"g41": "Granite 4.1 8B", "g42": "Granite 4.2 8B", "g30": "Granite 4.1 30B", "q38": "Qwen3.8-27B"}
PINNED = json.loads((HERE / "back-to-back.json").read_text())
STRICT = re.compile(r"#### (\-?[0-9\.\,]+)")
problems = []


def rows(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", newline="\n") as f:
        return {r["doc"]: r for r in map(json.loads, f)}


def norm(s):
    """The grader's reading of a number: no commas, dollar signs or final period."""
    return re.sub(r"\.$", "", s.replace(",", "").replace("$", "")).lower()


def answer(text):
    m = STRICT.search(text or "")
    return norm(m.group(1)) if m else None


def say(label, got, want):
    ok = got == want
    if not ok:
        problems.append(label)
    print(f"  {'ok ' if ok else 'BAD'} {label}: {got}" + ("" if ok else f"   article says {want}"))


def pct(a, b, places=1):
    return round(100 * a / b + 1e-9, places)


def compare(first, second, key):
    """One row per question: did the wording, the final answer and the mark change?"""
    out = []
    for doc in sorted(key):
        a, b = first[doc], second[doc]
        x, y = answer(a["text"]), answer(b["text"])
        out.append(dict(doc=doc, same=a["text"] == b["text"], ans=x != y, x=x, y=y,
                        r1=x == key[doc], r2=y == key[doc], a=a, b=b))
    return out


def counts(p):
    return (sum(not r["same"] for r in p), sum(r["ans"] for r in p), sum(r["r1"] != r["r2"] for r in p),
            sum(r["r1"] and not r["r2"] for r in p), sum(r["r2"] and not r["r1"] for r in p),
            pct(sum(r["r1"] for r in p), len(p)), pct(sum(r["r2"] for r in p), len(p)))


def length_gap(by_model, length, groups=5, resamples=1000, seed=0):
    """How much more often a held reply was right than a changed one, for replies
    of similar length. Each model's questions are split into equal groups by length."""
    data = []
    for tag, p in by_model.items():
        order = sorted(range(len(p)), key=lambda i: (length(p[i]), p[i]["doc"]))
        for rank, i in enumerate(order):
            data.append(((tag, rank * groups // len(order)), p[i]["same"], p[i]["r1"]))

    def gap(sample):
        cell = {}
        for g, same, right in sample:
            c = cell.setdefault(g, [0, 0, 0, 0])
            c[0 if same else 2] += 1
            c[1 if same else 3] += right
        top = bottom = 0
        for n1, k1, n0, k0 in cell.values():
            if n1 and n0:
                w = n1 * n0 / (n1 + n0)
                top += w * (k1 / n1 - k0 / n0)
                bottom += w
        return 100 * top / bottom

    rng = random.Random(seed)
    draws = sorted(gap(rng.choices(data, k=len(data))) for _ in range(resamples))
    return gap(data), draws[int(.025 * resamples)], draws[int(.975 * resamples) - 1]


def near(label, got, want, slack):
    ok = abs(got - want) <= slack
    if not ok:
        problems.append(label)
    print(f"  {'ok ' if ok else 'BAD'} {label}: {got:.1f} (article {want})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--output-limit", type=pathlib.Path, default=HERE.parent / "output-limit")
    args = ap.parse_args()
    questions = rows(HERE / "questions.jsonl")
    key = {d: norm(q["key"]) for d, q in questions.items()}
    say("questions", len(key), 1319)

    print("\nBack to back: the same questions twice on one server, 48 at once")
    want = {"g41": (312, 23, 14, 7, 7, 90.1, 90.1), "g42": (371, 36, 28, 13, 15, 87.6, 87.7),
            "g30": (319, 25, 19, 5, 14, 90.3, 91.0), "q38": (192, 15, 11, 8, 3, 89.1, 88.7)}
    A = {}
    for tag, name in MODELS.items():
        pair = []
        for part in ("P.jsonl", "P2.jsonl"):
            path = args.output_limit / tag / part
            if not path.is_file():
                sys.exit(f"Missing {path}. Get reports/output-limit from the same repository, or pass --output-limit.")
            if hashlib.sha256(path.read_bytes()).hexdigest() != PINNED[f"{tag}/{part}"]:
                sys.exit(f"{path} isn't the file this article used.")
            pair.append(rows(path))
        A[tag] = compare(*pair, key)
        say(f"{name}: wording, answer, mark, right to wrong, wrong to right, score 1, score 2", counts(A[tag]), want[tag])
    a = [r for p in A.values() for r in p]
    say("all four: pairs, wording, answer, mark, right to wrong, wrong to right", (len(a),) + counts(a)[:5], (5276, 1194, 99, 72, 33, 39))
    say("reworded but same answer", sum(not r["same"] and not r["ans"] for r in a), 1095)
    say("answer changed but not the mark", sum(r["ans"] and r["r1"] == r["r2"] for r in a), 27)
    cut = lambda r: r["a"]["finish"] != "stop" or r["b"]["finish"] != "stop"
    flip = lambda r: r["r1"] != r["r2"]
    c, f = [r for r in a if cut(r)], [r for r in a if not cut(r)]
    say("pairs with a cut-off reply, marks changed, percent", (len(c), sum(map(flip, c)), pct(sum(map(flip, c)), len(c))), (307, 45, 14.7))
    say("pairs where both finished, marks changed, percent", (len(f), sum(map(flip, f)), pct(sum(map(flip, f)), len(f))), (4969, 27, .5))
    say("changed marks with a cut-off reply, by model", {t: sum(cut(r) and flip(r) for r in p) for t, p in A.items()}, {"g41": 4, "g42": 24, "g30": 9, "q38": 8})
    say("Figure 2, cut-off part of each bar", (sum(cut(r) and not r["same"] for r in a), sum(cut(r) and r["ans"] for r in a), sum(cut(r) and flip(r) for r in a)), (156, 65, 45))

    print("\nThe roommates example (question 752, Granite 4.1 8B)")
    r = next(r for r in A["g41"] if r["doc"] == 752)
    say("first answer, second answer, key", (r["x"], r["y"], key[752]), ("300", "240", "240"))
    say("the two replies split after 'among'", r["a"]["text"].split("among")[0] == r["b"]["text"].split("among")[0], True)

    print("\nReply probability, back to back")
    held = [r for r in a if r["same"]]
    d = sorted(abs(r["a"]["lp"] - r["b"]["lp"]) for r in held)
    say("matching replies, with a different number", (len(d), sum(x > 0 for x in d)), (4082, 4067))
    say("typical and largest difference", (round((d[2040] + d[2041]) / 2, 2), round(d[-1], 2)), (.07, .94))
    edges = [0, .01, .03, .1, .3, 9]
    say("Figure 3 bars", [sum(x == 0 for x in d)] + [sum(lo < x <= hi for x in d) for lo, hi in zip(edges, edges[1:])], [15, 405, 618, 1687, 1228, 129])
    for tag, want_rate in {"g41": 440, "g42": 360, "g30": 450, "q38": 920}.items():
        seen = switches = 0
        for r in A[tag]:
            t, u = r["a"]["text"], r["b"]["text"]
            if r["same"]:
                seen += r["a"]["toks"]
            else:
                at = next((i for i, (m, n) in enumerate(zip(t, u)) if m != n), min(len(t), len(u)))
                seen += r["a"]["toks"] * at / max(len(t), 1) + 1
                switches += 1
        say(f"{MODELS[tag]}: about one switch in this many tokens", int(round(seen / switches, -1)), want_rate)
    say("Granite 4.1 8B: average tokens, percent matching", (round(sum(r["a"]["toks"] for r in A["g41"]) / 1319), round(100 * sum(r["same"] for r in A["g41"]) / 1319)), (124, 76))

    print("\nRestart: the same questions before and after restarting the server")
    want = {"g41": (296, 29, 19, 12, 7, 89.4, 89.0), "g42": (396, 52, 36, 18, 18, 83.2, 83.2),
            "g30": (304, 15, 14, 6, 8, 90.2, 90.4), "q38": (273, 19, 18, 11, 7, 70.9, 70.6)}
    B, seeds = {}, {}
    for tag, name in MODELS.items():
        run = {arm: rows(HERE / "restart" / tag / f"{arm}.jsonl.gz") for arm in ("s1234", "restart", "s5678", "s9012")}
        for arm, data in run.items():
            wrong = [doc for doc, r in data.items() if (answer(r["text"]) == key[doc]) != bool(r["right"])]
            if wrong:
                problems.append(f"{tag} {arm} marks")
                print(f"  BAD {name} {arm}: our reading differs from the saved mark on {len(wrong)} questions")
        B[tag] = compare(run["s1234"], run["restart"], key)
        say(f"{name}: wording, answer, mark, right to wrong, wrong to right, score 1, score 2", counts(B[tag]), want[tag])
        for x, y in (("s1234", "s5678"), ("s1234", "s9012"), ("s5678", "s9012")):
            seeds[tag, x, y] = counts(compare(run[x], run[y], key))[:3:2]
        if tag == "q38":
            say("Qwen: blank replies per run", [sum(not r["text"].strip() for r in run[k].values()) for k in ("s1234", "restart", "s5678", "s9012")], [61, 59, 76, 71])
            say("Qwen: replies with no final answer, first pair", [sum(answer(r["text"]) is None for r in run[k].values()) for k in ("s1234", "restart")], [358, 361])
    b = [r for p in B.values() for r in p]
    say("all four: pairs, wording, answer, mark, right to wrong, wrong to right", (len(b),) + counts(b)[:5], (5276, 1269, 115, 87, 47, 40))
    say("reworded but same answer", sum(not r["same"] and not r["ans"] for r in b), 1154)
    main_seeds = {k: v for k, v in seeds.items() if k[1] == "s1234"}
    say("new examples: fewest and most reworded, percent", (round(100 * min(v[0] for v in main_seeds.values()) / 1319), pct(max(v[0] for v in main_seeds.values()), 1319)), (88, 99.5))
    say("new examples: fewest and most marks changed", (min(v[1] for v in main_seeds.values()), max(v[1] for v in main_seeds.values())), (72, 350))
    ratio = [v[1] / counts(B[k[0]])[2] for k, v in main_seeds.items()]
    say("new examples against a restart, lowest and highest multiple", (round(min(ratio)), round(max(ratio))), (4, 19))

    print("\nBoth larger tests")
    both = a + b
    say("pairs, replies, reworded, same answer, marks changed", (len(both), 2 * len(both), counts(both)[0], sum(not r["same"] and not r["ans"] for r in both), counts(both)[2]), (10552, 21104, 2463, 2249, 159))
    for label, p, w in (("back to back", a, (91.6, 81.4)), ("restart", b, (85.2, 77.9))):
        s, n = [r for r in p if r["same"]], [r for r in p if not r["same"]]
        say(f"right when the wording held, when it changed ({label})", (pct(sum(r["r1"] for r in s), len(s)), pct(sum(r["r1"] for r in n), len(n))), w)

    def same_number(r):
        try:
            return r["ans"] and float(r["x"]) == float(r["y"])
        except (TypeError, ValueError):  # one reply has no answer, or not a proper number
            return False

    say("marks changed only by how the number was written", (sum(flip(r) and same_number(r) for r in a), sum(flip(r) and same_number(r) for r in b)), (1, 1))
    toks = lambda r: r["a"]["toks"] + r["b"]["toks"]
    chars = lambda r: len(r["a"]["text"]) + len(r["b"]["text"])
    for label, data, length, w in (("back to back", A, toks, (5, 3.0, 7.2)), ("back to back, no cut-offs", {t: [r for r in p if not cut(r)] for t, p in A.items()}, toks, (2, None, None)), ("restart", B, chars, (2, -.7, 3.9))):
        g = length_gap(data, length)
        near(f"gap for replies of similar length, {label}", g[0], w[0], .75)
        if w[1] is not None:
            near("  low end", g[1], w[1], .05)
            near("  high end", g[2], w[2], .05)
    for n, w in ((120, (1.6, 3.0)), (300, (1.0, 1.9)), (1319, (.5, .9))):
        say(f"95% range on a {n}-question test, points", tuple(round(196 * math.sqrt(k / 1319 / n), 1) for k in (11, 36)), w)

    print("\nSplitting the two seeds (Granite 4.1 8B)")
    split = {p.name.split(".")[0]: rows(p) for p in sorted((HERE / "seed-split").glob("*.jsonl.gz"))}
    base = split["examples1234_server1234"]
    marks = lambda x, y: counts(compare(x, y, key))[2]
    say("new examples only, marks changed", [marks(base, split[f"examples{n}_server1234"]) for n in (9012, 5678)], [69, 80])
    say("new server seed only, marks changed", [marks(base, split[f"examples1234_server{n}"]) for n in (9012, 5678)], [11, 15])
    first, again = (rows(HERE / "restart" / "g41" / f"{arm}.jsonl.gz") for arm in ("s1234", "restart"))
    other = rows(HERE / "restart" / "g41" / "s5678.jsonl.gz")
    say("nothing changed, marks changed", sorted([marks(first, base), marks(again, base), marks(first, again), marks(other, split["examples5678_server5678"])]), [12, 16, 17, 19])

    print("\nShort series: 120 questions")
    short = HERE / "short-series"
    with open(short / "pairs.csv", newline="") as fh:
        pairs = [dict(p, differ=int(p["differ"])) for p in csv.DictReader(fh)]
    with open(short / "passes.csv", newline="") as fh:
        passes = list(csv.DictReader(fh))
    run = {}
    for p in passes:
        folder = p["printout"].removesuffix(".txt")
        data = rows(short / "replies" / folder / f"{p['pass']}.jsonl")
        if len(data) != 120:
            problems.append(f"{folder} {p['pass']} has {len(data)} replies")
        run[folder, p["pass"]] = {doc: r.get("text", r.get("text_sha256")) for doc, r in data.items()}
        if sum(r["finish"] != "stop" for r in data.values()) != int(p["not_stopped_normally"]):
            problems.append(f"{folder} {p['pass']} finish reasons")
    differ = lambda x, y: sum(x[doc] != y[doc] for doc in x)
    home = {name: folder for folder, name in run if folder.startswith("series")}
    wrong = 0
    for p in pairs:
        folder = p["printout"].removesuffix(".txt")
        x, y = ((home[n], n) if folder == "across-series" else (folder, n) for n in (p["pass_1"], p["pass_2"]))
        wrong += differ(run[x], run[y]) != p["differ"]
    say("pairs in pairs.csv, and how many don't match the replies", (len(pairs), wrong), (44, 0))
    main_runs = {name: run[folder, name] for name, folder in home.items() if name != "d1"}
    is_busy = {p["pass"]: p["at_once"] == "48" for p in passes if p["part"] == "main"}
    busy = [n for n in main_runs if is_busy[n]]
    gaps = [differ(main_runs[x], main_runs[y]) for i, x in enumerate(busy) for y in busy[i + 1:]]
    say("busy runs, pairs, smallest and largest gap", (len(busy), len(gaps), min(gaps), max(gaps)), (8, 28, 31, 60))
    say("quiet runs that match series 1 with the cache off", sorted(n for n in main_runs if not is_busy[n] and differ(main_runs[n], main_runs["c1"]) == 0), ["a1", "b1", "c1", "c2", "f1", "f2", "f4", "f5", "f8"])
    say("second and third runs on stored work: gap between them, and from the nine", (differ(main_runs["a2"], main_runs["a5"]), differ(main_runs["a2"], main_runs["c1"])), (0, 39))
    say("the odd series: gap between its two quiet runs, and from the nine", (differ(main_runs["e1"], main_runs["e4"]), differ(main_runs["e1"], main_runs["c1"]), differ(main_runs["e4"], main_runs["c1"])), (27, 17, 17))
    pick = lambda what, part: [p["differ"] for p in pairs if p["comparison"] == what and p["part"] == part]
    say("Figure 1, busy pairs", sorted(pick("busy against busy", "main")), [31, 31, 36, 43, 51])
    say("Figure 1, quiet pairs", sorted(pick("quiet against quiet", "main")), [0, 0, 0, 0, 0, 27])
    say("quiet pairs in the four later checks, cache off", pick("quiet against quiet", "later"), [0, 0, 0, 0])
    say("quiet against busy, main series", sorted(pick("quiet against busy", "main")), [43, 50, 53])
    say("quiet against busy, later checks", sorted(pick("quiet against busy", "later")), [41, 45, 80, 96])
    say("one extra word, series 1", pick("one extra word", "main"), [116])
    secs = lambda n: [float(p["seconds"]) for p in passes if p["part"] == "main" and p["at_once"] == n]
    say("seconds for 120 questions, one at a time", (round(min(secs("1"))), round(max(secs("1")))), (134, 144))
    say("seconds for 120 questions, 48 at once", (min(secs("48")), max(secs("48"))), (4.2, 4.5))
    quiet_off = {p["pass"]: int(p["not_stopped_normally"]) for p in passes if p["part"] == "main" and p["at_once"] == "1" and p["cache"] == "off"}
    say("quiet runs with the cache off that didn't show 32 unfinished", {k: v for k, v in quiet_off.items() if v != 32}, {"e1": 33})

    print("\nFigure 4: caching")
    with open(short / "cache-readings.csv", newline="") as fh:
        readings = [(r["server"], int(r["requests_done"]), float(r["reused_percent_so_far"])) for r in csv.DictReader(fh)]
    checks = {"series-1": ("1A", "a1", "a2", "c1"), "later-granite-4.2-8b": ("later-granite-4.2-8b, first server", "a1", "a2", "c1"),
              "later-granite-4.1-8b-arc": ("later-granite-4.1-8b-arc, first server", "a1", "a2", "c1"),
              "later-granite-4.1-30b": ("later-granite-4.1-30b, first server", "a1", "a2", "c1")}
    bars, before, after = [], [], []
    for folder, (server, one, two, off) in checks.items():
        bars.append((differ(run[folder, one], run[folder, off]), differ(run[folder, two], run[folder, off])))
        before.append(max(v for s, n, v in readings if s == server and n < 119))
        after.append(max((n, v) for s, n, v in readings if s == server and n <= 240)[1])
    say("first run and second run, against the cache off", bars, [(0, 39), (0, 71), (0, 68), (0, 32)])
    say("most reuse logged during a first run, percent", max(before), 0)
    say("reuse by the end of the second run, percent", (round(min(after)), round(max(after))), (39, 44))
    say("most reuse logged by either Qwen server or the odd series, percent", max(v for s, n, v in readings if "qwen" in s or s == "2A"), 0)
    with open(short / "servers.csv", newline="") as fh:
        servers = {r["server"]: r for r in csv.DictReader(fh)}
    say("Qwen servers: caching in the log", [r["caching_in_log"] for s, r in servers.items() if "qwen" in s], ["off", "off"])
    say("Qwen: each server against itself, then against the other", (differ(run["later-qwen3.8-27b", "a1"], run["later-qwen3.8-27b", "a2"]), differ(run["later-qwen3.8-27b", "c1"], run["later-qwen3.8-27b", "c2"]), differ(run["later-qwen3.8-27b", "a1"], run["later-qwen3.8-27b", "c1"])), (0, 0, 43))

    print()
    if problems:
        sys.exit(f"{len(problems)} number(s) don't match the article: " + "; ".join(problems))
    print("Every number matches the article.")


if __name__ == "__main__":
    main()
