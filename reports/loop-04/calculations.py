"""Offline reconstruction from paired records and original shard measurements."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from statistics import mean

from grader import arc, arc_key, first_answer, gsm, long_math, reading, reading_key

ROOT = Path(__file__).resolve().parent
VERSIONS = ("full", "shared")
RULES = ("original", "strict", "lenient")


def read_csv(name):
    with (ROOT / name).open(encoding="utf8") as handle:
        return list(csv.DictReader(handle))


def records(path):
    with (ROOT / path).open(encoding="utf8") as handle:
        return list(map(json.loads, handle))


def check(condition, description):
    if not condition:
        raise ValueError(description)


def output(name, data, rebuild):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=data[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    target = ROOT / name
    if rebuild:
        target.write_bytes(buf.getvalue().encode())
    else:
        check(target.read_bytes() == buf.getvalue().encode(), name + " differs")
    print(buf.getvalue().strip())


def regrade(row, pair, manifest, files, keys, squad):
    """Read private source shards in memory only, matching each file by hash."""
    if not (squad if row == "loop1k" else keys):
        return
    for entry in manifest:
        if entry["row"] != row or entry["version"] != "full":
            continue
        digest = entry["answers_sha256"]
        check(digest in files, f"Missing source for {row} shard {entry['shard']}")
        raw = files[digest].read_bytes()
        check(hashlib.sha256(raw).hexdigest() == digest, "Source hash changed")
        generated = list(map(json.loads, raw.splitlines()))
        n = int(entry["questions"])
        check(len(generated) == 2 * n, "Wrong generation count")
        for side, data in enumerate(pair):
            items = [v for v in data.values() if v["shard"] == int(entry["shard"])]
            check(len(items) == n, "Wrong shard length")
            for i, v in enumerate(items):
                source = generated[side * n + i]
                check(source["arm"].startswith(("full", "compress")[side]), "Version order")
                check(source["id"] == generated[i]["id"], "Source pair order")
                text = source["text"]
                check((text == generated[n * (1 - side) + i]["text"]) == v["same_text"],
                      "Text agreement discrepancy")
                if row == "loop1k":
                    scores = reading(text, squad[v["id"]])
                else:
                    scores = arc(text, keys[v["id"]])
                check(scores == [v[k] for k in RULES], row + " grading discrepancy")


def recount(row, version):
    data = records(f"{row}/{version}.jsonl")
    by_id = {v["id"]: v for v in data}
    check(len(by_id) == len(data), row + " duplicate ID")
    for v in data:
        if row == "LOOP-1D-G":
            check(long_math(v["text"], v["gold"]) == [v["strict"], v["lenient"]], "Long math scores")
            continue
        if row == "loop1h":
            scores = gsm(v["text"], v["gold"])
            check(scores == [v[k] for k in RULES], row + " grading discrepancy")
            check(first_answer(v["text"], v["gold"]) == v["first_answer"], "First answer score")
        if row in ("loop1i", "loop1j", "loop1k"):
            check("text" not in v and "raw_text" not in v, "Unexpected answer text")
            check(type(v["same_text"]) is bool, "Missing agreement flag")
        if row == "loop1k":
            v["recorded"] = v["strict"] and v["tokens"] < 32
    return by_id


def accuracy(row, pair):
    a, b = pair
    check(a.keys() == b.keys(), row + " unmatched IDs")
    check(all(a[i]["shard"] == b[i]["shard"] for i in a), row + " unmatched shards")
    if row in ("loop1i", "loop1j", "loop1k"):
        check(all(a[i]["same_text"] == b[i]["same_text"] for i in a), "Agreement flags differ")
        print(row, sum(v["same_text"] for v in a.values()), "identical answers out of", len(a))
    for rule in (*RULES, "first_answer", "recorded"):
        values = [(a[i].get(rule), b[i].get(rule)) for i in a]
        if all(x == (None, None) for x in values):
            continue
        check(all(type(x) is bool for p in values for x in p), row + " incomplete scores")
        counts = Counter(values)
        both, left, right, neither = (counts[x] for x in [(1, 1), (1, 0), (0, 1), (0, 0)])
        yield dict(row=row, rule=rule, questions=len(a), full=both + left,
                   shared=both + right, both=both, full_only=left,
                   shared_only=right, neither=neither)


def measure(row, version, data, manifest):
    entries = [s for s in manifest if s["row"] == row and s["version"] == version]
    check(sorted(int(s["shard"]) for s in entries) == sorted({v["shard"] for v in data.values()}),
          row + " shard coverage")
    for s in entries:
        part = [v for v in data.values() if v["shard"] == int(s["shard"])]
        check(len(part) == int(s["questions"]), row + " question count")
        check(sum(v["original"] for v in part) == int(s["right"]), row + " original score")
        for field, score in (("same_text", "same_text"), ("first_answer_right", "first_answer"),
                             ("recorded_right", "recorded" if row == "loop1k" else "original")):
            if s[field]:
                check(sum(v[score] for v in part) == int(s[field]), row + " " + field)
        if all(v["tokens"] is not None for v in part):
            check(sum(v["tokens"] for v in part) == int(s["generated"]), row + " token total")
    rate = sum(int(s["decode_tokens"]) for s in entries) / sum(float(s["decode_seconds"]) for s in entries)
    peak = max(int(s["peak_allocated_bytes"]) for s in entries)
    return dict(row=row, version=version, shards=len(entries),
                first=sum(s["position"] == "1" for s in entries),
                peak_bytes=peak, peak_GB=f"{peak / 1e9:.4f}",
                generated=sum(int(s["generated"]) for s in entries),
                decode_tokens_per_second=f"{rate:.3f}")


def supporting():
    for plan in read_csv("plans.csv"):
        check(plan["plan_utc"] < plan["first_log_utc"] < plan["result_utc"], "Plan timing")
    for test in read_csv("single-slot.csv"):
        print(test["model"], "one slot", test["questions"], "questions",
              f"{float(test['mean']):+.4f}", "nats per token")
    for test in read_csv("batching.csv"):
        print("Batch", test["batch"], test["version"], test["distinct_changed"],
              "changed out of", test["distinct_questions"], "distinct questions,",
              test["mismatch_records"], "mismatch records")
    for cache in read_csv("cache.csv"):
        name = cache["version"]
        requests = [v for v in read_csv("preflight.csv") if v["version"] == name]
        ran = [v for v in requests if int(v["generated"])]
        peak = max(int(v["prompt"]) + int(v["generated"]) - 1 for v in ran)
        size = peak * int(cache["slots"]) * 2 * 55 * 96 * 2
        check(size == int(cache["peak_bytes"]), "cache size")
        print("Serving", name, len(requests), "offered,", len(ran), "decoded,",
              peak, "positions,", size, "bytes", dict(Counter(v["prompt"] for v in requests)))
    repeats = read_csv("repeats.csv")
    print("Fixed-length repeat controls", len(repeats), "pairs,",
          sum(int(v["changed"]) for v in repeats), "changed")
    for row in ("LOOP-1D-L", "LOOP-1D-R"):
        items = records(row + ".jsonl")
        for passes in sorted({v["passes"] for v in items}):
            batch = [v for v in items if v["passes"] == passes]
            check(len(batch) == len({v["id"] for v in batch}), "duplicate loss item")
            differences = []
            for v in batch:
                losses = v["loss"]
                check(len(losses["shared"]) == len(losses["full"]), "loss length")
                differences.append(mean(losses["shared"][1:128]) - mean(losses["full"][1:128]))
            print(row, passes, "passes,", len(batch), "items, mean loss difference", round(mean(differences), 6))
    bins = read_csv("loss-bins.csv")
    print("LOOP-1k LONG", len({v["id"] for v in records("LOOP-1k-LONG.jsonl")}),
          "items,", sum(int(v["disagreements"]) for v in bins), "disagreements in",
          sum(int(v["steps"]) for v in bins), "steps")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generations", type=Path, nargs="+", help="Original private generation files")
    parser.add_argument("--squad", help="Local validation.parquet for SQuAD (requires DuckDB)")
    parser.add_argument("--arc", help="Local ARC-V1-Feb2018.zip to regrade ARC")
    parser.add_argument("--rebuild", action="store_true", help="Write both summary tables")
    args = parser.parse_args()
    if bool(args.arc or args.squad) != bool(args.generations):
        parser.error("Supply --generations together with --arc or --squad for private regrading")
    files = {hashlib.sha256(p.read_bytes()).hexdigest(): p for p in args.generations or []}
    if not args.rebuild:
        for line in (ROOT / "checksums.sha256").read_text().splitlines():
            digest, path = line.split("  ", 1)
            check(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path)
    squad = reading_key(args.squad) if args.squad else {}
    keys = {v["id"]: v["answerKey"] for v in arc_key(args.arc)} if args.arc else {}
    print("ARC source", "verified test key" if keys else "saved per-answer flags")
    print("SQuAD source", "verified validation split" if squad else "saved per-answer flags")
    manifest = read_csv("manifest.csv")
    scores, stats = [], []
    for row in sorted({s["row"] for s in manifest}) + ["LOOP-1D-G"]:
        pair = [recount(row, version) for version in VERSIONS]
        if row == "loop1h":
            for version, data in zip(VERSIONS, pair):
                for rule in RULES[1:]:
                    lost = [v for v in data.values() if v["original"] and not v[rule]]
                    gained = sum(v[rule] and not v["original"] for v in data.values())
                    print(row, version, rule, len(lost), "lost,", gained, "gained,",
                          sum("#### Problem" in v["text"] for v in lost), "losses with a continuation")
        if row in ("loop1i", "loop1j", "loop1k"):
            regrade(row, pair, manifest, files, keys, squad)
        scores.extend(accuracy(row, pair))
        if row != "LOOP-1D-G":
            stats.extend(measure(row, v, data, manifest) for v, data in zip(VERSIONS, pair))
    output("accuracy.csv", scores, args.rebuild)
    output("summary.csv", stats, args.rebuild)
    supporting()


if __name__ == "__main__":
    main()
