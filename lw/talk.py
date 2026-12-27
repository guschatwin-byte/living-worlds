"""Talk (ledger job 9; Gus's decisions of 6 December 2026).

Gus: 1927 Gus "talks only to the people he deals with", and for the people he meets, "Dice decide who a person is; the
model writes their words only when 1927 Gus meets them, marked invented, then fixed. Rule 2 holds."

How it runs:

1. His mind says something to someone in the same place (`{"do": "talk", "to": id, "say": "..."}`). The referee checks
   they are there and awake.
2. The clock stops, as it does for his own mind, and the author is asked for the other person's reply. The author is
   told only who that person is (what the dice and the pack made of them: name, trade, character, what they are
   doing), what has passed between the two of them before, and what was just said to them. It invents nothing
   about the world beyond their words.
3. The reply goes into the log, marked invented, and is never written again (Gus: "then fixed"): the next time the two
   talk, the author is shown what was said before and goes on from it.
4. Talking makes them acquainted: next time he sees them, he knows their name, and he can ask them to meet
   (`arrange`). Whether they agree is the referee's, from their character and seeded dice, never the author's
   (standing rule 3); what he agrees to then becomes a promise, which the engine carries out for them as it does
   every promise (a person tries to keep their word; work comes first). The author's words promise nothing.

Rule 2 holds: a real public figure, or anyone alive today, is given no words at all. Nobody in the world is either
yet; the guard is here for when they are.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .character import MONTH_NAMES, in_words as character_words
from .clock import fmt

AUTHOR_BRIEF = (
    "You write what one person in London says, in a single moment, on a day between 31 December 1926 and the end of "
    "January 1927. You are given who they are (as the simulation made them: everything beyond a name, trade and "
    "address read from the 1927 directory is invented), what has passed between them and the man speaking to them, "
    "and what he has just said. Write only their reply, in their voice and the speech of their time, class and trade: "
    "a sentence to a few sentences. They know nothing of the future and nothing they could not know. Do not make up "
    "events, places or people beyond the reply itself. They make no promise in words: if he asks to meet, they may "
    "say they would like to, or they will see; whether they come is decided elsewhere. Nor do their words take a man on "
    "for work: unless you are given 'what_happens', they offer him no work, no trial, no meal for work and no hour to "
    "come back, though they may say who takes people on there. Where 'what_happens' is given, the world has decided "
    "it: their reply must fit it exactly, giving any hour and pay it names, and add nothing to it. Where "
    "'their_own_mind' is given, it is what they privately make of him: speak from it, as people do, without announcing "
    "it. They may name someone from their 'people_you_know', as given there and no further, if they would; they name "
    "nobody else.\n"
    "Answer with JSON only: {\"reply\": \"...\"}."
)


CIRCLE_BRIEF = (
    "You are one person in London, early in the morning of a day between 31 December 1926 and the spring of 1927. You are "
    "given who you are (as the simulation made you: everything beyond a name, trade and address read from the 1927 "
    "directory is invented), what has happened to you lately, whom you know, and what has passed between you and a man you "
    "have had some dealings with. He is a small part of your life. You have your work, your people and your own worries.\n"
    "Say what you make of him now, and what, if anything, you mean to do about him today. On most days most people do "
    "nothing about someone like him, and then you say nothing. But people do act: they take to a man or against him, see "
    "what he might do for them, put in a word, pass on what they know, warn him, want a favour, hold a grudge, keep out of "
    "his way. Act from your own character and your own interest, never to help his story along. Nothing you do is big: it "
    "is what an ordinary person would do on an ordinary day.\n"
    "You know nothing of the future and nothing you are not shown. Make up no event, place or person. Choose one of the "
    "'ways', with only the ids you are given. Words you mean to say to him are in the speech of your time, class and "
    "trade, one to three sentences, and promise him no work, bed, pay or meeting.\n"
    "Answer with JSON only: {\"view\": \"one or two sentences, in your own voice, on what you make of him\", \"feeling\": "
    "\"warmer\" | \"same\" | \"cooler\", \"today\": {\"do\": \"...\", and what that way asks for}}."
)


def no_words(b) -> bool:
    """Rule 2: a real public figure, or anyone alive today, is given no words."""
    return bool(getattr(b, "public_figure", False) or getattr(b, "alive_today", False))


def who(eng, b, t: int) -> dict:
    """The listener, as the dice and the pack made them, for the author."""
    w = eng.world
    out = {"name": b.name, "sex": b.sex, "age": b.age, "trade": (b.job or "out of work").replace("_", " "),
           "works_at": w.premises[b.employer].name if b.employer else None,
           "where_now": w.premises[b.loc].name, "doing_now": b.act.get("kind", ""),
           "real": bool(b.named_in), "clock": fmt(t)}
    if b.leanings:
        out["character"] = character_words(b)
    if b.birthday:                                   # they know their birthday; nobody in 1927 thinks about their sign
        out["birthday"] = f"{b.birthday[1]} {MONTH_NAMES[b.birthday[0] - 1]}"
    if b.household:
        out["home_life"] = b.household.get("kind")
    return out


def request(eng, a, b, said: str, t: int) -> dict:
    """What the author is shown for one reply."""
    w = eng.world
    pair = tuple(sorted((a.id, b.id)))
    before = [{"who": "they" if x["by"] == b.id else "he", "said": x["words"], "clock": fmt(x["t"])}
              for x in eng.talks.get(pair, [])[-12:]]
    from .circle import own_mind
    own = own_mind(eng, b, a) if a.mind == "external" else {}
    from .brainslot import as_seen                 # the author sees no "(placeholder)" either (job 25)
    return as_seen({"t": t, "speaker": a.id, "listener": b.id, "listener_is": who(eng, b, t),
                    "before": before, "said_to_them": said[:600], **({"their_own_mind": own} if own else {})})


class StandInAuthor:
    """For tests: no key, no cost. A plain reply, and a different one if they have talked before."""

    model = "stand-in"

    def write(self, req: dict) -> dict:
        return {"reply": "You again." if req["before"] else "Evening.", "model": self.model,
                "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}

    def think(self, req: dict) -> dict:
        """Someone around him (lw/circle.py): a different one of the ways open to them each day, so that all are tried."""
        ways, n = req["ways"], sum(map(ord, req["person"])) + req["t"] // 1440
        way = ways[n % len(ways)]
        met, known = way.get("where_you_have_met"), req["people_you_know"]
        return {"view": "He seems decent enough.", "feeling": ("same", "warmer", "cooler")[n % 3], "model": self.model,
                "today": {"do": way["do"], "say": "There you are. I wanted a word.", "say_if_not": "I asked. No luck.",
                          **({"at": met[-1]["id"]} if met else {}), **({"with": known[0]["id"]} if known else {})},
                "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}


class ClaudeAuthor:
    """The Claude API as author, and as the minds of the people around him, with each brief cached."""

    def __init__(self, model: str, prices: dict, key: str | None = None, max_tokens: int = 4000):
        from .mind import KEY_ENV, MindUnavailable
        self.model, self.prices, self.max_tokens = model, prices, max_tokens
        self.key = key or os.environ.get(KEY_ENV)
        if not self.key:
            raise MindUnavailable(f"no key: {KEY_ENV} is set only in Gus's Living Worlds cloud environment")

    def _call(self, brief: str, content: dict) -> tuple[str, str, dict]:
        from .mind import API, MindUnavailable
        body = {"model": self.model, "max_tokens": self.max_tokens,
                "system": [{"type": "text", "text": brief, "cache_control": {"type": "ephemeral"}}],
                "messages": [{"role": "user", "content": json.dumps(content, ensure_ascii=False)}]}
        r = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
            "x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=120) as f:
                resp = json.load(f)
        except urllib.error.HTTPError as e:
            raise MindUnavailable(f"the API refused the author's call ({e.code}): {e.read()[:300]!r}") from None
        except urllib.error.URLError as e:
            raise MindUnavailable(f"the API could not be reached: {e.reason}") from None
        text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
        u = resp.get("usage", {})
        usage = {"in": u.get("input_tokens", 0), "out": u.get("output_tokens", 0),
                 "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
        return text, resp.get("stop_reason", ""), usage

    def write(self, req: dict) -> dict:
        from .mind import cost
        text, stop, usage = self._call(AUTHOR_BRIEF, {
            k: req[k] for k in ("listener_is", "before", "said_to_them", "what_happens", "their_own_mind") if k in req})
        try:
            s, e = text.find("{"), text.rfind("}")
            out = json.loads(text[s:e + 1])
            reply = str(out["reply"])[:1200]
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            return {"reply": None, "model": self.model, "usage": usage, "cost_usd": cost(usage, self.prices),
                    "unreadable": text[:300], "stop_reason": stop}
        return {"reply": reply, "model": self.model, "usage": usage, "cost_usd": cost(usage, self.prices)}

    def think(self, req: dict) -> dict:
        """What one of the people around him makes of him today (lw/circle.py). A reply that cannot be read is a day on
        which they do nothing about him: the world does not stop for it."""
        from .mind import cost
        text, _stop, usage = self._call(CIRCLE_BRIEF, {k: v for k, v in req.items() if k not in ("t", "person")})
        spent = {"model": self.model, "usage": usage, "cost_usd": cost(usage, self.prices)}
        try:
            out = json.loads(text[text.find("{"):text.rfind("}") + 1])
            return {"view": str(out.get("view", "")), "feeling": str(out.get("feeling", "same")),
                    "today": out.get("today") if isinstance(out.get("today"), dict) else {}, **spent}
        except (ValueError, TypeError, AttributeError, json.JSONDecodeError):
            return {"unreadable": text[:300] or "(empty)", **spent}


def heard(eng, a, t: int) -> list[dict]:
    """What has been said to and by this person lately (`talk.heard_minutes` in the pack), for their own mind: they
    heard it."""
    out, back = [], int(eng.world.number("talk.heard_minutes"))
    for pair, lines in eng.talks.items():
        if a.id in pair:
            out += [{"clock": fmt(x["t"]), "who": "you" if x["by"] == a.id else x["name"], "said": x["words"]}
                    for x in lines if t - x["t"] <= back]
    return out[-12:]
