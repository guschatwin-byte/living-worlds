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
    "are shown, and each must be a different course, not the same one in other words. A way must be open as far as you "
    "can see: a place that is open, a thing you can pay for from your purse, a bet only where a man is taking bets, "
    "work only where you have a turn, a person who is here. If you are given 'ways_that_cannot_be_done', those were "
    "tried and cannot be: put different ones in their place.\n"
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


def _sum(text) -> int:
    """A sum of money as his mind is shown it ('7s a week', '8d'), in farthings; nought if it cannot be read."""
    from . import money
    try:
        return money.parse(str(text).split(" a ")[0])
    except (ValueError, TypeError, AttributeError):
        return 0


def weigh(world, request: dict, reply: dict) -> dict | None:
    """The turning point in a choice, if it is one: its area and how much it weighs.

    Gus, 30 December 2026 (ledger job 75): "Call me on stakes, not on the type of step." Until then a call was made
    on the kind of step (any asking for work, any letter, any bet, any bed), so he was called on a shilling bet and on
    the fifth asking at the same door. Now a choice is weighed by what stands to be gained or lost by it, read from
    what his own mind is shown (the pack's `live.stakes`):

    - **money**: the steps would spend a large share of his purse (a bed, a meal, a fare, a bet), or put something in pawn;
    - **work**: they would have him miss a turn he has been agreed; or he asks for work of someone, or writes to a
      place, for the first time (a new door, not the fifth knock at an old one);
    - **wider**: a night away from the district;
    - **people**: someone has come up to him and he must answer.

    Without `live.stakes` in the pack, the old weights by kind of step still hold."""
    cfg = world.c.get("live.stakes")
    if not cfg:
        return _weigh_by_step(world, request, reply)
    t, you = request["t"], request["you"]
    purse = _sum(you.get("purse"))
    prices = {}
    for row in [request["here"], *request.get("nearby", ())]:
        if row.get("id"):
            prices[row["id"]] = {"bed": _sum(row.get("bed")), "meal": _sum((row.get("meal") or {}).get("price"))}
    spoken = {p["id"] for p in you.get("people_you_know", ()) if isinstance(p, dict) and p.get("times_you_have_spoken_to_them")}
    written = {x["to"] for x in you.get("letters", ())}
    turns = [minute_from(str(x["next_turn"]).split(" until ")[0], t) for x in you.get("agreed", ()) if x.get("next_turn")]
    turns = [x for x in turns if x is not None and x > t]
    spend, found, works = 0, [], False

    def add(area: str, do: str, why: str, weight: float = 3) -> None:
        found.append({"area": area, "weight": weight, "do": do, "why": why})

    for i in reply.get("intents", ()):
        do = str(i.get("do", "")).strip().lower()
        if do == "take_bed":
            spend += prices.get(i.get("at"), {}).get("bed", 0)
        elif do == "eat":
            spend += prices.get(i.get("at"), {}).get("meal", 0)
        elif do == "bet":
            stake = _sum(i.get("stake"))
            spend += stake
            if purse and stake >= float(cfg["bet_share"]) * purse:
                add("risk", do, "a bet that is a real share of what he has")
        elif do == "go_beyond":
            fares = [x.get("fare_each_way") for x in request.get("ways_out_of_the_district", ()) if x.get("id") == i.get("by")]
            if i.get("travel") == "fare" and fares:
                spend += 2 * _sum(fares[0])
            until = minute_from(i.get("until"), t)
            if until is not None and until // DAY > t // DAY:
                add("wider", do, "a night away from the district")
        elif do == "pawn":
            add("money", do, "something of his put in pawn")
        elif do == "ask_for_work" and i.get("to") not in spoken:
            add("work", do, "the first time he asks this person for anything")
        elif do == "write_to" and i.get("at") not in written:
            add("work", do, "his first letter to this place")
        elif do == "work":
            works = True
        if do in ("idle", "sleep", "attend", "go_beyond", "drink") and not works:
            until = t + int(float(i.get("minutes", 0))) if do == "drink" else minute_from(i.get("until"), t)
            if until is not None and any(x + int(cfg["turn_grace"]) < until for x in turns):
                add("work", do, "it would have him miss a turn he has been given")
    if purse and spend >= float(cfg["purse_share"]) * purse and spend >= _sum(cfg["least"]):
        add("money", "spend", "it would take a large share of what he has")
    if request.get("come_to_you"):
        add("people", "answer", "someone has come up to him", world.number("live.call_weight"))
    best = max(found, key=lambda x: x["weight"], default=None)
    return best if best and best["weight"] >= world.number("live.call_weight") else None


def _weigh_by_step(world, request: dict, reply: dict) -> dict | None:
    """The weights by kind of step that held until 30 December 2026 (the pack's `live.weights`), for a pack without
    `live.stakes`; standing about for a long while in the daytime was one too."""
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


