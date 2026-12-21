"""Rebuild article tables from logged measurements or authenticated completions."""
import argparse, ast, csv, hashlib, io, json, math, re, statistics, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode=True
from rowb_items import ROOT, ROW, rebuild, encode
from intervals import tango, t_quantile, clopper
from rowb import grade, norm, CODE_RE

FIRST = ROW=="i"
ARMS = "AB" if FIRST else "OX"
NAMES = [a+r for a in ARMS for r in "38"]
REPLAY = "r3replay" if FIRST else "X3replay"
BASE = "A3" if FIRST else "X3"
PREFIX = "I4" if FIRST else "K7"
REV = "422ff4f8301c1e26ffbc3ec999a16f4bb450e78c"
def require(ok, where):
    if not ok:
        raise ValueError("Mismatch or missing evidence — "+str(where))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def verified_inputs():
    sets=rebuild()
    pins=json.loads((ROOT/"provenance.json").read_text())["pool_items_sha256"]
    require(len(pins)==16,"pool input count")
    for name,rows in sets.items():
        p=ROOT/"items"/f"items-{name}.jsonl"
        require(p.read_bytes()==encode(rows),p.name)
        if "shard" in name:
            require(sha(p)==pins[p.name],p.name)
    return sets

def rows_for(sets,s,name):
    label=BASE if name==REPLAY else name
    rows=sets[f"{PREFIX}{label[0]}-shard{s}"]
    return rows if name!=REPLAY else [r for r in rows if r["level"]][:50]

def features(item):
    """Recover answer and grouping from the visible final question and passage."""
    passage,question=item["prompt"].rsplit("Passage: ",1)[1].split("\nQuestion:")
    key=re.search(r"locker (\d{4})",question)[1]
    lines=re.findall(r"(?:Step (\d+): )?Locker (\d{4}) gets tag ([A-Z]{3}\d{3})\.",passage)
    mine=[(int(step or (idx+1)),idx,tag) for idx,(step,k,tag) in enumerate(lines) if k==key]
    best,at,tag=max(mine)
    pos=mine.index(max(mine))+1
    require(item["golds"]==[tag] and item["key"]==key and len(mine)==item["u"],item["id"])
    require(sorted(item["stale"])==sorted(t for _,_,t in mine if t!=tag),"stale codes")
    second=sorted(mine)[-2] if len(mine)>1 else (0,None,None)
    return dict(step=best,gap=best-second[0],position=pos,distance=len(lines)-1-at,
                candidates=sum(s>=37 for s,_,_ in mine),last=mine[-1][2],
                runner=second[2],final=lines[-1][2])

def groups(sets):
    rows=[r for s in range(8) for r in rows_for(sets,s,NAMES[2]) if r["level"]]
    require(len(rows)==len({r["id"] for r in rows})==1000,"evaluation cohort")
    require(sorted(Counter(r["slot"] for r in rows).values())==[166,166,167,167,167,167],"target balance")
    for subset in sets.values():
        for r in subset:
            features(r)
    return {r["id"]:features(r) for r in rows}

def partitions(f):
    if FIRST:
        return {"distance":("0","1-4","5-11","12+")[sum(f["distance"]>n for n in (0,4,11))]}
    out={"position":str(f["position"])}
    if f["position"]<8:
        out.update(candidates=str(f["candidates"]) if f["candidates"]<4 else "4-5",
                   distance=("1-19","20-33","34+")[sum(f["distance"]>n for n in (19,33))],
                   gap=("1-2","3-6","7+")[sum(f["gap"]>n for n in (2,6))],
                   step=("47-48","43-46","<=42")[sum(f["step"]<n for n in (47,43))])
    return out

def subset(f,field,label):
    return [k for k,v in f.items() if partitions(v).get(field)==label]

