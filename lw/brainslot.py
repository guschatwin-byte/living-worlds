"""The slot an AI mind plugs into.

When a person with an external mind needs to decide what to do, the
engine stops the clock and writes a request. The request holds only
what that person could perceive at that moment: where they are, who is
in the room, what is open nearby, what is in their purse. Nothing else
about the world is in it, so a mind cannot use what its character
could not know.

The mind answers with a short list of intents. The engine's referee
then decides what actually happens.
"""
from __future__ import annotations

from .character import in_words as character_words
from .household import in_words as household_words
from .hiring import agreed_words
from .promises import open_words, standing_words
from .record import lately
from . import money
from .clock import DAY, fmt, is_dark

INTENT_GUIDE = [
    {"do": "arrange", "with": "<id of someone you know>", "at": "<id of a public house>", "when": "<minute to meet, or the time as 'clock' gives it>",
     "note": "they may or may not agree; if they do, being in that house at that hour keeps your word"},
    {"do": "move", "to": "<premises id>"},
    {"do": "eat", "at": "<premises id you are in>", "meal": "<price key>"},
    {"do": "drink", "at": "<pub id you are in>", "minutes": 60},
    {"do": "work", "until": "<minute, or the time as 'clock' gives it>",
     "note": "at your own place of work, or where you have been given a turn (see 'agreed'), from just before its hour"},
    {"do": "sleep", "until": "<minute, or the time as 'clock' gives it>"},
    {"do": "idle", "until": "<minute, or the time as 'clock' gives it>", "why": "<a few words>"},
    {"do": "seek_work", "at": "<market id you are in>", "note": "the early-morning call-on for porters at a market"},
    {"do": "ask_for_work", "to": "<id of someone here>", "say": "<what you say to them>",
     "note": "they answer in their own words; whether you are set to work, told to come back, or turned away is the "
             "world's, and only someone who takes people on there can say yes"},
    {"do": "ask_way", "to": "<id of someone here>", "for": "<a kind of place, a trade or a name: pawnbroker, newspaper office, ...>",
     "say": "<what you say to them>",
     "note": "someone of the district may know; what they tell you of, you know from then on (places_you_know)"},
    {"do": "buy_paper", "at": "<id of a newsagent, tobacconist, stationer or station you are in>",
     "note": "a penny; the day's news, the football results when there are any, and who is advertising for a hand"},
    {"do": "write_to", "at": "<id of a place that takes people on>", "say": "<your letter>",
     "note": "paper and an envelope, and a stamp unless you are there to hand it in; you learn how it went only by "
             "calling there and asking for work once it has been read, a day or more later; one letter a day to a place"},
    {"do": "pawn", "at": "<id of a pawnbroker you are in>", "what": "<one of the things on you>",
     "note": "money lent on it now; it is gone until you redeem it, with interest"},
    {"do": "redeem", "at": "<id of the pawnbroker>", "what": "<the thing>"},
    {"do": "buy", "at": "<id of a stationer you are in>", "what": "notebook | pencil",
     "note": "what a stationer has, and its price, is shown under 'here'; it is yours from then on (things)"},
    {"do": "bet", "at": "<id of a public house you are in>", "stake": "<a sum, as 1s or 6d>", "on": "favourite | middling | outsider",
     "note": "only where a man is taking bets (see 'here'); settled in the evening; collect there if it wins"},
    {"do": "collect", "at": "<id of the public house where you placed the bet>"},
    {"do": "talk", "to": "<id of someone here>", "say": "<what you say to them>",
     "note": "they answer in their own words; once you have talked they know you, and you can arrange to meet"},
    {"do": "take_bed", "at": "<id of a lodging house, hotel or rooms you are in>",
     "note": "pay for a bed for the night (rooms: the week); refused if there is no room or you cannot pay"},
    {"do": "attend", "at": "<premises id you are in>", "until": "<minute, or the time as 'clock' gives it>", "what": "church | show | <what is going on here>"},
    {"do": "go_beyond", "by": "<id of a way out you are at>", "until": "<minute to be back, or the time as 'clock' gives it>", "what": "<where and why, a few words>",
     "travel": "walk | fare", "eat": "true if you want a bite at a stall",
     "note": "leave the district for a while; you come back by the same way at that minute; move to the way out first. "
             "Walking is free; a tram, bus or Tube costs the fare each way. A night away means paying for a bed "
             "if you can find one, or sleeping rough"},
]


