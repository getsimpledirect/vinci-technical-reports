"""Runs the eight wordings on the 72 matched cases. Needs torch 2.13.0, transformers 5.15.0, accelerate and safetensors.

python3 run.py <folder with the model's files> <output file> [how many cases]

Used for Gemma 4 E4B (34 minutes) and Qwen3.5 4B (49 minutes), on two CPU cores with 16 GB of memory. PLAN.md gives the exact versions.
The weights stay on disk and are read as needed.
"""
import copy, importlib.util, json, pathlib, sys
import torch, transformers
from accelerate import init_empty_weights
from safetensors.torch import load_file

HERE = pathlib.Path(__file__).resolve().parent


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def lines(name):
    return {r["item_id"]: r for r in map(json.loads, open(HERE.parent / "december" / f"{name}.jsonl"))}


weights, out = sys.argv[1:3]
prompt, wordings = module(HERE.parent / "december/prompt.py"), module(HERE / "wordings.py")
cases, key = lines("inputs"), lines("key")
torch.set_grad_enabled(False)
with init_empty_weights(include_buffers=False):
    config = transformers.AutoConfig.from_pretrained(weights)
    model = getattr(transformers, config.architectures[0])(config)
state = {}
for part in sorted(pathlib.Path(weights).glob("*.safetensors")):
    state.update(load_file(part))
model.load_state_dict(state, strict=False, assign=True)
model.tie_weights()
model.eval()
tok = transformers.AutoTokenizer.from_pretrained(weights)
LETTERS = {a: tok.encode(a, add_special_tokens=False)[0] for a in "ABC"}


def tokens(text):
    return tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, return_tensors="pt", return_dict=True, enable_thinking=False)["input_ids"][0]


def last(ids, cache=None):
    o = model(input_ids=ids[None], past_key_values=cache, use_cache=True, logits_to_keep=1)
    return o.logits[0, -1].float().log_softmax(-1), o.past_key_values


number = {t: n for n, t in enumerate(sorted({k["task_id"] for k in key.values()}))}
todo = sorted(i for i in key if key[i]["family"] in ("M1", "M2", "M4"))
with open(out, "w") as f:
    for i in todo[:int(sys.argv[3]) if len(sys.argv) > 3 else None]:
        built = {w: wordings.build(prompt, cases[i], w, key[i]["family"] == "M4", number[key[i]["task_id"]]) for w in wordings.CONDITIONS}
        ids = {w: tokens(text) for w, (text, _) in built.items()}
            # the wordings share the record, so that part is read once
        same = next(p for p in range(10**6) if len({int(v[p]) for v in ids.values()}) > 1)
        _, cache = last(ids["original"][:same])
        for w, (_, letters) in built.items():
            scores, _ = last(ids[w][same:], copy.deepcopy(cache))
            f.write(json.dumps({"item_id": i, "wording": w, "letters": letters, "letter": tok.decode([int(scores.argmax())]).strip(),
                                "logprob": {a: round(float(scores[LETTERS[a]]), 4) for a in letters}, "n_in": len(ids[w])}) + "\n")
            f.flush()
