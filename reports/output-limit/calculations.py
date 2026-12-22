"""Rebuild output-limit tables from the saved GSM8K completions."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from statistics import median

from grader import last_number, norm, strict

ROOT = Path(__file__).resolve().parent
MODELS = json.loads((ROOT / "tokenizers.json").read_text())
EXPECTED = {
    "g41": (607, 615, 10, 2, 18, 1),
    "g42": (590, 610, 23, 3, 47, 23),
    "g30": (607, 624, 18, 1, 19, 0),
    "q38": (604, 651, 47, 0, 57, 5),
}
VOTES = [f"S{i}" for i in range(1, 10)]
LIMITS = range(64, 1025, 32)
ALL = set(range(1319))
TEST = {i for i in ALL if hashlib.sha256(f"cb:{i}".encode()).digest()[0] % 2}
GROUPS = {"scored": TEST, "practice": ALL - TEST, "all": ALL}


def require(condition, label):
    if not condition:
        raise ValueError(label)


def load(path):
    rows = {}
    with (ROOT / path).open(encoding="utf8") as f:
        for line in f:
            r = json.loads(line)
            i = r["doc"]
            require(type(i) is int and i not in rows, path)
            rows[i] = r
    require(rows.keys() == ALL, path)
    return rows


def read_model(tag, questions):
    prompts = load(f"{tag}/prompts.jsonl")
    require(all(r["prompt"] and isinstance(r["stop"], list) for r in prompts.values()), tag)
    passes = {}
    for name in ["P", "PL", "P2", *VOTES]:
        rows = load(f"{tag}/{name}.jsonl")
        cap = 1024 if name == "PL" else 256
        for r in rows.values():
            require(r["text"] and r["finish"] in {"stop", "length"}
                    and 0 < r["toks"] <= cap
                    and (r["finish"] != "length" or r["toks"] == cap), (tag, name))
        passes[name] = rows
    return passes


def correct(rows, keys, scorer=strict):
    return {i for i, r in rows.items() if scorer(r["text"]) == keys[i]}


def cut(rows):
    return {i for i, r in rows.items() if r["finish"] == "length"}


def check_reference(tag, runs, keys):
    p, pl = runs["P"], runs["PL"]
    a, b = correct(p, keys) & TEST, correct(pl, keys) & TEST
    observed = (len(a), len(b), len(b - a), len(a - b),
                len(cut(p) & TEST), len(cut(pl) & TEST))
    require(observed == EXPECTED[tag], (tag, observed, EXPECTED[tag]))


def build_offsets(tag, rows, folder):
    from tokenizers import Tokenizer
    path = folder / f"{tag}.json"
    require(hashlib.sha256(path.read_bytes()).hexdigest() == MODELS[tag][2], tag)
    tokenizer = Tokenizer.from_file(str(path))
    for i in sorted(rows):
        text = rows[i]["text"]
        ids = tokenizer.encode(text, add_special_tokens=False).ids
        require(tokenizer.decode(ids, skip_special_tokens=False) == text, (tag, i))
        ends = []
        for limit in LIMITS:
            if limit >= len(ids):
                break
            prefix = tokenizer.decode(ids[:limit], skip_special_tokens=False)
            if not text.startswith(prefix):
                prefix = prefix.rstrip("\ufffd")
            require(text.startswith(prefix), (tag, i, limit))
            ends.append(len(prefix))
        yield json.dumps(dict(doc=i, visible=len(ids), ends=ends)) + "\n"


def compare(tag, runs, keys, offsets, summary, curve):
    p, pl, repeat = (runs[k] for k in ("P", "PL", "P2"))
    a, b, c = (correct(rows, keys) for rows in (p, pl, repeat))
    loose_a, loose_b = (correct(rows, keys, last_number) for rows in (p, pl))
    fixed, broken = b - a, a - b
    short = cut(p)
    same = {i for i in short if pl[i]["text"].startswith(p[i]["text"])}
    changed = {i for i in ALL if p[i]["text"] != repeat[i]["text"]}
    votes = [cut(runs[k]) for k in VOTES]
    prefixes = {limit: set() for limit in LIMITS}
    for i, row in pl.items():
        n, ends = offsets[i]["visible"], offsets[i]["ends"]
        require(0 < n <= 1024 and len(ends) == sum(k < n for k in LIMITS)
                and ends == sorted(ends) and all(0 <= j <= len(row["text"]) for j in ends),
                (tag, i))
        for k, limit in enumerate(LIMITS):
            text = row["text"] if limit >= n else row["text"][:ends[k]]
            if strict(text) == keys[i]:
                prefixes[limit].add(i)
    require(prefixes[1024] == b, tag)
    for name, group in GROUPS.items():
        def count(s):
            return len(group & s)

        base = dict(model=tag, split=name, n=len(group))
        summary.append(dict(
            **base, P=count(a), PL=count(b), fixed=count(fixed), broken=count(broken),
            cut_P=count(short), cut_PL=count(cut(pl)),
            fixed_cut=count(fixed & short), fixed_finished=count(fixed - short),
            broken_cut=count(broken & short), broken_finished=count(broken - short),
            prefix_yes=count(same), prefix_no=count(short - same),
            P2=count(c), repeat_fixed=count(c - a), repeat_broken=count(a - c),
            repeat_text_changed=count(changed),
            last_P=count(loose_a), last_PL=count(loose_b),
            last_fixed=count(loose_b - loose_a), last_broken=count(loose_a - loose_b),
            votes_cut=sum(map(count, votes)), tries=9 * len(group),
            all_nine_cut=count(set.intersection(*votes)),
            **{k: count(v) for k, v in zip(VOTES, votes)},
            visible_matches_usage=sum(offsets[i]["visible"] == pl[i]["toks"] for i in group),
            visible_matches_length=sum(offsets[i]["visible"] == pl[i]["toks"]
                                       for i in cut(pl) & group)))
        for limit, right in prefixes.items():
            curve.append(dict(**base, tokens=limit, right=count(right),
                              accuracy_pct=f"{100 * count(right) / len(group):.4f}",
                              real_P=count(a), delta_vs_P=count(right) - count(a),
                              prefix_only=count(right - a), P_only=count(a - right)))


def majority(runs, i):
    answers = [strict(runs[name][i]["text"]) for name in VOTES]
    counts = Counter(answer for answer in answers if answer)
    # Counter preserves the order of first occurrence on ties.
    return max(counts, key=counts.get, default=None)


def scored_column(runs, keys):
    p, repeat, pl = (runs[name] for name in ("P", "P2", "PL"))
    a, b, c = (correct(rows, keys) & TEST for rows in (p, repeat, pl))
    short = cut(p) & TEST
    fixed = short & (c - a)
    lengths = [pl[i]["toks"] for i in fixed if pl[i]["finish"] == "stop"]
    voted = {i for i in TEST if majority(runs, i) == keys[i]}

    def outcomes(rows, right):
        truncated = short & cut(rows)
        return [len(short & right), len(truncated),
                len(short - truncated - right), len(truncated & right)]

    def gain(group):
        return f"{len(voted & group) - len(a & group):+d}"

    def share(rows, right):
        finished = TEST - cut(rows)
        n = len(finished & right)
        return f"{n}/{len(finished)} ({n / len(finished):.2%})"

    return [
        len(short), *outcomes(repeat, b), *outcomes(pl, c),
        len(fixed), sum(pl[i]["text"].startswith(p[i]["text"]) for i in fixed),
        sum(n <= 320 for n in lengths), sum(n <= 512 for n in lengths), max(lengths),
        sum(p[i]["text"] == repeat[i]["text"] for i in short),
        len(voted), gain(TEST), len(voted & short), gain(short),
        len(voted - short), gain(TEST - short), len(c - b), len(b - c),
        median(p[i]["toks"] for i in TEST), share(p, a), share(pl, c),
    ]


def scored_table(data, keys):
    labels = [
        "P cut off",
        "P2 right", "P2 still cut off", "P2 finished wrong",
        "Of P2 right, also cut off",
        "PL right", "PL still cut off", "PL finished wrong",
        "Of PL right, also cut off",
        "PL fixes after P cutoff", "Exact continuations among those fixes",
        "Finished within 320 tokens", "Finished within 512 tokens",
        "Longest finished fix in tokens", "Identical P2 text after P cutoff",
        "Vote right", "Vote gain over P", "Vote right on P cutoffs", "Gain on P cutoffs",
        "Vote right on P finishes", "Gain on P finishes",
        "PL fixed versus P2", "PL broken versus P2", "Median P tokens",
        "Right among P finishes", "Right among PL finishes",
    ]
    columns = [scored_column(runs, keys) for runs in data.values()]
    lines = [
        "# Voting and retry study on 676 scored questions", "",
        "The first nine rows cover only questions cut off in P. "
        "Right includes correct answers that also hit the limit. The overlap rows "
        "show how many answers count in both right and still cut off.", "",
        "| Measure | " + " | ".join(data) + " |",
        "|---|" + "---:|" * len(data),
    ]
    for row in zip(labels, *columns, strict=True):
        lines.append("| " + " | ".join(map(str, row)) + " |")
    return "\n".join(lines) + "\n"


def save(path, contents, write):
    if write:
        path.write_bytes(contents.encode())
    else:
        require(path.read_bytes() == contents.encode(), f"Mismatch in {path.name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tokenizers", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    require(len(TEST) == 676, "split")
    questions = load("questions.jsonl")
    require(all(r["question"] and r["key"] for r in questions.values()), "questions")
    keys = {i: norm(r["key"]) for i, r in questions.items()}
    data = {tag: read_model(tag, questions) for tag in EXPECTED}
    for tag, runs in data.items():
        check_reference(tag, runs, keys)
    save(ROOT / "scored.md", scored_table(data, keys), args.write)
    summary, curve = [], []
    for tag, runs in data.items():
        path = ROOT / tag / "offsets.jsonl"
        if args.tokenizers:
            save(path, "".join(build_offsets(tag, runs["PL"], args.tokenizers)), args.write)
        compare(tag, runs, keys, load(path), summary, curve)
    for file, rows in [("summary.csv", summary), ("accuracy.csv", curve)]:
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        save(ROOT / file, buf.getvalue(), args.write)
        print(file, len(rows), "rows")


if __name__ == "__main__":
    main()
