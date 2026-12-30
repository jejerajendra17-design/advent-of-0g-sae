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


## Door II: The Toy Factory (25 Dec)

Sae is now a real chat tool. `chat.py` carries Sae's system prompt (remember the *why*: quote back the builder's reasoning, decisions, and reverted attempts), keeps the full conversation history across turns, and appends every message to `data/log.jsonl`.

- `python3 chat.py` runs the Door II conversation: five builder messages that ask Sae to recall the Door I wish, record a real decision (JSONL over a database, and why), note a reverted attempt (one big JSON array), quote that reasoning back from memory, and suggest the next door-sized step.
- `python3 chat.py --interactive` opens a live chat; type `/why` to ask Sae to recall every decision and its reasoning, `/quit` to leave.

Same call as Door I: model `0gm-2.0`, endpoint `https://router-api.0g.ai/v1/chat/completions`, header `X-0G-Source-Id: advent-of-0g`, key from the `ZG_API_KEY` environment variable only.


## Door III: The Library (26 Dec)

Sae saves the whole book. `save.py` sends ONE multi-turn call to `0gm-2.0` (same endpoint and `X-0G-Source-Id: advent-of-0g` header as Doors I-II) containing Sae's full chat log so far (`data/log.jsonl`, including the Door I wish letter) plus a long document: the two public-domain sample stories from the Advent of 0G starter kit, *A Christmas Carol* and *The Cricket on the Hearth*, fetched at run time from `0gfoundation/advent-of-0g-starter` so this repo stays small. Together they pass 65,536 tokens in a single call, so Sae keeps the original words instead of a summary.

- Run: `ZG_API_KEY=... python3 save.py` (the key is read from the environment / GitHub Actions secret and is never committed).
- The save record (date, model, message count, token usage, and Sae's confirmation reply quoting the Door I wish) is appended to `data/saves.jsonl` by `.github/workflows/door-3.yml`.

## Door IV - The Whispering Gallery (27 Dec)

Fresh sessions with no history. `ask.py` sends each question as one
lone user message (no system prompt, no prior turns) to 0GM-2.0 with
the campaign header, one at a time:

1. What was my Christmas wish?
2. What name did I give my agent, and what decision did we record
   about how to store our chat log?
3. Which two stories did I save in the Library, and on what date
   did I write my Christmas wish?

Whatever comes back has to come from what Door III saved. Answers land
in `data/asks.jsonl`; the wish answer becomes the Memory Card.

## Door V - The Workbench (28 Dec)

Connect a coding agent to the memory Sae built. With Claude Code:

```bash
uv tool install 0gm-memory
export ZGM_MEMORY_KEY=<your API key>
claude mcp add 0gm-memory -e ZGM_MEMORY_KEY=$ZGM_MEMORY_KEY -- 0gm-memory mcp
0gm-memory save --claude   # save past sessions (70k tokens min)
```

Then ask the agent about an old decision ("why did we choose to keep
Sae's chat log in data/log.jsonl instead of a database?"). The
0gm-memory plugin sends no campaign header, so `workbench.py` is the
attributed starter-kit ask for today: one fresh-session `0gm-2.0`
call with header `X-0G-Source-Id: advent-of-0g`, key only from the
`ZG_API_KEY` environment variable / GitHub secret, answer appended
to `data/workbench.jsonl` by `.github/workflows/door-5.yml`.
Status: prepared 28 Dec, not run yet - it runs after the Door III
save and Door IV ask, once a fresh API key is in the secret.


## Door VI - The Reindeer Stables (29 Dec, +800)

Sae gets one tool of its own: `add_to_gift_list(person, gift, reason)` via function calling on 0gm-2.0 with the campaign header. The gift idea comes from what Sae remembers (the Door I Christmas wish), the tool executes locally and appends `data/gift-list.jsonl`, then Sae confirms in a follow-up call. Full record in `data/tool-calls.jsonl`. Run via the "Door VI tool call" workflow (key only from the ZG_API_KEY secret). Status: prepared, not yet run.


## Door VII - The Sleigh Launch (30 Dec, +1,200)

Ship it: this public repo is Sae, shipped. `launch.py` asks the Door IV
question again ("What was my Christmas wish?") in a fresh session on
model `0gm-2.0` via pc.0g.ai with header `X-0G-Source-Id: advent-of-0g`,
key only from the `ZG_API_KEY` GitHub Actions secret, and appends the
answer to `data/door7.jsonl` via `.github/workflows/door-7.yml`.
That answer is the Memory Card answer for Door VII.

Status: prepared 30 Dec, not run yet - it runs once a fresh
`advent-door-7` API key is in the secret.
