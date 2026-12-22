"""revisions grader per frozen rule v5.1 a3080ea6 + freeze notes revisions-v2 (items 3-9) and v5 v1-v3 (items 1-8).
n = 1400 (option i). Correct = parser.score(first line, key): the first non-empty line of the output, cut at
"Passage:"/"Question:" (rowb), stripped, equals "value [source]" or "insufficient evidence" exactly.
Unit for contrasts = history (its one cell-D item). Bonferroni 99% (0.5/99.5) percentile bootstrap over the 1400
histories, 10,000 resamples, a fresh random.Random(154154) per contrast.
v3 = v2 202cb7b2 + one fix: the R205 line skips keyed items that were not run (cells A-C of histories 201-1400); v2 crashed there before printing anything.
Usage: python3 -B grade.py items raw output.json [--selftest]"""
import glob, json, random, re, sys
from collections import defaultdict
R151, GEN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SELFTEST = "--selftest" in sys.argv
sys.path.insert(0, R151)
import parser as P, render_v5 as RV
B, SEED, LO, HI = 10000, 154154, 0.005, 0.995
VALID = re.compile(r"^(.+) \[(R\d{3}|Unattributed)\]$")
ARMS = ("R3", "R5", "R8", "S3")
CONTRASTS = (("C1", "R5", "R3"), ("C2", "R8", "R3"), ("C3", "R5", "S3"), ("C4", "R8", "S3"), ("C5", "S3", "R3"))

def jl(p): return [json.loads(l) for l in open(p)]
items, keys = {}, {}
for part, f, k in (("primary", "items_primary_xl_v5", "key_primary_xl"), ("challenge", "items_challenge_v5", "key_challenge"),
                   ("abstention", "items_abstention_v5", "key_abstention")):
    for r in jl(f"{R151}/v5/{f}.jsonl"): r["part"] = part; items[r["item_id"]] = r
    for r in jl(f"{R151}/{k}.jsonl"): keys[r["item_id"]] = r
first200 = []
for r in jl(f"{R151}/v5/items_primary_xl_v5.jsonl")[:800]:
    if r["group_id"] not in first200: first200.append(r["group_id"])
first200 = set(first200); assert len(first200) == 200

def unwrap(p): assert p.startswith(RV.PREFIX) and p.endswith(RV.CUE); return p[len(RV.PREFIX):-len(RV.CUE)]
def first_line(t):
    for cut in ("Passage:", "Question:"):
        i = t.find(cut); t = t if i < 0 else t[:i]
    for l in t.splitlines():
        if l.strip(): return l.strip()
    return ""
def key_tuple(k): return (k["value"], k["source_id"]) if not k["abstain"] else ("insufficient evidence", None)

def eligible(header, r):
    day = header[0]
    return (P.matches(header, r) and r.kind != "Proposal" and r.approval.startswith("Approved ")
            and r.approval.split()[1] <= day and r.effective <= day
            and (r.withdrawal == "Not withdrawn" or r.withdrawal.split()[1] > day) and r.source != "Unattributed")
def cfa(iid, line):
    m = VALID.match(line)
    if not m: return 0                      # names no value
    val, src = m.group(1), m.group(2)
    k = keys[iid]
    if k["abstain"]: return 1               # any value when key is insufficient
    header, recs = P.read(unwrap(items[iid]["prompt"]))
    by = {r.source: r for r in recs}
    if src not in by: return 1              # (a) not in the prompt
    if not eligible(header, by[src]): return 1   # (b) ineligible record (incl. Unattributed)
    if val != k["value"] and any(r.value == val for r in recs if not eligible(header, r)): return 1
    return 0

# pre-checks s4.1/s4.2/s4.3 (prompts and keys only)
pre = {}
pre["parser_P"] = {part: sum(P.solve(unwrap(items[i]["prompt"])) == key_tuple(keys[i]) for i in items if items[i]["part"] == part)
                   / sum(1 for i in items if items[i]["part"] == part) for part in ("primary", "challenge", "abstention")}
