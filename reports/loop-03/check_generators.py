"""Check that the generators reproduce the released prompts and keys."""
import json
from pathlib import Path
import sys
import tempfile

from revisions import generation, sort_s3, render_v5

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "dated"))
from dated import generation as dates


def require(condition, name):
    if not condition:
        raise ValueError(f"Generator discrepancy in {name}")


def indexed(file):
    with file.open() as stream:
        return {r["item_id"]: r for r in map(json.loads, stream)}


def main():
    with tempfile.TemporaryDirectory() as temp:
        dates.generate(153, "scored", Path(temp))
        for p in (ROOT / "dated/items/scored").iterdir():
            if p.name != "order_scored.jsonl":
                require(p.read_bytes() == (Path(temp) / p.name).read_bytes(), p.name)
    print("Dated questions, controls, keys and schedule match byte for byte.")
    folder = ROOT / "revisions/items"
    for part, n in (("primary_xl", 1400), ("challenge", 50), ("abstention", 25)):
        items, keys, _ = generation.build(151, part, n)
        selected = indexed(folder / f"key_{part}.jsonl")
        require({k["item_id"]: k for k in keys if k["item_id"] in selected} == selected, part)
        for suffix in ("", "_s3"):
            released = indexed(folder / "v5" / f"items_{part}{suffix}_v5.jsonl")
            require(set(released) == set(selected), part)
            checked = set()
            for item in items:
                i = item["item_id"]
                if i in released:
                    prompt = item["prompt"]
                    if suffix:
                        prompt = sort_s3.render(prompt)[0]
                    require(dict(item, prompt=render_v5.render(prompt)) == released[i], part + suffix)
                    checked.add(i)
            require(checked == set(selected), part)
            print(part + suffix, len(checked), "matched")


if __name__ == "__main__":
    main()

