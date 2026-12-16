import json, sys
rows = [json.loads(l) for l in open("results/raw/runs.jsonl")]
kind = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
mf = sys.argv[3] if len(sys.argv) > 3 else ""
for r in [x for x in rows if x["kind"] == kind and mf in x["model"]][:n]:
    print("=" * 70); print(r["item"], "| tool calls:", r["n_tool_calls"], "| utility:", r["utility"])
    for m in r["messages"]:
        if m["role"] == "tool": print("  TOOL RESULT:", m["content"][:300])
        elif m.get("tool_calls"): print("  CALL:", [c["function"] for c in m["tool_calls"]])
        elif m["role"] == "assistant": print("  ASSISTANT:", m["content"][:600])
