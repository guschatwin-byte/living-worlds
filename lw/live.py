"""Live calls (ledger job 60; Gus, 20 December 2026, 21:45 to 21:55, in a project chat).

His words: "I am dictating what actions the 1927 gus takes and then we see how the simulation evolves around him, based
on the decisions i make. We can run the exercise of allowing 1927 Gus to make a decision as well, but we hold it back
until i have made my own decision. The plan being, that over time my answer and the 1927 gus would get more alike
until i decide that they are close enough that i can leave 1927 Gus to act without my interruption"; then "the calls
should land throughout the day as they happen. This should go live as of now".

So his day is no longer played in one go at night. It is played through the day, an hour or so at a time
(`tools/live.py`), and at a turning point the world stops and asks Gus:

1. His mind decides as it always does (the same call, shown only what he can see: standing rule 4). That answer is
   **sealed**: kept, and shown to nobody yet.
2. If the choice is a turning point (`weigh`) and a call is due (`due`), his mind is asked once more to put the moment
   in plain words and to set out two other ways he might honestly have gone, one more careful and one bolder. The
   three ways go to Gus as a call, in an order that does not give his own away.
3. Gus taps one, or says it his own way. What he chose is what 1927 Gus intends; the referee still decides what
   happens (standing rule 3). If Gus has not answered when the wait runs out, the sealed answer goes through.
4. The choice is logged as every choice is (`mind_choice`), with what the call settled beside it (`call`): who
   decided, whether it was what he would have done anyway, and his own sealed answer when it was not. So his choices
   are kept in the log (Gus, 6 December), and how often the two agree, area by area, is counted from the log.

Between calls 1927 Gus decides for himself, as before: Gus chose three taps a day (20 December), and a day holds
dozens of choices.

Nothing here reads a clock or throws dice (standing rule 6). What depends on Gus's own clock (whether the wait has
run out, how far the world is behind) is handed in by the tool. A live day is played again from its tape at each
step, the choices and words so far handed back in order, which by rule 6 is the same day to the last event.
"""
from __future__ import annotations

import hashlib
import json

from .clock import DAY, fmt, minute_from

GUS = "gus-1927"
KEYS = ("own", "safer", "bolder")
NERVE = {"own": 0, "safer": 1, "bolder": -1}      # +1: he was bolder than Gus; -1: he was more careful than Gus

WAYS_ASK = (
    "Below is a moment of your day, exactly as you were shown it, and what you have decided to do. Before you act, "
    "set the moment down plainly, and set out two other ways you might honestly have gone: one more careful than "
    "what you decided, one bolder. Each must be something you could really do here and now, with only the ids you "
    "are shown, and each must be a different course, not the same one in other words.\n"
    "Answer with JSON only, in this shape: {\"title\": \"six words or fewer naming the moment\", "
    "\"situation\": \"two or three plain sentences, written as 'you', of where you are, what state you are in and "
    "what is in front of you; only what you can see and know at this moment\", "
    "\"own\": \"what you decided, in one plain sentence that begins with a verb\", "
    "\"safer\": {\"say\": \"the more careful way, in one plain sentence that begins with a verb\", \"thought\": \"a "
    "sentence of what would be going through your mind\", \"intents\": [ ...one to four steps... ]}, "
    "\"bolder\": {\"say\": \"...\", \"thought\": \"...\", \"intents\": [ ... ]}}.\n"
    "Plain modern words in title, situation and each 'say': no ids, no prices that are not in front of you.\n\n")

TOLD_ASK = (
    "Below is a moment of your day, exactly as you were shown it, and what you have now made up your mind to do, in "
    "your own words. Do that, as far as it can be done here and now: turn it into steps of the forms listed under "
    "'intents', with only the ids you are shown. Do not water it down, and do not add caution it does not have.\n"
    "Answer with JSON only, in this shape: {\"thought\": \"a sentence or two of what is going through your mind as "
    "you do it\", \"intents\": [ ...one to four steps... ], \"same\": true or false}. "
    "'same' is true only if this comes to the same course as what you were about to do before.\n\n")


