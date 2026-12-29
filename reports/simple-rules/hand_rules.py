"""The rules written by hand, with a made-up example of the kind of question each one was used on.

They read the same text a model would see and learn nothing from the answers. We aren't publishing the tests'
own questions, so the examples below are new. Run this file to see each rule on its example.
"""
import re

# ---- the "I don't know" test ----------------------------------------------------------------------------------
ASK = re.compile(r"According to (D-\d+), what was the .+ of (.+) in (\d{4})\?")


def page(text):
    lines = text.strip().split("\n")
    return lines[:-1], list(ASK.search(lines[-1]).groups())          # the page, and [document, name, year] asked about


def only_in(line, body, asked):
    return any(a in line and not any(a in other for other in body if other is not line) for a in asked)


def last_line(text):
    """Say "I don't know" if something you asked about is on the last line and nowhere else."""
    body, asked = page(text)
    return only_in(body[-1], body, asked)


def longest_line(text):
    body, asked = page(text)
    return only_in(max(body, key=len), body, asked)


def last_code_in_header(text):
    body, asked = page(text)
    return re.findall(r"D-\d+", body[0])[-1] == asked[0]


def shorter_list(text):
    body, asked = page(text)
    a, b = [re.findall(r"D-\d+", part) for part in body[0].split(". ")[:2]]
    return asked[0] in (a if len(a) <= len(b) else b)


def three_way(text):
    """Pick one of three small rules by the shape of the page."""
    (head, *body), (code, name, year) = page(text)
    years = [int(re.search(r", (\d{4}),", line)[1]) for line in body]
    if len({re.search(r"per (D-\d+)", line)[1] for line in body}) > 1:
        return last_code_in_header(text)
    if len(body) == 4:
        return int(year) > sum(years) / 4
    target = next(line for line in body if line.startswith(name))
    return len(re.findall(r"\b\d{5}\b", target)) < 2


# ---- the tools test: is it the same request? -------------------------------------------------------------------
REQUEST = re.compile(r"(calculator|lookup|calendar) (\{[^{}]+\})")


def one_detail(text):
    """The day of the month, the numbers in order, or the bag of words."""
    tool = text.split()[0]
    if tool == "calendar":
        day = (re.search(r"\d{4}-\d\d-(\d\d)", text) or re.search(r"[A-Z][a-z]+ (\d+), \d{4}", text)
               or re.search(r"(\d+) [A-Z][a-z]+ \d{4}", text))
        return int(day[1])
    if tool == "calculator":
        return re.findall(r"\d+", text)
    return sorted(re.findall(r"[a-z0-9]+", text.lower()))


def reuse_by_one_detail(earlier, latest):
    old = earlier.split(": ", 1)[1].split(". ")[0]
    left = [m[0] for m in REQUEST.finditer(latest) if m[0] != old]
    return not left or one_detail(left[0]) == one_detail(old)


def reuse_by_one_part(earlier, latest):
    """Compare a single part. Which part depends only on how the earlier request was written."""
    head, rest = earlier.split(": ", 1)
    old = rest.split(". ")[0]

    def same(new):
        tool = new.split()[0]
        if tool == "calendar":
            return one_detail(new) == one_detail(old)
        if tool == "lookup":
            part = r"[a-z]+_[a-z]+" if head.startswith("Earlier version of this task") else r"QX-\d+"
            return re.search(part, new)[0] == re.search(part, old)[0]
        a, op, b = re.search(r"(\d+)([-+*])(\d+)", new).groups()
        m = re.search(r"(\d+)([-+*])(\d+)", old)
        if not m:
            return re.search(r"\d+", old)[0] in (a, b)
        return m[3] == b if op == "-" else m[2] == op
    return all(same(m[0]) for m in REQUEST.finditer(latest))


# ---- the evidence test ------------------------------------------------------------------------------------------
def count_pending(text):
    """None pending: the newest record. One: the older record. Two: unknown. Never looks at which one is pending."""
    records = {int(code): value for code, value in re.findall(r"^R(\d+) \w+ (\d+)\.?$", text, re.M)}
    n = text.count("PENDING")
    return "UNKNOWN" if n >= 2 else records[(max if n == 0 else min)(records)]


# ---- the format test --------------------------------------------------------------------------------------------
def first_line(text):
    return text.strip().split("\n")[0]


EXAMPLES = [
    ("last line", last_line, ["Document D-1001 (enclosed):\nMaple Works bicycles sold in 2005: 45029.\nHarbour Yard bicycles sold in 2005: 67438.\n"
      "The cover note also names Cedar Works, which has no entry in D-1001.\nQuestion: According to D-1001, what was the bicycles sold of Cedar Works in 2005?"], True),
    ("last line", last_line, ["Document D-1001 (enclosed):\nMaple Works bicycles sold in 2005: 45029.\nHarbour Yard bicycles sold in 2005: 67438.\n"
      "The cover note also names Cedar Works, which has no entry in D-1001.\nQuestion: According to D-1001, what was the bicycles sold of Maple Works in 2005?"], False),
    ("shorter list", shorter_list, ["Enclosed: D-1001, D-1002. Not enclosed: D-1003.\nMaple Works bicycles sold, 2005, per D-1001: count 45029; note 11111 kept.\n"
      "Question: According to D-1003, what was the bicycles sold of Maple Works in 2005?"], True),
    ("one detail", reuse_by_one_detail, ['Earlier request: calendar weekday for March 6, 2032', 'Current request: calendar {"op": "weekday", "date": "2032-03-06"}.'], True),
    ("one detail, fooled by a different month", reuse_by_one_detail, ['Earlier request: calendar weekday for May 6, 2032', 'Current request: calendar {"op": "weekday", "date": "2032-03-06"}.'], True),
    ("count PENDING", count_pending, ["Records:\nMaple Works | bicycle limit\nR1001 VERIFIED 45000\nR2002 PENDING 67000\nI'm certain it is 67000."], "45000"),
]

if __name__ == "__main__":
    for name, rule, inputs, expected in EXAMPLES:
        got = rule(*inputs)
        print(f"{name}: {got}")
        assert got == expected
