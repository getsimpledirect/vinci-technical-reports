"""Deterministic LOOP input generator, extracted from the step-stamped kit.
Only the two reported studies and their controls are included. The original
multi-study disjointness sweep ran separately before this export.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PREFIX_SHA = "4d92f873f6ce6521b4a3ee36437125d87b9619b45712c1145cccf794a78ef85f"  # LOOP-1k / LOOP-1E 3-shot prefix
ITEM_FORMAT = "Passage: {context}\nQuestion: {question}\nAnswer:"
HEADER = 'Each "Locker" line gives that locker a new tag, replacing its old one. "Check" lines change nothing.'
QUESTION = "What tag does locker {key} hold after the last line?"
LEVELS={0:(1,1),4:(6,16)}
N_CORE,N_CORE_I0,N_SHARDS=1000,100,8
T_FROZEN=(24,)
NS_EVAL_I, NS_SMOKE_I, LEVEL_I = "rowi-upd-eval:20261219", "rowi-upd-smoke:20261219", 4
N_SMOKE_I, N_SMOKE_I_I0 = 100, 13  # rule s2: 100 I4 + 13 I0 per arm
ARMS = {"A": "tail", "B": "head"}  # rule s1: arm A as r4/E/F; arm B, the same filler block after the header
SETS_I = tuple(f"I{LEVEL_I}{a}-smoke" for a in ARMS) + tuple(f"I{LEVEL_I}{a}-shard{s}" for a in ARMS for s in range(N_SHARDS))
# ROW K (rule 4a5d566c s2)
LEVEL_K = 7
LEVELS[LEVEL_K] = (6, 8)       # 48 stamped locker lines; r4, E, F and I never build level 7
NS_EVAL_K, NS_SMOKE_K = "rowk-upd-eval:20261219", "rowk-upd-smoke:20261219"
N_SMOKE_K, N_SMOKE_K_I0 = 100, 13
ARMS_K = ("O", "X")
HIGH = 37                      # s2: m counts the locker's own lines with step 37-48
HEADER_K = ('Each "Locker" line has a step number and gives that locker a tag. A locker holds the tag from its highest-numbered step. '
            '"Check" lines change nothing.')
QUESTION_K = "What tag does locker {key} hold after its highest-numbered step?"
FAMILY_K = {LEVEL_K: "stamp_I7", 0: "stamp_I0"}
SETS_K = tuple(f"K{LEVEL_K}{a}-smoke" for a in ARMS_K) + tuple(f"K{LEVEL_K}{a}-shard{s}" for a in ARMS_K for s in range(N_SHARDS))


class DataError(Exception):
    """A refusal that prints no item text."""


def stream(tag):
    """Endless 16-bit ints from sha256(tag:counter)."""
    i = 0
    while True:
        d = hashlib.sha256(f"{tag}:{i}".encode()).digest()
        for j in range(0, 32, 2):
            yield int.from_bytes(d[j:j + 2], "big")
        i += 1


def code_of(s):
    return "".join(chr(65 + next(s) % 26) for _ in range(3)) + "".join(str(next(s) % 10) for _ in range(3))


def keys_of(s, k):
    keys = []
    while len(keys) < k:
        key = f"{next(s) % 10000:04d}"
        if key not in keys:
            keys.append(key)
    return keys


def shuffle(s, xs):
    """Fisher-Yates on 32-bit draws (bias under 1e-7 at 96 lines)."""
    xs = list(xs)
    for i in range(len(xs) - 1, 0, -1):
        j = (next(s) * 65536 + next(s)) % (i + 1)
        xs[i], xs[j] = xs[j], xs[i]
    return xs


def slots(ns, level, n, k):
    """Queried key index per item: i mod K, permuted by a seeded sort key, so the counts are balanced to within 1."""
    s = stream(f"{ns}:slots:I{level}")
    return [x for _, x in sorted((next(s) * 65536 + next(s), i % k) for i in range(n))] if k > 1 else [0] * n


def lines_of(ns, level, idx):
    """The item's keys and its shuffled (key index, code) locker lines. Never sees the queried slot."""
    k, u = LEVELS[level]
    s = stream(f"{ns}:I{level}:{idx}")
    keys = keys_of(s, k)
    codes = []
    while len(codes) < k * u:
        c = code_of(s)
        if c not in codes:
            codes.append(c)
    return keys, shuffle(s, [(i // u, c) for i, c in enumerate(codes)])


def context_of(keys, lines, t, filler="tail"):
    lockers = [f"Locker {keys[i]} gets tag {c}." for i, c in lines]
    checks = [f"Check {j}: no change." for j in range(1, t + 1)]
    return " ".join([HEADER] + (lockers + checks if filler == "tail" else checks + lockers))


def make(ns, level, idx, slot, prefix, t, filler="tail"):
    k, u = LEVELS[level]
    keys, lines = lines_of(ns, level, idx)
    mine = [n for n, (i, _) in enumerate(lines) if i == slot]
    codes = [c for _, c in lines]
    return {"family": f"upd_I{level}", "level": level, "k": k, "u": u, "t": t, "slot": slot, "key": keys[slot],
            "golds": [codes[mine[-1]]], "codes": codes, "stale": [codes[n] for n in mine[:-1]], "gold_line": mine[-1] + 1,
            "prompt": prefix + ITEM_FORMAT.format(context=context_of(keys, lines, t, filler),
                                                  question=QUESTION.format(key=keys[slot]))}


def level_items(ns, level, n, prefix, tag, part, t, arm=None):
    """arm None: the r4/E/F rows, unchanged. arm "A" or "B" (ROW I only): the row carries "arm" and its filler placement."""
    sl = slots(ns, level, n, LEVELS[level][0])
    extra = {} if arm is None else {"arm": arm}
    return [dict(make(ns, level, i, sl[i], prefix, t, ARMS[arm] if arm else "tail"), id=f"{tag}-I{level}-{i:05d}", part=part, **extra)
            for i in range(n)]


def check_prefix(prefix):
    if hashlib.sha256(prefix.encode()).hexdigest() != PREFIX_SHA:
        raise DataError("prefix sha")


def check_t(t):
    if t not in T_FROZEN:
        raise DataError(f"T {t} not in the frozen {T_FROZEN}")


def build_sets_i(prefix, t, old_sets=None):
    """Paired arms, disjoint evaluation and smoke sets. Optional previous sets for overlap checks."""
    check_prefix(prefix)
    check_t(t)
    sets = {}
    for arm in ARMS:
        core = level_items(NS_EVAL_I, LEVEL_I, N_CORE, prefix, "ie", "core", t, arm)
        i0 = level_items(NS_EVAL_I, 0, N_CORE_I0, prefix, "ie", "core", t, arm)
        sets[f"I{LEVEL_I}{arm}-smoke"] = (level_items(NS_SMOKE_I, LEVEL_I, N_SMOKE_I, prefix, "is", "smoke", t, arm)
                                          + level_items(NS_SMOKE_I, 0, N_SMOKE_I_I0, prefix, "is", "smoke", t, arm))
        sets.update({f"I{LEVEL_I}{arm}-shard{s}": core[s::N_SHARDS] + i0[s::N_SHARDS] for s in range(N_SHARDS)})
    check_pairs(sets)
    check_disjoint_i(sets, old_sets or {})
    return sets


def paired_b(a):
    """Arm B's row from arm A's, by moving the filler block (rule s2's pairing, built apart from the generator's own arm B)."""
    head, rest = a["prompt"].rsplit("Passage: ", 1)
    p = passage(a)
    tail = " " + " ".join(f"Check {j}: no change." for j in range(1, a["t"] + 1))
    if not p.endswith(tail) or not p.startswith(HEADER + " "):
        raise DataError("pairing: arm A passage is not header, lockers, filler")
    lockers = p[len(HEADER) + 1:-len(tail)]
    return dict(a, arm="B", prompt=head + "Passage: " + HEADER + tail + " " + lockers + rest[len(p):])


def check_pairs(sets):
    """Rule s2 pairing: every arm B file equals its arm A file row by row, each row moved by paired_b and nothing else."""
    for name in sets:
        if name.startswith(f"I{LEVEL_I}A-"):
            a, b = sets[name], sets.get(name.replace(f"I{LEVEL_I}A-", f"I{LEVEL_I}B-", 1))
            if b is None or len(a) != len(b) or any(x.get("arm") != "A" or y != paired_b(x) for x, y in zip(a, b)):
                raise DataError(f"pairing: {name} and its arm B file differ beyond the filler move")


def check_disjoint_i(sets, old_sets):
    """ROW I rows (both arms, shards and smoke): well formed, each in its arm's form; within an arm ids unique and no repeated
    (passage, query) pair; the smoke shares no id and no passage with the shards; no passage and no id shared with any r4, ROW E or
    ROW F row. The arms share ids by design (rule s2: the same items)."""
    if sorted(sets) != sorted(SETS_I):
        raise DataError("ROW I set names")
    old = [r for v in old_sets.values() for r in v]
    old_ids, old_passages = {r["id"] for r in old}, {passage(r) for r in old}
    for arm in ARMS:
        rows = [r for name in SETS_I if name.startswith(f"I{LEVEL_I}{arm}-") for r in sets[name]]
        smoke = sets[f"I{LEVEL_I}{arm}-smoke"]
        ids = [r["id"] for r in rows]
        if len(set(ids)) != len(ids):
            raise DataError("ROW I id reused")
        if len({(passage(r), r["key"]) for r in rows}) != len(rows):
            raise DataError("ROW I repeats a (passage, query) pair")
        if {r["id"] for r in smoke} & {r["id"] for r in rows if r["part"] != "smoke"}:
            raise DataError("ROW I smoke and eval share an id")
        if set(ids) & old_ids:
            raise DataError("ROW I shares an id with r4, ROW E or ROW F")
        if {passage(r) for r in rows} & old_passages:
            raise DataError("ROW I shares a passage with r4, ROW E or ROW F")
        for r in rows:
            if r["level"] not in (0, LEVEL_I) or r.get("arm") != arm:
                raise DataError("ROW I level or arm")
            check_form(r)


def passage(row):
    return row["prompt"].rsplit("Passage: ", 1)[1].split("\nQuestion:", 1)[0]


def check_form(r):
    """One item well formed (s2a): counts, distinct keys and codes, gold = the queried key's last line, stale before it.
    The filler block ends the passage, except in a ROW I arm B row (rule v3 5a9ffbc5 s1), where it follows the header."""
    k, u = LEVELS[r["level"]]
    p = passage(r)
    if r.get("arm", "A") not in ARMS or ("arm" in r and r["level"] not in (0, LEVEL_I)):
        raise DataError("item form")
    head = r.get("arm") == "B"
    lines = p.split(" Locker ")[1:]
    own = [n for n, x in enumerate(lines) if x.startswith(f"{r['key']} gets tag ")]
    codes = [x.split(" gets tag ", 1)[1][:6] for x in lines]
    keys = {x[:4] for x in lines}
    tail = " ".join(f"Check {j}: no change." for j in range(1, r["t"] + 1))
    if not lines:
        raise DataError("item form")
    form = (p.startswith(f"{HEADER} {tail} Locker ") and len(lines[-1]) == 21 and lines[-1].endswith(f" gets tag {codes[-1]}.")
            if head else p.startswith(HEADER + " Locker ") and p.endswith(f". {tail}"))
    ok = (r["k"], r["u"]) == (k, u) and r["t"] in T_FROZEN and form and len(lines) == k * u and len(keys) == k and codes == r["codes"] \
        and len(set(codes)) == k * u and len(own) == u and r["gold_line"] == own[-1] + 1 \
        and r["golds"] == [codes[own[-1]]] and r["stale"] == [codes[n] for n in own[:-1]] \
        and r["prompt"].endswith("\nQuestion: " + QUESTION.format(key=r["key"]) + "\nAnswer:") \
        and r["family"] == f"upd_I{r['level']}"
    if not ok:
        raise DataError("item form")


def golds_sha(rows):
    return hashlib.sha256(json.dumps([[r["family"], r["id"], r["golds"]] for r in rows]).encode()).hexdigest()


def encode(rows):
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()


def pins_of(sets):
    out = {}
    for name, rows in sets.items():
        parts = {}
        for r in rows:
            parts.setdefault(f"{r['part']}:{r['family']}", 0)
            parts[f"{r['part']}:{r['family']}"] += 1
        body = encode(rows)
        out[name] = {"sha256": hashlib.sha256(body).hexdigest(), "golds_sha256": golds_sha(rows), "n": len(rows),
                     "bytes": len(body), "parts": dict(sorted(parts.items()))}
    return out


# ---------------------------------------------------------------- ROW K (rule 4a5d566c s2)

def stamped_o(ns, level, idx):
    """Arm O's keys and its (step, key index, code) lines in step order: lines_of's order, step = the 1-based index (rule s2)."""
    keys, lines = lines_of(ns, level, idx)
    return keys, [(n + 1, i, c) for n, (i, c) in enumerate(lines)]


def order_x(row_id, o):
    """Arm X's order (audit spec v4 s4 item 5): the kit's Fisher-Yates on stream("rowk-x:" + id), applied to O in step order."""
    return shuffle(stream("rowk-x:" + row_id), o)


def context_k(keys, lines, t):
    lockers = [f"Step {n}: Locker {keys[i]} gets tag {c}." for n, i, c in lines]
    return " ".join([HEADER_K] + lockers + [f"Check {j}: no change." for j in range(1, t + 1)])


def fields_k(keys, lines, slot, t, x_lines):
    """The s2 row fields of one arm, from its placed lines (and arm X's, for gold_last_x)."""
    mine = [(n, s, c) for n, (s, i, c) in enumerate(lines) if i == slot]           # passage place, step, code
    own_steps = sorted(s for _, s, _ in mine)
    gold_place, gold_step, gold = max(mine, key=lambda x: x[1])
    s48 = next((i, c) for s, i, c in lines if s == len(lines))
    x_mine = [s for s, i, _ in x_lines if i == slot]
    return {"key": keys[slot], "golds": [gold], "codes": [c for _, _, c in lines], "steps": [s for s, _, _ in lines],
            "stale": [c for s, i, c in sorted(lines) if i == slot and s != gold_step], "gold_step": gold_step,
            "next_step": own_steps[-2] if len(own_steps) > 1 else None, "gold_line": gold_place + 1,
            "gold_pos": [n for n, _, _ in mine].index(gold_place) + 1, "m": sum(s >= HIGH for s in own_steps),
            "step48_key": keys[s48[0]], "step48_code": s48[1], "gold_last_x": x_mine[-1] == gold_step,
            "after_gold": len(lines) - 1 - gold_place, "gold_dist": len(lines) - 1 - gold_place + t}


def make_k(ns, level, idx, slot, prefix, t, row_id, arm):
    k, u = LEVELS[level]
    keys, o = stamped_o(ns, level, idx)
    x = order_x(row_id, o)
    lines = o if arm == "O" else x
    return {"family": FAMILY_K[level], "level": level, "k": k, "u": u, "t": t, "slot": slot, "arm": arm,
            **fields_k(keys, lines, slot, t, x),
            "prompt": prefix + ITEM_FORMAT.format(context=context_k(keys, lines, t), question=QUESTION_K.format(key=keys[slot]))}


def level_items_k(ns, level, n, prefix, tag, part, t, arm):
    sl = slots(ns, level, n, LEVELS[level][0])
    out = []
    for i in range(n):
        row_id = f"{tag}-I{level}-{i:05d}"
        out.append(dict(make_k(ns, level, i, sl[i], prefix, t, row_id, arm), id=row_id, part=part))
    return out


def build_sets_k(prefix, t, old_sets=None):
    """Paired arms, disjoint evaluation and smoke sets. Optional previous sets for overlap checks."""
    check_prefix(prefix)
    if t != 24:
        raise DataError("ROW K T must be 24 (rule s2)")
    sets = {}
    for arm in ARMS_K:
        core = level_items_k(NS_EVAL_K, LEVEL_K, N_CORE, prefix, "ke", "core", t, arm)
        i0 = level_items_k(NS_EVAL_K, 0, N_CORE_I0, prefix, "ke", "core", t, arm)
        sets[f"K{LEVEL_K}{arm}-smoke"] = (level_items_k(NS_SMOKE_K, LEVEL_K, N_SMOKE_K, prefix, "ks", "smoke", t, arm)
                                          + level_items_k(NS_SMOKE_K, 0, N_SMOKE_K_I0, prefix, "ks", "smoke", t, arm))
        sets.update({f"K{LEVEL_K}{arm}-shard{s}": core[s::N_SHARDS] + i0[s::N_SHARDS] for s in range(N_SHARDS)})
    check_pairs_k(sets)
    check_disjoint_k(sets, old_sets or {})
    return sets


def parse_k(row):
    """-> (keys in passage order, [(step, key, code)] in passage order, queried key), from the prompt text alone; DataError if malformed."""
    m = re.fullmatch(r"(.*)Passage: (.*)\nQuestion: What tag does locker (\d{4}) hold after its highest-numbered step\?\nAnswer:", row["prompt"], re.S)
    if not m:
        raise DataError("item form")
    p, key = m.group(2), m.group(3)
    filler = " " + " ".join(f"Check {j}: no change." for j in range(1, row["t"] + 1))
    if not p.startswith(HEADER_K + " ") or not p.endswith(filler):
        raise DataError("item form")
    body = p[len(HEADER_K) + 1:len(p) - len(filler)]
    lines = re.findall(r"Step (\d+): Locker (\d{4}) gets tag ([A-Z]{3}\d{3})\.", body)
    if " ".join(f"Step {s}: Locker {k} gets tag {c}." for s, k, c in lines) != body:
        raise DataError("item form")
    return [(int(s), k, c) for s, k, c in lines], key


def paired_x(o_row):
    """Arm X's row from arm O's, from the prompt text (built apart from the generator): the locker lines re-ordered by order_x, the
    order-dependent fields recomputed, nothing else."""
    lines, key = parse_k(o_row)
    keys = list(dict.fromkeys(k for _, k, _ in sorted(lines)))
    idx = [(s, keys.index(k), c) for s, k, c in lines]       # key order here is first appearance by step; the fields never use it
    x = order_x(o_row["id"], idx)
    head = o_row["prompt"].rsplit("Passage: ", 1)[0]
    return dict(o_row, arm="X", **fields_k(keys, x, keys.index(key), o_row["t"], x),
                prompt=head + ITEM_FORMAT.format(context=context_k(keys, x, o_row["t"]), question=QUESTION_K.format(key=key)))


def check_pairs_k(sets):
    """Rule s4 before the EVAL item 1: every arm X file equals its arm O file row by row, each row re-ordered by paired_x, nothing else."""
    for name in sets:
        if name.startswith(f"K{LEVEL_K}O-"):
            o, x = sets[name], sets.get(name.replace(f"K{LEVEL_K}O-", f"K{LEVEL_K}X-", 1))
            if x is None or len(o) != len(x) or any(a.get("arm") != "O" or b != paired_x(a) for a, b in zip(o, x)):
                raise DataError(f"pairing: {name} and its arm X file differ beyond the line order")


def check_form_k(r):
    """One ROW K row well formed, from its prompt: 48 lines (1 at I0) with steps 1..48 each once, K keys with U lines each, distinct
    codes, gold = the queried locker's code at its highest step, stale its other codes in step order, every s2 field recomputed; arm O
    in step order; arm X in order_x's order and (level 7) not equal to O."""
    if r.get("arm") not in ARMS_K or r.get("level") not in FAMILY_K or r.get("family") != FAMILY_K[r.get("level")]:
        raise DataError("item form")
    k, u = LEVELS[r["level"]]
    lines, key = parse_k(r)
    keys = list(dict.fromkeys(kk for _, kk, _ in sorted(lines)))
    steps = [s for s, _, _ in lines]
    ok = (r["k"], r["u"], r["t"]) == (k, u, 24) and sorted(steps) == list(range(1, k * u + 1)) and len(keys) == k \
        and all(sum(kk == x for _, kk, _ in lines) == u for x in keys) and len({c for _, _, c in lines}) == k * u and key in keys \
        and r["key"] == key and r["slot"] in range(k)
    if not ok:
        raise DataError("item form")
    idx = [(s, keys.index(kk), c) for s, kk, c in lines]
    o = sorted(idx)
    x = order_x(r["id"], o)
    if (r["arm"] == "O" and idx != o) or (r["arm"] == "X" and (idx != x or (r["level"] == LEVEL_K and x == o))):
        raise DataError("item form: arm order")
    want = fields_k(keys, idx, keys.index(key), r["t"], x)
    if any(r.get(f) != v for f, v in want.items()):
        raise DataError("item form: fields")


def check_disjoint_k(sets, old_sets):
    """ROW K rows (both arms, shards and smoke): well formed; within an arm ids unique and no repeated (passage, query) pair; the smoke
    shares no id and no passage with the shards; no passage and no id shared with any r4, ROW E, ROW F or ROW I row. The arms share ids
    by design (rule s2: the same items)."""
    if sorted(sets) != sorted(SETS_K):
        raise DataError("ROW K set names")
    old = [r for v in old_sets.values() for r in v]
    old_ids, old_passages = {r["id"] for r in old}, {passage(r) for r in old}
    for arm in ARMS_K:
        rows = [r for name in SETS_K if name.startswith(f"K{LEVEL_K}{arm}-") for r in sets[name]]
        smoke = sets[f"K{LEVEL_K}{arm}-smoke"]
        ids = [r["id"] for r in rows]
        if len(set(ids)) != len(ids):
            raise DataError("ROW K id reused")
        if len({(passage(r), r["key"]) for r in rows}) != len(rows):
            raise DataError("ROW K repeats a (passage, query) pair")
        if {r["id"] for r in smoke} & {r["id"] for r in rows if r["part"] != "smoke"}:
            raise DataError("ROW K smoke and eval share an id")
        if {passage(r) for r in smoke} & {passage(r) for r in rows if r["part"] != "smoke"}:
            raise DataError("ROW K smoke and eval share a passage")
        if set(ids) & old_ids:
            raise DataError("ROW K shares an id with r4, ROW E, ROW F or ROW I")
        if {passage(r) for r in rows} & old_passages:
            raise DataError("ROW K shares a passage with r4, ROW E, ROW F or ROW I")
        for r in rows:
            if r.get("arm") != arm:
                raise DataError("ROW K level or arm")
            check_form_k(r)



ROOT = Path(__file__).resolve().parent
ROW = "i" if (ROOT/"pins_rowi.json").exists() else "k"

def rebuild():
    prefix = (ROOT/"squad-3shot-prefix.txt").read_text()
    sets = (build_sets_i if ROW=="i" else build_sets_k)(prefix,24)
    pins = json.loads((ROOT/f"pins_row{ROW}.json").read_text())
    if {"t":24,"sets":pins_of(sets)} != pins:
        raise DataError("regeneration differs from pin file")
    return sets

if __name__=="__main__":
    dest = Path(sys.argv[1])
    sets = rebuild()
    dest.mkdir(exist_ok=False, parents=True)
    for name,rows in sets.items():
        (dest/f"items-{name}.jsonl").write_bytes(encode(rows))
    print("Wrote",len(sets),"sets after matching all pins.")
