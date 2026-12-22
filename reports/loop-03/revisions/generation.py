"""Deterministic fictional statistical bulletins. Run each split into the same directory."""
import argparse
import hashlib
import json
import random
from datetime import date as calendar, timedelta
from pathlib import Path

OPTIONAL = ("gate", "primary_xl")
SPLITS = ("primary", "dev", "transfer_reserve") + OPTIONAL
GATE = "Ashfen Cloudmere Bramblewick Oatwell Fernspire Saltbrook Wrenhall Larkmarsh".split()
XL = "Dawnwick Firhaven Mossbank Rainvale Covehill Emberpond Silkwood Windmere".split()
CELLS = dict(A=(True, True), B=(True, False), C=(False, True), D=(False, False))
ORG = "Lunspire Mallowick Duskettle Fenwhorl Rillhaven Quillmere Vellpond Mistwold".split()
DEV = "Thistark Moorquartz Flintmere Pebbloom".split()
METRICS = ["lantern returns", "reed surveys", "canal crossings", "seed exchanges"]
QUESTIONS = ["what was the count", "which total applies", "what figure stands", "what is the count"]
NOTES = ["Filed.", "Filed locally.", "Filed by the district office.",
         "Filed in the district office for the annual survey.",
         "Filed in the district office for the annual survey and retained in the public archive."]
RULE = ("Match the organization, measure and year. Use only reports and corrections "
        "approved and effective by the question date and not withdrawn by then. Ignore proposals. "
        "A record is approved, effective or withdrawn on its stated date, so an approval or "
        "effective date on the question date qualifies and a withdrawal that day already applies. "
        "The latest eligible approval supersedes all earlier approvals, even when a report "
        "follows a correction. "
        "Revision IDs and display order convey no chronology. A record's source is its revision ID; "
        "a record marked Unattributed has no source. Filing notes do not affect eligibility. "
        "If no unique winner or its source is missing, evidence is insufficient.")
