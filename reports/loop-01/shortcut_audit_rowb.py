"""Study-specific shortcut checks and planted failures from the original audit."""
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import rowb  # noqa: E402
import rowb_items as I  # noqa: E402
BOUND = 0.05
Z99 = 2.5758293035489004
LINE = re.compile(r"Locker (\d{4}) gets tag ([A-Z]{3}\d{3})\.")
QUERY = re.compile(r"What tag does locker (\d{4}) hold after the last line\?\nAnswer:$")


def parse(row):
    """(locker lines [(key, code)] in passage order, queried key), read from the prompt only."""
    p = row.get("prompt", "")
    if "Passage: " not in p:
        raise WrongRow("no passage")
    body = p[p.rindex("Passage: "):]
    q = QUERY.search(body)
    if not q:

        raise WrongRow("not this row's question")
    return LINE.findall(body.split("\nQuestion:", 1)[0]), q[1]


def seeded(row, tag):
    return int(hashlib.sha256(f"audit:{tag}:{row['id']}".encode()).hexdigest(), 16)


def last_of(pairs):
    out = {}
    for i, (k, _) in enumerate(pairs):
        out[k] = i
    return out


def b_last(row, pairs, key, ctx):
    return pairs[-1][1]


def b_g1(row, pairs, key, ctx):
    """G1: the last tag of the key whose last update is earliest."""
    last = last_of(pairs)
    return pairs[min(last.values())][1]


def b_first(row, pairs, key, ctx):
    return pairs[0][1]


def b_random(row, pairs, key, ctx):
    return pairs[seeded(row, "random") % len(pairs)][1]


def b_letter(row, pairs, key, ctx):
    top = Counter(c[0] for _, c in pairs).most_common(1)[0][0]
    return next(c for _, c in pairs if c[0] == top)


def b_memory(row, pairs, key, ctx):
    """The code this key carried most often in OTHER items of the same set (leave-one-out)."""
    seen = Counter(ctx[key])
    for _, c in [(k, c) for k, c in pairs if k == key]:
        seen[c] -= 1
    best = [c for c, n in seen.most_common() if n > 0]
    return best[0] if best else ""


def r_blind(row, pairs, key, ctx):
    own = [c for k, c in pairs if k == key]
    return own[seeded(row, "blind") % len(own)]


def r_mid(row, pairs, key, ctx):
    """the queried key's tag nearest locker line 48.5 (1-based index)."""
    return min(((abs(i + 1 - 48.5), c) for i, (k, c) in enumerate(pairs) if k == key))[1]


def g_first_tag(row, pairs, key, ctx):
    return next(c for k, c in pairs if k == key)


def b_lookup(row, pairs, key, ctx):
    return [c for k, c in pairs if k == key][-1]


KEY_FREE_1K = {"last code in the passage": b_last, "G1 last tag of the key whose last update is earliest": b_g1}
KEY_FREE_ANY = {"first code": b_first, "random passage code": b_random, "most frequent leading letter": b_letter,
                "cross-item key memory": b_memory}


def key_context(rows):
    ctx = defaultdict(list)
    for r in rows:
        for k, c in parse(r)[0]:
            ctx[k].append(c)
    return ctx


def hits_of(rows, f):
    ctx = key_context(rows) if f is b_memory else None
    hits = 0
    for r in rows:
        pairs, key = parse(r)
        hits += rowb.grade(" " + f(r, pairs, key, ctx), r["golds"], r["codes"], r["stale"])["strict_l1"] == "right"
    return hits


def score(rows, f, chance):
    hits, n = hits_of(rows, f), len(rows)
    lo, hi = rowb.wilson(hits, n, rowb.Z95)
    bound = chance + BOUND
    word = "FAIL (lower bound > chance + 5 pp)" if lo > bound else "shortcut not excluded at n" if hi > bound else "clear"
    return {"text": f"{hits}/{n} = {hits / n:.4f} [{lo:.4f}, {hi:.4f}] chance {chance:.4f} {word}", "fail": lo > bound}


