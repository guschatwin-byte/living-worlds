"""Minds without AI.

RoutineBrain is what every resident runs on until an AI mind is plugged
in: work your shift, eat when hungry, sleep before the next shift, and
spend free evenings the way your purse and the licensing hours allow.

A brain never changes the world. It returns a short plan (a list of
intents); the engine's referee decides what actually happens.
"""
from __future__ import annotations

import random
import zlib

from .character import favoured, lean, pub_pull, round_pull, soon, steady_now, tight
from .promises import todays
from .clock import DAY, minute_of_day, weekday

EATERY_ORDER = ["coffee_stall", "cafe", "dining_rooms", "teashop", "corner_house", "pub"]
FOREVER = 10 ** 9


def next_time_of_day(t: int, mod: int) -> int:
    """The next absolute minute, strictly after t, whose clock time is mod."""
    day0 = t - minute_of_day(t)
    cand = day0 + mod
    return cand if cand > t else cand + DAY


class RoutineBrain:
    def next_intents(self, a, eng, t: int, rng: random.Random) -> list[dict]:
        w = eng.world
        if a.visit is not None:
            return self._visitor(a, eng, t)
        mod, wd = minute_of_day(t), weekday(t)
        purse = eng.balance(a.id)
        at_home = a.loc == a.home

        on_until = w.shifts.closes_at(a.shift, t) if a.employed and a.shift else None
        kept = w.kept_on_until(a.employer, a.shift, t) if a.employed and a.shift else None
        if kept is not None and (on_until is None or kept > on_until):
            on_until = kept                             # an occasion at their place of work keeps them on
        nxt = w.shifts.next_opening(a.shift, t + 1) if a.employed and a.shift else None
        travel = eng.trip_minutes(a, a.home, a.employer) if a.employed else 0

        # ---- 1. on shift ---------------------------------------------------
        if on_until and "beat" in w.c and a.job in w.c["beat"]["jobs"]:      # a constable walks his beat (lw/afterdark.py)
            from .afterdark import beat_intents
            began_ = w.shifts.opened_at(a.shift, t)
            left_ = on_until - t
            hungry = ("meal.break_hunger" in w.c and a.hunger >= w.c["meal.break_hunger"][0] and left_ > 75
                      and began_ is not None and t - began_ >= 60 and a.flags.get("break_at", t - DAY) <= t - 180)
            walked = beat_intents(a, eng, t, on_until, began_, hungry)
            if walked:
                return walked
        if on_until:
            if a.loc != a.employer:
                # Out for a meal and turned away this minute (the place was full, or nobody was serving):
                # on to the next place, if they can still be back in the time a meal out is given.
                if a.flags.get("turned_away") == t and "meal.back_within" in w.c:
                    spare = int(w.number("meal.back_within")) - (t - a.flags.get("break_at", t))
                    meal = self._meal_plan(a, eng, t, purse, free=min(spare, on_until - t - 30), back_to=a.employer, allow_home=False)
                    if meal:
                        return meal
                return [{"do": "move", "to": a.employer}]
            left = on_until - t
            began = w.shifts.opened_at(a.shift, t)
            if began is None:
                began = t
            if "meal.break_hunger" not in w.c:          # a pack without the meal figures: the old flat rule
                if (a.hunger >= 55 and left > 75 and t - began >= 60
                        and a.flags.get("break_at", t - DAY) <= t - 180):
                    a.flags["break_at"] = t
                    meal = self._meal_plan(a, eng, t, purse, free=left - 30, back_to=a.employer, allow_home=False)
                    if meal:
                        return meal
                return [{"do": "work", "until": on_until if left <= 300 else t + 240}]
            # When they stop for a meal is their own: by how hungry they let themselves get, which differs from
            # person to person and day to day, or, where the law fixes dinner hours for their trade, at a time
            # of their own inside those hours. So a workplace does not all stop at the same minute.
            if a.flags.get("break_shift") != began:
                a.flags["break_shift"] = began
                dice = random.Random(eng.seed * 1_000_003 + a.idx * 7919 + began)
                lo, hi = w.c["meal.break_hunger"]
                a.flags["break_trig"] = lo + dice.random() * (hi - lo)
                day0 = began - minute_of_day(began)
                for key, flag in (("meal.dinner_hours", "dinner_at"), ("meal.tea_hours", "tea_at")):
                    hours = w.c.get(key)
                    a.flags.pop(flag, None)
                    if hours and a.shift in hours["shifts"] and began <= day0 + hours["from"] and on_until >= day0 + hours["until"]:
                        room = hours["until"] - hours["from"] - hours["end_by"]
                        a.flags[flag] = day0 + hours["from"] + int(dice.random() * max(1, room))
            trig, last = a.flags["break_trig"], a.flags.get("break_at", t - DAY)
            dinner_at = a.flags.get("dinner_at") if a.flags.get("dined") != began else None
            tea_at = a.flags.get("tea_at") if a.flags.get("had_tea") != began else None
            if dinner_at is not None:                   # dinner first, inside the dinner hours
                what, due, may = "dinner", dinner_at, left > 75 and t - began >= 60 and last <= t - 180
            elif tea_at is not None:                    # then tea, on the premises
                what, due, may = "tea", tea_at, left > 25 and last <= t - 90
            else:                                       # otherwise by how hungry they are
                what, due = "hunger", (None if a.hunger >= trig else eng.hungry_at(a, t, trig))
                may = left > 75 and t - began >= 60 and last <= t - 180
            if may and (due is None or t >= due):
                cover = eng.cover(a, t)
                if cover == "wait":                     # the others are at their own meal: mind the place till one is back
                    return [{"do": "work", "until": t + int(w.number("meal.wait_for_cover")), "waiting": True}]
                a.flags["break_at"] = t
                a.flags["had_tea" if what == "tea" else "dined"] = began
                meal = self._meal_at_work(a, eng, t, rng, purse, left, alone=cover == "alone", tea=what == "tea")
                if meal:
                    return meal
            until = on_until if left <= 300 else t + 240
            if due is not None and t < due < until:     # work on, but only until the meal falls due
                until = due
            return [{"do": "work", "until": until}]

        # How long until they must be back at work, and how long the trip there takes from here.
        to_work = eng.trip_minutes(a, a.loc, a.employer) if a.employed else 0
        free = (nxt - t) if nxt is not None else FOREVER

        # ---- 2. about to start --------------------------------------------
        if free <= to_work + 10:
            if a.loc != a.employer:
                return [{"do": "move", "to": a.employer}]
            return [{"do": "idle", "until": nxt, "why": "waiting to start work"}]

        # ---- an occasion: someone who means to see the New Year in stays up for it ----
        out = self._outing(a, eng, t, nxt)
        if not out and (a.promises or a.standing):      # or something they have promised to do
            out = self._promise_due(a, eng, t, rng, nxt, travel)
        if out:
            leave = out["arrive"] - eng.trip_minutes(a, a.loc, out["at"])
            if t >= leave - 2:
                out["going"] = True
                if out.get("id"):                       # a promise to meet a friend for a drink
                    stay = max(20, out["until"] - max(t + eng.trip_minutes(a, a.loc, out["at"]), out["when"]))
                    stay = min(stay, out.get("room", stay))     # work comes first: away in time for the next shift
                    return [{"do": "move", "to": out["at"]},
                            {"do": "drink", "at": out["at"], "minutes": stay, "promise": out["id"],
                             "why": [f"had promised {eng.agents[out['with']].name}"]}]
                return [{"do": "move", "to": out["at"]},
                        {"do": "attend", "at": out["at"], "until": out["until"], "what": out["what"]}]
            free = min(free, leave - t)                 # whatever they do first, they must be away in time

        # ---- 3. sleep ------------------------------------------------------
        # They must be up in time to get ready and get to work: never sleep past that.
        must_be_up = (nxt - travel - 40) if nxt is not None else FOREVER
        if a.leanings and not out:                      # in the pub with a glass just emptied: one more, or home?
            more = self._another_round(a, eng, t, rng, purse, must_be_up, free)
            if more:
                return more
        wake_at = min(next_time_of_day(t, a.wake_default), must_be_up, t + 10 * 60)
        to_wake = wake_at - t
        night = mod >= 21 * 60 or mod < 5 * 60
        tired = a.fatigue >= 75 or (to_wake <= 9 * 60 and (night or a.fatigue >= 50))
        home_and_back = eng.trip_minutes(a, a.loc, a.home) + travel
        if tired and not out and to_wake >= 90 and (at_home or home_and_back + 120 <= free):
            if not at_home:
                return [{"do": "move", "to": a.home}, {"do": "sleep", "until": wake_at}]
            return [{"do": "sleep", "until": wake_at}]

        # ---- 4. eat --------------------------------------------------------
        if a.hunger >= 50 and a.flags.get("no_food_until", t) <= t:        # (the run may begin before minute 0)
            # Someone whose evening is their own goes home to eat, where the meal is already paid for or
            # costs least, unless they are too hungry to wait for it.
            homeward = w.c.get("meal.home_to_eat")
            if (homeward and not at_home and a.hunger < homeward["below_hunger"]
                    and (nxt is None or free >= homeward["free_minutes"])
                    and purse >= eng.home_meal_price(a)
                    and eng.trip_minutes(a, a.loc, a.home) + 40 <= free):
                return [{"do": "move", "to": a.home}, {"do": "eat", "at": a.home, "meal": "price.meal_home"}]
            meal = self._meal_plan(a, eng, t, purse, free=free - 10, back_to=a.employer if nxt else None,
                                   allow_home=True, returning=False)
            if meal:
                return meal
            meal_price = w.amount("price.meal_home")
            if free > 90 and a.leanings and purse < 3 * meal_price:      # time enough, and the purse is the trouble
                if eng.saved(a) > 0:           # what they have put by is for a day like this
                    return [{"do": "draw", "amount": int(w.number("save.draw_meals")) * meal_price, "for": "a meal"}]
                if a.flags.get("asked_help") is None:      # or someone they know, who is with them now
                    for b_id in sorted(getattr(eng, "knows", {}).get(a.id, ())):
                        b = eng.agents[b_id]
                        if b.loc == a.loc and b.visit is None and b.act.get("kind") != "sleep":
                            return [{"do": "ask_help", "of": b_id}]
            a.flags["no_food_until"] = t + 180
            if free > 90:                      # there was time; the purse was the trouble
                eng.note(t, "went_without", a, {"hunger": round(a.hunger)})

        # ---- 5. free time --------------------------------------------------
        horizon = t + 90 + rng.randrange(0, 61)
        if nxt is not None:
            horizon = min(horizon, max(t + 5, nxt - to_work - 10))
        if out:
            horizon = min(horizon, max(t + 2, leave - 2))

        if (not a.employed and wd <= 5 and 3 * 60 + 30 <= mod < 6 * 60
                and not a.flags.get("sought_work")):
            markets = w.of_type("market")
            if markets:
                return [{"do": "move", "to": markets[0]}, {"do": "seek_work", "at": markets[0]}]

        if (wd == 6 and a.churchgoer and 10 * 60 <= mod < 10 * 60 + 50 and not a.flags.get("church")
                and not a.flags.get("not_church")):
            if a.leanings and rng.random() >= w.c["choice.church"][int(round(a.leanings["devout"] * 2))]:
                a.flags["not_church"] = True              # not this Sunday
                churches = []
            else:
                churches = w.nearest(a.loc, w.of_type("church"))
            service_end = t - mod + 12 * 60 + 15
            if churches and (nxt is None or service_end + eng.trip_minutes(a, churches[0], a.employer) + 10 <= nxt):
                return [{"do": "move", "to": churches[0]},
                        {"do": "attend", "at": churches[0], "until": service_end, "what": "church"}]

        asked = a.asked if a.asked and t <= a.asked["until"] else None
        pub = asked["to"] if asked else a.local_pub
        if 18 * 60 <= mod < 22 * 60 and not a.flags.get("pub") and pub:
            pint = w.amount("price.pint_mild")
            walk = eng.trip_minutes(a, a.loc, pub)
            stay = 45 + rng.randrange(0, 76)
            back = eng.trip_minutes(a, pub, a.employer) if nxt is not None else 0
            if a.leanings:                              # the pull of the pub weighed against the pull of home
                pull, why = pub_pull(a, eng, t, wd, must_be_up, asked)
                go = favoured(rng, pull, w.number("choice.noise"))
            else:                                       # a pack without character: the old flat chance
                why = []
                go = rng.random() < [0.16, 0.16, 0.18, 0.20, 0.34, 0.40, 0.14][wd] * (1.0 if a.sex == "m" else 0.35)
            shuts = w.closes_at(pub, t + walk)           # no use arriving as the towels go on
            if shuts is not None:
                stay = min(stay, shuts - (t + walk))
            if (go and purse >= 3 * pint and shuts is not None and stay >= 20
                    and walk + stay + back + 10 <= free):
                self._ask_friends(a, eng, t, pub)
                return [{"do": "move", "to": pub},
                        {"do": "drink", "at": pub, "minutes": stay, "why": why}]

        if wd == 5 and 18 * 60 + 45 <= mod < 19 * 60 + 40 and not a.flags.get("show") and free > 6 * 60:
            seat = w.amount("price.theatre_gallery")
            theatres = w.of_type("theatre")
            keen = (0.5 + a.wants["amusement"] / 100.0) if a.wants else 1.0
            if theatres and purse >= seat + w.amount("price.pint_mild") * 4 and rng.random() < w.number("choice.show", 0.10) * keen:
                th = theatres[rng.randrange(len(theatres))]
                return [{"do": "move", "to": th},
                        {"do": "attend", "at": th, "until": t - mod + 22 * 60 + 45, "what": "show"}]

        if not at_home and home_and_back + 45 <= free and not (out and eng.lives_outside(a)):
            at_home_until = horizon if nxt is None else min(horizon, nxt - travel - 10)
            return [{"do": "move", "to": a.home}, {"do": "idle", "until": at_home_until, "why": "at home"}]
        return [{"do": "idle", "until": horizon, "why": "at home" if at_home else "passing the time"}]

    # ---- character: friends, and one more ----------------------------------
    def _ask_friends(self, a, eng, t: int, pub: str) -> None:
        """Someone going for a drink asks along whoever they know that is with them at that moment
        (workmates leaving together, people in the same house). The asking stands for three-quarters of an hour."""
        for b_id in sorted(getattr(eng, "knows", {}).get(a.id, ())):
            b = eng.agents[b_id]
            if b.loc == a.loc and b.visit is None and b.act.get("kind") != "sleep" and not b.flags.get("pub"):
                b.asked = {"by": a.id, "to": pub, "until": t + 45}

    def _another_round(self, a, eng, t: int, rng, purse: int, must_be_up: int, free: int) -> list[dict] | None:
        """In the pub, the last glass empty: stay for one more, or go? Wanting it, friends there and a night for it
        pull one way; what is already drunk, an early start, a thin purse and tiredness pull the other."""
        w = eng.world
        if not a.flags.get("pub") or a.loc == a.employer or w.premises[a.loc].type != "pub":
            return None
        closes = w.closes_at(a.loc, t)
        pint = w.amount("price.pint_mild")
        if closes is None or closes - t < 20 or purse < pint:
            return None
        friends = sum(1 for b_id in getattr(eng, "knows", {}).get(a.id, ())
                      if eng.agents[b_id].loc == a.loc and eng.agents[b_id].act.get("kind") == "drink")
        pull, why = round_pull(a, eng, t, must_be_up, friends)
        minutes = min(closes - t, 35 + rng.randrange(0, 36))
        on_to_work = eng.trip_minutes(a, a.loc, a.employer) if (a.employed and free < FOREVER) else 0
        if not favoured(rng, pull, w.number("choice.noise")) or minutes + 10 + on_to_work > free:
            return self._fix_another_evening(a, eng, t, rng)        # going home: "same again one night next week?"
        return [{"do": "drink", "at": a.loc, "minutes": minutes, "why": why}]

    def _fix_another_evening(self, a, eng, t: int, rng) -> list[dict] | None:
        """Leaving a pub where a friend is drinking, a person may fix another evening with them. They ask; the
        referee's dice, on the friend's own character and regard, say whether the friend agrees."""
        w = eng.world
        if "promise.arrange_chance" not in w.c or a.flags.get("arranged") is not None:
            return None
        if rng.random() >= w.number("promise.arrange_chance") * lean(a, "sociable"):
            return None
        for b_id in sorted(getattr(eng, "knows", {}).get(a.id, ())):
            b = eng.agents[b_id]
            if (b.loc == a.loc and b.act.get("kind") == "drink" and b.visit is None
                    and not any(p["with"] == b_id and p["state"] in ("made", "going") for p in a.promises)
                    and not any(s["with"] == b_id for s in a.standing)):
                lo, hi = w.c["promise.days_ahead"]
                when = t - minute_of_day(t) + (lo + rng.randrange(0, hi - lo + 1)) * DAY + int(w.number("promise.evening_minute"))
                return [{"do": "arrange", "with": b_id, "at": a.loc, "when": when}]
        return None

    def _promise_due(self, a, eng, t: int, rng, nxt: int | None, travel: int) -> dict | None:
        """The next thing this person has promised to do today, if they mean to keep it.

        A promise is weighed once, when it is time to set out: their steadiness and their regard for the friend
        against tiredness, an early start and a thin purse. The dice choose, favouring the stronger. Someone at
        work at the hour cannot come. A promise not set out for is broken, and logged with its reason."""
        w = eng.world
        todays(a, eng, t)
        wait = int(w.number("promise.wait_minutes", 25))
        due = None
        for p in a.promises:
            if p["state"] != "made":
                continue
            if t > p["when"] + wait:                     # the hour has gone by: at work, asleep, or it slipped
                p["state"] = "broken"
                eng.note(t, "broke_word", a, {"with": eng.agents[p["with"]].name, "why": "could not get away"})
            elif due is None or p["when"] < due["when"]:
                due = p
        if len(a.promises) > 12:
            del a.promises[:len(a.promises) - 12]
        if due is None or due["when"] - t > 3 * 60:      # not yet on their mind (a night worker may sleep through it)
            return None
        leave = due["when"] - eng.trip_minutes(a, a.loc, due["at"])
        if t < leave - 2:
            due["arrive"] = due["when"]
            return due                                   # not yet: but whatever they do first, they must be away in time
        # Work comes first: is there room for it before the next shift, there and on to work?
        there = eng.trip_minutes(a, a.loc, due["at"])
        on_to_work = eng.trip_minutes(a, due["at"], a.employer) if (nxt is not None and a.employed) else 0
        due["room"] = (nxt - max(t + there, due["when"]) - on_to_work - 10) if nxt is not None else FOREVER
        if due["room"] < 20:
            due["state"] = "broken"
            eng.note(t, "broke_word", a, {"with": eng.agents[due["with"]].name, "why": "work came first"})
            return None
        k = w.c["promise.keep"]
        must_be_up = (nxt - travel - 40) if nxt is not None else FOREVER
        hold = k["base"] + k["steady"] * steady_now(a, t) + k["regard"] * (eng.regard(a.id, due["with"]) - 50.0)
        drags = {"too tired": k["tired"] * max(0.0, a.fatigue - 60.0), "an early start": k["early_start"] * soon(t, must_be_up),
                 "short of money": k["cost"] * tight(a, eng, 2)}
        pint = w.amount("price.pint_mild")
        if eng.balance(a.id) < pint or w.closes_at(due["at"], max(t, due["when"])) is None:
            due["state"] = "broken"
            eng.note(t, "broke_word", a, {"with": eng.agents[due["with"]].name, "why": "had not the price of a drink" if eng.balance(a.id) < pint else "the house was shut"})
            return None
        if not favoured(rng, hold - sum(drags.values()), w.number("choice.noise")):
            due["state"] = "broken"
            worst = max(sorted(drags), key=lambda name: drags[name])
            eng.note(t, "broke_word", a, {"with": eng.agents[due["with"]].name, "why": worst if drags[worst] > 0 else "did not feel like it"})
            return None
        due["state"] = "going"
        due["arrive"] = due["when"]
        return due

    # ---- occasions ---------------------------------------------------------
    def _outing(self, a, eng, t: int, nxt: int | None) -> dict | None:
        """What this person means to do for an occasion that is coming, if anything.

        Each person decides once, the first time they are free to think about it in the hours before it
        (the pack says how many): a seeded throw against the pack's chance for each part of the occasion,
        in the pack's order. Nobody goes who would be at work, or who would have too little rest before
        their next shift (again the pack's figure)."""
        if a.outing is None:
            w = eng.world
            for parts in w.occasions.values():
                first = min(p["from"] for p in parts)
                last = max(p["from"] + p["arrive_over"] for p in parts)      # people are still arriving until then
                if not (first - 60 * w.number("outing.decide_hours_before") <= t <= last):
                    continue
                r = eng._rng(a, salt=3101)
                a.outing = {}
                for p in parts:
                    if not p["places"] or t > p["from"] + p["arrive_over"] or (p["who"] == "churchgoer" and not a.churchgoer):
                        continue                                 # (someone who comes off work late can still join)
                    if p["living_here"] and eng.lives_outside(a):
                        continue                                 # they have a church of their own at home
                    keen = 1.0
                    if a.leanings:                               # the sociable are likelier to join a crowd, the devout a service
                        keen = a.leanings["devout"] / 0.8 if p["who"] == "churchgoer" else lean(a, "sociable")
                    if r.random() >= p["resident_chance"] * keen:
                        continue
                    place = w.nearest(a.loc, p["places"])[0]
                    until = p["until"] - r.randrange(0, p["leave_over"] + 1)
                    if nxt is not None and nxt < until + 60 * w.number("outing.rest_before_work_hours"):
                        break                                    # work comes first
                    a.outing = {"at": place, "what": p["what"], "until": until,
                                "arrive": max(t, p["from"] + r.randrange(0, p["arrive_over"] + 1))}
                    break
        out = a.outing
        if not out or out.get("going") or t >= out["until"] - 10:
            return None
        return out

    def _visitor(self, a, eng, t: int) -> list[dict]:
        """Someone who neither lives nor works here and has come for an occasion: in, there, and home again."""
        v = a.visit
        if v.get("done"):
            if v.get("after"):                       # after the show: supper, a stall, a square, a station (lw/afterdark.py)
                from .afterdark import after_the_show
                more = after_the_show(a, eng, t)
                if more:
                    return more
            if a.loc != a.home:
                return [{"do": "move", "to": a.home}]
            return [{"do": "idle", "until": t + 400 * DAY, "why": "gone home"}]
        leave = v["arrive"] - eng.trip_minutes(a, a.loc, v["at"])
        if t < leave - 1:
            return [{"do": "idle", "until": leave, "why": "not yet come"}]
        v["done"] = True
        return [{"do": "move", "to": v["at"]}, {"do": "attend", "at": v["at"], "until": v["until"], "what": v["what"]}]

    # ---- a meal in working hours ---------------------------------------------
    def _meal_at_work(self, a, eng, t: int, rng, purse: int, left: int, alone: bool, tea: bool = False) -> list[dict] | None:
        """Where someone on a shift eats. If they are the only one there to serve, at their post. Otherwise the
        staff meal where the house gives one; or what they carried from home; or out, and back. Tea is taken
        on the premises."""
        w = eng.world
        e = a.employer
        staff_meal = bool(w.type_of(e).get("staff_meal"))
        if alone:
            key = "price.staff_meal" if staff_meal else "price.meal_home"
            cost = w.amount(key) if staff_meal else eng.home_meal_price(a)
            return [{"do": "eat", "at": e, "meal": key, "at_post": True, "tea": tea}] if purse >= cost else None
        if tea and not staff_meal:
            return ([{"do": "eat", "at": e, "meal": "price.meal_home", "carried": True, "tea": True}]
                    if purse >= eng.home_meal_price(a) else None)
        if staff_meal or e == a.home:                   # fed by the house, or living in: the old way serves
            return self._meal_plan(a, eng, t, purse, free=left - 30, back_to=e, allow_home=e == a.home)
        carry = w.c.get("meal.carried")
        if carry and a.leanings:
            chance = carry["careful"][int(round(a.leanings["thrift"] * 2))]
            if a.household.get("someone_at_home"):
                chance += carry["someone_at_home"]
            if rng.random() < chance and purse >= eng.home_meal_price(a):
                return [{"do": "eat", "at": e, "meal": "price.meal_home", "carried": True}]
        return self._meal_plan(a, eng, t, purse, free=left - 30, back_to=e, allow_home=False)

    # ---- helpers -----------------------------------------------------------
    def _meal_plan(self, a, eng, t: int, purse: int, free: int, back_to: str | None,
                   allow_home: bool, returning: bool = True) -> list[dict] | None:
        """Decide where to eat within the time available. Returns a plan, or
        None if there is nowhere they can afford or reach in time.

        back_to is where they must be afterwards (their workplace), if anywhere.
        returning says whether the plan itself should walk them back."""
        w = eng.world

        def fits(to_place: int, place: str) -> bool:
            back = eng.trip_minutes(a, place, back_to) if back_to else 0
            return to_place + 30 + back <= free

        if back_to and a.loc == back_to and w.type_of(back_to).get("staff_meal"):
            if purse >= w.amount("price.staff_meal") and 20 <= free:
                return [{"do": "eat", "at": back_to, "meal": "price.staff_meal"}]
        home_cost = eng.home_meal_price(a)
        if allow_home and purse >= home_cost:
            trip = eng.trip_minutes(a, a.loc, a.home)
            if a.loc == a.home and fits(0, a.home):
                return [{"do": "eat", "at": a.home, "meal": "price.meal_home"}]
            if 0 < trip <= 12 and fits(trip, a.home):
                return [{"do": "move", "to": a.home}, {"do": "eat", "at": a.home, "meal": "price.meal_home"}]
        weigh = w.c.get("meal.choice")
        if weigh is None:                               # a pack without the meal figures: the old fixed order
            for kind in EATERY_ORDER:
                meal_key = w.types.get(kind, {}).get("meal")
                if not meal_key or purse < w.amount(meal_key):
                    continue
                for pid in w.nearest(a.loc, w.of_type(kind))[:6]:
                    if w.walk_minutes(a.loc, pid) > 15:
                        continue
                    walk = eng.trip_minutes(a, a.loc, pid)
                    if not fits(walk, pid):
                        continue
                    if w.is_open(pid, t + walk) and (w.closes_at(pid, t + walk) or 0) >= t + walk + 35:
                        plan = [{"do": "move", "to": pid}, {"do": "eat", "at": pid, "meal": meal_key}]
                        if back_to and returning:
                            plan.append({"do": "move", "to": back_to})
                        return plan
        else:
            # Each person weighs the walk, the price, their own liking for the place (which does not change from
            # day to day, so they have a usual place) and whether someone they know is eating there now.
            put_off = a.flags.get("full") or {}
            friends_at = set()
            if a.leanings:
                for b_id in getattr(eng, "knows", {}).get(a.id, ()):
                    b = eng.agents[b_id]
                    if b.act.get("kind") == "eat" and b.loc != b.home and b.loc != b.employer:
                        friends_at.add(b.loc)
            best = None
            most_off = weigh["friend"] * 1.5                # the most a friend's being there can take off a score
            for walk_m, pid, meal_key, price in eng.eateries_near(a.loc):      # nearest first
                if best is not None and walk_m * weigh["minute"] - most_off > best[0][0]:
                    break                                   # nothing further off can beat the best so far
                if purse < price or put_off.get(pid, t) > t or not eng.someone_serving(pid):
                    continue
                liking = (zlib.crc32(f"{eng.seed}:{a.idx}:{pid}".encode()) % 1000) / 1000.0
                score = walk_m * weigh["minute"] + price / 4.0 * weigh["penny"] + liking * weigh["liking"]
                if pid in friends_at:
                    score -= weigh["friend"] * (0.5 + a.leanings["sociable"])
                if best is not None and (score, pid) >= best[0]:
                    continue
                walk = eng.trip_minutes(a, a.loc, pid)
                if not fits(walk, pid):
                    continue
                if not (w.is_open(pid, t + walk) and (w.closes_at(pid, t + walk) or 0) >= t + walk + 35):
                    continue
                best = ((score, pid), meal_key)
            if best is not None:
                pid, meal_key = best[0][1], best[1]
                plan = [{"do": "move", "to": pid}, {"do": "eat", "at": pid, "meal": meal_key}]
                if back_to and returning:
                    plan.append({"do": "move", "to": back_to})
                return plan
        if allow_home and purse >= home_cost and a.loc != a.home:
            if fits(eng.trip_minutes(a, a.loc, a.home), a.home):
                return [{"do": "move", "to": a.home}, {"do": "eat", "at": a.home, "meal": "price.meal_home"}]
        return None
