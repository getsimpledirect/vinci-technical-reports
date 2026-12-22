"""Run the two study graders and rebuild the article counts on CPU."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

import prompt_parser

ROOT = Path(__file__).resolve().parent


def rows(path):
    with path.open() as stream:
        for line in stream:
            yield json.loads(line)


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def original_grade(folder, target):
    args = ["items", str(target), "raw"] if folder.name == "dated" else ["items", "raw", str(target)]
    subprocess.run([sys.executable, "-B", "grade.py", *args], cwd=folder, check=True,
                   stdout=subprocess.DEVNULL)
    return json.loads(target.read_bytes())


def paired(a, b, ids):
    counts = Counter((bool(a[i]), bool(b[i])) for i in ids)
    return dict(fixed=counts[False, True], broken=counts[True, False],
                both_right=counts[True, True], both_wrong=counts[False, False])


def line(text):
    body = re.split("Passage:|Question:", text, maxsplit=1)[0]
    return next((s.strip() for s in body.splitlines() if s.strip()), "")


def answer_type(s):
    if re.fullmatch(r"\d+ \[R\d{3}\]", s):
        return "number and ID"
    if re.fullmatch(r"\d+ \[Unattributed\]", s):
        return "number and unattributed"
    if s == "insufficient evidence":
        return "exact abstention"
    if s.lower().startswith("evidence is insufficient"):
        return "reversed with verb"
    if s.lower().startswith("evidence insufficient"):
        return "reversed with suffix" if len(s.rstrip(".")) > 21 else "reversed"
    return "other"


def revision_records(text):
    from revisions import parser, render_v5
    check(text.startswith(render_v5.PREFIX) and text.endswith(render_v5.CUE), "revision wrapper")
    return parser.read(text[len(render_v5.PREFIX):-len(render_v5.CUE)])


def no_answer_reason(text):
    from revisions import parser
    header, records = revision_records(text)
    day = header[0]
    eligible = [r for r in records if parser.matches(header, r)
                and r.kind != "Proposal" and r.approval.startswith("Approved ")
                and r.approval.split()[1] <= day and r.effective <= day
                and (r.withdrawal == "Not withdrawn" or r.withdrawal.split()[1] > day)]
    if not eligible:
        return "no valid record"
    latest = max(r.approval for r in eligible)
    winners = [r for r in eligible if r.approval == latest]
    if len(winners) > 1:
        return "tie"
    check(winners[0].source == "Unattributed", "unexpected answerable case")
    return "missing ID"


def revision_breakdown(path, questions, keys, scores, answers):
    histories = defaultdict(dict)
    for x in rows(path / "v5/items_primary_xl_v5.jsonl"):
        histories[x["group_id"]][x["cell"]] = x["item_id"]
    matched = [h for h in histories.values() if set(h) == set("ABCD")]
    check(len(matched) == 200, "matched histories")
    result = {}
    for arm in ("R3", "R5", "R8", "S3"):
        sorted_view = arm == "S3"
        positions = {}
        for view, sorted_input in (("original", False), ("displayed", sorted_view)):
            cells = defaultdict(list)
            for history in matched:
                for cell, i in history.items():
                    _, records = revision_records(questions[i, sorted_input])
                    last = records[-1].source == keys[i][1]
                    if not sorted_input:
                        check(last == (cell in "AB"), "original record position")
                    group = ("D" if cell == "D" else "A-C", "last" if last else "not last")
                    cells[" ".join(group)].append(scores[arm][i])
                    if cell == "D":
                        cells["D"].append(scores[arm][i])
            positions[view] = {k: dict(right=sum(v), total=len(v)) for k, v in cells.items()}

        reasons = defaultdict(lambda: dict(total=0, exact=0, meaning=0, numeric=0))
        for i, s in answers[arm].items():
            reason = no_answer_reason(questions[i, sorted_view])
            exact = scores[arm][i]
            abstains = bool(exact or re.match(r"^evidence (?:is )?insufficient\b", s, re.I))
            numeric = bool(re.fullmatch(r"\d+ \[(?:R\d{3}|Unattributed)\]", s))
            check(abstains != numeric, "unclassified no-answer line")
            for name in (reason, "all"):
                counts = reasons[name]
                counts["total"] += 1
                counts["exact"] += exact
                counts["meaning"] += int(abstains)
                counts["numeric"] += int(numeric)
        check(reasons["all"]["total"] == 25, "no-answer coverage")
        result[arm] = dict(position=positions, no_answer=reasons)
    return result


def recount_intervals(folder, scores, primary, keys):
    """Repeat the independent reviewers' sampling orders for the article contrasts."""
    if folder.name == "dated":
        import numpy as np
        scorer = runpy.run_path(str(folder / "scorers.py"))
        histories = defaultdict(list)
        for row in rows(folder / "items/scored/items_scored.jsonl"):
            i = row["id"]
            near = scorer["predict"](*scorer["parse"](row["prompt"]))[2]
            histories[row["shard"], row["group"]].append(
                (scores["R8"][i] - scores["R3"][i], scores["R8"][i] - int(near == keys[i]["answer"])))
        means = np.array([np.mean(histories[k], axis=0) for k in sorted(histories)])
        rng = np.random.default_rng(153153)
        intervals = {}
        for j, label in enumerate(("eight_vs_three", "eight_vs_nearest")):
            draws = sum(means[offset + rng.integers(0, 64, (10000, 64)), j].sum(axis=1)
                        for offset in (0, 64)) / 128
            tail = (1 - .9875) / 2
            intervals[label] = np.quantile(draws, [tail, 1 - tail]).tolist()
        return intervals
    import random
    rng = random.Random(154154)
    n = len(primary)
    data = [(scores["R5"][i] - scores["R3"][i], scores["R8"][i] - scores["R3"][i])
            for i in primary]
    samples = []
    for _ in range(10000):
        five = eight = 0
        for _ in range(n):
            a, b = data[rng.randrange(n)]
            five += a
            eight += b
        samples.append((five / n, eight / n))
    return {name: [sorted(col)[50], sorted(col)[9949]]
            for name, col in zip(("five_vs_three", "eight_vs_three"), zip(*samples))}