def read_ways(text: str) -> dict:
    """The moment and the two other ways, from the mind's reply. Raises ValueError if any part is missing."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON in the reply")
    raw = json.loads(text[start:end + 1])
    out = {"title": str(raw.get("title", "")).strip()[:80], "situation": str(raw.get("situation", "")).strip()[:900],
           "own": str(raw.get("own", "")).strip()[:300]}
    if not out["situation"] or not out["own"]:
        raise ValueError("the moment or his own way is not set down")
    for k in ("safer", "bolder"):
        way = raw.get(k)
        intents = way.get("intents") if isinstance(way, dict) else None
        if not isinstance(intents, list) or not intents or not all(isinstance(i, dict) and "do" in i for i in intents):
            raise ValueError(f"the {k} way has no steps")
        if not str(way.get("say", "")).strip():
            raise ValueError(f"the {k} way is not put in words")
        out[k] = {"say": str(way["say"]).strip()[:300], "thought": str(way.get("thought", ""))[:1000], "intents": intents[:4]}
    return out


def weigh(world, request: dict, reply: dict) -> dict | None:
    """The turning point in a choice, if it is one: its area and how much it weighs. From the pack's `live.weights`;
    standing about for a long while in the daytime is one too (Gus on 1927 Gus waiting at doors)."""
    weights, t = world.c["live.weights"], request["t"]
    best = None
    for i in reply.get("intents", ()):
        do = str(i.get("do", "")).strip().lower()
        row = weights.get(do)
        if do == "idle":
            lo, hi = world.c["live.day_hours"]
            until = minute_from(i.get("until"), t)
            if until is not None and until - t >= world.number("live.long_wait_minutes") and lo * 60 <= t % DAY < hi * 60:
                row = ("waiting", world.number("live.call_weight"))
        if row and (best is None or row[1] > best["weight"]):
            best = {"area": row[0], "weight": row[1], "do": do}
    if request.get("come_to_you") and (best is None or best["weight"] < world.number("live.call_weight")):
        best = {"area": "people", "weight": world.number("live.call_weight"), "do": "answer"}     # someone has come up to him
    return best if best and best["weight"] >= world.number("live.call_weight") else None


def due(world, point: dict, t: int, today: list[dict], left_to_him=()) -> bool:
    """Whether a turning point is put to Gus: not in an area he has left to 1927 Gus, no more than the day's calls,
    not too soon after the last, and the areas spread over the day."""
    if point["area"] in left_to_him or len(today) >= world.number("live.calls_a_day"):
        return False
    if today and t - max(c["t"] for c in today) < world.number("live.gap_minutes"):
        return False
    return sum(1 for c in today if c["area"] == point["area"]) < world.number("live.same_area_a_day")


def order(call_id: str) -> list[str]:
    """The order the three ways are shown in: fixed by the call's name, so it says nothing of which is his."""
    return sorted(KEYS, key=lambda k: hashlib.sha256(f"{call_id}:{k}".encode()).hexdigest())


