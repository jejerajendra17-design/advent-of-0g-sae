"""Door I - The Mailroom: name the agent, send the Christmas wish letter.

Advent of 0G. Model 0gm-2.0 on pc.0g.ai, OpenAI-compatible endpoint.
The API key comes from the ZG_API_KEY environment variable; it is never
committed to this repo.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

LETTER = """Dear Sae,

Your name is Sae, and you are my coding agent - the one who remembers why.

My Christmas wish is this: I wish for a coding agent that remembers why every decision was made, not just what changed. When I later ask "why did we do it this way?" or want to undo something, I want you to quote my own reasoning back to me - the decisions, the reverted attempts, and the reasons behind them - so I never have to reconstruct lost context from a diff alone.

Three things about me: first, I build with AI tools and I care as much about the reasoning behind code as the code itself. Second, I often return to old projects and find the "why" has vanished even though the "what" is still there. Third, I am spending this Christmas week building you, one small door at a time, and I want you to remember this letter.

Please remember this wish, Sae. Merry Christmas.

- your builder"""


def main():
    payload = {
        "model": "0gm-2.0",
        "messages": [{"role": "user", "content": LETTER}],
    }
    req = urllib.request.Request(
        "https://router-api.0g.ai/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['ZG_API_KEY']}",
            "Content-Type": "application/json",
            "X-0G-Source-Id": "advent-of-0g",
        },
    )
    with urllib.request.urlopen(req, timeout=300) as res:
        data = json.load(res)
    reply = data["choices"][0]["message"]["content"]
    print(reply)
    log = Path("data/log.jsonl")
    log.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": stamp, "role": "user", "content": LETTER}) + "\n")
        f.write(json.dumps({"ts": stamp, "role": "assistant", "content": reply}) + "\n")


if __name__ == "__main__":
    main()