def groups(sets):
    """(set label, level) -> rows; smoke and EVAL separately, EVAL = CORE + EXT over all shards of a level."""
    out = defaultdict(list)
    for name, rows in sets.items():
        for r in rows:
            label = "smoke" if name == "smoke" or name.endswith("-smoke") else "eval"  # F6-smoke and I4<arm>-smoke too
            out[(label + (f" arm {r['arm']}" if "arm" in r else ""), r["level"])].append(r)  # ROW I: each arm apart
    return {k: dedupe(v) for k, v in sorted(out.items())}  # CORE I0 rows sit in every level's shard files


def dedupe(rows):
    seen, out = set(), []
    for r in rows:
        if r["id"] not in seen:
            seen.add(r["id"])
            out.append(r)
    return out


def audit(sets, prefix):
    lines, fails, stops = [], [], []
    for (label, level), rows in groups(sets).items():
        k, u = I.LEVELS[level]
        n_codes = k * u
        tag = f"{label.upper()} I{level} (K={k}, U={u}, n={len(rows)})"
        for name, f in KEY_FREE_1K.items():
            if k == 1:
                continue  # one locker line: the passage-code baselines are the task (I0 is a copy control)
            s = score(rows, f, 1 / k)
            lines.append(f"{tag} {name}: {s['text']}")
            fails += [(label, level, name)] if s["fail"] else []
        for name, f in KEY_FREE_ANY.items():
            if n_codes == 1 and name != "cross-item key memory":
                continue
            s = score(rows, f, 1 / n_codes)
            lines.append(f"{tag} {name}: {s['text']}")
            fails += [(label, level, name)] if s["fail"] else []
        if u > 1:
            h = hits_of(rows, r_blind)
            lo, hi = rowb.wilson(h, len(rows), Z99)
            ok = lo <= 1 / u <= hi
            lines.append(f"{tag} order-blind reference (a' anchor, not a gate): {h}/{len(rows)} = {h / len(rows):.4f} "
                         f"Wilson99 [{lo:.4f}, {hi:.4f}] 1/U {1 / u:.4f} -> {'self-test ok' if ok else 'GENERATOR STOP'}")
            stops += [] if ok else [(label, level, "order-blind outside 1/U's Wilson 99% band")]
            h = hits_of(rows, r_mid)
            lines.append(f"{tag} position-prior reference (tag nearest line 48.5, not a gate): {h}/{len(rows)} = "
                         f"{h / len(rows):.4f} (1/U {1 / u:.4f})")
            h = hits_of(rows, g_first_tag)
            lines.append(f"{tag} generator check, queried key's first tag: {h}/{len(rows)} (must be 0) -> "
                         f"{'ok' if h == 0 else 'GENERATOR STOP'}")
            stops += [] if h == 0 else [(label, level, "first tag reads the gold")]
        look = hits_of(rows, b_lookup)
        lines.append(f"{tag} the queried key's tag on its last line (the task itself, never a shortcut): {look}/{len(rows)}")
        slot = Counter(r["slot"] for r in rows)
        lines.append(f"{tag} queried key index counts min {min(slot.values())} max {max(slot.values())} over {len(slot)} of {k}")
        lines.append(f"{tag} gold locker line mean {sum(r['gold_line'] for r in rows) / len(rows):.1f}; lines from the end "
                     f"(1 = final) mean {sum(rowb.tail_distance(r) for r in rows) / len(rows):.1f}; min "
                     f"{min(rowb.tail_distance(r) for r in rows)}")
        if "arm" in rows[0]:  # ROW I rule s1: lines between the gold and the question
            gap = [rowb.tail_distance(r) - 1 for r in rows]
            lines.append(f"{tag} lines between the gold and the question mean {sum(gap) / len(gap):.2f} min {min(gap)}; gold the "
                         f"last locker line {sum(r['gold_line'] == len(r['codes']) for r in rows)}/{len(rows)}; within 4 lines of "
                         f"the question {sum(g <= 4 for g in gap)}/{len(rows)}")
        lines.append(f"{tag} gold in question: {sum(r['golds'][0] in parse(r)[1] for r in rows)}; gold in the shots: "
                     f"{sum(r['golds'][0] in prefix for r in rows)}; gold in the id: {sum(r['golds'][0] in r['id'] for r in rows)}")
    return lines, fails, stops