def recorded():
    p=(ROOT/"pool.txt").read_text()
    q=(ROOT/"recount.txt").read_text()
    def line(s):
        return next(l for l in p.splitlines() if l.startswith(s+" "))
    a={k:int(n) for k,n in re.findall(r"^ACC (\w+) CORE (\d+)/1000 .*?I0 100/100",p,re.M)}
    require(a=={k:int(n) for k,n in re.findall(r"^CELL (\w+) (?:CORE |right=)(\d+)/1000.*I0[= ]100/100",q,re.M)} and set(a)==set(NAMES),"recount")
    require("n=400" in line("REPLAY") and "outputs_changed=0" in p and "changed outputs=0" in q,"replay")
    cells=[[int(x) for x in m] for m in re.findall(r"^(?:C1|C2|K1).*?both=(\d+) arm1_only=(\d+) arm2_only=(\d+) neither=(\d+)",p,re.M)]
    d=dict(total=a,pairs=cells,errors={},bins={})
    if FIRST:
        d["interaction"]=ast.literal_eval(re.search(r"d counts=(\{.*?\})",q)[1])
        for k in NAMES:
            m=re.search(r"stale=(\d+) other_locker=(\d+)",line("WRONG "+k))
            d["errors"][k]=[int(m[1]),int(m[2]),int(line("LASTCODE "+k+":").split()[2].split("/")[0])]
        for r,label,n,x,y in re.findall(r"BIN r=(\d) arm B distance (\S+) lines: n=(\d+) A ([.\d]+) B ([.\d]+)",p):
            for arm,rate in zip("AB",[x,y]):
                hits=round(int(n)*float(rate))
                require(abs(hits/int(n)-float(rate))<=0.000051,"rounded distance rate")
                d["bins"].setdefault("distance",{}).setdefault(label,{})[arm+r]=[hits,int(n)]
    else:
        for k in ("X3","X8"):
            m=re.search(r"s=(\d+) L=(\d+).*next_highest=(\d+)",line("PULL "+k))
            d["errors"][k]=list(map(int,m.groups()))
            require(f"stale own tag {m[1]}" in line("WRONG "+k),"stale")
            for code,field in zip(["M","POS","STEP","GAP","DIST"],["candidates","position","step","gap","distance"]):
                for label,x,n in re.findall(r"(m\d\+?|\d+(?:-\d+|\+)?|<= 42): (\d+)/(\d+)",line("BY_"+code+" "+k)):
                    label=label.replace(" ","").removeprefix("m").replace("4+","4-5") if code=="M" else label.replace(" ","")
                    d["bins"].setdefault(field,{}).setdefault(label,{})[k]=[int(x),int(n)]
    return d

def grade_one(x,it,depth):
    require(x["r"]==depth and x["finish_reason"] in ("stop","length"),"decoding")
    require(0<x["prompt_tokens"]<=2016 and len(x["output_ids"])==x["gen_tokens"]<=32,"tokens")
    require(all(x[a]==it[a] for a in "id part family level k u t key slot golds codes stale gold_line".split()),"item metadata")
    g=grade(x["output_text"],it["golds"],it["codes"],it["stale"])
    require(all(x["grade"][a]==g[a] for a in ("strict_l1","lenient","bin")),"grade")
    tag=next((t.upper() for t in norm(g["line"]).split() if CODE_RE.fullmatch(t)),None)
    return int(g["strict_l1"]=="right"),g["bin"],tag,x["output_ids"]

def read_raw(root,sets):
    expected=json.loads((ROOT/"expected-outputs.json").read_text())
    require(len(expected)==48,"output count")
    derived={}
    if (root/"SANITISED.json").is_file():
        derived={k:v["derivative_sha256"] for k,v in json.loads((root/"SANITISED.json").read_text())["files"].items()}
    forms=set()
    for name,h in expected.items():
        p=root/name
        require(p.is_file(),name)
        got=sha(p)
        if got==h:
            forms.add("original")
        else:
            require(name.endswith("results.json") and derived.get(name)==got,name)
            forms.add("sanitised derivative")
    print("Run metadata verified as",", ".join(sorted(forms)))
    out={k:{} for k in NAMES+[REPLAY]}
    versions=set()
    for s in range(8):
        folder=root/f"shard{s}"
        res=json.loads((folder/"results.json").read_text())
        require(res["revision"]==REV,"checkpoint")
        for k in out:
            depth=int((BASE if k==REPLAY else k)[1])
            rec=res["loads"][k]
            require(rec["status"]=="DONE" and rec["r"]==depth and rec["depth_check"]["met"] is True and rec["probe"]["resolved_num_loop_passes"]==depth,k+" depth")
            require(rec["planted"] and all(t["ok"] for t in rec["planted"]) and rec["tokenizer"]["equal"],"controls")
            versions.add(json.dumps(rec["versions"],sort_keys=True))
            p=folder/f"gen-{k}.jsonl"
            require(sha(p)==rec["gen_sha256"],k)
            items={r["id"]:r for r in rows_for(sets,s,k)}
            for l in p.read_text().splitlines():
                x=json.loads(l)
                key=x["id"]
                it=items.pop(key)
                require(key not in out[k],"duplicate")
                out[k][key]=grade_one(x,it,depth)
            require(not items,"missing rows")
    print("Observed runtime versions",sorted(versions))
    return out

