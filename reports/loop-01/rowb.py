"""Scoring and shortcut helpers extracted from the experimental runner."""
import re, string, math
T_KIT = 24
Z95 = 1.959963984540054
CODE_RE = re.compile(r"^[a-z]{3}[0-9]{3}$")
def norm(s):
    """Official SQuAD v1.1 normalisation: lower, drop punctuation, drop a/an/the, collapse spaces."""
    clean = "".join(ch for ch in s.lower() if ch not in set(string.punctuation))
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", clean).split())

def first_line(text):
    return next((s.strip() for s in text.split("\n") if s.strip()), "")

def grade(text, golds, codes, stale):
    """STRICT-L1 (decides), LENIENT (gold code a whole token of the first line) and the outcome bin (r4 s3: mutually
    exclusive, first match wins: no answer, right, right_code_other_form, stale, other_locker, not_passage_code).
    The grader sees the output, the golds, the passage codes and the queried key's stale codes, never the depth (rule s7)."""
    line = first_line(text)
    toks = norm(line).split()
    gold = {norm(g) for g in golds}
    old = {norm(c) for c in stale} - gold
    strict = "no_answer" if not line else "right" if norm(line) in gold else "parsed_wrong"
    lenient = "no_answer" if not line else "right" if gold & set(toks) else "parsed_wrong"
    found = next((t for t in toks if CODE_RE.match(t)), None)
    others = {norm(c) for c in codes} - gold - old
    if not line:
        b = "no_answer"
    elif strict == "right":
        b = "right"
    elif found in gold:
        b = "right_code_other_form"
    elif found in old:
        b = "stale"
    elif found in others:
        b = "other_locker"
    else:
        b = "not_passage_code"
    return {"strict_l1": strict, "lenient": lenient, "bin": b, "line": line}

def wilson(k, n, z):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

def tail_distance(row):
    """Lines from the passage end to the gold's line, 1 = the final line (calc r4v4_tail_check.py). A ROW I arm B row ends
    with its locker lines (the filler follows the header), so its T filler lines are not counted."""
    return len(row["codes"]) + (0 if row.get("arm") == "B" else row["t"]) - (row["gold_line"] - 1)
