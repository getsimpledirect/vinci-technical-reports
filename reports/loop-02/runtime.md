# Runtime and scoring

The original generation files and per-shard results were retrieved privately from retained run storage. Across both studies, 88 source files matched digests recorded at run time; the 8 LOOP 01 run-metadata files had no recorded digest and matched a second, separate retrieval. `collect.py` regraded the generations and every table matched. A second reviewer repeated the retrieval and reran the checks separately, producing byte-identical output and the same figures. Raw outputs are in raw/. The per-shard run-metadata files there are sanitised derivatives; raw/SANITISED.md lists what was removed.

Fresh histories have not been tested. These results describe these 1,000 histories.

CPU checks were exercised with Python 3.12.16. The original pool and recount logs record Python 3.12.3. All CPU code in this folder uses the standard library.

The measured runtime used CUDA 13.0, torch 2.14.0+cu130, vLLM 0.35.0 and transformers 5.25.1. All 8 shards of this study (16 across both studies) recorded the same SHA-256 digests for the environment lock and pip freeze.

- Environment lock: `214a5ad56177569091733f7b1ad6cb70a6870e5aa2a184619fdd8744bcdc4f5e`
- pip freeze: `ab123957aabc2c9482b10febf84497b4d9fef3c07ccc9eb82a34835d20a1ac61`

The retrieved lock file matches the recorded digest. It is included as `requirements.lock`. The raw checker reports recorded versions.

The experimental runner used a 2,048-token context, 32-token generation cap, tensor parallel size 1, a single sequence, eager mode, no prefix caching or chunked prefill, and a text configuration override for loop count. It stopped at EOS, either stop string (`Passage:` or `Question:`), or the cap. Newline alone did not stop decoding.

Decoding was greedy: temperature 0.0, top_p 1.0, top_k -1, seed 0, n 1, as set in the runner. The checkpoint's stored generation_config (do_sample true, temperature 1.0), which appears in the load logs, was not used.

Grading takes the first nonempty line, lowercases it, deletes ASCII punctuation and English articles, then collapses whitespace. The whole normalized line must equal the target. For misses, the first code-shaped token determines the error class. A target embedded in a sentence earns no strict credit.

`generation.py` is an optional standalone inference adapter. Run one process per shard and load. For example, `python3 -B generation.py O3 0 ../../new-02.jsonl` uses a GPU and may download model weights. It was checked for command-line parsing only. It does not reproduce the original depth hooks, warm-up or fleet wrapper. Confirm executed depth independently before interpreting new outputs. Never insert rerun generations into the historical archive.
