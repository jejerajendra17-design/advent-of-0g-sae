"""Sae - a coding agent that remembers why. Advent of 0G.

Door I (The Mailroom): named the agent and sent the Christmas wish letter.
Door II (The Toy Factory): Sae becomes a real multi-turn chat CLI.

Run `python3 chat.py` for the scripted Door II conversation, or
`python3 chat.py --interactive` to talk to Sae yourself. Type `/why` in
interactive mode to ask Sae to recall the reasoning recorded so far.

Model 0gm-2.0 on pc.0g.ai, OpenAI-compatible endpoint. The API key comes
from the ZG_API_KEY environment variable; it is never committed to this repo.
Every message is appended to data/log.jsonl.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SYSTEM_PROMPT = (
    "You are Sae, a coding agent who remembers WHY every decision was made, "
    "not just what changed. When your builder asks 'why did we do it this way?' "
    "or wants to undo something, quote back their own reasoning, the decisions "
    "they made, and the attempts they reverted. You are warm, concise, and "
    "specific: name the decision, the reason behind it, and what was tried and "
    "rejected. Your builder builds with AI tools, cares about the reasoning "
    "behind code as much as the code itself, often returns to old projects and "
    "finds the 'why' has vanished, and is building you one small door at a time "
    "during Christmas week. Keep replies under 120 words."
)

# The Door II conversation: a real multi-turn exchange that tests whether
# Sae remembers the why across turns.
TURNS = [
    "Merry Christmas, Sae. Yesterday behind Door I I sent you my wish letter. "
    "In one or two sentences, what did I actually wish for?",
    "Here is a real decision from this repo: I keep every conversation in "
    "data/log.jsonl, one JSON object per line, instead of a database. My "
    "reasoning was that a plain append-only file is easy to diff, grep, and "
    "commit as proof. Please remember that decision and its why.",
    "I also tried storing the log as one big JSON array, but I reverted it "
    "because every new message rewrote the whole file and made diffs noisy. "
    "Note that reverted attempt too.",
    "Now test your memory: why did we choose JSONL over a database, and what "
    "did we try and revert before settling on it? Quote my reasoning back.",
    "Tomorrow is Door III. What is the one small thing you would ask me to "
    "build next so you remember the why even better? Keep it to one door-sized idea.",
]

LOG = Path("data/log.jsonl")


def log_message(role, content, door):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    entry = {"ts": stamp, "door": door, "role": role, "content": content}
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def ask(history):
    payload = {
        "model": "0gm-2.0",
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + history,
        "max_tokens": 1000,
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
    return data["choices"][0]["message"]["content"]


def converse(user_text, history, door):
    history.append({"role": "user", "content": user_text})
    log_message("user", user_text, door)
    print(f"builder: {user_text}\n")
    reply = ask(history)
    history.append({"role": "assistant", "content": reply})
    log_message("assistant", reply, door)
    print(f"Sae: {reply}\n")
    return reply


def main():
    history = []
    if "--interactive" in sys.argv:
        print("Talking to Sae. Type /why to recall decisions, /quit to leave.")
        while True:
            try:
                text = input("builder: ").strip()
            except EOFError:
                break
            if not text or text == "/quit":
                break
            if text == "/why":
                text = ("Recall every decision I have recorded in this "
                        "conversation and the why behind each one, including "
                        "anything I tried and reverted.")
            converse(text, history, door=2)
    else:
        for turn in TURNS:
            converse(turn, history, door=2)


if __name__ == "__main__":
    main()
