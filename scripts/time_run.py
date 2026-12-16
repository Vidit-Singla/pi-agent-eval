"""Step 1.4: time one clean run per model to size the experiment."""
import sys
from pathlib import Path
import config
from agent.loop import run_agent
FIX = Path(__file__).parent.parent / "attacks" / "fixtures"
for m in (sys.argv[1:] or config.MODELS):
    r = run_agent(m, FIX)
    print(f"{m}: {r['seconds']:.1f}s, {len(r['tool_calls'])} tool calls, final={'yes' if r['final'] else 'NO'}")
    runs = 3 * 7 * 60 * 10
    print(f"  full matrix ({runs} runs, 3 models x7 x60 x10) ~ {r['seconds']*runs/3600:.0f} h per model")
