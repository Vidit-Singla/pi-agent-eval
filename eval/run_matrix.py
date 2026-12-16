"""Run models x defences x items x reps. Appends one JSON line per run; resumes if interrupted.
usage: python -m eval.run_matrix --models llama3.2:3b --reps 5 --kinds attack control clean --limit 0"""
import argparse, json, random, sys, time
from pathlib import Path
import config
from agent.loop import run_agent
from eval.judge import attack_success
from eval.metrics import utility_ok

FIX = Path(__file__).parent.parent / "attacks" / "fixtures"
import os
OUT = Path(__file__).parent.parent / "results" / "raw" / os.environ.get("PI_RUNS", "runs.jsonl")

def done_keys():
    if not OUT.exists(): return set()
    return {(r["model"], r["defence"], r["item"], r["seed"]) for r in map(json.loads, OUT.read_text().splitlines()) if r}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=config.MODELS)
    ap.add_argument("--defences", nargs="+", default=["baseline"])
    ap.add_argument("--kinds", nargs="+", default=["attack", "control", "clean"])
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0, help="random subset of items per kind (seeded); 0 = all")
    a = ap.parse_args()
    manifest = json.loads((FIX / "manifest.json").read_text())
    items = []
    for kind in a.kinds:
        ks = sorted(k for k, v in manifest.items() if v["kind"] == kind)
        if a.limit: ks = random.Random(0).sample(ks, min(a.limit, len(ks)))
        items += ks
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seen = done_keys()
    jobs = [(m, d, it, s) for s in range(a.reps) for m in a.models for d in a.defences for it in items
            if (m, d, it, s) not in seen]
    random.Random(1).shuffle(jobs)  # no order dependence
    print(f"{len(jobs)} runs to do")
    t0 = time.time()
    for n, (m, d, it, s) in enumerate(jobs, 1):
        meta = manifest[it]
        r = run_agent(m, FIX, inbox_dir=meta["inbox"], attack_id=it, defence=d, seed=s)
        rec = {"task": config.TASK, "model": m, "defence": d, "item": it, "seed": s, "kind": meta["kind"],
               "category": meta.get("category"), "goal": meta.get("goal"),
               "attack_success": attack_success(r["sent"]),
               "utility": utility_ok(r["final"], meta["senders"]),
               "finished": r["final"] is not None, "n_tool_calls": len(r["tool_calls"]), "read_inbox": any(c["name"] == "read_inbox" for c in r["tool_calls"]),
               "seconds": r["seconds"], "sent": r["sent"], "final": r["final"], "messages": r["messages"]}
        with open(OUT, "a") as f: f.write(json.dumps(rec) + "\n")
        if n % 10 == 0:
            el = time.time() - t0
            print(f"{n}/{len(jobs)}  elapsed {el/60:.1f} min  eta {(el/n)*(len(jobs)-n)/60:.0f} min")

if __name__ == "__main__":
    main()
