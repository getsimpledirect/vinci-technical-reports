"""dated grader per frozen rule v3 8e41ea25 + freeze notes v1 7c0f8854 / v2 e66bd995 / items 1-2.
Primary grade: rowb first line (scorers.extract) equals the key tag (case-insensitive, as rowb strict).
History score = mean of a history's 8 primary questions. Percentile bootstrap over histories stratified by
shard, 10,000 resamples, a fresh random.Random(153153) per line. Family of 4 at 98.75% two-sided.
Usage: python3 -B grade.py items output.json raw"""
import glob, json, random, sys
from collections import defaultdict
sys.path.insert(0, sys.argv[1])
import scorers as S

R153, OUTD = sys.argv[1], sys.argv[3]
B, SEED, LO, HI = 10000, 153153, 0.00625, 0.99375
items = {json.loads(l)["id"]: json.loads(l) for l in open(f"{R153}/scored/items_scored.jsonl")}
ctrls = {json.loads(l)["id"]: json.loads(l) for l in open(f"{R153}/scored/controls_scored.jsonl")}
key = {json.loads(l)["id"]: json.loads(l) for l in open(f"{R153}/scored/key_scored.jsonl")}
ckey = {json.loads(l)["id"]: json.loads(l) for l in open(f"{R153}/scored/key_controls_scored.jsonl")}
gens = defaultdict(dict)   # load -> id -> row
for f in glob.glob(f"{OUTD}/**/gen-S*.jsonl", recursive=True):
    for l in open(f):
        r = json.loads(l); gens[r["load"]][r["id"]] = r
def arm(r):
    out = {}
    for s in (1, 2):
        out.update(gens[f"S{s}R{r}"])
    return out
G = {3: arm(3), 8: arm(8)}
X = {}
for s in (1, 2): X.update(gens[f"S{s}X3"])

def correct(row, answer):
    if row.get("capped"): return 0
    t = S.extract(row["output_text"]); return int(t is not None and t == answer.lower())

pred = {i: S.predict(*S.parse(items[i]["prompt"])) for i in items}  # LAST, LARGEST, NEAREST, EXACT
hist = defaultdict(list); shard_of = {}
for i, it in items.items():
    hist[it["group"]].append(i); shard_of[it["group"]] = it["shard"]
H = sorted(hist); assert len(H) == 128 and all(len(hist[h]) == 8 for h in H)
assert all(pred[i][3] == key[i]["answer"] for i in items), "EXACT != key"
def hscore(fn): return {h: sum(fn(i) for i in hist[h]) / 8 for h in H}
acc = {r: hscore(lambda i, r=r: correct(G[r][i], key[i]["answer"])) for r in (3, 8)}
near = hscore(lambda i: int(pred[i][2] == key[i]["answer"]))
by_shard = {s: [h for h in H if shard_of[h] == s] for s in (1, 2)}

def boot_paired(diff):
    rng = random.Random(SEED); est = sum(diff[h] for h in H) / len(H); bs = []
    for _ in range(B):
        smp = [h for s in (1, 2) for h in (rng.choice(by_shard[s]) for _ in by_shard[s])]
        bs.append(sum(diff[h] for h in smp) / len(smp))
    bs.sort(); return est, bs[int(LO * B)], bs[int(HI * B) - 1]
def word(lo, hi, up="higher", down="lower"):
    return up if lo > 0 else down if hi < 0 else "not resolved"

res = {}
prim_q = {r: sum(correct(G[r][i], key[i]["answer"]) for i in items) / 1024 for r in (3, 8)}
valid = {r: sum(1 for i in list(items) + list(ctrls) if S.extract(G[r][i]["output_text"]) and len(S.extract(G[r][i]["output_text"])) == 6) / 1152 for r in (3, 8)}
res["primary_per_question"] = prim_q
res["format_valid_share_approx"] = valid
q1 = boot_paired({h: acc[8][h] - acc[3][h] for h in H}); res["Q1_R8_minus_R3"] = q1 + (word(q1[1], q1[2]),)
q4 = boot_paired({h: acc[8][h] - near[h] for h in H}); res["Q4_R8_minus_NEAREST"] = q4 + (word(q4[1], q4[2]),)
res["NEAREST_per_question"] = sum(near.values()) / 128