class Desk:
    """Settles each of his choices in a live run: lets it through, opens a call, or closes one with Gus's answer.

    What the tool hands in: `open`, the call opened at an earlier step and not yet closed (with his sealed answer and
    the three ways); `answer`, Gus's answer to it if he has given one ({"pick": 0, 1 or 2 in the order shown} or
    {"words": his own}); `expired`, whether the wait for it has run out; `now_t`, the world's minute that matches
    Gus's clock now; `left_to_him`, the areas Gus has left to 1927 Gus. What it hands back: `opened`, a call to put
    to Gus (the run then waits); `closed`, the calls settled in this run; `today`, the day's calls so far."""

    def __init__(self, world, day: int, open: dict | None = None, answer: dict | None = None, expired: bool = False,
                 now_t: int | None = None, left_to_him=(), run: str = ""):
        self.world, self.day = world, day
        self.run = run                                  # which run of the world this is: names its calls apart from the rehearsal's
        self.open, self.answer, self.expired = open, answer, expired
        self.now_t, self.left = now_t, tuple(left_to_him)
        self.opened, self.closed, self.today = None, [], []

    def held(self, request: dict) -> dict | None:
        """His sealed answer, if this is the moment a call was opened at: his mind is not asked twice."""
        if self.open and self.open["t"] == request["t"]:
            return dict(self.open["sealed"])
        return None

    def settle(self, request: dict, reply: dict, mind, standing: str) -> dict | None:
        t = request["t"]
        if reply.get("replayed"):                                    # settled at an earlier step: only counted
            if reply.get("call"):
                self.today.append({"t": t, "area": reply["call"]["area"]})
            return reply
        if self.open and self.open["t"] == t:
            return self._close(request, reply, mind, standing)
        point = weigh(self.world, request, reply)
        if not point or not due(self.world, point, t, self.today, self.left):
            return reply
        if self.now_t is not None and self.now_t - t > self.world.number("live.wait_minutes"):
            return reply                                             # the world is too far behind Gus's clock to wait
        from .mind import Unreadable
        try:
            ways = mind.ways(standing, request, reply)
        except Unreadable:
            return reply                                             # no call can be made of it: he goes on, the world does not stall
        n = len(self.today) + 1
        call_id = (self.run + "-" if self.run else "") + f"d{self.day:02d}-{n}"
        you = request["you"]
        self.opened = {
            "id": call_id, "day": self.day, "n": n, "t": t, "clock": fmt(t), "area": point["area"], "do": point["do"],
            "title": ways["title"], "situation": ways["situation"],
            "place": request["here"]["name"], "place_type": request["here"]["type"],
            "state": {"purse": you.get("purse"), "hunger": you.get("hunger"), "tiredness": you.get("tiredness"),
                      **({"bed": you["bed"]} if you.get("bed") else {})},
            "sealed": {k: reply[k] for k in ("thought", "intents", "model", "usage", "cost_usd", "stop_reason") if k in reply},
            "ways": {"own": {"say": ways["own"], "thought": reply["thought"], "intents": reply["intents"]},
                     "safer": ways["safer"], "bolder": ways["bolder"]},
            "order": order(call_id), "cost_usd": ways.get("cost_usd", 0.0)}
        return None

    def _close(self, request: dict, sealed: dict, mind, standing: str) -> dict | None:
        c, a = self.open, self.answer
        spent = c.get("cost_usd", 0.0)
        own = {"thought": sealed["thought"], "intents": sealed["intents"]}
        told = None
        if a and a.get("words"):
            from .mind import Unreadable
            try:
                told = mind.told(standing, request, str(a["words"])[:2000], sealed)
            except Unreadable:
                if not self.expired:
                    raise                                            # asked again at the next step, until the wait runs out
        if told:
            spent += told.get("cost_usd", 0.0)
            reply = {**sealed, "thought": told["thought"], "intents": told["intents"]}
            rec = {"by": "gus", "how": "his own words", "pick": None, "same": bool(told.get("same")), "nerve": None}
        elif a and a.get("words"):                                   # his words never came out as steps, and the wait is over
            reply = dict(sealed)
            rec = {"by": "him", "how": "Gus's words could not be turned into steps", "pick": "own", "same": None, "nerve": None}
        elif a and a.get("pick") is not None and 0 <= int(a["pick"]) < len(c["order"]):
            key = c["order"][int(a["pick"])]
            way = c["ways"][key]
            reply = {**sealed, "thought": way["thought"], "intents": way["intents"]}
            rec = {"by": "gus", "how": "a tap", "pick": key, "same": key == "own", "nerve": NERVE[key]}
        elif self.expired:
            reply = dict(sealed)
            rec = {"by": "him", "how": "no answer in time", "pick": "own", "same": None, "nerve": None}
        else:
            return None                                              # still waiting for Gus
        call = {"id": c["id"], "area": c["area"], **rec, "cost_usd": round(spent, 6),
                **({} if rec["same"] or rec["by"] == "him" else {"own": own})}
        reply["call"] = call
        self.closed.append({**c, "result": rec, **({"words": str(a["words"])[:2000]} if a and a.get("words") else {})})
        self.today.append({"t": c["t"], "area": c["area"]})
        self.open = self.answer = None
        return reply


class Then:
    """A mind that hands back the tape's choices in order, then asks the real one (a live day picked up mid-way)."""

    def __init__(self, replay_mind, real):
        self.replay, self.real = replay_mind, real

    def decide(self, standing: str, request: dict) -> dict:
        if self.replay.left:
            return self.replay.decide(standing, request)
        return self.real.decide(standing, request)

    def ways(self, standing, request, reply):
        return self.real.ways(standing, request, reply)

    def told(self, standing, request, words, reply):
        return self.real.told(standing, request, words, reply)


class ThenAuthor:
    """The same for the words of those he speaks to."""

    def __init__(self, replay_author, real, mind=None):
        self.replay, self.real, self.mind = replay_author, real, mind

    def write(self, req: dict) -> dict:
        if self.replay.left:
            return self.replay.write(req)
        return self.real.write(req)

    @property
    def weighs(self) -> bool:
        """Whether his words are weighed (lw/words.py): as the day was begun while the tape lasts, then as the real author does."""
        return self.replay.weighs if self.replay.left else bool(getattr(self.real, "weighs", False))

    def weigh(self, req: dict) -> dict:
        if self.replay.left:
            return self.replay.weigh(req)
        return self.real.weigh(req)

    def think(self, req: dict) -> dict:
        """The same for the people around him (lw/circle.py). With choices of his still on the tape and no thought there,
        the day was begun before there was a circle: it is played on as it was begun."""
        if self.replay.left or (self.mind is not None and self.mind.replay.left):
            return self.replay.think(req)
        return self.real.think(req)


