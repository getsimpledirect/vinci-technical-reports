"""Send every prompt in prompts.jsonl.gz to a local vLLM server and save the replies. Standard library only."""
import argparse, concurrent.futures as cf, gzip, hashlib, json, os, sys, threading, time, urllib.request, zipfile

a = argparse.ArgumentParser()
a.add_argument("--url", default="http://127.0.0.1:8000")
a.add_argument("--model", default="Qwen/Qwen3.8-27B")
a.add_argument("--workers", type=int, default=48)
a.add_argument("--check", action="store_true", help="send three requests and stop")
a = a.parse_args()
STOP = ["Question:", "</s>", "<|im_end|>"]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "replies.jsonl")


def get(path):
    with urllib.request.urlopen(a.url + path, timeout=30) as r:
        return json.load(r)


def ask(job):
    limit, row = job
    body = {"model": a.model, "prompt": row["prompt"], "max_tokens": limit, "temperature": 0, "seed": 0, "stop": STOP}
    for attempt in range(5):
        try:
            q = urllib.request.Request(a.url + "/v1/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(q, timeout=600) as r:
                d = json.load(r)
            c = d["choices"][0]
            return {"set": row["set"], "doc": row["doc"], "limit": limit, "text": c["text"], "finish": c["finish_reason"],
                    "stop": c.get("stop_reason"), "tokens": d["usage"]["completion_tokens"], "prompt_tokens": d["usage"]["prompt_tokens"]}
        except Exception as e:
            err = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{row['set']} question {row['doc']} at {limit}: {err}")


raw = open(os.path.join(HERE, "prompts.jsonl.gz"), "rb").read()
rows = [json.loads(line) for line in gzip.decompress(raw).decode().splitlines()]
jobs = [(256, r) for r in rows] + [(1024, r) for r in rows if r["set"] in ("shortest", "longest")]
assert len(jobs) == 15828, len(jobs)
if a.check:
    for job in (jobs[0], jobs[1319], jobs[-1]):
        d = ask(job)
        print(d["set"], d["doc"], d["limit"], d["finish"], d["tokens"], repr(d["text"][:80]))
    sys.exit("Check finished. Run again without --check to start.")

done = set()
if os.path.exists(OUT):
    good = []
    for line in open(OUT, encoding="utf-8"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        done.add((d["set"], d["doc"], d["limit"]))
        good.append(json.dumps(d, ensure_ascii=False) + "\n")
    with open(OUT, "w", encoding="utf-8") as f:
        f.writelines(good)
todo = [j for j in jobs if (j[1]["set"], j[1]["doc"], j[0]) not in done]
try:
    version = get("/version")
except Exception as e:
    version = f"not available: {e}"
settings = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "server": version, "models": get("/v1/models"), "stop": STOP, "temperature": 0,
            "seed": 0, "workers": a.workers, "prompts_sha256": hashlib.sha256(raw).hexdigest(), "already_done": len(done)}
with open(os.path.join(HERE, "settings.jsonl"), "a") as f:
    f.write(json.dumps(settings) + "\n")
print(f"{len(done)} already saved, {len(todo)} to go")
lock, t0, n = threading.Lock(), time.time(), 0
with open(OUT, "a", encoding="utf-8") as f, cf.ThreadPoolExecutor(a.workers) as pool:
    for d in pool.map(ask, todo):
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
        n += 1
        if n % 500 == 0:
            f.flush()
            print(f"{n} of {len(todo)}, {(time.time() - t0) / 60:.1f} minutes", flush=True)
saved = [json.loads(line) for line in open(OUT, encoding="utf-8")]
assert len({(d["set"], d["doc"], d["limit"]) for d in saved}) == len(saved) == len(jobs), len(saved)
with zipfile.ZipFile(os.path.join(HERE, "example-length-results.zip"), "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name in ("replies.jsonl", "settings.jsonl"):
        z.write(os.path.join(HERE, name), name)
print("Finished. The replies are in example-length-results.zip")
