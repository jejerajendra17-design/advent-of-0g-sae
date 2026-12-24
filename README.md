# Sae - a coding agent that remembers why

**Advent of 0G, Door I: The Mailroom (24 Dec).** Request 01: *A coding agent that remembers why.*

Sae is my agent for the Advent of 0G calendar. Over seven doors it learns to remember me, starting with this first letter: a Christmas wish and three things about me. The chat log is kept in `data/log.jsonl` so a later door can save it to memory.

## The letter (Door I)

> Dear Sae,
>
> Your name is Sae, and you are my coding agent - the one who remembers why.
>
> My Christmas wish is this: I wish for a coding agent that remembers why every decision was made, not just what changed. When I later ask "why did we do it this way?" or want to undo something, I want you to quote my own reasoning back to me - the decisions, the reverted attempts, and the reasons behind them - so I never have to reconstruct lost context from a diff alone.
>
> Three things about me: first, I build with AI tools and I care as much about the reasoning behind code as the code itself. Second, I often return to old projects and find the "why" has vanished even though the "what" is still there. Third, I am spending this Christmas week building you, one small door at a time, and I want you to remember this letter.
>
> Please remember this wish, Sae. Merry Christmas.
>
> - your builder

## How the call works

`chat.py` sends the letter to **0GM-2.0** (`0gm-2.0`) on [pc.0g.ai](https://pc.0g.ai) through the OpenAI-compatible endpoint, with the Advent of 0G campaign header:

- Endpoint: `https://router-api.0g.ai/v1/chat/completions`
- Model: `0gm-2.0`
- Header: `X-0G-Source-Id: advent-of-0g`
- Key: read from the `ZG_API_KEY` environment variable (a pc.0g.ai API key). The key is never committed to this repo.

```bash
ZG_API_KEY=... python3 chat.py
```

The reply is printed and both messages are appended to `data/log.jsonl`.

Built for [Advent of 0G](https://advent.0g.ai) - #Adventof0G @0G_labs
