# Runtime and grading

The run records identify TML-d24-varloop-research, revision `422ff4f8301c1e26ffbc3ec999a16f4bb450e78c`, with vLLM 0.35.0, torch 2.14.0+cu130 and CUDA 13.0. Decoding was greedy with up to 32 new tokens. R is the original display order and X3 is the three-pass replay. The number following the letter is the pass count.

Each generation file has a matching metadata file. The original output digest appears there and in the change log. The package checksum covers the public bytes. The raw rows include output text and generated IDs. Replaying the scoring does not require running the model.

S1 and S2 are the two shards. The grader normalizes the first nonempty line before the next passage or question marker. It counts capped responses as incorrect. The generator stores the two initial random states to reproduce the original draws without internal seed labels. Its published entry point supports the scored split and seed 153.
