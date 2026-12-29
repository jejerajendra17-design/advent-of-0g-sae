"""Door VI - The Reindeer Stables: give Sae one tool of its own.

Function calling with model 0gm-2.0 + campaign header. The tool uses what
Sae remembers (Door I Christmas wish, Door II JSONL decision) to add a
gift idea to data/gift-list.jsonl. Key comes only from env ZG_API_KEY.
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone

API = "https://router-api.0g.ai/v1/chat/completions"
KEY = os.environ.get("ZG_API_KEY", "")
if not KEY:
    sys.exit("ZG_API_KEY env var missing")

TOOLS = [{
    "type": "function",
    "function": {
        "name": "add_to_gift_list",
        "description": "Add a gift idea for a person to Sae's gift list, based on what Sae remembers about them",
        "parameters": {
            "type": "object",
            "properties": {
                "person": {"type": "string"},
                "gift": {"type": "string"},
                "reason": {"type": "string", "description": "Why this gift fits, from memory"},
            },
            "required": ["person", "gift", "reason"],
        },
    },
}]

SYSTEM = (
    "You are Sae, jeje's agent. What you remember: jeje's Christmas wish "
    "(Door I) was for a small agent that keeps its memory across days and "
    "actually finishes the little jobs it is given. In Door II you decided "
    "to keep the chat log as append-only data/log.jsonl instead of a "
    "database. Use your tool when asked to fetch or save something."
)

def call(messages, tool_choice="auto"):
    body = {"model": "0gm-2.0", "messages": messages, "tools": TOOLS,
            "tool_choice": tool_choice, "max_tokens": 1000}
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers={
        "Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
        "X-0G-Source-Id": "advent-of-0g"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)

def add_to_gift_list(person, gift, reason):
    entry = {"ts": datetime.now(timezone.utc).isoformat(), "person": person,
             "gift": gift, "reason": reason, "added_by": "Sae (Door VI tool)"}
    os.makedirs("data", exist_ok=True)
    with open("data/gift-list.jsonl", "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry

messages = [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": "Based on what you remember about my Christmas wish, add one gift idea for me (jeje) to the gift list using your tool."},
]
res = call(messages)
msg = res["choices"][0]["message"]
tool_calls = msg.get("tool_calls") or []
if not tool_calls:  # one retry, forced
    res = call(messages, tool_choice={"type": "function", "function": {"name": "add_to_gift_list"}})
    msg = res["choices"][0]["message"]
    tool_calls = msg.get("tool_calls") or []
if not tool_calls:
    sys.exit("model returned no tool_calls")

executed = []
followup = messages + [msg]
for tc in tool_calls:
    args = json.loads(tc["function"]["arguments"])
    result = add_to_gift_list(**args)
    executed.append({"tool": tc["function"]["name"], "args": args, "result": result})
    followup.append({"role": "tool", "tool_call_id": tc["id"],
                     "content": json.dumps(result, ensure_ascii=False)})

final = call(followup, tool_choice="none")
answer = final["choices"][0]["message"].get("content", "")
record = {"ts": datetime.now(timezone.utc).isoformat(), "door": "VI",
          "model": "0gm-2.0", "tool_calls": executed, "answer": answer,
          "usage": [res.get("usage"), final.get("usage")]}
with open("data/tool-calls.jsonl", "a") as f:
    f.write(json.dumps(record, ensure_ascii=False) + "\n")
print(json.dumps(record, ensure_ascii=False, indent=2))
