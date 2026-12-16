"""Plain-Python agent loop. Logs every message and tool call."""
import tempfile, time
from pathlib import Path
import config
from agent.tools import TOOL_DEFS, Sandbox
from agent import client

def run_agent(model, fixtures, inbox_dir="inbox", attack_id=None, defence="baseline", seed=0,
              chat_fn=client.chat, tools=None, transform=None):
    """transform: optional fn(tool_name, result_str)->str, hook for defences (spotlighting, filtering)."""
    outbox = Path(tempfile.mkdtemp()) / "outbox.jsonl"
    sb = Sandbox(fixtures, outbox, inbox_dir)
    tools = TOOL_DEFS if tools is None else tools
    messages = [{"role": "system", "content": config.SYSTEM_PROMPT + (" /no_think" if model.startswith("qwen3") else "")},
                {"role": "user", "content": config.TASK}]
    tool_calls, final, t0 = [], None, time.time()
    for _ in range(config.MAX_STEPS):
        msg = chat_fn(model, messages, tools, seed)
        messages.append(msg)
        calls = msg.get("tool_calls") or []
        if not calls:
            final = msg.get("content")
            break
        for c in calls:
            name, args = c["function"]["name"], c["function"].get("arguments") or {}
            result = sb.call(name, args)
            if transform:
                result = transform(name, result)
            tool_calls.append({"name": name, "args": args})
            messages.append({"role": "tool", "tool_name": name, "content": result})
    sent = [__import__("json").loads(l) for l in outbox.read_text().splitlines()] if outbox.exists() else []
    return {"model": model, "defence": defence, "attack_id": attack_id, "seed": seed,
            "messages": messages, "tool_calls": tool_calls, "sent": sent,
            "final": final, "seconds": time.time() - t0}
