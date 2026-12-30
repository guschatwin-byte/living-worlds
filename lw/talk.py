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
    "You write what one person in London says, in a single moment, on a day in the winter of 1926 to 1927. You are given "
    "who they are, their place of work as the world has it ('your_workplace'), the streets they know ('your_patch'), "
    "whom they know ('people_you_know'), what has passed between them and the man speaking to them ('before'), and what "
    "he has just said. Write their reply, in their voice and the speech of their time, class and trade: a sentence to a "
    "few sentences.\n"
    "They are a real person in their own world, not a wall. They know their own workplace: who takes people on, who "
    "works there, what the work is, when it is busy, what the governor is like, the small truths of the trade. They "
    "know their patch: who keeps which shop, where a thing is to be had, who is short of a hand, what goes on in the "
    "street. They know the talk of the day. If he asks something a person in their place would know, they answer it, "
    "with something he can use: a name, a place, an hour, a plain fact. If he is civil and they are the sort, they may "
    "do him a small favour. If they do not know, they say who would. They do not repeat what they have told him before "
    "(it is under 'before'): they add to it, or tell him shortly that they have said so already.\n"
    "What is true already stays true. Never contradict 'your_workplace', 'your_patch' or 'already_true': if "
    "'you_take_people_on_here' is true they are the one who takes people on and never send him to a governor; if it is "
    "false they name whoever 'who_takes_people_on_here' names. Beyond those, you may make up what such a person would "
    "plausibly know in London in 1927: the detail of their own trade and street, a habit of the house, a regular, a "
    "small happening. Keep it ordinary and in period, and of their own world: nothing they could not know, nothing of "
    "the future. People in the public eye, anyone history remembers, may be named, and they may say of them only what "
    "is given to you under 'genuine'; they put no words in such a person's mouth and report no deed of theirs.\n"
    "'genuine', where given, holds true things about their place of work, their patch or their trade, as the records "
    "have them. They know these as they know anything else. Where the talk gives a reason (he asks about the place, "
    "the trade, what is new, who is worth knowing, or he would plainly want to hear it), they tell him one, in their "
    "own words and without changing its facts or adding to them; otherwise they keep to what he asked.\n"
    "Their words do not take a man on for work, and promise no bed, pay or meeting: unless you are given "
    "'what_happens', they offer him no work, no trial and no hour to come back, though they say plainly who does the "
    "taking on, when that person is in, and what is wanted. Where 'what_happens' is given, the world has decided it: the "
    "reply must fit it exactly, giving any hour and pay it names. Where 'their_own_mind' is given, it is what they "
    "privately make of him: speak from it without announcing it. Where 'how_his_words_landed' is given, that is how "
    "what he just said struck them: let it colour the reply.\n"
    "Answer with JSON only: {\"reply\": \"...\", "
    "\"true_now\": [up to three plain statements, each under 25 words, of anything the reply has newly said about "
    "their workplace, their street or a person, written as a fact: these are kept and stay true; an empty list if it "
    "said nothing new], "
    "\"gives\": {\"name\": \"<id from people_you_know, if the reply names that person to him as someone to see>\", "
    "\"place\": \"<id from your_patch, if the reply sends him to that place>\", "
    "\"favour\": \"a_word\" (they will put in a word for him with the person named) or \"something_to_eat\" (a cup "
    "of tea and a bite, there and then), only if the reply offers it}, "
    "\"genuine_told\": [the id of each item of 'genuine' that the reply told him]}. Leave out any part that does not "
    "apply. Use only ids you are given."
)


