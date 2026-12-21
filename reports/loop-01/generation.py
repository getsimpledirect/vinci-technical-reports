"""Optional GPU rerun of one load on the frozen inputs. Does not produce historical evidence."""
import argparse, json, sys
from pathlib import Path
sys.dont_write_bytecode=True
from calculations import REV, NAMES, REPLAY, BASE, verified_inputs, rows_for, require, grade, ROOT
MODEL="thinkingmachines/TML-d24-varloop-research"

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("load",choices=NAMES+[REPLAY])
    ap.add_argument("shard",type=int,choices=range(8))
    ap.add_argument("file",type=Path,help="new file outside the package")
    args=ap.parse_args()
    require(not args.file.exists() and not args.file.resolve().is_relative_to(ROOT),"choose a new output location")
    rows=rows_for(verified_inputs(),args.shard,args.load)
    r=int((BASE if args.load==REPLAY else args.load)[1])
    import vllm
    require(vllm.__version__.split("+")[0]=="0.35.0","inference version")
    llm=vllm.LLM(model=MODEL,revision=REV,tokenizer_revision=REV,tensor_parallel_size=1,
        max_model_len=2048,max_num_seqs=1,enable_chunked_prefill=False,max_num_batched_tokens=2048,
        enable_prefix_caching=False,enforce_eager=True,seed=0,gpu_memory_utilization=0.85,
        trust_remote_code=False,dtype="auto",hf_overrides={"text_config":{"loop_num_passes":r}})
    params=vllm.SamplingParams(temperature=0.,top_p=1.,top_k=-1,max_tokens=32,
        stop=["Passage:","Question:"],ignore_eos=False,seed=0,n=1)
    with args.file.open("x") as out:
        for fam in sorted({it["family"] for it in rows}):
            batch=[it for it in rows if it["family"]==fam]
            answers=llm.generate([it["prompt"] for it in batch],params,use_tqdm=False)
            for it,ans in zip(batch,answers,strict=True):
                require(len(ans.prompt_token_ids)<=2016,"prompt budget")
                c=ans.outputs[0]
                result=dict(id=it["id"],requested_passes=r,output_text=c.text,
                    output_ids=list(c.token_ids),finish_reason=c.finish_reason,
                    grade=grade(c.text,it["golds"],it["codes"],it["stale"]))
                print(json.dumps(result),file=out)

if __name__=="__main__":
    main()