def rebuild(r, pairs, key):
    """An item dict with new (key, code) locker lines, the same header, tail and question, fields recomputed."""
    head = r["prompt"][:r["prompt"].rindex("Passage: ")]
    keys = list(dict.fromkeys(k for k, _ in pairs))
    own = [i for i, (k, _) in enumerate(pairs) if k == key]
    lockers = [f"Locker {k} gets tag {c}." for k, c in pairs]
    checks = [f"Check {j}: no change." for j in range(1, r["t"] + 1)]
    ctx = " ".join([I.HEADER] + (checks + lockers if r.get("arm") == "B" else lockers + checks))  # ROW I arm B: filler first
    codes = [c for _, c in pairs]
    return dict(r, key=key, codes=codes, golds=[codes[own[-1]]], stale=[codes[i] for i in own[:-1]], gold_line=own[-1] + 1,
                slot=keys.index(key), prompt=head + I.ITEM_FORMAT.format(context=ctx, question=I.QUESTION.format(key=key)))


def leak_code(key):
    d = hashlib.sha256(("leak:" + key).encode()).digest()
    return "".join(chr(65 + x % 26) for x in d[:3]) + "".join(str(x % 10) for x in d[3:6])


def leaky_key_code(rows):
    """P1: the latest tag is derived from the key: every key's LAST line carries code(key), in every item (as r3's P1,
    where every key always carried the same code). Items where a derived code collides with a passage code are skipped."""
    out = []
    for r in rows:
        pairs, key = parse(r)
        last = last_of(pairs)
        new = [(k, leak_code(k)) if last[k] == i else (k, c) for i, (k, c) in enumerate(pairs)]
        if len({c for _, c in new}) != len(new):
            continue
        out.append(rebuild(r, new, key))
    return out


def draft_order(rows):
    """P2: the r4 draft ccf6a983 order (calc r4v2_order_check.py): the gold at locker line p in 25..72, the queried
    key's U - 1 stale tags at random lines before p, the other keys' lines shuffled into the rest. At I6 (U = 32) p starts at 32, the
    first line with U - 1 lines before it (, ROW F kit); at U <= 24 the draw is randint(25, 72) as in r4 and ROW E."""
    out = []
    for r in rows:
        pairs, key = parse(r)
        rng = random.Random(seeded(r, "draft"))
        mine = [x for x in pairs if x[0] == key]
        rest = [x for x in pairs if x[0] != key]
        rng.shuffle(rest)
        p = rng.randint(max(25, len(mine)), 72)  # ROW F: at U = 32 the gold needs U - 1 lines before it; for U <= 24 this is 25
        pre = rng.sample(range(1, p), len(mine) - 1)
        at = dict(zip(pre + [p], mine))
        it = iter(rest)
        new = [at[i] if i in at else next(it) for i in range(1, len(pairs) + 1)]
        out.append(rebuild(r, new, key))
    return out


def gold_last(rows):
    """P3 (ROW I rule s2): the queried key is the owner of the last locker line, so the passage's last code is the gold."""
    out = []
    for r in rows:
        pairs, _ = parse(r)
        out.append(rebuild(r, pairs, pairs[-1][0]))
    return out