def audit(folder):
    provenance = json.loads((folder / "provenance.json").read_bytes())
    for name, digests in provenance["files"].items():
        check(sha256((folder / name).read_bytes()).hexdigest() == digests["published"], name)
    dated = folder.name == "dated"
    path = folder / "items"
    questions, keys, groups = {}, {}, defaultdict(list)
    errors = Counter()
    if dated:
        extract = runpy.run_path(str(folder / "scorers.py"))["extract"]
        for part, filename in (("items", "key_scored.jsonl"), ("controls", "key_controls_scored.jsonl")):
            for k in rows(path / "scored" / filename):
                keys[k["id"]] = k
            for x in rows(path / "scored" / f"{part}_scored.jsonl"):
                i = x["id"]
                questions[i, False] = x["prompt"]
                groups[part].append(i)
                if part == "items":
                    groups[x["group"], keys[i]["arm"]].append(i)
                errors[part] += prompt_parser.dated(x["prompt"]) != keys[i]["answer"]
    else:
        for part in ("primary_xl", "challenge", "abstention"):
            for k in rows(path / f"key_{part}.jsonl"):
                keys[k["item_id"]] = ("insufficient evidence", None) if k["abstain"] else (k["value"], k["source_id"])
            for suffix in ("", "_s3"):
                for x in rows(path / "v5" / f"items_{part}{suffix}_v5.jsonl"):
                    i = x["item_id"]
                    questions[i, bool(suffix)] = x["prompt"]
                    errors[part + suffix] += prompt_parser.revisions(x["prompt"]) != keys[i]
                    if not suffix:
                        groups[x["cell"] if part == "primary_xl" else part].append(i)
                        if part == "challenge":
                            groups["pair", x["group_id"]].append(i)
    answers = defaultdict(dict)
    scores, types, used = defaultdict(dict), defaultdict(Counter), set()
    for f in sorted((folder / "raw").glob("gen-*.jsonl")):
        for r in rows(f):
            arm, i = r["load"][2:], r["id"]
            key = i, arm == "S3"
            used.add(key)
            check(sha256(questions[key].encode()).hexdigest() == r["prompt_sha256"], "prompt digest")
            check(i not in scores[arm], "duplicate response")
            if dated:
                ok = not r["capped"] and extract(r["output_text"]) == keys[i]["answer"].lower()
            else:
                s = line(r["output_text"])
                value, source = keys[i]
                ok = s == (f"{value} [{source}]" if source else value)
                if i in groups["abstention"]:
                    answers[arm][i] = s
                    types[arm][answer_type(s)] += 1
            scores[arm][i] = int(ok)
    check(used == set(questions), "question coverage")
    primary = groups["items" if dated else "D"]
    result = dict(prompt_count=len(used), key_disagreements=errors, no_answer_lines=types)
    pairs = [v for k, v in groups.items() if isinstance(k, tuple)]
    check(len(pairs) == (512 if dated else 50) and all(len(p) == 2 for p in pairs), "pairs")
    for arm, score in scores.items():
        if arm == "X3":
            continue
        check(set(score) == set(keys), "arm coverage")
        counts = {k: sum(score[i] for i in v) for k, v in groups.items() if isinstance(k, str)}
        counts["pairs_both"] = sum(all(score[i] for i in pair) for pair in pairs)
        if not dated:
            counts["easier"] = sum(counts[k] for k in "ABC")
        if arm in ("R5", "R8"):
            counts["vs_three"] = paired(scores["R3"], score, primary)
        result[arm] = counts
    if not dated:
        result["revision_breakdown"] = revision_breakdown(path, questions, keys, scores, answers)
    if "--recounts" in sys.argv:
        result["independent_intervals"] = recount_intervals(folder, scores, primary, keys)
    return result


def main():
    report = {}
    with tempfile.TemporaryDirectory() as work:
        for study in ("dated", "revisions"):
            folder = ROOT / study
            result = audit(folder)
            if "--audit-only" not in sys.argv:
                grade = original_grade(folder, Path(work) / "grade.json")
                result["grade"] = grade
                expected = json.loads((folder / "expected-outputs.json").read_bytes())
                check(grade == expected, f"{study} grade changed")
            report[study] = result
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