def possible(eng, a, intents: list, t: int) -> str | None:
    """Whether a way put to Gus could be done as far as anyone could tell beforehand: None if so, else the plain reason.

    Gus, 30 December 2026 (ledger job 75): "Check each option is possible before it reaches me: the bet on day 14 and
    the room on day 15 were both refused." Each step is checked against the world as it stands, in order, following
    him from place to place and counting what he would have spent: is he there, is it open, is anyone taking bets, is
    there a bed free, has he the money, has he a turn agreed. It changes nothing and throws no dice: what the dice
    would decide (whether he is taken on, whether a letter is read) is not looked at, only what would be turned away
    at the door."""
    from . import edge, money
    from .arrival import bed_price, beds_free
    from .hiring import config
    w = eng.world
    loc, purse, now, home, bed_until = a.loc, eng.balance(a.id), t, a.home, a.bed_until

    def name(pid) -> str:
        return w.premises[pid].name.replace(" (placeholder)", "") if pid in w.premises else str(pid)

    for i in intents:
        if not isinstance(i, dict):
            return "a step that is not a step"
        do = str(i.get("do", "")).strip().lower()
        at = i.get("at") or i.get("to") or i.get("by")
        if do in ("move", "eat", "drink", "take_bed", "attend", "buy_paper", "write_to", "pawn", "redeem", "bet", "collect",
                  "buy", "seek_work", "go_beyond") and at not in w.premises:
            return f"there is no such place as {at}"
        until = minute_from(i.get("until"), now) if "until" in i else None
        if do in ("sleep", "idle", "attend", "work", "go_beyond") and (until is None or until <= now):
            return "the hour named has passed or cannot be read"
        if do == "move":
            now += w.walk_minutes(loc, at)
            loc = at
            continue
        if do in ("eat", "drink", "take_bed", "attend", "buy_paper", "pawn", "redeem", "bet", "collect", "buy", "seek_work",
                  "go_beyond") and at != loc:
            return f"he would not be at {name(at)}: he must go there first"
        if do == "eat":
            key = str(i.get("meal", ""))
            if key not in w.c:
                return "no such meal"
            closes = w.closes_at(at, now)
            if at != home and (closes is None or closes < now + 30):
                return f"{name(at)} is shut, or all but shut"
            price = w.amount(key)
            if purse < price:
                return f"he has not the {money.fmt(price)} for it"
            purse -= price
            now += 30
        elif do == "drink":
            if w.premises[at].type != "pub" or w.closes_at(at, now) is None:
                return f"{name(at)} is not an open public house"
            if purse < w.amount("price.pint_mild"):
                return "he has not the price of a pint"
            purse -= w.amount("price.pint_mild")
        elif do == "take_bed":
            if bed_until is None:
                return "he has a home of his own"
            price = bed_price(w, at)
            if price is None:
                return f"no beds are let at {name(at)}"
            if not beds_free(eng, at, now):
                return f"there is no bed free at {name(at)}"
            if purse < price[0]:
                return f"a bed there is {money.fmt(price[0])} and he has {money.fmt(purse)}"
            purse -= price[0]
            home, bed_until = at, now + price[1]
        elif do == "sleep":
            if loc != home or (bed_until is not None and bed_until <= now):
                return "he has no bed there to sleep in"
            now = until
        elif do == "work":
            rec = a.taken_on.get(loc)
            if not (a.employed and loc == a.employer):
                if not rec or not rec.get("next"):
                    return f"he has no turn agreed at {name(loc)}"
                s_, e_ = rec["next"]
                if not (s_ - int(w.number("hire.early_minutes")) <= now < e_):
                    return f"his turn at {name(loc)} is not at that hour"
            now = until
        elif do in ("talk", "ask_for_work", "ask_way"):
            b = eng.agents.get(i.get("to"))
            if b is None or not str(i.get("say") or i.get("for") or "").strip():
                return "nobody of that name, or nothing to say"
            if loc == a.loc and now == t and (b.loc != loc or b.act.get("kind") in ("sleep", "walk", "away")):
                return f"{b.name} is not there to be spoken to"
            if loc != a.loc and b.employer != loc and b.home != loc and b.loc != loc:
                return f"{b.name} is not to be found at {name(loc)}"
            now += int(w.number("talk.minutes"))
        elif do == "buy_paper":
            if not edge.sells_papers(w, at) or not w.is_open(at, now):
                return f"no newspaper is to be had at {name(at)} just then"
            if purse < w.amount("price.newspaper"):
                return "he has not a penny for a paper"
            purse -= w.amount("price.newspaper")
        elif do == "write_to":
            if ("hire." + w.premises[at].type) not in w.c:
                return f"nobody at {name(at)} takes people on"
            gap = int(w.c["edge.letter"]["days_between"])
            if any(x["to"] == at and now // DAY - x["t"] // DAY < gap for x in a.letters):
                return "he has already sent them a letter today"
            cost = w.amount("price.notepaper") + (0 if loc == at else w.amount("price.stamp"))
            if purse < cost:
                return "he has not the price of paper and a stamp"
            purse -= cost
        elif do == "bet":
            cfg = w.c["edge.bet"]
            if w.premises[at].type != "pub" or not w.is_open(at, now):
                return f"{name(at)} is not an open public house"
            if not edge.runner_about(eng, at, now):
                return "nobody there is taking bets today"
            if not int(cfg["from_hour"]) * 60 <= now % DAY < int(cfg["until_hour"]) * 60:
                return "bets are taken before the afternoon's racing only"
            try:
                stake = money.parse(str(i.get("stake")))
            except (ValueError, TypeError):
                stake = 0
            if i.get("on") not in cfg["prices"] or stake <= 0 or stake > money.parse(str(cfg["most"])):
                return "no such bet, or more than the runner will take"
            if purse < stake:
                return "he has not the stake"
            purse -= stake
        elif do == "collect":
            if not any(x["at"] == at and not x["done"] and x["settle"] <= now for x in a.bets):
                return "nothing settled to collect there"
        elif do == "pawn":
            what = str(i.get("what", "")).strip().lower()
            if not edge.is_pawnbroker(w, at) or not w.is_open(at, now):
                return "no pawnbroker open there"
            if what not in a.things or what not in w.c["edge.pawn"]["loans"]:
                return "he has no such thing to pledge"
        elif do == "redeem":
            what = str(i.get("what", "")).strip().lower()
            rec = next((x for x in a.pawned if x["what"] == what and x["at"] == at), None)
            if rec is None or not w.is_open(at, now):
                return "nothing of his is pledged there, or the shop is shut"
            if purse < edge.redeem_price(w, rec, now):
                return "he has not the money to redeem it"
        elif do == "buy":
            what = str(i.get("what", "")).strip().lower()
            if what not in edge.stationer_sells(w, at) or not w.is_open(at, now):
                return "no stationer open there selling that"
            if purse < w.amount("price." + what):
                return f"he has not the price of a {what}"
            purse -= w.amount("price." + what)
        elif do == "attend":
            if w.closes_at(at, now) is None:
                return f"{name(at)} is shut"
            if i.get("what") == "show" and purse < w.amount("price.theatre_gallery"):
                return "he has not the price of a seat"
            now = until
        elif do == "seek_work":
            if w.premises[at].type != "market":
                return "men are called on for work at a market, not there"
        elif do == "go_beyond":
            if w.premises[at].type not in ("gateway", "beyond"):
                return "that is not a way out of the district"
            if i.get("travel") == "fare" and "beyond.fare_each_way" in w.c and purse < 2 * money.parse(str(w.c["beyond.fare_each_way"])):
                return "he has not the fare there and back"
            now = until
        elif do == "idle":
            now = until
        elif do == "arrange":
            b = eng.agents.get(i.get("with"))
            if b is None or b.id not in getattr(eng, "knows", {}).get(a.id, ()) or i.get("at") not in w.premises:
                return "he does not know them, or there is no such house"
        else:
            return f"'{do}' is not something that can be done"
    return None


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
        self.dropped = []                               # calls not made because a way could not be done (job 75)

    def held(self, request: dict) -> dict | None:
        """His sealed answer, if this is the moment a call was opened at: his mind is not asked twice."""
        if self.open and self.open["t"] == request["t"]:
            return dict(self.open["sealed"])
        return None

    def settle(self, request: dict, reply: dict, mind, standing: str, eng=None) -> dict | None:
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
        a = eng.agents.get(request["agent"]) if eng is not None else None
        if a is not None and possible(eng, a, reply["intents"], t):
            return reply                 # what he means to do cannot be done: nothing to put to Gus; he tries, and learns why
        try:
            ways = mind.ways(standing, request, reply)
            spent = ways.get("cost_usd", 0.0)
            if a is not None:            # job 75: each way is checked before it reaches Gus; one more asking if any fails
                bad = {k: why for k in ("safer", "bolder") if (why := possible(eng, a, ways[k]["intents"], t))}
                if bad:
                    ways = mind.ways(standing, {**request, "ways_that_cannot_be_done": {
                        k: {"what": ways[k]["say"], "why_not": why} for k, why in bad.items()}}, reply)
                    spent += ways.get("cost_usd", 0.0)
                    if any(possible(eng, a, ways[k]["intents"], t) for k in ("safer", "bolder")):
                        self.dropped.append({"t": t, "why": "a way put up twice could not be done", "ways": bad})
                        return reply     # still not possible: no call; he goes his own way and the world does not stall
            ways["cost_usd"] = spent
        except Unreadable:
            return reply                                             # no call can be made of it: he goes on, the world does not stall
        n = len(self.today) + 1
        call_id = (self.run + "-" if self.run else "") + f"d{self.day:02d}-{n}"
        you = request["you"]
        self.opened = {
            "id": call_id, "day": self.day, "n": n, "t": t, "clock": fmt(t), "area": point["area"], "do": point["do"],
            **({"stake": point["why"]} if point.get("why") else {}),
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
