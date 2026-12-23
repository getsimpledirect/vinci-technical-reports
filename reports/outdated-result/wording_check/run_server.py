"""Runs the wordings, or thinking mode, through a llama.cpp server. It picks up where it stopped.

python3 run_server.py <output name> <port> [wording,wording or all] [thinking]

Used for Gemma 4 12B, for thinking mode on Gemma 4 E4B, and for the second-engine check. PLAN.md names the model files.
Server options: -t 2 --jinja -c 4096 -np 1 --swa-full --cache-ram 0 for the wordings, and -np 8 with 4,608 tokens of room each for thinking.
"""
import importlib.util, json, pathlib, sys, time, urllib.request
HERE = pathlib.Path(__file__).resolve().parent
DEC = HERE.parent / "december"


def module(p):
    s = importlib.util.spec_from_file_location(p.stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def lines(n):
    return {r["item_id"]: r for r in map(json.loads, open(DEC / f"{n}.jsonl"))}


name, port = sys.argv[1], sys.argv[2]
think = len(sys.argv) > 4 and sys.argv[4] == "thinking"
prompt, C = module(DEC / "prompt.py"), module(HERE / "wordings.py")
wanted = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "all" else list(C.CONDITIONS)
cases, key = lines("inputs"), lines("key")
number = {t: n for n, t in enumerate(sorted({k["task_id"] for k in key.values()}))}
kinds = {"M1": "current pass", "M4": "outdated pass", "M2": "current failure"}


def post(path, body):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=7200).read())


out = HERE / f"{name}{'_thinking' if think else ''}.jsonl"
done = {(r["item_id"], r["condition"]) for r in map(json.loads, open(out))} if out.exists() else set()
import os
PART = os.environ.get("PART", "")
todo = sorted((i for i in key if key[i]["family"] in (("M1", "M4") if think else kinds) and key[i]["group_id"].startswith(PART)), key=lambda i: (key[i]["group_id"], key[i]["family"]))
t0, n = time.time(), 0


def one(i, w):
    text, letters = C.build(prompt, cases[i], w, key[i]["family"] == "M4", number[key[i]["task_id"]])
    chat = post("/apply-template", {"messages": [{"role": "user", "content": text}], "chat_template_kwargs": {"enable_thinking": think}})["prompt"]
    r = post("/completion", {"prompt": chat, "temperature": 0, "top_k": 1, "n_predict": 3000 if think else 16, "n_probs": 10, "cache_prompt": True, "seed": 1, "return_tokens": False} | ({"n_probs": 0} if think else {}))
    top = {}
    if not think and r.get("completion_probabilities"):
        first = r["completion_probabilities"][0]
        top = {x["token"]: round(x["logprob"], 4) for x in first.get("top_logprobs", [])}
    return {"item_id": i, "condition": w, "group_id": key[i]["group_id"], "kind": kinds[key[i]["family"]], "letters": letters, "raw": r["content"], "stop": r.get("stop_type"),
            "n_in": r.get("tokens_evaluated"), "n_new": r.get("tokens_predicted"), "first": top, "end_of_prompt": chat[-60:]}


if think:
    from concurrent.futures import ThreadPoolExecutor
    import threading
    lock = threading.Lock()
    def go(i):
        if (i, "original") in done: return
        row = one(i, "original")
        with lock, open(out, "a") as f: f.write(json.dumps(row) + "\n")
    with ThreadPoolExecutor(8) as ex: list(ex.map(go, todo))
else:
    with open(out, "a") as f:
        for i in todo:
            for w in wanted:
                if (i, w) in done: continue
                f.write(json.dumps(one(i, w)) + "\n"); f.flush(); n += 1
                if n in (1, 8, 16) or n % 96 == 0: print(n, round(time.time() - t0), "s", flush=True)
print("finished", name, round(time.time() - t0), "s")
