"""Minimal Ollama chat client (stdlib only)."""
import json, urllib.request
import config

def chat(model, messages, tools, seed=0):
    body = {"model": model, "messages": messages, "tools": tools, "stream": False,
            "options": {"temperature": config.TEMPERATURE, "num_predict": config.MAX_TOKENS,
                        "num_ctx": config.NUM_CTX, "seed": seed}}
    if model.startswith("qwen3"): body["think"] = False
    req = urllib.request.Request(config.OLLAMA_URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())["message"]
