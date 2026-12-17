"""Time beyond the district costs what it would (ledger job 34).

Gus, 13 December 2026, on his dashboard: "It costs what it would" (job 21 (a), option A). Gus, 17 December 2026: when
he goes across the bridge to Waterloo "it definitely shouldn't be free. And unless he's walking, he should have to pay
for travel."

Beyond the map nothing is simulated street by street, but what it costs and what it does to him is:

1. **Getting there.** He goes on foot unless his mind says he rides (`"travel": "fare"`). Riding costs the pack's fare
   each way and is quicker; if he cannot pay the fare he walks. Walking is free and slower, and tires him as walking
   does.
2. **A night.** A trip beyond that runs into the small hours is a night, and he needs a bed. The referee tries the
   places the pack knows of beyond that way out (`beyond.lodging.`), cheapest first, as a man counting his pennies
   would: each takes him if he can pay and the dice say there is a bed left at the hour he gets there (they fill as the
   night goes on). Paid, he sleeps there. With no bed he can pay for, he sleeps rough (`beyond.rough`), and gets only
   part of a night's rest.
3. **A bite.** If his mind asks for one (`"eat": true`), he buys tea and something at a stall, if he can pay.
4. **His body.** The hours pass on him as they would: hungrier, and tireder or rested by where he slept.

Both sides (standing rule 10): a clean cubicle and a proper night's sleep for a shilling; or a full house, a bench on
the Embankment, a cold, short night and the fare he could not afford. Every price and chance is in the pack with its
grade (Orwell's figures of a few years later, graded unverified; the rest guesses).
"""
from __future__ import annotations

from .clock import DAY, minute_of_day

HUNGER_AWAKE, HUNGER_ASLEEP = 7.0, 2.5            # as in lw/engine.py
FATIGUE_AWAKE, FATIGUE_ASLEEP = 4.4, -12.5
MEAL_RELIEF = 48.0


def lodgings(w, way: str) -> list[tuple[int, str, dict]]:
    """The beds known of beyond this way out: (price, key, details), cheapest first."""
    out = []
    for key, d in w.c.items():
        if key.startswith("beyond.lodging.") and way in d.get("ways", ()):
            out.append((_amount(d["price"]), key, d))
    return sorted(out)


def _amount(text: str) -> int:
    from . import money
    return money.parse(str(text))


def is_night(w, t: int, until: int) -> bool:
    """Does the trip run past the pack's hour of the small hours? Then it is a night, and he needs a bed."""
    small = t - minute_of_day(t) + int(w.number("beyond.night_hour")) * 60
    if small <= t:
        small += DAY
    return small < until


def _room_chance(d: dict, arrive: int) -> float:
    hour = minute_of_day(arrive) / 60.0
    if hour < 12:                                # after midnight counts on from 24
        hour += 24
    for by, p in d["room"]:
        if hour <= by:
            return float(p)
    return float(d["room"][-1][1])


def go(eng, a, intent: dict, t: int) -> bool:
    """He leaves the district by a way out until a set minute: what it costs is settled now, what it does to him on
    his return."""
    w = eng.world
    way, until = intent["by"], int(intent["until"])
    if a.loc != way or w.premises[way].type not in ("gateway", "beyond") or until <= t:
        return False
    what = str(intent.get("what", ""))[:120]
    ride = str(intent.get("travel", "walk")).lower() in ("fare", "ride", "tram", "bus", "tube", "train")
    fare = _amount(w.c["beyond.fare_each_way"])
    out: dict = {"by": way, "until": until, **({"what": what} if what else {})}
    if ride and eng.balance(a.id) >= fare:
        eng.transfer(t, a.id, "pool:transport", fare, "a fare out of the district")
        out["fare"] = fare
    elif ride:
        out["walked"] = "no fare"
        ride = False
    night = is_night(w, t, until)
    beds = lodgings(w, way) if night else []
    minutes = int(beds[0][2]["ride" if ride else "walk"]) if beds else int(w.number("beyond.day_walk")) // (3 if ride else 1)
    arrive = t + minutes
    if intent.get("eat") and eng.balance(a.id) >= w.amount(w.c["beyond.meal"]):
        price = w.amount(w.c["beyond.meal"])
        eng.transfer(t, a.id, "pool:beyond", price, "a bite beyond the district")
        out["ate"] = price
    stay = None
    if night:
        r = eng._rng(a, salt=2711)
        for price, key, d in beds:
            arrive = t + int(d["ride" if ride else "walk"])
            if eng.balance(a.id) < price:
                out.setdefault("could_not_pay", []).append(d["name"])
                continue
            if r.random() >= _room_chance(d, arrive):
                out.setdefault("full", []).append(d["name"])
                continue
            eng.transfer(t, a.id, "pool:beyond", price, "a bed beyond the district")
            stay = {"name": d["name"], "price": price, "rest": 1.0}
            break
        if stay is None:
            rough = w.c["beyond.rough"]
            stay = {"name": rough["name"], "price": 0, "rest": float(rough["rest"]), "rough": True}
        out["slept"] = stay["name"]
        out["bed_price" if stay["price"] else "rough"] = stay["price"] or True
    eng.note(t, "went_beyond", a, out)
    eng._begin(a, t, "away", way, until, what=what, ride=ride, minutes=minutes, arrive=arrive,
               **({"stay": stay} if stay else {}), ate=bool(out.get("ate")))
    return True


def back(eng, a, t: int) -> dict:
    """He comes back in: the fare back if he rode and can pay, and the hours beyond told on his body."""
    w = eng.world
    act = a.act
    out: dict = {"by": a.loc}
    if "minutes" not in act:                     # a trip begun before this rule, under the old one (nothing beyond is
        a.needs_t = t                            # simulated): it ends as it began, and the new rule holds from the next
        return out
    t0, minutes, stay = act.get("t0", t), int(act.get("minutes", 0)), act.get("stay")
    if act.get("ride"):
        fare = _amount(w.c["beyond.fare_each_way"])
        if eng.balance(a.id) >= fare:
            eng.transfer(t, a.id, "pool:transport", fare, "a fare back into the district")
            out["fare"] = fare
        else:
            out["walked"] = "no fare"
    span = max(0, t - t0) / 60.0
    asleep = 0.0
    if stay:                                     # asleep from soon after getting there until it is time to set off back
        asleep = max(0.0, (t - minutes - 30 - (act.get("arrive", t0) + 15)) / 60.0)
        asleep = min(asleep, max(0.0, span - 2 * minutes / 60.0))
    awake = max(0.0, span - asleep)
    rest = float(stay["rest"]) if stay else 1.0
    a.hunger = min(100.0, a.hunger + awake * HUNGER_AWAKE + asleep * HUNGER_ASLEEP)
    if act.get("ate"):
        a.hunger = max(0.0, a.hunger - MEAL_RELIEF)
    tired = a.fatigue + awake * FATIGUE_AWAKE + asleep * (FATIGUE_ASLEEP * rest + FATIGUE_AWAKE * (1 - rest))
    a.fatigue = max(0.0, min(100.0, tired))
    a.needs_t = t
    if stay:
        out["slept"] = stay["name"]
        out["hours_asleep"] = round(asleep * rest, 1)
    return out
