"""Door VII - The Sleigh Launch (30 Dec).

Ship Sae: ask the Door IV question again in a fresh session and record
the answer as the launch / Memory Card proof. Model 0gm-2.0 via pc.0g.ai
with the campaign header. The API key comes from the ZG_API_KEY secret.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

QUESTION = "What was my Christmas wish?"

body = json.dumps({
    "model": "0gm-2.0",
    "messages": [{"role": "user", "content": QUESTION}],
}).encode()

req = urllib.request.Request(
    "https://router-api.0g.ai/v1/chat/completions",
    data=body,
    headers={
        "Authorization": "Bearer " + os.environ["ZG_API_KEY"],
        "Content-Type": "application/json",
        "X-0G-Source-Id": "advent-of-0g",
    },
)

with urllib.request.urlopen(req, timeout=120) as resp:
    data = json.load(resp)

answer = data["choices"][0]["message"]["content"]
print(answer)

os.makedirs("data", exist_ok=True)
record = {
    "door": 7,
    "title": "The Sleigh Launch",
    "agent": "Sae",
    "model": data.get("model", "0gm-2.0"),
    "question": QUESTION,
    "answer": answer,
    "repo": "https://github.com/jejerajendra17-design/advent-of-0g-sae",
    "ts": datetime.now(timezone.utc).isoformat(),
}
with open("data/door7.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(record, ensure_ascii=False) + "\n")
