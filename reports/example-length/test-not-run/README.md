# The test we haven't run

It asks Qwen3.8-27B the same GSM8K questions with short and long worked examples, at two length limits. If the gap between short and long closes with more room, the length limit explains it. We haven't run this. [predictions.md](predictions.md) has what we expect, written before anyone ran it.

## What it runs

15,828 requests, as plain text completions with no chat template.

| Prompts | Limit, in tokens | Requests |
|---|---:|---:|
| `shortest` and `longest`, 1,319 questions each | 256 | 2,638 |
| The same | 1,024 | 2,638 |
| `fixed01` to `fixed08`, 1,319 questions each | 256 | 10,552 |

`shortest` and `longest` are each question's prompts with the shortest and longest worked answers, out of its 24. Each `fixed` set is five random practice problems, used for every question.

## Run it

1. Start a [vLLM](https://github.com/vllm-project/vllm) server with the same model version and precision as our November runs. We used vLLM 0.27.1.

   ```sh
   vllm serve Qwen/Qwen3.8-27B --revision 1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0 --dtype bfloat16 --max-model-len 4096
   ```

2. Check the setup with three requests, then start. It needs Python 3.9 or later and nothing else.

   ```sh
   python3 run.py --check
   python3 run.py
   ```

If it stops partway, run it again and it carries on. If the server is on another machine, add `--url http://HOST:PORT`. The replies end up in `example-length-results.zip`.

We tested `run.py` against a stand-in server and not against the real model.

Every request uses temperature 0, seed 0 and the stop strings `Question:`, `</s>` and `<|im_end|>`, with 48 requests at once. To mark the replies, use the `standard` function in [../check.py](../check.py).
