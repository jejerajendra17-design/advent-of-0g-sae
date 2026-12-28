"""Door V - The Workbench (28 Dec 2026).

Door V connects a coding agent (Claude Code) to the memory built in
Doors III-IV via the 0gm-memory plugin:

    uv tool install 0gm-memory
    export ZGM_MEMORY_KEY=<your API key>
    claude mcp add 0gm-memory -e ZGM_MEMORY_KEY=$ZGM_MEMORY_KEY -- 0gm-memory mcp
    0gm-memory save --claude   # save past sessions (70k tokens min)

The plugin sends no campaign header, so the door also asks for one
starter-kit ask today (npm run ask) so the call is attributed. This
script is that attributed ask, in the same pattern as ask.py: one
fresh-session 0GM-2.0 call carrying X-0G-Source-Id: advent-of-0g,
asking the agent about an old decision from the saved memory. The
answer is appended to data/workbench.jsonl. The API key comes only
from the ZG_API_KEY environment variable / GitHub secret.
"""
import json, os, urllib.request
from datetime import datetime, timezone

API_KEY = os.environ["ZG_API_KEY"]
QUESTION = (
    "why did we choose to keep Sae's chat log in data/log.jsonl instead of a "
    "database, and what was my Christmas wish? Answer from memory, quoting "
    "my original reasoning as closely as you can."
)

payload = json.dumps({
    "model": "0gm-2.0",
    "messages": [{"role": "user", "content": QUESTION}],
}).encode()
req = urllib.request.Request(
    "https://router-api.0g.ai/v1/chat/completions",
    data=payload,
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "X-0G-Source-Id": "advent-of-0g",
    },
)
with urllib.request.urlopen(req, timeout=300) as r:
    data = json.load(r)

answer = data["choices"][0]["message"]["content"]
print(answer)
os.makedirs("data", exist_ok=True)
with open("data/workbench.jsonl", "a") as f:
    f.write(json.dumps({
        "at": datetime.now(timezone.utc).isoformat(),
        "door": 5,
        "agent": "Claude Code",
        "question": QUESTION,
        "answer": answer,
        "usage": data.get("usage"),
    }) + "\n")
