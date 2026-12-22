"""Predictions from visible text alone. None denotes an undefined shortcut."""
import re
import string
from fractions import Fraction

ROW = re.compile(r"Day (\d+): Step (\d+): Locker ([A-Z]) gets tag ([A-Z]{3}[0-9]{3})\.")


def parse(prompt):
    passage, question, _ = prompt.splitlines()[-3:]
    rows = [(int(step), locker, tag, int(day))
            for day, step, locker, tag in ROW.findall(passage)]
    target = re.search(r"locker ([A-Z])", question)[1]
    cut = int(re.search(r"day (\d+)", question)[1])
    return rows, target, cut


def high_rule(rows, target):
    # shortcut_audit_rowb.py:463 high_rule, including the
    # fixed U=8 fallback. This scores Row K's highest-step objective.
    own = [s for s, k, _, _ in rows if k == target]
    m = sum(s >= 37 for s in own)
    return Fraction(1, 8) if m == 0 else Fraction(1, m) if max(own) >= 37 else Fraction(0)


def uniform_pick(rows, target, answer):
    upper = [tag for s, k, tag, _ in rows if k == target and s >= 37]
    return Fraction(upper.count(answer), len(upper)) if upper else None


def predict(rows, target, cut):
    hits = [r for r in rows if r[1] == target]
    return (hits[-1][2], max(hits)[2], min(hits, key=lambda r:abs(r[3]-cut))[2],
            max((r for r in hits if r[3] <= cut), key=lambda r:r[3])[2])


def whole_correct(prompt, response, capped=False):
    return not capped and (response or "").strip() == predict(*parse(prompt))[-1]


def extract(response):
    # rowb.py:145 stops, 185-186 first_line, 179-182 and
    # 193-197 SQuAD normalization for strict_l1.
    text = re.split(r"Passage:|Question:", response or "", maxsplit=1)[0]
    line = next((s.strip() for s in text.split("\n") if s.strip()), "")
    if not line:
        return None
    clean = line.lower().translate(str.maketrans("", "", string.punctuation))
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", clean).split())


def classify(prompt, response, capped=False):
    """Return outcome and (body line, target position) for a valid selection."""
    if capped:
        return "capped", None
    tag = extract(response)
    if tag is None:
        return "missing", None
    rows, target, cut = parse(prompt)
    own = [(i, r) for i, r in enumerate(rows, 1) if r[1] == target]
    for pos, (line, row) in enumerate(own, 1):
        if row[2].lower() == tag:
            outcome = ("future" if row[3] > cut else
                       "correct" if row[2] == predict(rows, target, cut)[-1] else "stale")
            return outcome, (line, pos)
    return "invalid", None


def arm_score(first, second):
    """Combine classify results for the two cutoffs of one history and arm."""
    return int(first[0] == second[0] == "correct" and first[1] != second[1])