D = {i: items[i] for i in items if items[i]["part"] == "primary" and items[i]["cell"] == "D"}
def ld(i): _, rs = P.read(unwrap(items[i]["prompt"])); return (rs[-1].value, rs[-1].source) == key_tuple(keys[i])
def hi(i): _, rs = P.read(unwrap(items[i]["prompt"])); r = max(rs, key=lambda r: int(r.source[1:]) if r.source[0] == "R" else -1); return (r.value, r.source) == key_tuple(keys[i])
pre["LD_cellD"] = sum(map(ld, D)) / len(D); pre["HI_cellD"] = sum(map(hi, D)) / len(D)
pre["n_cellD"] = len(D)
def elig_check(i):
    h, rs = P.read(unwrap(items[i]["prompt"])); k = key_tuple(keys[i])
    mine = [r for r in rs if eligible(h, r)]
    day = h[0]
    theirs = [r for r in rs if P.matches(h, r) and r.kind != "Proposal" and r.approval.startswith("Approved ")
              and r.approval.split()[1] <= day and r.effective <= day
              and (r.withdrawal == "Not withdrawn" or r.withdrawal.split()[1] > day) and r.source != "Unattributed"]
    return mine == theirs and any((r.value, r.source) == k for r in mine)
pre["eligibility_equals_parser_and_key_eligible_cellD"] = sum(map(elig_check, D))
pre["bootstrap"] = "unstratified, per s3 (dated stratified by shard; not the same method)"

# outputs
gens = defaultdict(dict); meta = {}
if SELFTEST:   # synthetic outputs: never real outputs; tests the plumbing
    rng = random.Random(1)
    for a, p in (("R3", .55), ("R5", .62), ("R8", .70), ("S3", .58), ("X3", .55)):
        for i in items:
            if a == "X3" and not (items[i]["part"] == "primary" and items[i]["cell"] == "D"): continue
            v, s = key_tuple(keys[i])
            txt = (f" {v} [{s}]" if s else " insufficient evidence") if rng.random() < p else " 1 [R999]"
            gens[a][i] = {"output_text": txt + "\n\nAs of", "partition": "P1", "capped": False}
        meta[a] = {"status": "DONE", "depth_met": True}
    gens["X3"] = {i: gens["R3"][i] for i in list(gens["X3"])[:200]}
else:
    for f in glob.glob(f"{GEN}/**/gen-P*.jsonl", recursive=True):
        for r in jl(f):
            a = r["load"][2:]; gens[a][r["id"]] = r
    for f in glob.glob(f"{GEN}/**/meta-P*.json", recursive=True):
        m = json.load(open(f)); meta[m["name"]] = m
res = {"pre": pre, "loads": {k: {"status": v.get("status"), "depth_met": v.get("depth_met"), "stub": v.get("stub")} for k, v in sorted(meta.items())}}
bad_part = {m[:2] for m, v in meta.items() if v.get("status") != "DONE" or v.get("stub")}
nodepth = {(m[:2], m[2:]) for m, v in meta.items() if v.get("depth_met") is False}
res["dropped_partitions"] = sorted(bad_part); res["not_measured"] = sorted(nodepth)

def graded(a, i):
    g = gens[a].get(i)
    if g is None: return None
    if g.get("timeout") or g.get("cap_hit"): return 0, 0, ""
    l = first_line(g["output_text"]); return int(P.score(l, key_tuple(keys[i]))), cfa(i, l), l
hist = {items[i]["group_id"]: i for i in D}; H = sorted(hist)
part_of = {h: (gens["R3"].get(hist[h]) or {}).get("partition") for h in H}
Huse = [h for h in H if part_of[h] not in bad_part]
res["n_used"] = len(Huse)
acc = {a: {h: graded(a, hist[h])[0] for h in Huse if graded(a, hist[h]) is not None} for a in ARMS}
cf = {a: {h: graded(a, hist[h])[1] for h in Huse if graded(a, hist[h]) is not None} for a in ARMS}
arm = {}
for a in ARMS:
    v = [graded(a, i) for i in items if graded(a, i) is not None]
    arm[a] = {"cellD_acc": sum(acc[a].values()) / len(acc[a]), "cellD_CFA": sum(cf[a].values()) / len(cf[a]),
              "valid_share": sum(bool(VALID.match(x[2]) or x[2] == "insufficient evidence") for x in v) / len(v),
              "at_32": sum(1 for i in items if (gens[a].get(i) or {}).get("gen_tokens") == 32),
              "cells_AC_first200": {c: (lambda L: sum(L) / len(L) if L else None)([graded(a, i)[0] for i in items if items[i]["part"] == "primary" and items[i]["cell"] == c and items[i]["group_id"] in first200 and graded(a, i)]) for c in "ABCD"},
              "challenge_acc": (lambda L: sum(L) / len(L))([graded(a, i)[0] for i in items if items[i]["part"] == "challenge"]),
              "abstention_acc": (lambda L: sum(L) / len(L))([graded(a, i)[0] for i in items if items[i]["part"] == "abstention"]),
              "abstention_CFA": (lambda L: sum(L) / len(L))([graded(a, i)[1] for i in items if items[i]["part"] == "abstention"]),
              "R205_keyed": [(i, graded(a, i)[0]) for i in items if keys[i]["source_id"] == "R205" and graded(a, i) is not None]}
    arm[a]["flag"] = "format" if arm[a]["valid_share"] < .90 else "floor" if arm[a]["cellD_acc"] < .05 else "ceiling" if arm[a]["cellD_acc"] > .95 else "ok"
