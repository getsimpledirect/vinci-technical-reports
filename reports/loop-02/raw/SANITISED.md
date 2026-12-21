# Sanitised run metadata

The eight `results.json` files in this folder are derivatives of the original per-shard run records.
Only infrastructure details were replaced with `[removed]`: filesystem paths (56 values), GPU device UUIDs (16 values) and internal job identifiers (8 values).
In 32 values only the path or UUID part was replaced; file digests, device model and driver version were kept.
No key, count, timing, version or other measured value was changed. The files were re-serialised with indentation, so their bytes differ from the originals.
A second reviewer compared each derivative with its private original and found differences only at the listed fields.
The original digests remain in `../expected-outputs.json`. `SANITISED.json` lists, for each file, the original and derivative SHA-256 and every replaced field.
The generation files (`gen-*.jsonl`) are the originals, unchanged, and match `../expected-outputs.json`.
`calculations.py --raw raw` accepts a `results.json` only if it matches either its original digest or the derivative digest listed in `SANITISED.json`.
The originals are kept privately.