def rescore(out,f):
    require(len(out[REPLAY])==400 and all(out[BASE][k][3]==v[3] for k,v in out[REPLAY].items()),"replay")
    for name in NAMES:
        controls=[v for k,v in out[name].items() if k not in f]
        require(len(controls)==100 and all(v[0] for v in controls),"copy controls")
    def right(k,name): return out[name][k][0]
    cohort=[k for k,v in f.items() if FIRST or v["position"]<8]
    d=dict(total={a:sum(right(k,a) for k in f) for a in NAMES},pairs=[],errors={},bins={})
    for a,b in ([("A3","B3"),("A8","B8")] if FIRST else [("X3","X8")]):
        c=Counter((right(k,a),right(k,b)) for k in cohort)
        d["pairs"].append([c[v] for v in [(1,1),(0,1),(1,0),(0,0)]])
    if FIRST:
        d["interaction"]=dict(Counter(right(k,"B8")-right(k,"B3")-right(k,"A8")+right(k,"A3") for k in f))
    for name in (NAMES if FIRST else NAMES[2:]):
        wrong=[k for k in cohort if not right(k,name)]
        stale=sum(out[name][k][1]=="stale" for k in wrong)
        def match(field): return sum(out[name][k][2]==f[k][field] for k in wrong)
        d["errors"][name]=([stale,sum(out[name][k][1]=="other_locker" for k in wrong),match("final")]
                           if FIRST else [stale,match("last"),match("runner")])
        for k,v in f.items():
            for field,label in partitions(v).items():
                z=d["bins"].setdefault(field,{}).setdefault(label,{}).setdefault(name,[0,0])
                z[0]+=right(k,name)
                z[1]+=1
    return d

def tables(d,f):
    out={}
    def add(name,headers,rows):
        s=io.StringIO()
        w=csv.writer(s,lineterminator="\n")
        w.writerow(headers.split())
        w.writerows(rows)
        out[name+".csv"]=s.getvalue()
    a=d["total"]
    e=d["errors"]
    b=d["bins"]
    add("controls","condition copy_right copy_n replay_n replay_changed",
        [[k,100,100,400 if k==BASE else "",0 if k==BASE else ""] for k in NAMES])
    if FIRST:
        require(all(a[k]+sum(e[k][:2])==1000 for k in NAMES),"answer mix")
        add("figure-1","condition n correct stale other_locker wrong_matching_final",
            [[k,1000,a[k],*e[k]] for k in NAMES])
        changes=[]
        for arm in ARMS:
            l,h=arm+"3",arm+"8"
            gains=[e[l][i]-e[h][i] for i in [0,1]]
            require(sum(gains)==a[h]-a[l],"net errors")
            changes.append([arm,a[h]-a[l],*gains])
        add("table-2","layout extra_correct fewer_stale fewer_other",changes)
        joint=[x for x,n in d["interaction"].items() for _ in range(n)]
        require(len(joint)==1000 and sum(joint)==changes[1][1]-changes[0][1],"interaction")
        add("interaction","difference histories",sorted(d["interaction"].items()))
        combos=[("B3-A3",1000,a["A3"],a["B3"]),("B8-A8",1000,a["A8"],a["B8"])]
        mean=statistics.mean(x["distance"] for x in f.values())
        add("baselines","mean_sentences_A mean_sentences_B copy_final_right copy_final_n guess_probability",
            [[round(mean+24,3),mean,len(subset(f,"distance","0")),1000,1/16]])
    else:
        hard={k:v for k,v in f.items() if v["position"]!=8}
        n=len(hard)
        require(n==875,"primary set")
        final=[b["position"]["8"][k][0] for k in ("X3","X8")]
        right=[a[k]-count for k,count in zip(("X3","X8"),final)]
        require(right==[n-e[k][0] for k in ("X3","X8")],"all errors stale")
        add("table-1","order n correct_3 correct_8",
            [["ordered",1000,a["O3"],a["O8"]],["shuffled",1000,a["X3"],a["X8"]],
             ["shuffled_earlier",n,*right],["shuffled_last",1000-n,*final]])
        combos=[("X8-X3",n,*right)]
        add("stale","condition errors stale last_shown second_highest uniform_expected_last",
            [[k,n-h,*e[k],round(e[k][0]/7,6)] for k,h in zip(("X3","X8"),right)])
        m=Counter(v["candidates"] for v in hard.values())
        rule=sum(Fraction(count,i or 8) for i,count in m.items())/n
        add("shortcut","candidates histories expectation",[[i,c,str(Fraction(1,i or 8))] for i,c in sorted(m.items())])
        add("baselines","n qualifying qualifying_all theoretical_coverage expected_rule observed_model difference_pp",
            [[n,n-m[0],sum(v["candidates"]>0 for v in f.values()),1-math.comb(36,8)/math.comb(48,8),float(rule),right[1]/n,float(100*(Fraction(right[1],n)-rule))]])
    paired,ci=[],[]
    def interval(name,point,method,limits):
        ci.append([name,method,*[f"{v*100:.6f}" for v in [point,*limits]]])
    def student(name,x):
        mu=statistics.mean(x)
        h=statistics.stdev(x)*t_quantile(119/120,len(x)-1)/math.sqrt(len(x))
        interval(name,mu,"paired_t",(mu-h,mu+h))
    for (label,n,l,h),(both,gain,loss,neither) in zip(combos,d["pairs"],strict=True):
        require(both+loss==l and both+gain==h and both+loss+gain+neither==n,label)
        paired.append([label,n,both,gain,loss,neither,h-l,round(100*loss/l,4)])
        if FIRST:
            interval(label,(h-l)/n,"Tango",tango(gain,loss,n,statistics.NormalDist().inv_cdf(119/120)))
        else:
            student(label,[1]*gain+[-1]*loss+[0]*(both+neither))
    add("table-1" if FIRST else "table-2","contrast n both_right fixed lost both_wrong net loss_pct_of_original_right",paired)
    if FIRST:
        student("interaction",joint)
    else:
        for k,(errors,last,second) in e.items():
            interval(k+"_last",last/errors,"Clopper-Pearson",clopper(last,errors))
        interval("X8_accuracy_descriptive",right[1]/875,"Clopper-Pearson",clopper(right[1],875))
    add("intervals","comparison method estimate_percent_or_pp low_98.333 high_98.333",ci)
    catalog={}
    for x in f.values():
        for field,label in partitions(x).items():
            catalog.setdefault(field,set()).add(label)
    require({k:set(v) for k,v in b.items()}==catalog,"partition coverage")
    extras=[]
    for field,labels in catalog.items():
        keys=["A3","B3","A8","B8"] if FIRST else ["X3","X8"]
        title="group n "+" ".join(keys)
        records=[]
        for label in sorted(labels,key=lambda v:int(re.search(r"\d+",v)[0]),reverse=field=="step"):
            ids=subset(f,field,label)
            row=[label,len(ids)]
            for k in keys:
                hit,n=b[field][label][k]
                require(0<=hit<=n==len(ids),field+" "+label)
                row.append(hit)
            records.append(row)
        for j,k in enumerate(keys):
            require(sum(row[j+2] for row in records)==(a[k] if FIRST or field=="position" else 875-e[k][0]),"group sum "+field)
        if FIRST:
            add("table-3",title,records)
            add("excluding-final",title,[["1+",1000-records[0][1],*[a[k]-records[0][j+2] for j,k in enumerate(keys)]]])
        elif field=="position":
            add("figure-1",title+" pct3 pct8",[r+[round(100*r[i]/r[1],1) for i in (2,3)] for r in records])
        elif field=="candidates":
            add("table-3",title+" shortcut_pct", [r+[round(100*statistics.mean(1/(f[k]["candidates"] or 8) for k in subset(f,field,r[0])),6)] for r in records])
        else:
            extras.extend([[field,*r,round(100*r[3]/r[1],1)] for r in records])
    if extras:
        add("table-4","field group n X3 X8 pct8",extras)
    return out

