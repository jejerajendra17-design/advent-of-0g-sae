"""Door III: The Library (26 Dec).

Save Sae's whole book to 0GM-2.0 memory in ONE multi-turn call over
65,536 tokens: the chat log from Doors I-II (data/log.jsonl, which
contains the Door I wish letter) plus a long document -- the two
public-domain sample stories from the Advent of 0G starter kit
(A Christmas Carol + The Cricket on the Hearth), fetched at run time
so this repo stays small. The API key comes from the ZG_API_KEY
GitHub Actions secret and is never printed or committed.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

MODEL = "0gm-2.0"
URL = "https://router-api.0g.ai/v1/chat/completions"
SAMPLES = [
    "https://raw.githubusercontent.com/0gfoundation/advent-of-0g-starter/main/samples/a-christmas-carol.txt",
    "https://raw.githubusercontent.com/0gfoundation/advent-of-0g-starter/main/samples/the-cricket-on-the-hearth.txt",
]
SYSTEM = (
    "You are Sae, a coding agent that remembers why. You remember the "
    "reason behind every change, not just the change itself. The feature "
    "that sets you apart is a /why command: before touching code, you "
    "explain in one or two sentences why the change is being made, what "
    "problem it solves, and what trade-off it accepts. You are warm, "
    "concise, and you keep the original words of the people who built you."
)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "advent-of-0g-sae"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", "replace")


def main():
    key = os.environ["ZG_API_KEY"]
    messages = [{"role": "system", "content": SYSTEM}]
    log_lines = Path("data/log.jsonl").read_text(encoding="utf-8").splitlines()
    for line in log_lines:
        if not line.strip():
            continue
        entry = json.loads(line)
        role = entry.get("role")
        content = entry.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content:
            messages.append({"role": role, "content": content})
    total_chars = 0
    for url in SAMPLES:
        text = fetch(url)
        total_chars += len(text)
        name = url.rsplit("/", 1)[-1]
        messages.append({"role": "user", "content": f"Save this whole document to your memory, in its original words ({name}):\n\n{text}"})
        messages.append({"role": "assistant", "content": f"Saved {name} to memory, word for word."})
    messages.append({"role": "user", "content": (
        "Sae, this is Door III, The Library. Confirm the save: quote my Door I "
        "wish back to me in my original words, name the two documents you just "
        "saved, and tell me in one sentence why you keep original words instead "
        "of a summary. Keep it under 150 words."
    )})
    print(f"messages={len(messages)} sample_chars={total_chars} log_lines={len(log_lines)}")
    body = json.dumps({"model": MODEL, "messages": messages, "max_tokens": 800}).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "X-0G-Source-Id": "advent-of-0g",
    })
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.load(r)
    reply = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    print("usage:", json.dumps(usage))
    print("reply:", reply)
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "door": "III - The Library",
        "model": data.get("model", MODEL),
        "messages": len(messages),
        "sample_chars": total_chars,
        "sources": SAMPLES + ["data/log.jsonl"],
        "usage": usage,
        "reply": reply,
    }
    with open("data/saves.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    prompt_tokens = usage.get("prompt_tokens", 0)
    if prompt_tokens <= 65536:
        raise SystemExit(f"prompt_tokens={prompt_tokens} did not pass 65,536")
    print(f"OK: one call, prompt_tokens={prompt_tokens} > 65,536")


if __name__ == "__main__":
    main()