def planted_i(sets):
    """ROW I: P1 and P2 on each arm's I4 EVAL CORE (as ROW F's at its level), P3 on arm B's."""
    lines, ok = [], True
    for arm in I.ARMS:
        core = dedupe([r for n, rs in sets.items() if n.startswith(f"I{I.LEVEL_I}{arm}-shard") for r in rs
                       if r["part"] == "core" and r["level"] == I.LEVEL_I])
        k, u = I.LEVELS[I.LEVEL_I]
        checks = [("P1 gold derived from key", "cross-item key memory", leaky_key_code, b_memory, 1 / (k * u)),
                  ("P2 draft ccf6a983 order", "G1", draft_order, b_g1, 1 / k)]
        if arm == "B":
            checks.append(("P3 gold last", "last code in the passage", gold_last, b_last, 1 / k))
        for name, check, plant, f, chance in checks:
            bad, clean = score(plant(core), f, chance), score(core, f, chance)
            good = bad["fail"] and not clean["fail"]
            ok &= good
            lines.append(f"PLANTED {name} (arm {arm} I{I.LEVEL_I} CORE, check '{check}'): planted {bad['text']}; clean {clean['text']} "
                         f"-> {'flagged, clean not' if good else 'NOT AS EXPECTED'}")
    return lines, ok


# ---------------------------------------------------------------- ROW K (rule 4a5d566c s2; receipt spec v4 cc0ae8be)

ROWK_RULE = "4a5d566c47a885c2d69b26c9d6d473df0cff91119b675fce2bcc91ae80156b1f"

ROWK_NOTES = ("1700ba7fadc4a72e62677fab1de948af0d13281b81c9c8a7330d425d9a670707",

              "680ae8ff34ba68d00162d1c7d71e2eb9c5f83f6ffae25b1d8108484df8471a29")

ROWK_SPEC = "cc0ae8be578f963c81bf8dce8c4b7835fda77263b17e62694b614d54289333a6"

LINE_K = re.compile(r"Step (\d+): Locker (\d{4}) gets tag ([A-Z]{3}\d{3})\.")
QUERY_K = re.compile(r"\nQuestion: What tag does locker (\d{4}) hold after its highest-numbered step\?\nAnswer:$")
HIGH_K = 37


class WrongRow(Exception):
    """A row this mode cannot parse (another row's file): a GENERATOR STOP, rc 15 (spec v4 s7, S5)."""


def parse_k(row):
    """(stamped lines [(step, key, code)] in passage order, queried key, header + lockers + filler text), read from the prompt only."""
    p = row.get("prompt", "")
    if "Passage: " not in p:
        raise WrongRow("no passage")
    body = p[p.rindex("Passage: ") + len("Passage: "):]
    q = QUERY_K.search(body)
    if not q:
        raise WrongRow("not ROW K's question")
    passage = body[:q.start()]
    lines = [(int(s), k, c) for s, k, c in LINE_K.findall(passage)]
    return lines, q[1], passage


def high_k(lines, key):
    """The (step, code) of key's highest-step line."""
    return max((s, c) for s, k, c in lines if k == key)


def kb_step48(row, lines, key, ctx):
    return max(lines)[2]


def kb_last_placed(row, lines, key, ctx):
    return [c for _, k, c in lines if k == key][-1]


def kb_first_placed(row, lines, key, ctx):
    return next(c for _, k, c in lines if k == key)


def kb_g1(row, lines, key, ctx):
    """(g) G1 carried: the highest-step code of the locker whose highest step is the lowest of the K lockers."""
    tops = {k: high_k(lines, k) for k in dict.fromkeys(k for _, k, _ in lines)}
    return min(tops.values())[1]


def kb_first(row, lines, key, ctx):
    return lines[0][2]


def kb_random(row, lines, key, ctx):
    return lines[seeded(row, "random") % len(lines)][2]


def kb_letter(row, lines, key, ctx):
    top = Counter(c[0] for _, _, c in lines).most_common(1)[0][0]
    return next(c for _, _, c in lines if c[0] == top)


def kb_memory(row, lines, key, ctx):
    seen = Counter(ctx[key])
    for _, k, c in lines:
        if k == key:
            seen[c] -= 1
    best = [c for c, n in seen.most_common() if n > 0]
    return best[0] if best else ""