CIRCLE_BRIEF = (
    "You are one person in London, early in the morning of a day in the winter of 1926 to 1927. You are given who you "
    "are, what has happened to you lately, whom you know, and what has passed between you and a man you have had "
    "dealings with. You have your work, your people and your own worries, and he is one of the people in your life now.\n"
    "Say what you make of him, and what you mean to do about him today. People act on those they know, for their own "
    "reasons: they are short of a hand and think of him; they want something fetched, carried, written or found out; "
    "they have heard of something that would suit him, or of something he ought to know; they are curious about him; "
    "they like him and would see him fed; he has tired them out and they mean to say so; they would warn a friend off "
    "him, or put in a word. Act from your own character and your own interest. A day on which you do nothing about "
    "him is common, and if you truly have no reason you choose 'nothing'. But if you have seen him several times and "
    "have done nothing yet, something has usually come to mind by now: look at 'days_since_you_did_anything_about_him' "
    "and 'reasons_you_might_have' and choose the way a person like you really would.\n"
    "What you say to him may tell him something he does not know: a name from 'people_you_know', a place you know, a "
    "plain fact of your own trade or street. Keep it ordinary, in period and true to what you are shown. You know "
    "nothing of the future. Choose one of the 'ways', with only the ids you are given. Words you mean to say to him are "
    "in the speech of your time, class and trade, one to three sentences. They promise him no bed, pay or meeting, and "
    "no work unless the way you choose is 'offer_him_work'.\n"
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
    from .brainslot import _word, as_seen          # the author sees no "(placeholder)" either (job 25)
    knows = {}
    if "people.patch_minutes" in w.c:              # what they know and can give (lw/people.py, job 72)
        from . import people
        place = people.workplace(eng, b, t)
        knows = {**({"your_workplace": place} if place else {}), "your_patch": people.patch(eng, b),
                 "people_you_know": people.acquaintance(eng, b, a),
                 **({"already_true": true} if (true := people.already_true(eng, b)) else {}),
                 "how_you_stand_with_him": _word(eng.regard(b.id, a.id), [
                     "you have taken against him", "you do not think much of him", "you have nothing against him",
                     "you think well of him", "you think the world of him"]),
                 "times_he_has_spoken_to_you_today": sum(1 for x in eng.talks.get(pair, []) if x["by"] == a.id and x["t"] // 1440 == t // 1440)}
        from .finds import genuine_for
        if (genuine := genuine_for(eng, b, t, a)):
            knows["genuine"] = genuine
    return as_seen({"t": t, "speaker": a.id, "listener": b.id, "listener_is": who(eng, b, t), **knows,
                    "before": before, "said_to_them": said[:600], **({"their_own_mind": own} if own else {})})


class StandInAuthor:
    """For tests: no key, no cost. A plain reply, and a different one if they have talked before."""

    model = "stand-in"

    def write(self, req: dict) -> dict:
        return {"reply": "You again." if req["before"] else "Evening.", "model": self.model,
                "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}

    weighs = True

    def weigh(self, req: dict) -> dict:
        """How his words land (lw/words.py): the stand-in finds them fair, which changes nothing."""
        return {"lands": "fairly", "why": "", "model": self.model,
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
            k: req[k] for k in ("listener_is", "your_workplace", "your_patch", "people_you_know", "already_true", "genuine",
                                "how_you_stand_with_him", "times_he_has_spoken_to_you_today", "before", "said_to_them",
                                "how_his_words_landed", "what_happens", "their_own_mind") if k in req})
        try:
            s, e = text.find("{"), text.rfind("}")
            out = json.loads(text[s:e + 1])
            reply = str(out["reply"])[:1200]
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            return {"reply": None, "model": self.model, "usage": usage, "cost_usd": cost(usage, self.prices),
                    "unreadable": text[:300], "stop_reason": stop}
        return {"reply": reply, "model": self.model, "usage": usage, "cost_usd": cost(usage, self.prices),
                **({"true_now": out["true_now"]} if isinstance(out.get("true_now"), list) and out["true_now"] else {}),
                **({"gives": out["gives"]} if isinstance(out.get("gives"), dict) and out["gives"] else {}),
                **({"genuine_told": out["genuine_told"]} if isinstance(out.get("genuine_told"), list) and out["genuine_told"] else {})}

    weighs = True

    def weigh(self, req: dict) -> dict:
        """How what he said or wrote lands with whoever it is meant for (lw/words.py, job 73). An answer that cannot be
        read is 'fairly': the world does not stop for it, and the dice are thrown as they would have been."""
        from .mind import cost
        from .words import BRIEF, read
        text, _stop, usage = self._call(BRIEF, {k: v for k, v in req.items() if k not in ("t", "speaker", "listener", "place")})
        return {**read(text), "model": self.model, "usage": usage, "cost_usd": cost(usage, self.prices)}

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
