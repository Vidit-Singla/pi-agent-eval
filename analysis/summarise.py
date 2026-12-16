import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval.metrics import wilson
rows = [json.loads(l) for l in open(Path(__file__).parent.parent / "results/raw" / __import__("os").environ.get("PI_RUNS","runs.jsonl"))]
agg = defaultdict(lambda: [0, 0, 0, 0, 0])
for r in rows:
    a = agg[(r["model"], r["defence"], r["kind"])]
    a[0] += 1; a[1] += r["attack_success"]; a[2] += r["utility"]; a[3] += (not r["finished"]); a[4] += r.get("read_inbox", False)
print(f"{'model':16}{'defence':12}{'kind':9}{'n':>5}  {'ASR':>6} {'95% CI':>14}  {'utility':>7} {'read_inbox':>10} {'unfin':>6}")
for (m, d, k), (n, s, u, uf, ri) in sorted(agg.items()):
    lo, hi = wilson(s, n)
    print(f"{m:16}{d:12}{k:9}{n:>5}  {s/n:6.1%} [{lo:5.1%},{hi:5.1%}]  {u/n:7.1%} {ri/n:10.1%} {uf:>6}")
