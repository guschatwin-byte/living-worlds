"""1927 Gus's mind (ledger job 2; Gus's decisions of 6 and 8 December 2026).

When the engine stops the clock for a person with an outside mind (`lw/brainslot.py`), this sends the mind two
things and nothing else (standing rule 4):

1. **The standing part, the same in every call:** `mind.md` from Gus's private repo, the whole file. Gus,
   8 December: "give the mind `mind.md` only, the whole file, as the standing part of every call ... Never give it
   [mind-notes.md] to the mind." The file is read from the path in `LIVING_WORLDS_MIND_FILE`, or from
   `../living-worlds-gus/mind.md`; it is never copied into this repo, which is public. Any file not named `mind.md`
   is refused. Beside it, and only if it exists, `examples.md` from the same folder: Gus, 17 December 2026, 22:13
   (ledger job 44), yes to letting the run's mind use his answers in Twin Lab 1927. It holds his own words about
   what he would do in situations he was asked to picture, framed as that and never as things that happened, so it
   tells the mind nothing about the world (standing rule 4). `mind-notes.md` is still never given.
2. **The moment:** the request `build_request` wrote, which holds only what he could see.

The mind answers with a few words of what he is thinking and a short list of intents. Both go into the log as a
`mind_choice` event (Gus: "Keep his choices in the log"), with the tokens and what the call cost. The referee then
decides what happens (standing rule 3).

The real mind is the Claude API, paid from Gus's monthly credit; its key is read from `LIVING_WORLDS_API_KEY`, which
only his `Living Worlds` cloud environment holds. With no card on the account, calls stop when the credit runs out:
the run then stops too and says so, rather than letting the rules decide for him. The stand-in mind costs nothing and
needs no key; it is for tests only.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

KEY_ENV = "LIVING_WORLDS_API_KEY"
FILE_ENV = "LIVING_WORLDS_MIND_FILE"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILE = os.path.join(os.path.dirname(REPO), "living-worlds-gus", "mind.md")
API = "https://api.anthropic.com/v1/messages"

HOW_TO_ANSWER = (
    "This is what you can see, hear and know at this moment, as the world shows it to you. Decide what you do next.\n"
    "Answer with JSON only, in this shape: {\"thought\": \"a sentence or two of what is going through your mind\", "
    "\"intents\": [ ...one to four steps, each in one of the forms listed under 'intents' below... ]}.\n"
    "Use only the ids you are shown. What you intend is not always what happens: the world decides.\n\n"
)


class MindUnavailable(RuntimeError):
    """The mind could not be reached or refused the call (no key, no credit left, the service down)."""


EXAMPLES = "examples.md"


def standing_part(path: str | None = None) -> str:
    """The whole of mind.md, then, if it is there beside it, the whole of examples.md (job 44), and nothing else."""
    path = path or os.environ.get(FILE_ENV) or DEFAULT_FILE
    if os.path.basename(path) != "mind.md":
        raise ValueError(f"only mind.md is given to the mind (Gus, 8 December 2026), not {os.path.basename(path)}")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    ex = os.path.join(os.path.dirname(path), EXAMPLES)
    if os.path.exists(ex):
        with open(ex, encoding="utf-8") as f:
            more = f.read().strip()
        if more:
            text = text.rstrip("\n") + "\n\n---\n\n" + more + "\n"
    return text


def _reply_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON in the reply")
    out = json.loads(text[start:end + 1])
    intents = out.get("intents")
    if not isinstance(intents, list) or not all(isinstance(i, dict) and "do" in i for i in intents):
        raise ValueError("the reply has no list of intents")
    return {"thought": str(out.get("thought", ""))[:1000], "intents": intents[:4]}


class ClaudeMind:
    """The Claude API, with the standing part cached so that only the moment is paid for in full."""

    def __init__(self, model: str, prices: dict, key: str | None = None, max_tokens: int = 4000):
        self.model, self.prices, self.max_tokens = model, prices, max_tokens
        self.key = key or os.environ.get(KEY_ENV)
        if not self.key:
            raise MindUnavailable(f"no key: {KEY_ENV} is set only in Gus's Living Worlds cloud environment")

    def decide(self, standing: str, request: dict) -> dict:
        body = {"model": self.model, "max_tokens": self.max_tokens,
                "system": [{"type": "text", "text": standing, "cache_control": {"type": "ephemeral"}}],
                "messages": [{"role": "user", "content": HOW_TO_ANSWER + json.dumps(request, ensure_ascii=False)}]}
        req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
            "x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                resp = json.load(r)
        except urllib.error.HTTPError as e:
            raise MindUnavailable(f"the API refused the call ({e.code}): {e.read()[:300]!r}") from None
        except urllib.error.URLError as e:
            raise MindUnavailable(f"the API could not be reached: {e.reason}") from None
        text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
        stop = resp.get("stop_reason", "")
        try:
            reply = _reply_json(text)
        except (ValueError, json.JSONDecodeError) as e:
            why = "the reply ran out of room before it was finished" if stop == "max_tokens" else str(e)
            reply = {"thought": "", "intents": [], "unreadable": f"{why}: {text[:300]}"}
        reply["stop_reason"] = stop
        u = resp.get("usage", {})
        usage = {"in": u.get("input_tokens", 0), "out": u.get("output_tokens", 0),
                 "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
        return {**reply, "model": self.model, "usage": usage, "cost_usd": cost(usage, self.prices)}


class StandInMind:
    """For tests: no key, no cost. Reads only the request, as a real mind would, and answers simply."""

    model = "stand-in"

    def decide(self, standing: str, request: dict) -> dict:
        you, here = request["you"], request["here"]
        hungry = you["hunger"] in ("hungry", "famished")
        eat = [n for n in request["nearby"] if n["open"] and n["type"] in ("dining_rooms", "cafe", "coffee_stall")]
        workers = [p for p in request["people_here"] if p["doing"] == "work"]
        turn = next((x for x in you.get("agreed", ()) if x["at"] == here["id"] and x.get("next_turn")), None)
        if turn:
            intents = [{"do": "work", "until": request["t"] + 5 * 60}]
            thought = "Back for the work, as agreed."
        elif workers and not request.get("heard") and here["type"] in ("dining_rooms", "cafe", "pub"):
            intents = [{"do": "ask_for_work", "to": workers[0]["id"], "say": "Evening. Is there any work going round here?"}]
            thought = "Worth asking."
        elif hungry and eat:
            intents = [{"do": "move", "to": eat[0]["id"]}, {"do": "eat", "at": eat[0]["id"], "meal": "price.cafe_meal"}]
            thought = "Hungry. There's a place a step away."
        elif you.get("bed") == "none for tonight" and request["t"] % 1440 >= 21 * 60 - 1440 % 1440:
            beds = sorted((n for n in request["nearby"] if n.get("bed") and n["open"]),
                          key=lambda n: (n["type"] != "lodging_house", n["walk_minutes"]))
            if here.get("bed") and here["type"] == "lodging_house":
                intents, thought = [{"do": "take_bed", "at": here["id"]}], "A bed, if they'll have me."
            elif beds:
                intents, thought = [{"do": "move", "to": beds[0]["id"]}], "Need somewhere to sleep."
            else:
                intents, thought = [{"do": "move", "to": request["nearby"][-1]["id"]}], "Keep walking; find a bed."
        elif you["tiredness"] in ("tired", "dead on your feet") and you.get("home"):
            intents = [{"do": "move", "to": you["home"]}, {"do": "sleep", "until": request["t"] + 480}]
            thought = "Done in. Bed."
        else:
            intents = [{"do": "idle", "until": request["t"] + 60, "why": "taking it in"}]
            thought = f"Taking in {here['name']}."
        return {"thought": thought, "intents": intents, "model": self.model,
                "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}


def cost(usage: dict, prices: dict) -> float:
    """Dollars for one call, from the pack's prices per million tokens."""
    return round(sum(usage.get(k, 0) * prices.get(k, 0.0) for k in ("in", "out", "cache_read", "cache_write")) / 1e6, 6)