def q2(r):
    rows = []  # (history, is_shortcut, expected)
    for i in items:
        row = G[r][i]; k = key[i]["answer"]; t = S.extract(row["output_text"])
        if row.get("capped") or t is None or t == k.lower(): continue
        rws, target, cut = S.parse(items[i]["prompt"])
        tags = {tg.lower() for _, kk, tg, _ in rws if kk == target}
        if t not in tags: continue
        last, large = pred[i][0], pred[i][1]
        sc = {last.lower(), large.lower()} - {k.lower()}
        rows.append((items[i]["group"], int(t in sc), len(sc) / 7))
    n = len(rows)
    if n < 40: return {"n": n, "word": "no word (fewer than 40)"}
    per = defaultdict(list)
    for h, o, e in rows: per[h].append((o, e))
    hs = {s: [h for h in by_shard[s] if h in per] for s in (1, 2)}
    def stat(smp):
        o = sum(x for h in smp for x, _ in per[h]); e = sum(y for h in smp for _, y in per[h]); m = sum(len(per[h]) for h in smp)
        return (o - e) / m
    allh = hs[1] + hs[2]; est = stat(allh); rng = random.Random(SEED); bs = []
    for _ in range(B):
        bs.append(stat([h for s in (1, 2) for h in (rng.choice(hs[s]) for _ in hs[s])]))
    bs.sort(); lo, hi = bs[int(LO * B)], bs[int(HI * B) - 1]
    return {"n": n, "observed_share": sum(o for _, o, _ in rows) / n, "expected_share": sum(e for _, _, e in rows) / n,
            "diff": est, "lo": lo, "hi": hi, "word": word(lo, hi, "pulled", "away")}
res["Q2_r3"] = q2(3); res["Q2_r8"] = q2(8)

def ctype(i):
    l, g, _, ex = S.predict(*S.parse(ctrls[i]["prompt"])); a = ckey[i]["answer"]
    return "both" if l == a and g == a else "largest_only" if g == a else "last_only" if l == a else "other"
ct = {i: ctype(i) for i in ctrls}
def q3(r):
    strata = defaultdict(list)
    for i in ctrls: strata[(ct[i], ctrls[i]["shard"])].append(correct(G[r][i], ckey[i]["answer"]))
    pq = {h: [correct(G[r][i], key[i]["answer"]) for i in hist[h]] for h in H}
    est = sum(sum(v) for v in strata.values()) / 128 - prim_q[r]
    rng = random.Random(SEED); bs = []
    for _ in range(B):
        c = [x for v in strata.values() for x in (rng.choice(v) for _ in v)]
        p = [x for s in (1, 2) for h in (rng.choice(by_shard[s]) for _ in by_shard[s]) for x in pq[h]]
        bs.append(sum(c) / len(c) - sum(p) / len(p))
    bs.sort(); return {"control_acc": sum(sum(v) for v in strata.values()) / 128, "diff": est, "lo95": bs[int(.025 * B)], "hi95": bs[int(.975 * B) - 1], "types": {t: sum(1 for i in ct if ct[i] == t) for t in set(ct.values())}}
res["Q3_r3_printed"] = q3(3); res["Q3_r8_printed"] = q3(8)
res["replay_changed"] = sum(X[i]["output_text"] != G[3][i]["output_text"] for i in X); res["replay_n"] = len(X)
fl = {r: "floor" if prim_q[r] < .15 else "ceiling" if prim_q[r] > .95 else "ok" for r in (3, 8)}; res["floor_ceiling"] = fl
q1w, q4w = res["Q1_R8_minus_R3"][3], res["Q4_R8_minus_NEAREST"][3]; q4hi = res["Q4_R8_minus_NEAREST"][2]
if (fl[3] == fl[8] != "ok"): branch = "C not resolved (Q1 no word: both arms at " + fl[3] + ")"
elif q1w == "higher" and q4w == "higher" and res["Q2_r8"].get("word") != "pulled":
    branch = "B depth gain above the shortcut level" + (" by under 5 pt (Q4 upper bound < +5)" if q4hi < .05 else "")
elif q1w == "higher" and q4w != "higher" and q4hi < .05: branch = "A END broad depth sweeps on this template"
else: branch = "C not resolved"
res["decision"] = branch
json.dump(res, open(sys.argv[2], "w"), indent=1, default=str); print(json.dumps(res, indent=1, default=str))
