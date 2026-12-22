"""Resolve a fictional bulletin using only its displayed text."""
import re
from dataclasses import dataclass

DATE = r"\d{4}-\d{2}-\d{2}"
HEADER = re.compile(rf"(?:As of |On )({DATE}), .*?for (.*?) at (.*?) in (\d{{4}})\?")
ENTRY = re.compile(
    rf"(R\d{{3}}|Unattributed) (?:— |/ )(Report|Correction|Proposal)\. "
    rf"(.*?) (?:reported|listed) (\d+) (.*?) in (\d{{4}})\. "
    rf"(Approved {DATE}|Pending)\. Effective ({DATE})\. "
    rf"(Not withdrawn|Withdrawn {DATE})\. (.*)"
)


@dataclass(frozen=True)
class Record:
    source: str
    kind: str
    entity: str
    value: str
    metric: str
    year: str
    approval: str
    effective: str
    withdrawal: str
    note: str


def read(prompt):
    lines = prompt.splitlines()
    header = HEADER.fullmatch(lines[0])
    if not header:
        raise ValueError("Unrecognized question")
    records = []
    for line in lines[2:]:
        match = ENTRY.fullmatch(line)
        if not match:
            raise ValueError(line)
        records.append(Record(*match.groups()))
    return header.groups(), records


def matches(header, record):
    _, metric, entity, year = header
    return (record.metric, record.entity, record.year) == (metric, entity, year)


def solve(prompt):
    header, records = read(prompt)
    day = header[0]
    # ISO dates compare chronologically. All three events apply on their date.
    valid = [r for r in records
             if matches(header, r)
             and r.kind != "Proposal" and r.approval.startswith("Approved ")
             and r.approval.split()[1] <= day and r.effective <= day
             and (r.withdrawal == "Not withdrawn" or r.withdrawal.split()[1] > day)]
    if valid:
        latest = max(r.approval for r in valid)
        leaders = [r for r in valid if r.approval == latest]
        if len(leaders) == 1 and leaders[0].source != "Unattributed":
            return leaders[0].value, leaders[0].source
    return "insufficient evidence", None


def score(response, result):
    value, source = result
    expected = f"{value} [{source}]" if source else "insufficient evidence"
    return response.strip() == expected