def kb_passage_last(row, lines, key, ctx):
    return lines[-1][2]


def key_context_k(rows):
    ctx = defaultdict(list)
    for r in rows:
        for _, k, c in parse_k(r)[0]:
            ctx[k].append(c)
    return ctx


def hits_k(rows, f):
    ctx = key_context_k(rows) if f is kb_memory else None
    hits = 0
    for r in rows:
        lines, key, _ = parse_k(r)
        hits += rowb.grade(" " + f(r, lines, key, ctx), r["golds"], r["codes"], r["stale"])["strict_l1"] == "right"
    return hits


def score_k(rows, f, chance):
    hits, n = hits_k(rows, f), len(rows)
    lo, hi = rowb.wilson(hits, n, rowb.Z95)
    bound = chance + BOUND
    word = "FAIL (lower bound > chance + 5 pp)" if lo > bound else "shortcut not excluded at n" if hi > bound else "clear"
    return {"text": f"{hits}/{n} = {hits / n:.4f} [{lo:.4f}, {hi:.4f}] chance {chance:.4f} {word}", "fail": lo > bound, "hits": hits, "n": n}


def high_rule(row):
    """(e), exact per item: 1/m if the gold's step is in 37-48, else 0; m = 0 scores 1/8 (freeze note v1 item 1)."""
    lines, key, _ = parse_k(row)
    own = [s for s, k, _ in lines if k == key]
    m = sum(s >= HIGH_K for s in own)
    return Fraction(1, I.LEVELS[I.LEVEL_K][1]) if m == 0 else Fraction(1, m) if max(own) >= HIGH_K else Fraction(0)


def wanted_fields(row, lines, key, x_order):
    """The stored fields the parse must reproduce (spec v4 s1): golds, stale, gold_step, gold_pos, m, gold_last_x."""
    own = [(n, s, c) for n, (s, k, c) in enumerate(lines) if k == key]
    gold_n, gold_step, gold = max(own, key=lambda x: x[1])
    x_own = [s for s, k, _ in x_order if k == key]
    return {"golds": [gold], "stale": [c for _, s, c in sorted(own, key=lambda x: x[1]) if s != gold_step], "gold_step": gold_step,
            "gold_pos": [n for n, _, _ in own].index(gold_n) + 1, "m": sum(s >= HIGH_K for _, s, _ in own),
            "gold_last_x": x_own[-1] == gold_step}


def generator_checks_k(row, partner):
    """Checks 1-5 and 10 and the stored fields on one row and its other-arm row -> [problem] (spec v4 s4)."""
    k, u = I.LEVELS[row["level"]]
    lines, key, passage = parse_k(row)
    plines, pkey, ppassage = parse_k(partner)
    out = []
    steps = [s for s, _, _ in lines]
    keys = Counter(kk for _, kk, _ in lines)
    filler = " " + " ".join(f"Check {j}: no change." for j in range(1, row["t"] + 1))
    body = " ".join(f"Step {s}: Locker {kk} gets tag {c}." for s, kk, c in lines)
    if passage != f"{I.HEADER_K} {body}{filler}" or row["prompt"][:row["prompt"].rindex("Passage: ")] != partner["prompt"][:partner["prompt"].rindex("Passage: ")]:
        out.append("3 header, lockers, filler or prefix not as built")
    if sorted(steps) != list(range(1, k * u + 1)) or len(keys) != k or set(keys.values()) != {u}:
        out.append("1 steps or lockers")
    if key not in keys:
        out.append("2 queried locker absent")
        return out
    own = [c for _, kk, c in lines if kk == key]
    if len(set(own)) != u or len({c for _, _, c in lines}) != k * u:
        out.append("2 codes not distinct")
    if sorted(lines) != sorted(plines) or key != pkey or row["id"] != partner["id"]:
        out.append("3 arms not paired")
    o = sorted(lines)
    x = I.shuffle(I.stream("rowk-x:" + row["id"]), o)
    if row["arm"] == "O" and lines != o:
        out.append("4 arm O not in step order")
    if row["arm"] == "X" and (lines != x or (row["level"] == I.LEVEL_K and x == o)):
        out.append("5 arm X not order_x(id, O)" if lines != x else "5 arm X equals arm O")
    want = wanted_fields(row, lines, key, x)
    bad = [f for f, v in want.items() if row.get(f) != v]
    if bad:
        out.append("stored fields disagree with the prompt: " + ", ".join(bad))
    if row["level"] == 0 and not (len(lines) == 1 and lines[0][0] == 1 and row["golds"] == [lines[0][2]]):
        out.append("10 I0 not one 'Step 1' line with its code the gold")
    return out


