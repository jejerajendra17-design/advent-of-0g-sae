#!/usr/bin/env python3
"""Door IV - The Whispering Gallery.

Fresh sessions, no history: each question is sent as a single user
message with no system prompt and no prior turns, so anything the
model answers must come from what Door III saved to memory.
Answers are appended to data/asks.jsonl.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

ENDPOINT = "https://router-api.0g.ai/v1/chat/completions"
MODEL = "0gm-2.0"
QUESTIONS = [
    "What was my Christmas wish?",
    "What name did I give my agent, and what decision did we record "
    "about how to store our chat log?",
    "Which two stories did I save in the Library, and on what date "
    "did I write my Christmas wish?",
]


def ask(api_key, question):
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": question}],
        "max_tokens": 600,
    }).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-0G-Source-Id": "advent-of-0g",
    })
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read())


def main():
    api_key = os.environ.get("ZG_API_KEY", "").strip()
    if not api_key:
        sys.exit("ZG_API_KEY is not set")
    os.makedirs("data", exist_ok=True)
    for question in QUESTIONS:
        result = ask(api_key, question)
        answer = result["choices"][0]["message"]["content"]
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "door": 4,
            "question": question,
            "answer": answer,
            "usage": result.get("usage", {}),
        }
        with open("data/asks.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"Q: {question}\nA: {answer}\n")


if __name__ == "__main__":
    main()
