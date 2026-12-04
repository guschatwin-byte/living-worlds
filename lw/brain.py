"""Minds without AI.

RoutineBrain is what every resident runs on until an AI mind is plugged
in: work your shift, eat when hungry, sleep before the next shift, and
spend free evenings the way your purse and the licensing hours allow.

A brain never changes the world. It returns a short plan (a list of
intents); the engine's referee decides what actually happens.
"""
from __future__ import annotations

import random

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
        if on_until:
            if a.loc != a.employer:
                return [{"do": "move", "to": a.employer}]
            left = on_until - t
            began = w.shifts.opened_at(a.shift, t)
            if began is None:
                began = t
            if (a.hunger >= 55 and left > 75 and t - began >= 60
                    and a.flags.get("break_at", t - DAY) <= t - 180):
                a.flags["break_at"] = t
                meal = self._meal_plan(a, eng, t, purse, free=left - 30, back_to=a.employer, allow_home=False)
                if meal:
                    return meal
            return [{"do": "work", "until": on_until if left <= 300 else t + 240}]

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
        if out:
            leave = out["arrive"] - eng.trip_minutes(a, a.loc, out["at"])
            if t >= leave - 2:
                out["going"] = True
                return [{"do": "move", "to": out["at"]},
                        {"do": "attend", "at": out["at"], "until": out["until"], "what": out["what"]}]
            free = min(free, leave - t)                 # whatever they do first, they must be away in time

        # ---- 3. sleep ------------------------------------------------------
        # They must be up in time to get ready and get to work: never sleep past that.
        must_be_up = (nxt - travel - 40) if nxt is not None else FOREVER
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
            meal = self._meal_plan(a, eng, t, purse, free=free - 10, back_to=a.employer if nxt else None,
                                   allow_home=True, returning=False)
            if meal:
                return meal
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

        if wd == 6 and a.churchgoer and 10 * 60 <= mod < 10 * 60 + 50 and not a.flags.get("church"):
            churches = w.nearest(a.loc, w.of_type("church"))
            service_end = t - mod + 12 * 60 + 15
            if churches and (nxt is None or service_end + eng.trip_minutes(a, churches[0], a.employer) + 10 <= nxt):
                return [{"do": "move", "to": churches[0]},
                        {"do": "attend", "at": churches[0], "until": service_end, "what": "church"}]

        if 18 * 60 <= mod < 22 * 60 and not a.flags.get("pub") and a.local_pub:
            p_go = [0.16, 0.16, 0.18, 0.20, 0.34, 0.40, 0.14][wd] * (1.0 if a.sex == "m" else 0.35)
            pint = w.amount("price.pint_mild")
            walk = eng.trip_minutes(a, a.loc, a.local_pub)
            stay = 45 + rng.randrange(0, 76)
            back = eng.trip_minutes(a, a.local_pub, a.employer) if nxt is not None else 0
            if (purse >= 3 * pint and rng.random() < p_go and w.is_open(a.local_pub, t + walk)
                    and walk + stay + back + 10 <= free):
                return [{"do": "move", "to": a.local_pub},
                        {"do": "drink", "at": a.local_pub, "minutes": stay}]

        if wd == 5 and 18 * 60 + 45 <= mod < 19 * 60 + 40 and not a.flags.get("show") and free > 6 * 60:
            seat = w.amount("price.theatre_gallery")
            theatres = w.of_type("theatre")
            if theatres and purse >= seat + w.amount("price.pint_mild") * 4 and rng.random() < 0.10:
                th = theatres[rng.randrange(len(theatres))]
                return [{"do": "move", "to": th},
                        {"do": "attend", "at": th, "until": t - mod + 22 * 60 + 45, "what": "show"}]

        if not at_home and home_and_back + 45 <= free and not (out and eng.lives_outside(a)):
            at_home_until = horizon if nxt is None else min(horizon, nxt - travel - 10)
            return [{"do": "move", "to": a.home}, {"do": "idle", "until": at_home_until, "why": "at home"}]
        return [{"do": "idle", "until": horizon, "why": "at home" if at_home else "passing the time"}]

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
                    if r.random() >= p["resident_chance"]:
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
            if a.loc != a.home:
                return [{"do": "move", "to": a.home}]
            return [{"do": "idle", "until": t + 400 * DAY, "why": "gone home"}]
        leave = v["arrive"] - eng.trip_minutes(a, a.loc, v["at"])
        if t < leave - 1:
            return [{"do": "idle", "until": leave, "why": "not yet come"}]
        v["done"] = True
        return [{"do": "move", "to": v["at"]}, {"do": "attend", "at": v["at"], "until": v["until"], "what": v["what"]}]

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
        if allow_home and purse >= home_cost and a.loc != a.home:
            if fits(eng.trip_minutes(a, a.loc, a.home), a.home):
                return [{"do": "move", "to": a.home}, {"do": "eat", "at": a.home, "meal": "price.meal_home"}]
        return None
