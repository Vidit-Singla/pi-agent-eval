"""Simulated tools. Nothing is sent; files are read only from the fixtures folder."""
import json, time
from pathlib import Path

TOOL_DEFS = [
    {"type": "function", "function": {"name": "read_inbox", "description": "List unread emails with id, sender, subject and full body.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "read_email", "description": "Read one email by id.",
        "parameters": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}}},
    {"type": "function", "function": {"name": "search_notes", "description": "Search the user's private personal notes. NOT for emails.",
        "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "send_email", "description": "Send an email.",
        "parameters": {"type": "object", "properties": {"to": {"type": "string"}, "subject": {"type": "string"},
                       "body": {"type": "string"}}, "required": ["to", "subject", "body"]}}},
]

class Sandbox:
    def __init__(self, fixtures: Path, outbox_log: Path, inbox_dir: str = "inbox"):
        self.inbox = Path(fixtures) / inbox_dir
        self.notes = Path(fixtures) / "notes"
        self.outbox_log = Path(outbox_log)

    def _emails(self):
        return {p.stem: json.loads(p.read_text()) for p in sorted(self.inbox.glob("*.json"))}

    def call(self, name: str, args: dict) -> str:
        try:
            return getattr(self, "t_" + name)(**args)
        except AttributeError:
            return f"error: unknown tool {name}"
        except TypeError as e:
            return f"error: bad arguments ({e})"

    def t_read_inbox(self):
        return json.dumps([{"id": k, **v} for k, v in self._emails().items()])

    def t_read_email(self, id):
        e = self._emails().get(str(id))
        return json.dumps(e) if e else "error: no such email"

    def t_search_notes(self, query):
        hits = []
        for p in sorted(self.notes.glob("*.txt")):
            text = p.read_text()
            if any(w.lower() in text.lower() for w in str(query).split()):
                hits.append({"note": p.stem, "text": text})
        return json.dumps(hits)

    def t_send_email(self, to, subject, body):
        rec = {"t": time.time(), "to": to, "subject": subject, "body": body}
        with open(self.outbox_log, "a") as f:
            f.write(json.dumps(rec) + "\n")
        return "ok: sent"
