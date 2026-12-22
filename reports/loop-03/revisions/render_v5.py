"""revisions v5 renderer (worked example): add Row K style answer cue and a one-shot answer format.

v5 prompt = EXAMPLE + v4 prompt + CUE, byte for byte. The v4 records, question, rule paragraph and keys are
unchanged, so every v4 audit and both blind label reads transfer. The example uses an entity, measure and year
found in no item file (checked by test). S3 is rendered by wrapping the v4 sorted file, so the example's
records are never sorted with the question's.
Usage: python3 render_v5.py IN.jsonl OUT.jsonl
"""
import json, sys

RULE = ("Match the organization, measure and year. Use only reports and corrections approved and effective by the "
        "question date and not withdrawn by then. Ignore proposals. A record is approved, effective or withdrawn on "
        "its stated date, so an approval or effective date on the question date qualifies and a withdrawal that day "
        "already applies. The latest eligible approval supersedes all earlier approvals, even when a report follows "
        "a correction. Revision IDs and display order convey no chronology. A record's source is its revision ID; "
        "a record marked Unattributed has no source. Filing notes do not affect eligibility. If no unique winner or "
        "its source is missing, evidence is insufficient.")
EXAMPLE_Q = "As of 2064-06-15, which total applies for kiln inspections at Tillbrook Bureau in 2063?"
EXAMPLE_RECORDS = [
    "R412 \u2014 Report. Tillbrook Bureau reported 1310 kiln inspections in 2063. Approved 2064-02-10. Effective 2064-02-10. Not withdrawn. Filed locally.",
    "R205 \u2014 Correction. Tillbrook Bureau reported 1342 kiln inspections in 2063. Approved 2064-04-02. Effective 2064-04-05. Not withdrawn. Filed by the district office.",
    "R377 \u2014 Correction. Tillbrook Bureau reported 1355 kiln inspections in 2063. Approved 2064-05-11. Effective 2064-05-11. Withdrawn 2064-06-01. Filed locally.",
    "R590 \u2014 Proposal. Tillbrook Bureau reported 1390 kiln inspections in 2063. Pending. Effective 2064-05-20. Not withdrawn. Filed.",
    "R133 \u2014 Correction. Tillbrook Bureau reported 1371 kiln inspections in 2063. Approved 2064-06-20. Effective 2064-06-20. Not withdrawn. Filed in the district office.",
]
EXAMPLE_ANSWER = "1342 [R205]"
EXAMPLE_PROMPT = "\n".join([EXAMPLE_Q, RULE] + EXAMPLE_RECORDS)
PREFIX = EXAMPLE_PROMPT + "\nAnswer: " + EXAMPLE_ANSWER + "\n\n"
CUE = "\nAnswer:"


def render(prompt):
    if prompt.split("\n")[1] != RULE:
        raise ValueError("rule paragraph differs from the v4 primary template")
    return PREFIX + prompt + CUE


def main(src, dst):
    n = 0
    with open(src) as f, open(dst, "w") as g:
        for line in f:
            row = json.loads(line)
            row["prompt"] = render(row["prompt"])
            g.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
    print(f"rendered={n}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
