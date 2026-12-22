"""revisions arm S3 renderer: sort each prompt's record lines by visible effective date, ascending.

Visible facts only: the date is read from the record line's own "Effective YYYY-MM-DD" text.
Ties keep their original display order (stable sort). Record lines without an effective date
(none expected) keep their original relative order after the dated lines.
Question, rule paragraph and every non-record line are unchanged and keep their positions.
Usage: python3 sort_s3.py IN.jsonl OUT.jsonl
"""
import json, re, sys

REC = re.compile(r"^(R\d{3}|Unattributed) \u2014 ")
EFF = re.compile(r"Effective (\d{4}-\d{2}-\d{2})")


def render(prompt):
    lines = prompt.split("\n")
    idx = [i for i, l in enumerate(lines) if REC.match(l)]
    recs = [lines[i] for i in idx]
    def key(pair):
        pos, line = pair
        m = EFF.search(line)
        return (0, m.group(1), pos) if m else (1, "", pos)
    ordered = [l for _, l in sorted(enumerate(recs), key=key)]
    out = list(lines)
    for i, l in zip(idx, ordered):
        out[i] = l
    return "\n".join(out), len(recs), sum(1 for l in recs if not EFF.search(l))


def main(src, dst):
    n = undated = 0
    with open(src) as f, open(dst, "w") as g:
        for line in f:
            row = json.loads(line)
            row["prompt"], k, u = render(row["prompt"])
            n += k; undated += u
            g.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"records={n} undated={undated}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