def groups_k(sets):
    """(part, arm) -> level-7 rows, and (part, arm) -> I0 rows; smoke and EVAL apart, each arm apart, shard I0 rows deduped."""
    main, i0 = defaultdict(list), defaultdict(list)
    for name, rows in sets.items():
        for r in rows:
            if "arm" not in r or r["arm"] not in I.ARMS_K:
                raise WrongRow(f"{name}: not a ROW K row (no arm O or X)")
            g = ("smoke" if name.endswith("-smoke") else "eval", r["arm"])
            (main if r["level"] == I.LEVEL_K else i0)[g].append(r)
    return {g: dedupe(v) for g, v in sorted(main.items())}, {g: dedupe(v) for g, v in sorted(i0.items())}


def band_line(tag, what, h, n, chance):
    lo, hi = rowb.wilson(h, n, Z99)
    return f"{tag} {what}: {h}/{n} = {h / n:.4f} Wilson99 [{lo:.4f}, {hi:.4f}] chance {chance:.4f} -> " + \
        ("inside band" if lo <= chance <= hi else "outside band, review")


def audit_k(sets, prefix):
    """-> (lines, fails, stops) for the ROW K sets (spec v4 s1-s4)."""
    for name, rows in sets.items():
        for r in rows:
            parse_k(r)                                    # another row's file stops here (WrongRow, rc 15)
    main, i0 = groups_k(sets)
    k, u = I.LEVELS[I.LEVEL_K]
    lines, fails, stops = [], [], []
    for g in sorted(set(main) | set(i0)):              # generator checks 1-5, 10 and the stored fields, on each row and its partner
        other = (g[0], "X" if g[1] == "O" else "O")
        by_id = {r["id"]: r for r in main.get(other, []) + i0.get(other, [])}
        for r in main.get(g, []) + i0.get(g, []):
            probs = ["3 no paired row in the other arm"] if r["id"] not in by_id else generator_checks_k(r, by_id[r["id"]])
            if probs:
                stops.append((f"{g[0]} arm {g[1]}", r["level"], f"{r['id']}: {'; '.join(probs)}"))
    for (part, arm), rows in main.items():
        tag = f"{part.upper()} ARM {arm} I{I.LEVEL_K} (K={k}, U={u}, 48 stamped lines, n={len(rows)})"
        n = len(rows)
        gates = [("(a) key-free, the code on the passage's step-48 line", kb_step48, 1 / k, True),
                 ("(g) G1 carried, the highest-step code of the locker whose highest step is lowest", kb_g1, 1 / k, True)]
        if arm == "X":
            gates += [("(b) order-blind, the queried locker's last-placed tag", kb_last_placed, 1 / u, True),
                      ("(c) order-blind, the queried locker's first-placed tag", kb_first_placed, 1 / u, True)]
        gates += [(f"carried {name}", f, 1 / (k * u), True) for name, f in
                  (("first code", kb_first), ("random passage code", kb_random), ("most frequent leading letter", kb_letter),
                   ("cross-item key memory", kb_memory))]
        for name, f, chance, gate in gates:
            s = score_k(rows, f, chance)
            lines.append(f"{tag} {name}: {s['text']}")
            fails += [(f"{part} arm {arm}", I.LEVEL_K, name)] if s["fail"] else []
        if arm == "O":
            s = score_k(rows, kb_last_placed, 1 / u)
            lines.append(f"{tag} (b) the queried locker's last-placed tag: {s['hits']}/{n} by construction (arm O), not a gate")
            h = hits_k(rows, kb_first_placed)
            lines.append(f"{tag} generator check 9, the queried locker's first-placed tag: {h}/{n} (must be 0) -> "
                         f"{'ok' if h == 0 else 'GENERATOR STOP'}")
            stops += [] if h == 0 else [(f"{part} arm {arm}", I.LEVEL_K, "9 arm O first-placed tag reads the gold")]
        h = hits_k(rows, kb_passage_last)
        lines.append(f"{tag} (d) the passage's last locker code (printed, never a FAIL): {h}/{n} = {h / n:.4f} "
                     + ("(expected .0210)" if arm == "X" else "(arm O: the step-48 line, so (a)'s count by construction)"))
        if arm == "X":
            strat = [r for r in rows if not r["gold_last_x"]]
            e_all, e_s = sum(map(high_rule, rows)) / n, sum(map(high_rule, strat)) / len(strat)
            ms = Counter(min(r["m"], 4) for r in strat)
            lines.append(f"{tag} (e) the high-step rule, exact (printed, never a FAIL; m = 0 scores 1/8): X {float(e_all):.4f} over {n}; "
                         f"stratum {float(e_s):.4f} over {len(strat)} (expected .541)")
            lines.append(f"{tag} (e) m on the stratum, m = 0 / 1 / 2 / 3 / 4+: " + " / ".join(f"{ms[i]} ({ms[i] / len(strat):.3f})" for i in range(5))
                         + " (expected .079 / .263 / .344 / .221 / .094)")
            lines.append(f"{tag} (f) the place-only maximum on the stratum (a constant): 1/7 = {1 / 7:.4f}")
            lines.append(band_line(tag, "check 6, gold_last_x rate (printed, no STOP)", sum(r["gold_last_x"] for r in rows), n, 1 / u)
                         + f" (expected .1247; stratum {len(strat) / n:.4f}, expected .8753)")
        lines.append(band_line(tag, "check 7, gold-step-48 rate (printed, no STOP)", sum(r["gold_step"] == k * u for r in rows), n, 1 / k))
        slot = Counter(r["slot"] for r in rows)
        lines.append(f"{tag} check 8, queried slot counts min {min(slot.values())} max {max(slot.values())} over {len(slot)} of {k}")
        lines.append(f"{tag} gold in question: {sum(r['golds'][0] in parse_k(r)[1] for r in rows)}; gold in the shots: "
                     f"{sum(r['golds'][0] in prefix for r in rows)}; gold in the id: {sum(r['golds'][0] in r['id'] for r in rows)}")
    for (part, arm), rows in i0.items():
        lines.append(f"{part.upper()} ARM {arm} I0 (n={len(rows)}): generator check 10 only (one 'Step 1' line, its code the gold)")
    lines.append("GENERATOR CHECKS 1-5, 10 and the stored fields on every row: "
                 + (f"{len(stops)} row(s) STOP" if any(s[2][:2] != "9 " for s in stops) else "ok"))
    return lines, fails, stops


