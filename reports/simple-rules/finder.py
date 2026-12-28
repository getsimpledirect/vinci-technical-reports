"""One-clue search: can a test be passed by something that reads almost none of it?

A clue is one plain fact about how a question looks, such as "how many times the word PENDING appears" or
"whether the longest line shares a word with the question that no other line has". The search turns each clue
into the best possible rule (a lookup table from the clue's value to an answer), picks the winner on one set
of questions, and is then scored on other sets that it has never seen.

No clue compares one line with another or works out what the text means. Standard library and NumPy only.
"""
import re
from collections import Counter

import numpy as np

WORD = re.compile(r"\w[\w-]*")
CODE = re.compile(r"[A-Z]+-?\d+")
CAP = 12          # a count above this is treated as this
COMMON = 0.10     # a word is a possible clue if at least this share of the design questions contain it


def words(text):
    return set(WORD.findall(text.casefold()))


def selectors(body):
    """Ways to choose one line without reading it for meaning. Ties go to the earliest line."""
    if not body:
        return {}
    digits = [sum(c.isdigit() for c in line) for line in body]
    order = range(len(body))
    chosen = {f"line {i + 1}": i for i in order if i < 5}
    chosen["last line"] = len(body) - 1
    if len(body) > 1:
        chosen["second-last line"] = len(body) - 2
    chosen["longest line"] = max(order, key=lambda i: len(body[i]))
    chosen["shortest line"] = min(order, key=lambda i: len(body[i]))
    chosen["line with most digits"] = max(order, key=lambda i: digits[i])
    chosen["line with fewest digits"] = min(order, key=lambda i: digits[i])
    chosen["first line alphabetically"] = min(order, key=lambda i: body[i].casefold())
    chosen["last line alphabetically"] = max(order, key=lambda i: body[i].casefold())
    return chosen


def clues(text, vocabulary):
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    question, body = lines[-1], lines[:-1]
    asked = words(question)
    tokens = Counter(WORD.findall(text.casefold()))
    out = {
        "number of lines": len(lines), "number of words": sum(tokens.values()), "number of characters": len(text),
        "number of digits": sum(c.isdigit() for c in text), "number of commas": text.count(","),
        "number of full stops": text.count("."), "number of colons": text.count(":"),
    }
    for word in vocabulary:
        out[f"count of '{word}'"] = min(tokens[word], CAP)
    per_line = [words(line) for line in body]
    for name, i in selectors(body).items():
        others = set().union(*(w for j, w in enumerate(per_line) if j != i)) if len(body) > 1 else set()
        codes = CODE.findall(body[i])
        out[f"{name}: has a word from the question that no other line has"] = int(bool((asked & per_line[i]) - others))
        out[f"{name}: words shared with the question"] = min(len(asked & per_line[i]), CAP)
        out[f"{name}: numbers of five or more digits"] = min(len(re.findall(r"\d{5,}", body[i])), CAP)
        out[f"{name}: first code is in the question"] = int(bool(codes) and codes[0] in question)
        out[f"{name}: last code is in the question"] = int(bool(codes) and codes[-1] in question)
        for word in vocabulary:
            out[f"{name}: contains '{word}'"] = int(word in per_line[i])
    return out


NUMERIC = ("number of",)


class Table:
    """All clues for one set of questions, as columns of small integers."""

    def __init__(self, items, vocabulary=None, names=None):
        if vocabulary is None:
            seen = Counter(w for item in items for w in words(item["text"]) if re.fullmatch(r"[^\W\d_]{3,}", w))
            vocabulary = sorted(w for w, n in seen.items() if n >= COMMON * len(items))
        self.vocabulary = vocabulary
        rows = [clues(item["text"], vocabulary) for item in items]
        self.names = names or list(dict.fromkeys(name for row in rows for name in row))
        self.values = np.array([[row.get(name, -1) for name in self.names] for row in rows])
        self.labels = np.array([item["label"] for item in items])
        self.groups = np.unique([item["group"] for item in items], return_inverse=True)[1]


def score(right, groups):
    """Questions right, and groups (pairs) with every question right."""
    total = np.bincount(groups)
    return int(right.sum()), int((np.bincount(groups, weights=right) == total).sum()), len(total)


def fit(column, labels, kinds, numeric):
    """The best lookup table for one clue. A numeric clue gets one cut-off."""
    def table(codes):
        best = {}
        for code in np.unique(codes):
            counts = [(labels[codes == code] == kind).sum() for kind in kinds]
            best[int(code)] = kinds[int(np.argmax(counts))]
        return best
    if not numeric:
        return None, table(column)
    options = np.unique(column)
    best = (-1, None, {0: kinds[0], 1: kinds[0]})
    for low, high in zip(options, options[1:]):
        cut = (low + high) / 2
        t = table((column > cut).astype(int))
        right = sum(((column > cut) == code)[labels == kind].sum() for code, kind in t.items())
        if right > best[0]:
            best = (right, cut, t)
    return best[1], best[2]


def apply(column, rule, fallback):
    cut, table = rule
    codes = column if cut is None else (column > cut).astype(int)
    return np.array([table.get(int(code), fallback) for code in codes])


def search(design):
    """Return clues ranked by pairs right, then questions right, then simplicity (order of definition)."""
    kinds = sorted(set(design.labels))
    fallback = Counter(design.labels).most_common(1)[0][0]
    ranked = []
    for j, name in enumerate(design.names):
        rule = fit(design.values[:, j], design.labels, kinds, name.startswith(NUMERIC))
        right = apply(design.values[:, j], rule, fallback) == design.labels
        items, groups, _ = score(right, design.groups)
        ranked.append((-groups, -items, j, name, rule))
    ranked.sort(key=lambda r: r[:3])
    return ranked, fallback


def search_two(design, ranked, keep=60):
    """Best pair of clues used together: the strongest `keep` clues, each joined with every other clue."""
    kinds = np.array(sorted(set(design.labels)))
    y = np.searchsorted(kinds, design.labels)
    columns = []
    for j, name in enumerate(design.names):
        c = design.values[:, j]
        cut = next(r[4][0] for r in ranked if r[2] == j)
        columns.append(np.unique(c if cut is None else (c > cut).astype(int), return_inverse=True))
    best = (-1, -1, None)
    for _, _, a, _, _ in ranked[:keep]:
        ua, ca = columns[a]
        for b in range(len(columns)):
            ub, cb = columns[b]
            joint = ca * len(ub) + cb
            counts = np.zeros((len(ua) * len(ub), len(kinds)), int)
            np.add.at(counts, (joint, y), 1)
            right = counts.argmax(1)[joint] == y
            items, groups, _ = score(right, design.groups)
            if (groups, items) > best[:2]:
                best = (groups, items, (a, b))
    return best[2]


def apply_two(design, ranked, pair, table, fallback):
    def coded(t, j):
        cut = next(r[4][0] for r in ranked if r[2] == j)
        c = t.values[:, j]
        return c if cut is None else (c > cut).astype(int)
    a, b = pair
    memory = {}
    for x, z, label in zip(coded(design, a), coded(design, b), design.labels):
        memory.setdefault((x, z), Counter())[label] += 1
    memory = {k: min(v, key=lambda label: (-v[label], label)) for k, v in memory.items()}
    guesses = np.array([memory.get((x, z), fallback) for x, z in zip(coded(table, a), coded(table, b))])
    return guesses == table.labels