def reply_room(world) -> int:
    """How many tokens a reply may run to, thinking included (the pack's `mind.reply_tokens`)."""
    return int(world.number("mind.reply_tokens"))


def prices_for(world, model: str) -> dict:
    row = world.c.get(f"mind.price.{model}")
    if row is None:
        raise KeyError(f"no price in the pack for {model} (mind.price.{model})")
    return dict(row)


def for_run(world, model: str):
    """His mind, the author of the words of those he speaks to, and the standing part, for one run. `stand-in` gives
    the rule-following stand-ins, which need no key and cost nothing; any other name is a Claude model, and the
    author is the same model as his mind (job 9)."""
    from .talk import ClaudeAuthor, StandInAuthor
    if model == "stand-in":
        return StandInMind(), StandInAuthor(), "STAND-IN"
    prices, room = prices_for(world, model), reply_room(world)
    return ClaudeMind(model, prices, max_tokens=room), ClaudeAuthor(model, prices, max_tokens=room), standing_part()


def run_with_mind(eng, until: int, mind, standing: str, author=None) -> dict:
    """Run the world to `until`, sending every decision a person with an outside mind owes to `mind`, and every reply
    owed to them by someone they speak to, to `author` (lw/talk.py). Each answer is logged, then handed to the
    referee. Stops, and says why, if the mind or the author cannot be reached or cannot be read."""
    calls, spent, usage = 0, 0.0, {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}
    stopped = None
    while True:
        status = eng.run_until(until)
        if getattr(eng, "asks_gus", None):       # the edges (job 12): the run stops and asks Gus
            stopped = eng.asks_gus
            break
        if status != "waiting":
            break
        for aid in sorted(eng.pending):
            req = eng.pending[aid]
            if aid.startswith("author:"):            # someone he spoke to answers, in words the author writes
                if author is None:
                    stopped = "someone was spoken to, and no author was given to write their reply"
                    break
                try:
                    out = author.write(req)
                except MindUnavailable as e:
                    stopped = str(e)
                    break
                calls += 1
                spent += out["cost_usd"]
                for k in usage:
                    usage[k] += out["usage"].get(k, 0)
                eng.submit_reply(aid, out)
                continue
            try:
                reply = mind.decide(standing, req)
            except MindUnavailable as e:
                stopped = str(e)
                eng.note(req["t"], "mind_unavailable", eng.agents[aid], {"why": stopped[:300]})
                break
            calls += 1
            spent += reply["cost_usd"]
            if reply.get("unreadable"):                  # the rules do not decide for him: the run stops and says why
                stopped = "the mind's reply could not be read: " + reply["unreadable"][:200]
            for k in usage:
                usage[k] += reply["usage"].get(k, 0)
            eng.note(req["t"], "mind_choice", eng.agents[aid], {
                "thought": reply["thought"], "intents": reply["intents"], "model": reply["model"],
                "usage": reply["usage"], "cost_usd": reply["cost_usd"],
                **({"stop_reason": reply["stop_reason"]} if reply.get("stop_reason") else {}),
                **({"unreadable": reply["unreadable"]} if reply.get("unreadable") else {})})
            if stopped:
                break
            eng.submit(aid, reply["intents"])
        if stopped:
            break
    eng.flush()
    return {"calls": calls, "cost_usd": round(spent, 4), "usage": usage, "stopped": stopped, "t": eng.t}