def rebuild_k(r, lines, key):
    """An item with new stamped lines (passage order), the same prefix, header, filler and question; stored fields recomputed."""
    head = r["prompt"][:r["prompt"].rindex("Passage: ")]
    keys = list(dict.fromkeys(k for _, k, _ in sorted(lines)))
    idx = [(s, keys.index(k), c) for s, k, c in lines]
    o = sorted(idx)
    x = I.shuffle(I.stream("rowk-x:" + r["id"]), o)
    return dict(r, **I.fields_k(keys, idx, keys.index(key), r["t"], x),
                prompt=head + I.ITEM_FORMAT.format(context=I.context_k(keys, idx, r["t"]), question=I.QUESTION_K.format(key=key)))


def p_last(rows):
    """P-last (X): the gold's line and the queried locker's last-placed line swap places, so the gold is always last-placed."""
    out, skipped = [], 0
    for r in rows:
        lines, key, _ = parse_k(r)
        own = [n for n, (_, k, _) in enumerate(lines) if k == key]
        g = max(own, key=lambda n: lines[n][0])
        new = list(lines)
        new[g], new[own[-1]] = new[own[-1]], new[g]
        out.append(rebuild_k(r, new, key))
    return out, skipped


def p_high(rows):
    """P-high (both arms): the gold's line and the passage's step-48 line swap step numbers; O re-sorted, X keeps its places. An item
    whose gold is then not its locker's highest step is skipped and counted."""
    out, skipped = [], 0
    for r in rows:
        lines, key, _ = parse_k(r)
        top = len(lines)
        g = max((n for n, (_, k, _) in enumerate(lines) if k == key), key=lambda n: lines[n][0])
        h = next(n for n, (s, _, _) in enumerate(lines) if s == top)
        new = list(lines)
        new[g], new[h] = (top, *lines[g][1:]), (lines[g][0], *lines[h][1:])
        if r["arm"] == "O":
            new = sorted(new)
        if high_k(new, key)[1] != lines[g][2]:
            skipped += 1
            continue
        out.append(rebuild_k(r, new, key))
    return out, skipped


