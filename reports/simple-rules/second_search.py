"""The same search as finder.py, written again from its description in the article. It shares no code with it.

second_search(sets) takes a list of question sets. The first is the one to choose on and the rest are fresh. Each
question is (text, answer, pair). The question itself is the last line of the text.
"""
import re
from collections import Counter, defaultdict

import numpy as np


def tokens(s):
    return re.findall(r"\w[\w-]*", s.casefold())


def facts(text, common):
    lines = [x.strip() for x in text.split("\n") if x.strip()]
    question, body = lines[-1], lines[:-1]
    asked, count, on_line = set(tokens(question)), Counter(tokens(text)), [set(tokens(x)) for x in body]
    out = {"n lines": len(lines), "n words": sum(count.values()), "n characters": len(text), "n digits": sum(map(str.isdigit, text)),
           "n commas": text.count(","), "n stops": text.count("."), "n colons": text.count(":")}
    for w in common:
        out["w " + w] = min(count[w], 12)
    digits, low, n = [sum(map(str.isdigit, x)) for x in body], [x.casefold() for x in body], len(body)
    pick = {f"line{i + 1}": i for i in range(min(n, 5))}
    pick["last"] = n - 1
    if n > 1:
        pick["second-last"] = n - 2
    pick["longest"], pick["shortest"] = int(np.argmax([len(x) for x in body])), int(np.argmin([len(x) for x in body]))
    pick["most digits"], pick["fewest digits"] = int(np.argmax(digits)), int(np.argmin(digits))
    pick["abc first"], pick["abc last"] = low.index(min(low)), low.index(max(low))
    for name, i in pick.items():
        rest = set().union(*[on_line[j] for j in range(n) if j != i]) if n > 1 else set()
        codes = re.findall(r"[A-Z]+-?\d+", body[i])
        out[name + "|only"] = int(bool((asked & on_line[i]) - rest))
        out[name + "|shared"] = min(len(asked & on_line[i]), 12)
        out[name + "|long numbers"] = min(len(re.findall(r"\d{5,}", body[i])), 12)
        out[name + "|first code"] = int(bool(codes) and codes[0] in question)
        out[name + "|last code"] = int(bool(codes) and codes[-1] in question)
        for w in common:
            out[f"{name}|has {w}"] = int(w in on_line[i])
    return out


def learn(x, y):
    table = defaultdict(Counter)
    for a, b in zip(x, y):
        table[a][b] += 1
    return {a: min(b, key=lambda k: (-b[k], k)) for a, b in table.items()}


def marks(guess, y, group):
    ok = defaultdict(lambda: True)
    for a, b, g in zip(guess, y, group):
        ok[g] &= a == b
    return [sum(a == b for a, b in zip(guess, y)), sum(ok.values())]


def second_search(sets, keep=60):
    seen = Counter(w for t, _, _ in sets[0] for w in set(tokens(t)) if re.fullmatch(r"[^\W\d_]{3,}", w))
    common = sorted(w for w, k in seen.items() if k >= .1 * len(sets[0]))
    table = [[facts(t, common) for t, _, _ in s] for s in sets]
    names = list(dict.fromkeys(k for f in table[0] for k in f))
    kinds, usual = sorted({a for _, a, _ in sets[0]}), Counter(a for _, a, _ in sets[0]).most_common(1)[0][0]
    X = [{k: [f.get(k, -1) for f in d] for k in names} for d in table]
    Y, G = [[a for _, a, _ in s] for s in sets], [[g for _, _, g in s] for s in sets]
    cut = {}
    for k in (k for k in names if k.startswith("n ")):
        best, options = (-1, None), sorted(set(X[0][k]))
        for a, b in zip(options, options[1:]):
            z = [v > (a + b) / 2 for v in X[0][k]]
            t = learn(z, Y[0])
            right = sum(t[u] == y for u, y in zip(z, Y[0]))
            if right > best[0]:
                best = (right, (a + b) / 2)
        cut[k] = best[1]

    def code(i, k):
        if k not in cut:
            return X[i][k]
        return [0] * len(X[i][k]) if cut[k] is None else [v > cut[k] for v in X[i][k]]
    scored = []
    for k in names:
        z = code(0, k)
        t = learn(z, Y[0])
        scored.append((marks([t[u] for u in z], Y[0], G[0]), k, t))
    order = sorted(range(len(names)), key=lambda i: (-scored[i][0][1], -scored[i][0][0], i))
    design, one, t = scored[order[0]]
    fresh_one = [marks([t.get(u, usual) for u in code(i, one)], Y[i], G[i]) for i in range(1, len(sets))]
    codes = {k: np.unique(np.array(code(0, k), dtype=float), return_inverse=True)[1] for k in names}
    y = np.array([kinds.index(a) for a in Y[0]])
    group = np.unique(np.array([str(g) for g in G[0]]), return_inverse=True)[1]
    size, best = np.bincount(group), (-1, -1)
    for a in order[:keep]:
        for b in names:
            joint = codes[names[a]] * (codes[b].max() + 1) + codes[b]
            votes = np.zeros((joint.max() + 1, len(kinds)), int)
            np.add.at(votes, (joint, y), 1)
            ok = votes.argmax(1)[joint] == y
            s = (int((np.bincount(group, weights=ok) == size).sum()), int(ok.sum()))
            if s > best[:2]:
                best = (*s, names[a], b)
    t = learn(list(zip(code(0, best[2]), code(0, best[3]))), Y[0])
    fresh_two = [marks([t.get(u, usual) for u in zip(code(i, best[2]), code(i, best[3]))], Y[i], G[i]) for i in range(1, len(sets))]
    return {"facts": len(names), "one": one, "one, saved": design, "one, fresh": fresh_one,
            "two": list(best[2:]), "two, saved": [best[1], best[0]], "two, fresh": fresh_two}