def _word(value: float, words: list[str]) -> str:
    return words[min(len(words) - 1, int(value // (100 / len(words))))]


def _not_done(eng, a, t: int) -> list[dict]:
    """What he tried today that did not come off, and why, as he would know it (ledger job 65)."""
    w = eng.world
    return [{"tried": x["do"], **({"at": w.premises[x["about"]].name} if x["about"] in w.premises else {}),
             "last_tried": fmt(x["t"]), "times": x["times"], "why": x["why"]}
            for x in a.flags.get("not_done", []) if x["t"] // DAY == t // DAY]


def _way_name(name: str) -> str:
    """A way off the map, as he would put it: the pack calls the gateways the homes of those who live outside."""
    return name.replace("Home beyond the district via ", "Out of the district by ")


def _heard(eng, a, t: int) -> list:
    from .talk import heard
    return heard(eng, a, t) if getattr(eng, "talks", None) else []


def _prices(w, pid: str) -> dict:
    """What a person would see in the window or be told at the door: a meal's price, a bed's."""
    from .arrival import bed_price
    out = {}
    meal = w.type_of(pid).get("meal")
    if meal:
        out["meal"] = {"key": meal, "price": money.fmt(w.amount(meal))}
    bed = bed_price(w, pid)
    if bed:
        out["bed"] = money.fmt(bed[0]) + (" a night" if bed[1] == 1440 else " a week")
    return out


PLACEHOLDER = " (placeholder)"     # the pack's word on a place it invented: nobody in 1927 could see it (job 25)


def as_seen(x):
    """What a mind is shown, with the pack's "(placeholder)" taken off every name in it (ledger job 25; standing rule
    4): a man in 1927 sees "Dining rooms, Bedfordbury" over the door, never the builder's label."""
    if isinstance(x, str):
        return x.replace(PLACEHOLDER, "")
    if isinstance(x, list):
        return [as_seen(v) for v in x]
    if isinstance(x, dict):
        return {k: as_seen(v) for k, v in x.items()}
    return x


def build_request(eng, a, t: int) -> dict:
    """Everything his mind is shown at a choice, as anyone there could see it."""
    return as_seen(_request(eng, a, t))


def _request(eng, a, t: int) -> dict:
    from . import aims, circle, edge, finds, own, person, spine
    w = eng.world
    here = w.premises[a.loc]
    knows = getattr(eng, "knows", {}).get(a.id, set())
    his = a.mind == "external" and "memory.people_shown" in w.c      # his own days, as he would remember them (job 71)
    been = own.visits_today(a, t) if his else {}

    def seen(pid: str) -> dict:
        v = been.get(pid)
        return {"been_here_today": f"{v['times']} time{'s' if v['times'] > 1 else ''}, last at {v['last']}"} if v else {}
    people = []
    beyond_here = here.type in ("gateway", "beyond")        # those "here" are at home beyond the district, out of sight
    for other in eng.agents.values():
        if beyond_here or other.id == a.id or other.loc != a.loc or other.act.get("kind") in ("walk", "sleep"):
            continue
        known = other.id in knows
        people.append({"id": other.id, "known": known,
                       "name": other.name if known else None,
                       "seems": ("a " + (other.job or "man out of work").replace("_", " "))
                       if other.act.get("kind") == "work" else ("a woman" if other.sex == "f" else "a man"),
                       "doing": other.act.get("kind", "")})
    people.sort(key=lambda p: (not p["known"], p["id"]))
    nearby = []
    for pid, p in w.premises.items():
        if pid == a.loc or p.type in ("gateway", "beyond"):        # ways off the map are devices, not places to see
            continue
        walk = w.walk_minutes(a.loc, pid)
        if walk <= 6:
            nearby.append({"id": pid, "name": p.name, "type": p.type, "walk_minutes": walk,
                           "open": w.is_open(pid, t), **_prices(w, pid), **seen(pid),
                           **({"upstairs": True} if p.attrs.get("floor") == "upstairs" else {})})
    nearby.sort(key=lambda n: (n["walk_minutes"], n["id"]))
    fare = money.fmt(money.parse(str(w.c["beyond.fare_each_way"]))) if "beyond.fare_each_way" in w.c else None
    ways_out = sorted(({"id": pid, "name": _way_name(p.name), "walk_minutes": w.walk_minutes(a.loc, pid),
                        **({"fare_each_way": fare} if fare else {})}
                       for pid, p in w.premises.items() if p.type in ("gateway", "beyond")),
                      key=lambda x: (x["walk_minutes"], x["id"]))
    centre_lat, centre_lon = here.lat, here.lon
    going_on = w.going_on(here.id, t)          # only what is under way here and now: never what is to come
    return {
        "agent": a.id,
        "t": t,
        "clock": fmt(t),
        "dark": is_dark(t, centre_lat, centre_lon),
        **({"weather": sky} if (sky := spine.weather_words(w, t)) else {}),
        "you": {
            **({"your_plan": aims.in_words(a, t)} if a.aims else {}),
            **({"birthday": person.words(a), "age": a.age} if a.mind == "external" and a.birthday else {}),
            "hunger": _word(a.hunger, ["full", "comfortable", "peckish", "hungry", "famished"]),
            "tiredness": _word(a.fatigue, ["fresh", "fine", "flagging", "tired", "dead on your feet"]),
            "drink": _word(min(99.0, a.drink * 25), ["clear-headed", "feeling the drink a little", "feeling the drink",
                                                      "the worse for drink"]),
            **({"today_so_far": own.today(eng, a, t), "your_earlier_days_here": own.earlier(eng, a, t)} if his
               else {"lately": lately(a.memory)}),   # their own days, from the log: nobody else's
            **({"household": household_words(a)} if a.household else {}),
            **({"promised": open_words(a, eng), "every_week": standing_words(a, eng)} if (a.promises or a.owes or a.standing) else {}),
            "people_you_know": own.people(eng, a, t) if his else sorted(getattr(eng, "knows", {}).get(a.id, ()))[:12],
            **({"character": character_words(a),
                "wanting": {k: _word(a.wants[k], ["not at all", "a little", "rather", "badly"]) for k in ("company", "amusement", "drink")}}
               if a.leanings else {}),
            "purse": money.fmt(eng.balance(a.id)),
            "home": a.home if a.bed_until is None or a.bed_until > t else None,
            "employer": a.employer, "job": a.job,
            **({"agreed": agreed_words(eng, a, t)} if a.taken_on else {}),
            **({"things": edge.things_words(eng, a, t)} if (a.things or a.pawned) else {}),
            **({"your_diary": edge.diary_words(a)} if a.mind == "external" else {}),
            **({"paper": paper} if (paper := edge.paper_words(eng, a, t)) else {}),
            **({"letters": edge.letter_words(eng, a, t)} if a.letters else {}),
            **({"bets": bets} if (bets := edge.bet_words(eng, a, t)) else {}),
            **({"did_not_come_off": failed} if (failed := _not_done(eng, a, t)) else {}),
            **({"places_you_know": known} if (known := edge.known_words(eng, a, t)) else {}),
            **({"what_you_have_found_out": got} if his and (got := finds.his(eng, a)) else {}),
            **({"bed": ("paid for until " + fmt(a.bed_until)) if a.bed_until > t else "none for tonight"}
               if a.bed_until is not None else {}),
        },
        "here": {"id": here.id, "name": here.name, "type": here.type, "open": w.is_open(here.id, t), **_prices(w, here.id),
                 **seen(here.id),
                 **({"upstairs": True} if here.attrs.get("floor") == "upstairs" else {}),
                 **({"going_on": going_on} if going_on else {}), **edge.here_words(eng, a, t)},
        **({"come_to_you": came} if a.mind == "external" and (came := circle.come_to_him(eng, a, t)) else {}),
        **({"heard": heard} if (heard := _heard(eng, a, t)) else {}),
        "people_here": people[:12],
        "more_people_here": max(0, len(people) - 12),
        "nearby": nearby[:20],
        **({"landmarks": edge.landmarks(eng, a)} if a.mind == "external" and "see.landmarks" in w.c else {}),
        "ways_out_of_the_district": ways_out,
        "intents": INTENT_GUIDE,
    }


def build_circle_request(eng, b, gus, t: int) -> dict:
    """Everything one of the people around 1927 Gus is shown when they think of him, once a day (lw/circle.py, ledger job
    70). It is theirs alone: who they are, what has happened to them, and of him only what he has said and done in front of
    them. Not where he is, what he has in his pocket, what he thinks, or where he comes from."""
    return as_seen(_circle_request(eng, b, gus, t))


def _circle_request(eng, b, gus, t: int) -> dict:
    from . import circle, talk
    from .account import what_they_do
    w = eng.world
    lines = eng.talks.get(tuple(sorted((b.id, gus.id))), [])[-int(w.number("circle.lines_shown")):]
    who = {k: v for k, v in talk.who(eng, b, t).items() if k not in ("clock", "where_now", "doing_now", "real")}
    nxt = w.shifts.next_opening(b.shift, t) if b.employed and b.shift else None
    rec = next((r for r in gus.taken_on.values() if r["boss"] == b.id), None)
    beside = b.employer in gus.taken_on if b.employer else False
    thinks = eng.regard(b.id, gus.id)
    return {
        "t": t, "person": b.id, "clock": fmt(t), "you": {
            **who, "purse": money.fmt(eng.balance(b.id)), "lately": lately(b.memory),
            "next_at_work": fmt(nxt) if nxt is not None and nxt < t + DAY else "not today",
            **({"you_have_promised": open_words(b, eng)} if (b.promises or b.owes) else {})},
        "him": {"name": gus.name, "seems": "a man in his thirties, not long in London",
                "how_you_stand": _word(thinks, ["you have taken against him", "you do not think much of him", "you have nothing against him",
                                                "you think well of him", "you think the world of him"]),
                **({"he_works_for_you": agreed_words(eng, gus, t)} if rec else {"he_works_where_you_do": True} if beside else {}),
                **({"owes_you_money": True} if any(d["to"] == b.id for d in gus.owes) else {}),
                **({"what_others_have_told_you": [f"{x['by']} spoke {'well' if x['well'] else 'ill'} of him" for x in b.told_of]} if b.told_of else {}),
                **({"what_you_made_of_him_last": b.view["text"]} if b.view else {})},
        "what_has_passed_between_you": [{"when": fmt(x["t"]), "who": "you" if x["by"] == b.id else "he", "said": x["words"]} for x in lines],
        "people_you_know": [{"id": x.id, "name": x.name, "does": what_they_do(w, x)} for x in circle.people(eng, b, gus)],
        **circle.reasons(eng, b, gus, t),
        "ways": circle.ways(eng, b, gus, t),
    }