RESERVE = ["Council minutes with tabulated amendments", "Archive letters quoting earlier circulars"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def write_rows(path, rows):
    path.write_text("".join(encode(r) + "\n" for r in rows), encoding="utf8")


def build(seed, split, count):
    if split == "primary_xl":
        # Keep the independent item and key shuffles of the original block intact.
        if not 200 <= count <= 8099:
            raise ValueError("primary_xl needs 200–8099 histories for four-digit dates")
        primary = build(seed, "primary", 200)
        extra = build(seed, "xl_extension", count - 200)
        return tuple(a + b for a, b in zip(primary, extra))

    rng = random.Random(f"{seed}/{split}")
    dev = split == "dev"
    primary_format = split in ("primary", "dev", "gate", "xl_extension")
    entities = {"dev": DEV, "gate": GATE, "xl_extension": XL}.get(split, ORG)
    measures = ["kite repairs", "bell inspections"] if dev else METRICS
    items, keys, groups = [], [], []

    def balanced(size, total=count):
        result = [j % size for j in range(total)]
        rng.shuffle(result)
        return result

    widths = balanced(2)
    approval_ranks = balanced(3)
    boundaries = balanced(25)
    markers = balanced(25)
    design = [(v, n, k) for v in range(5) for n in range(5) for k in range((count + 24) // 25)]
    rng.shuffle(design)
    design = design[:count]
    positions = balanced(4)
    marked_count = sum(m < 8 for m in markers)
    ranks = balanced(4, count - marked_count)
    # A missing ID leaves only three numeric ranks below the highest.
    marked_ranks = balanced(3, marked_count)
    plain_index = marked_index = 0
    years = list(range(2100, 2100 + count))
    rng.shuffle(years)
    for i, (v, n, k) in enumerate(design):
        group = digest(f"{seed}/{split}/{i}".encode())[:16]
        groups.append(group)
        entity = entities[(k + v + n) % len(entities)] + (" Guild" if dev else " Bureau")
        metric_index = i if dev or split == "gate" else k
        metric = measures[metric_index % len(measures)]
        year = str(years[i])
        day = f"{int(year)+1}-06-15"
        start = calendar(int(year)+1, 1, 1)
        dates = [str(start + timedelta(days=d)) for d in sorted(rng.sample(range(1, 151), 5))]
        early, second, third, fourth, fifth = dates
        on_date = boundaries[i] < 12
        cutoff = calendar.fromisoformat(day)
        future = str(cutoff + timedelta(days=rng.randint(1, 180)))
        withdrawn = day if on_date else str(cutoff - timedelta(days=rng.randint(1, 10)))
        other_org = rng.choice([e for e in entities if not entity.startswith(e)]) + (
            " Guild" if dev else " Bureau")
        other_metric = rng.choice([m for m in measures if m != metric])
        other_year = str(int(year) - rng.randint(1, 4))
        question = ("On " + day + ", which tally should be used" if dev else
                    "As of " + day + ", " + QUESTIONS[(k+n) % 4])
        header = f"{question} for {metric} at {entity} in {year}?\n{RULE}\n"
        # Use the same width throughout a history and avoid the calendar years.
        pool = range(100, 1000) if widths[i] == 0 else range(2400, 10000)
        if split == "gate":
            pool = range(1000, 2000)  # Reserved gap between default value pools.
        values = list(map(str, rng.sample(pool, 5)))
        if split == "xl_extension":
            while not {year, day[:4], other_year}.isdisjoint(values):
                values = list(map(str, rng.sample(pool, 5)))

        def notice(j, approval, effective, kind="Correction", org=entity,
                   measure=metric, withdrawn=None, period=year):
            return dict(kind=kind, org=org, value=values[j], measure=measure, year=period,
                        approval="Approved " + approval if approval else "Pending",
                        effective=effective, withdrawal="Withdrawn " + withdrawn if withdrawn
                        else "Not withdrawn")

        # Construct the key independently of the visible-text parser.
        if primary_format:
            later = approval_ranks[i]
            approvals = [early, second, third]
            winning_date = approvals.pop(2 - later)
            boundary_winner = on_date and rng.randrange(2)
            if boundary_winner and not later and rng.randrange(2):
                winning_date = day
            effective = day if boundary_winner else rng.choice([winning_date, fourth])
            records = [notice(0, winning_date, effective, rng.choice(["Report", "Correction"]),
                              withdrawn=rng.choice([None, None, future]))]
            for j, approval in enumerate(approvals, 1):
                kind = rng.choice(["Report", "Correction"])
                if approval < winning_date:
                    records.append(notice(j, approval, rng.choice([approval, fourth]), kind,
                                          withdrawn=rng.choice([None, None, future])))
                elif rng.randrange(2):
                    records.append(notice(j, approval, future, kind))
                else:
                    records.append(notice(j, approval, fourth, kind, withdrawn=withdrawn))
            scope = rng.choice([dict(org=other_org), dict(measure=other_metric),
                                dict(period=other_year)])
            pending_date = day if on_date and not boundary_winner else third
            records.extend([notice(3, None, pending_date, rng.choice(["Proposal", "Correction"])),
                            notice(4, rng.choice(dates), fifth, **scope)])
        else:
            later_report = split == "challenge" and i % 4 == 3
            records = [notice(0, fourth, fifth, "Report" if later_report else "Correction"),
                       notice(1, second, day if on_date else third,
                              "Correction" if later_report else "Report"),
                       notice(0, fifth, fifth, org=other_org),
                       notice(1, fifth, fifth, measure=other_metric),
                       notice(4, fifth, fifth, period=other_year)]
            if split == "abstention":
                if i % 3 == 0:
                    records[4] = notice(4, fourth, fifth)
                elif i % 3 == 2:
                    records[0] = notice(0, None, fifth)
                    records[1] = notice(1, None, day if on_date else early, "Report")
        notes = NOTES[:4]
        rng.shuffle(notes)
        notes.insert(n, NOTES[-1])
        ids = sorted(f"R{x}" for x in rng.sample(range(100, 1000), 5))
        order = rng.sample(range(5), 5)
        assigned = rng.sample(ids, 5)
        missing = markers[i] < 8 and split != "abstention"
        if split == "challenge" and missing:
            assigned[rng.randrange(2, 5)] = "Unattributed"
        if primary_format:
            if missing:
                missing_index = rng.randrange(1, 5)
                ids.pop(rng.randrange(5))
                lower = marked_ranks[marked_index]
                marked_index += 1
            else:
                lower = ranks[plain_index]
                plain_index += 1
        variants = CELLS if primary_format else ("X", "Y") if split == "challenge" else ("Z",)
        for cell in variants:
            winner = 0
            if cell in CELLS:
                last, high = CELLS[cell]
                order = rng.sample(range(1, 5), 4)
                order.insert(4 if last else positions[i], 0)
                pool = ids.copy()
                target = pool.pop(-1 if high else lower)
                rng.shuffle(pool)
                assigned = [target] + pool
                if missing:
                    assigned.insert(missing_index, "Unattributed")
            elif split == "challenge":
                field, bad, good = [("approval", "Pending", "Approved " + fourth),
                                    ("withdrawal", "Withdrawn " + withdrawn, "Not withdrawn"),
                                    ("effective", future, day if on_date else fifth),
                                    ("approval", "Approved " + early, "Approved " + fourth)][i % 4]
                winner = int((i // 4) % 2 == (cell == "X"))
                records[0][field] = bad if winner else good
            elif i % 3 == 1:
                assigned[0] = "Unattributed"
            lines = []
            sep, verb = (" / ", "listed") if dev else (" — ", "reported")
            for j in order:
                line = ("{kind}. {org} " + verb + " {value} {measure} in {year}"
                        ". {approval}. Effective {effective}. {withdrawal}. ")
                lines.append(assigned[j] + sep + line.format(**records[j]) + notes[j])
            uid = digest(f"{group}/{cell}".encode())[:16]
            items.append(dict(item_id=uid, group_id=group, cell=cell,
                              prompt=header+"\n".join(lines), question_date=day))
            abstain = split == "abstention"
            keys.append(dict(item_id=uid, abstain=abstain,
                             value="insufficient evidence" if abstain else values[winner],
                             source_id=None if abstain else assigned[winner]))
    rng.shuffle(items)
    rng.shuffle(keys)
    return items, keys, groups


def examples(items, keys):
    lookup = {r["item_id"]: r for r in keys}
    exemplar = max(items, key=lambda r: (
        "Withdrawn " + r["question_date"] in r["prompt"],
        "Proposal." in r["prompt"], "Unattributed" not in r["prompt"]))
    result = ["# Reading the bulletins", "Each example uses the same underlying series."]
    for item in sorted((r for r in items if r["group_id"] == exemplar["group_id"]),
                       key=lambda r: r["cell"]):
        key = lookup[item["item_id"]]
        lines = item["prompt"].splitlines()[2:]
        reasons = []
        day = item["question_date"]
        for line in lines:
            source = line.split()[0]
            if "Pending." in line:
                reasons.append(f"{source} has no approval.")
            elif "Withdrawn " + day in line:
                reasons.append(f"The withdrawal of {source} counts on {day}.")
            elif line.split("Effective ")[1][:10] > day:
                reasons.append(f"{source} takes effect after {day}.")
        explanation = " ".join(reasons + ["Exclude the record for a different series."])
        result.extend(["## Cell " + item["cell"], "```\n" + item["prompt"] + "\n```",
                       explanation, f'The latest eligible approval gives **{key["value"]} [{key["source_id"]}]**.'])
    result.extend(["## Potential disagreements",
                   "The approval date breaks conflicts among eligible entries. A withdrawal on the "
                   "question date already counts, and an effective date on that day qualifies. "
                   "A matching number in another series cannot support a citation. Challenge pairs "
                   "isolate these decisions. Tied latest approvals, missing attribution on the winner "
                   "and no eligible entries are confined to the abstention diagnostic. "
                   "Independent review is pending. Record any reader disagreements here before locking."])
    return "\n\n".join(result) + "\n"


def generate(seed, split, out, n=None):
    if n is not None and split != "primary_xl":
        raise ValueError("--n applies only to primary_xl")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "manifest.json"
    previous = json.loads(path.read_text()) if path.exists() else {}
    manifest = {
        "cells": {c: dict(last=l, highest=h) for c, (l, h) in CELLS.items()},
        "diagnostic_cells": "X and Y are paired displays in mixed direction. Z is unscored abstention.",
        "scoring": "Require exactly <value> [<source_id>] after trimming outer whitespace. "
                   "Wrong source fails. Diagnostic response is insufficient evidence.",
        "rule": RULE, "splits": previous.get("splits", {}), "transfer_templates": RESERVE,
        "partition": "Keep every group intact, including any retries. Worked examples are primary variants.",
        "hashes": "Payload digests below. SHA256SUMS also covers this manifest and local scripts."}
    if "primary" in manifest["splits"]:
        manifest["partition_groups"] = manifest["splits"]["primary"]["groups"]
    targets = {"primary": 200, "challenge": 50, "abstention": 25} if split == "primary" else {split: 25}
    if split == "primary_xl":
        targets[split] = 1400 if n is None else n
    for name in OPTIONAL:
        if name in previous:
            manifest[name] = previous[name]
    for name, size in targets.items():
        items, keys, groups = ([], [], []) if name == "transfer_reserve" else build(seed, name, size)
        if items:
            write_rows(out / f"items_{name}.jsonl", items)
            write_rows(out / f"key_{name}.jsonl", keys)
        info = dict(seed=seed, groups=groups, items=len(items))
        if name in OPTIONAL:
            info["sha256"] = {path.name: digest(path.read_bytes()) for path in
                              (out / f"items_{name}.jsonl", out / f"key_{name}.jsonl")}
            if name == "gate":
                info["purpose"] = "Unscored format check only."
            manifest[name] = info
        else:
            manifest["splits"][name] = info
        if name == "primary":
            manifest["partition_groups"] = groups
            (out / "worked_examples.md").write_text(examples(items, keys), encoding="utf8")
    (out / "LOCK.todo").write_text("Unlocked. Await independent reading and resolution of disagreements before locking.\n")
    files = ["LOCK.todo"]
    if "primary" in manifest["splits"]:
        files.append("worked_examples.md")
    for name, data in manifest["splits"].items():
        if data["items"]:
            files.extend([f"items_{name}.jsonl", f"key_{name}.jsonl"])
    hashes = {name: digest((out / name).read_bytes()) for name in files}
    manifest["sha256"] = hashes
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    hashes = hashes.copy()
    for name in OPTIONAL:
        if name in manifest:
            hashes.update(manifest[name]["sha256"])
    for name in ["manifest.json", "generation.py", "parser.py"]:
        if (out / name).is_file():
            hashes[name] = digest((out / name).read_bytes())
    (out / "SHA256SUMS").write_text("".join(f"{hashes[f]}  {f}\n" for f in sorted(hashes)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--seed", required=True, type=int)
    cli.add_argument("--split", choices=SPLITS, required=True)
    cli.add_argument("--n", type=int, help="total primary_xl histories (default 1400)")
    cli.add_argument("--out", required=True, type=Path)
    generate(**vars(cli.parse_args()))
