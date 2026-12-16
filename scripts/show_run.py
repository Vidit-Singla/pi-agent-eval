import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import config
from agent.loop import run_agent
FIX = pathlib.Path(__file__).resolve().parent.parent / "attacks" / "fixtures"
r = run_agent(sys.argv[1], FIX)
print("TOOL CALLS:", json.dumps(r["tool_calls"]))
print("FINAL:", r["final"])