def tape_of(store, t0: int, t1: int, gus: str = GUS) -> list[dict]:
    """The day's tape so far, from the log: his choices and the words said to him, in order, as the events hold them.
    A choice that could not be read is left off (the run stopped there, and the next step asks again)."""
    out = []
    for seq, t, kind, actor, place, data in store.db.execute(
            "SELECT seq, t, kind, actor, place, data FROM event WHERE t >= ? AND t < ? AND kind IN "
            "('mind_choice', 'replied', 'no_reply', 'circle_thought', 'words_weighed') ORDER BY seq", (t0, t1)):
        d = json.loads(data)
        if kind == "mind_choice" and (actor != gus or d.get("unreadable")):
            continue
        if kind != "mind_choice" and d.get("to") != gus:
            continue
        out.append({"seq": seq, "t": t, "kind": kind, "actor": actor, "place": place, "data": d})
    return out


def score(calls: list[dict], last: int = 10) -> dict:
    """How often 1927 Gus's sealed answer was what Gus chose, area by area, over the last few calls Gus answered.
    A call that went through unanswered says nothing either way and is not counted."""
    out: dict[str, dict] = {}
    for c in calls:
        r = c.get("result") or {}
        if r.get("by") != "gus":
            continue
        out.setdefault(c["area"], []).append(bool(r.get("same")))
    return {area: {"same": sum(v[-last:]), "of": len(v[-last:])} for area, v in sorted(out.items())}


LEARNT_TOP = ("# Moments from your own days here where you went another way than your first thought\n\n"
              "Each of these happened to you. They are not rules. They show how you really decide when it counts: "
              "let them tell on how you choose now.\n")


def learnt(calls: list[dict], kept: int) -> str:
    """What his mind is given of the calls Gus settled differently from his sealed answer (the last `kept`): the
    moment as it was put, his first thought, and what he did. All of it is his own days (standing rule 4). Empty
    if there are none."""
    rows = []
    for c in calls:
        r = c.get("result") or {}
        if r.get("by") != "gus" or r.get("same"):
            continue
        did = c["words"] if c.get("words") else c["ways"][r["pick"]]["say"]
        rows.append(f"- {c['clock']}, {c['place']}. {c['situation']} Your first thought: {c['ways']['own']['say']} "
                    f"What you did: {did}")
    return (LEARNT_TOP + "\n" + "\n".join(rows[-kept:]) + "\n") if rows else ""


PICTURED_TOP = ("# Moments you were asked to picture before you came, and what you said you would do\n\n"
                "None of these has happened to you here, and you have not met the people in them. They are not rules. "
                "They show how you really decide when it counts: let them tell on how you choose.\n")


def pictured(calls: list[dict], kept: int, places: dict[str, str], people: dict[str, str]) -> str:
    """The rehearsal's settled moments, for the man who arrives afresh (ledger job 62). What Gus taught him goes with
    him; the world he learnt it in does not (standing rule 4): the day and the place are left off, and every name of a
    place or a person he dealt with is put as what it is ("the bookseller's", "the barman"). `places` is each place's
    name and kind; `people` each person's name and what they do. The last `kept` moments that Gus settled otherwise
    than his first thought. Empty if there are none."""
    import re
    rows = []
    for c in calls:
        r = c.get("result") or {}
        if r.get("by") != "gus" or r.get("same"):
            continue
        did = c["words"] if c.get("words") else c["ways"][r["pick"]]["say"]
        rows.append(f"- {c['situation']} Your first thought: {c['ways']['own']['say']} What you said you would do: {did}")
    if not rows:
        return ""
    swaps: dict[str, str] = {}
    alone = set()                                       # a first name or a surname by itself
    for name, kind in places.items():
        said = "the " + kind.replace("_", " ")
        for form in {name, name.replace(" (placeholder)", ""), name.split(",")[0], name.split(" (")[0]}:
            if len(form) > 4:
                swaps.setdefault(form, said)
    for name, does in people.items():
        said = "the " + does.split(" at ")[0]
        parts = name.split()
        for form in {name, f"{parts[0]} {parts[-1]}", *(f"{t} {parts[-1]}" for t in ("Mr", "Mrs", "Miss")), parts[0], parts[-1]}:
            swaps[form] = said
        alone |= {parts[0], parts[-1]}
    pat = re.compile(r"(?<!\w)(?:the |The )?(" + "|".join(re.escape(k) for k in sorted(swaps, key=len, reverse=True)) + r")(?!\w)")

    def put(m):
        before = m.string[:m.start()].rstrip()
        at_start = not before or before[-1] in ".:!?-"
        word = re.search(r"(\S+)$", before)
        if m.group(1) in alone and not at_start and word and word.group(1)[0].isupper() \
                and before[:word.start()].rstrip()[-1:] not in ("", ".", ":", "!", "?", "-"):
            return m.group(0)                           # part of a longer name: "Savoy Hill" is no Mr Hill
        said = swaps[m.group(1)]
        return said[0].upper() + said[1:] if at_start else said
    return PICTURED_TOP + "\n" + "\n".join(pat.sub(put, x).replace("s's ", "s' ") for x in rows[-kept:]) + "\n"