def coverage():
    rows=[(str(p.relative_to(ROOT)),p.stat().st_size,sha(p)) for p in sorted(ROOT.rglob("*"))
          if p.is_file() and "__pycache__" not in p.parts and p not in [ROOT/"manifest.csv",ROOT/"checksums.sha256"]]
    manifest="path,bytes,sha256\n"+"".join(f"{p},{n},{h}\n" for p,n,h in rows)
    checks="".join(f"{h}  {p}\n" for p,n,h in rows)+hashlib.sha256(manifest.encode()).hexdigest()+"  manifest.csv\n"
    return manifest,checks

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw",type=Path,help="directory containing shard0 to shard7")
    ap.add_argument("--check",action="store_true",help="verify tables and manifest")
    ap.add_argument("--export",type=Path,help="new directory for recomputed CSVs")
    args=ap.parse_args()
    if args.check:
        expected=coverage()
        for name,data in zip(["manifest.csv","checksums.sha256"],expected):
            require((ROOT/name).read_bytes()==data.encode(),name)
    sets=verified_inputs()
    f=groups(sets)
    d=recorded()
    if args.raw:
        measured=rescore(read_raw(args.raw,sets),f)
        require(measured==d,"raw data vs recorded counts")
        d=measured
    result=tables(d,f)
    if args.check:
        for name,body in result.items():
            require((ROOT/"tables"/name).read_bytes()==body.encode(),name)
    if args.export:
        args.export.mkdir(parents=True,exist_ok=False)
        for name,body in result.items():
            (args.export/name).write_bytes(body.encode())
    print("PASS",len(result),"tables. 18 input sets regenerated. 16 evaluation digests matched pool.")
    print("Raw results and generations verified and regraded." if args.raw else "Aggregate checks only. Raw outputs were not read.")
    print(result["intervals.csv"])

if __name__=="__main__":
    main()
