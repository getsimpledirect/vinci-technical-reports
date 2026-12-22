# Runtime and grading

The run records identify TML-d24-varloop-research, revision `422ff4f8301c1e26ffbc3ec999a16f4bb450e78c`, with vLLM 0.35.0, torch 2.14.0+cu130 and CUDA 13.0. Decoding was greedy with up to 32 new tokens. R is the original display order and X3 is the three-pass replay. The number following the letter is the pass count.

Each generation file has a matching metadata file. The original output digest appears there and in the change log. The package checksum covers the public bytes. The raw rows include output text and generated IDs. Replaying the scoring does not require running the model.

P1 through P8 are the eight partitions. S3 uses the sorted records with the same worked example. All 8,700 generations reached the 32-token limit. Under the reading rule this is separate from a timeout. The grader compares the first nonempty line before a passage or question marker with the exact requested answer. A line that fails the value-and-source pattern cannot trigger a critical false approval in the grader.

The generator uses seed 151. The selection keeps all cell D questions and cells A through C for the first 200 histories. The plan omits unused variants. Its original design includes a deterministic reference solver, which requires no model run.