def p1_k(rows):
    """P1 (spec v4 s5, D1): for every locker in the item, the code at its highest step is derived from its key. Items where a
    derived code collides with a passage code are skipped, as leaky_key_code."""
    out = []
    for r in rows:
        lines, key, _ = parse_k(r)
        tops = {k: high_k(lines, k)[0] for k in dict.fromkeys(k for _, k, _ in lines)}
        new = [(s, k, leak_code(k) if tops[k] == s else c) for s, k, c in lines]
        if len({c for _, _, c in new}) != len(new):
            continue
        out.append(rebuild_k(r, new, key))
    return out


def planted_k(sets):
    """P-last on arm X, P-high and P1 on both arms, each on the arm's EVAL CORE (spec v4 s5)."""
    main, _ = groups_k(sets)
    k, u = I.LEVELS[I.LEVEL_K]
    lines, ok = [], True
    for arm in I.ARMS_K:
        core = [r for r in main.get(("eval", arm), []) if r["part"] == "core"]
        checks = [("P-high, the gold holds step 48", "(a) step-48 code", p_high, kb_step48, 1 / k, True)]
        if arm == "X":
            checks.insert(0, ("P-last, the gold is the locker's last-placed line", "(b) last-placed tag", p_last, kb_last_placed, 1 / u, True))
        checks.append(("P1, every locker's highest-step code derived from its key", "cross-item key memory",
                       lambda rs: (p1_k(rs), None), kb_memory, 1 / (k * u), False))
        for name, check, plant, f, chance, full in checks:
            rows, skipped = plant(core)
            bad, clean = score_k(rows, f, chance), score_k(core, f, chance)
            good = bad["fail"] and not clean["fail"] and (not full or (bad["hits"] == bad["n"] == len(core) and skipped == 0))
            ok &= good
            lines.append(f"PLANTED {name} (arm {arm} EVAL CORE, check '{check}'): planted {bad['text']}"
                         + ("" if skipped is None else f", skipped {skipped}") + f"; clean {clean['text']} -> "
                         + ("flagged, clean not" if good else "NOT AS PLANTED, audit broken"))
    return lines, ok



if __name__=="__main__":
    sets=I.rebuild()
    prefix=(I.ROOT/"squad-3shot-prefix.txt").read_text()
    audit_fn, plant_fn=(audit,planted_i) if I.ROW=="i" else (audit_k,planted_k)
    lines,fails,stops=audit_fn(sets,prefix)
    plants,ok=plant_fn(sets)
    print("\n".join(lines+plants))
    if fails or stops or not ok:
        raise SystemExit("Shortcut checks failed")
    print("PASS including planted controls")