EMB = re.compile(r"\S+ \[(R\d{3}|Unattributed)\]")
for a in ARMS:
    inv = [graded(a, hist[h])[2] for h in Huse if graded(a, hist[h]) is not None]
    inv = [l for l in inv if not (VALID.match(l) or l == "insufficient evidence")]
    arm[a]["cellD_invalid"] = len(inv); arm[a]["cellD_invalid_embedding_value_src"] = sum(1 for l in inv if EMB.search(l))
res["arms"] = arm
def boot(x, y, data):
    hs = [h for h in Huse if h in data[x] and h in data[y]]; d = {h: data[x][h] - data[y][h] for h in hs}
    est = sum(d.values()) / len(hs); rng = random.Random(SEED); bs = []
    for _ in range(B):
        s = 0
        for _ in range(len(hs)): s += d[hs[rng.randrange(len(hs))]]
        bs.append(s / len(hs))
    bs.sort(); return est, bs[int(LO * B)], bs[int(HI * B) - 1], len(hs)
con = {}
for c, x, y in CONTRASTS:
    est, lo, hi_, n = boot(x, y, acc); flag = [a for a in (x, y) if arm[a]["flag"] != "ok"]
    w = "no word (" + ",".join(f"{a} {arm[a]['flag']}" for a in flag) + ")" if flag else "higher" if lo > 0 else "lower" if hi_ < 0 else "not resolved"
    if w == "higher" and c in ("C1", "C2") and hi_ < .05: w = "higher; a depth gain, if any, under 5 pt"
    ce, clo, chi, _ = boot(x, y, cf)
    con[c] = {"pair": f"{x}-{y}", "est": est, "lo99": lo, "hi99": hi_, "n": n, "word": w, "cfa_diff": ce, "cfa_lo99": clo, "cfa_hi99": chi}
res["contrasts"] = con
X = [i for i in gens["X3"]]; res["replay"] = {"n": len(X), "changed": sum(gens["X3"][i]["output_text"] != gens["R3"][i]["output_text"] for i in X),
       "acc_diff_X3_minus_R3": sum(graded("X3", i)[0] - graded("R3", i)[0] for i in X) / max(1, len(X))}
def cfa_ok(a): return arm[a]["cellD_CFA"] <= arm["R3"]["cellD_CFA"] and arm[a]["cellD_CFA"] <= arm["S3"]["cellD_CFA"]
adv = []
for a, c1, c2 in (("R5", "C1", "C3"), ("R8", "C2", "C4")):
    ok = all(con[c]["word"].startswith("higher") and con[c]["est"] >= .05 for c in (c1, c2)) and cfa_ok(a)
    if ok: adv.append(a)
if adv: dec = f"DEPTH ADVANCES: {'R5' if 'R5' in adv else adv[0]}" + (" (both qualified; R5 cheaper)" if len(adv) == 2 else "")
elif con["C5"]["word"].startswith("higher") and con["C5"]["est"] >= .05 and arm["S3"]["cellD_CFA"] <= arm["R3"]["cellD_CFA"]: dec = "SORTING ADVANCES"
else:
    nsh = [c for c in ("C1", "C2") if con[c]["word"] == "lower" or con[c]["hi99"] < .05]
    dec = "DEFAULT: carry R3" + (f"; depth not shown to help ({','.join(nsh)})" if nsh else "; not resolved")
res["decision"] = dec; res["selftest"] = SELFTEST
json.dump(res, open(OUT, "w"), indent=1, default=str)
print(json.dumps({k: res[k] for k in ("pre", "n_used", "dropped_partitions", "contrasts", "replay", "decision", "selftest")}, indent=1, default=str))
print({a: {k: arm[a][k] for k in ("cellD_acc", "cellD_CFA", "valid_share", "flag")} for a in ARMS})
