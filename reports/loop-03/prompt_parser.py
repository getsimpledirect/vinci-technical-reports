"""Independent solutions from prompt strings alone. No keys or generator imports."""
import re


def dated(text):
    passage, question = text.strip().splitlines()[-3:-1]
    locker = question.partition("locker ")[2][0]
    limit = int(re.search(r"day (\d+)", question)[1])
    candidates = []
    for event in passage.split("Day ")[1:]:
        day = int(event.partition(":")[0])
        marker = f"Locker {locker} gets tag "
        if marker in event and day <= limit:
            candidates.append((day, event.partition(marker)[2][:6]))
    return max(candidates)[1]


def revisions(text):
    lines = text.splitlines()
    start = max(i for i, s in enumerate(lines) if s.startswith(("As of ", "On ")) and s.endswith("?"))
    question = lines[start]
    as_of = re.search(r"\d{4}-\d\d-\d\d", question)[0]
    metric, _, rest = question.rsplit(" for ", 1)[1].partition(" at ")
    entity, year = rest[:-1].rsplit(" in ", 1)
    candidates = []
    for line in lines[start + 1:]:
        if not re.match(r"(?:R\d{3}|Unattributed) ", line):
            continue
        head, fact, status, effect, withdrawal, *_ = line.split(". ")
        if "Proposal" in head or not status.startswith("Approved "):
            continue
        match = re.fullmatch(re.escape(entity) + r" (?:reported|listed) (\d+) "
                             + re.escape(metric + " in " + year), fact)
        if not match:
            continue
        approved = status.split()[-1]
        if max(approved, effect.split()[-1]) > as_of:
            continue
        if withdrawal.startswith("Withdrawn ") and withdrawal.split()[-1] <= as_of:
            continue
        candidates.append((approved, match[1], head.split()[0]))
    candidates.sort(reverse=True)
    if candidates and (len(candidates) == 1 or candidates[0][0] != candidates[1][0]):
        _, value, source = candidates[0]
        if source != "Unattributed":
            return value, source
    return "insufficient evidence", None

