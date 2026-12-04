"""The engine: the loop that runs the world.

Nothing here is AI. The engine keeps a queue of 'who needs attention
when', advances the clock to the next entry, asks that person's mind
what they intend, and then acts as referee: it checks the intent
against the rules (is the place open, can they pay, are they there)
and records what actually happened.

Everything that happens is written to an event log and every penny
that moves is written to a ledger, so any day can be replayed.
"""
from __future__ import annotations

import heapq
import json
import random
from collections import defaultdict

from .household import hand_over, keeps_others
from .character import WANTS, WANT_LEANING, lean, steady_now
from .record import NOTABLE
from . import money
from .agents import Agent
from .brain import RoutineBrain
from .clock import DAY, day_index, minute_of_day, weekday
from .world import World

EXTERNAL = "EXTERNAL"          # the rest of the economy, outside the district

# How fast needs change, in points per hour (0..100 scales).
HUNGER_AWAKE, HUNGER_ASLEEP = 7.0, 2.5
FATIGUE_AWAKE, FATIGUE_WORK, FATIGUE_ASLEEP = 4.4, 5.2, -12.5
MEAL_RELIEF = 48.0

CUSTOMER_ACTS = {"eat", "drink", "attend"}


class Engine:
    def __init__(self, world: World, agents: list[Agent], seed: int = 1927,
                 record_timeline: bool = False):
        self.world = world
        self.agents: dict[str, Agent] = {a.id: a for a in agents}
        self.seed = seed
        self.t0 = int(getattr(world, "start_minute", 0))      # when the run begins; 0 is midnight on 1 January 1927
        self.t = self.t0
        self.lead_in: dict | None = None                     # the figures for the hours before 1 January, if any
        self.brain = RoutineBrain()
        self._wears_off = world.number("body.drink.wears_off_per_hour", 0.0)     # drink: pints an hour
        self._memory_keep = int(world.number("record.memory_keep", 0))
        # Wants (lw/character.py): how fast each builds through the waking day and how fast company eases it.
        self._wants = [(k, world.c[f"want.{k}"]["rise_per_hour"], world.c[f"want.{k}"].get("ease_per_hour", 0.0), WANT_LEANING[k])
                       for k in WANTS] if "want.company" in world.c else []
        self._shift_minutes: dict[str, int] = {}             # how long each shift's working week is
        self._regard: dict[tuple[str, str], float] = {}      # what one person thinks of another they know (lw/promises.py)
        self._pseq = 0
        self.bal: dict[str, int] = defaultdict(int)
        self._q: list[tuple] = []
        self._qseq = 0
        self._eseq = 0
        self._lseq = 0
        self._events: list[tuple] = []
        self._ledger: list[tuple] = []
        self.pending: dict[str, dict] = {}        # decisions awaited from external minds
        self.timeline: dict[str, list] | None = defaultdict(list) if record_timeline else None
        self.daily: list[dict] = []
        self._day_counts: dict[str, int] = defaultdict(int)
        self._day_minutes: dict[str, int] = defaultdict(int)
        self.violations: list[str] = []
        self._started = False

    @property
    def residents(self) -> list[Agent]:
        """Everyone who lives or works in the district: all but the visitors who come in for an occasion."""
        return [a for a in self.agents.values() if a.visit is None]

    # ------------------------------------------------------------------ setup
    def start(self) -> None:
        """Put everyone where they belong when the run begins and prime the queue.

        The run begins at world.start_minute. At midnight people are in bed or on the night shift. On an
        evening (the pack starts the run at six on 31 December, so that the New Year arrives with people where
        they would have been) they are at work if their shift is on, and otherwise at home and awake."""
        if self._started:
            return
        self._started = True
        w, t0 = self.world, self.t0
        evening = minute_of_day(t0) != 0
        for a in self.agents.values():
            a.loc = a.home
            a.needs_t = t0
            if evening:
                a.hunger, a.fatigue = w.number("start.evening_hunger"), w.number("start.evening_fatigue")
            r = self._rng(a, salt=99)
            if a.visit is not None:                  # a visitor for an occasion has not come yet; visitors
                self._begin(a, t0, "idle", a.home, t0 + 1 + r.randrange(0, 10), why="not yet come")   # carry no money here
                continue
            if a.wage:                               # the run opens just after payday
                lo, hi = w.number("start.cash_weeks_min"), w.number("start.cash_weeks_max")
                kept = a.wage - self.housekeeping_due(a)      # what is theirs after housekeeping
                start_cash = int(kept * (lo + (hi - lo) * r.random()))
            else:
                start_cash = r.randrange(0, w.amount("start.cash_unwaged") + 1)
            if start_cash:
                self.transfer(t0, EXTERNAL, a.id, start_cash, "cash in hand at the start")
            on_now = a.employed and a.shift and w.shifts.is_open(a.shift, t0)
            if on_now:                               # whoever is on shift is already at work
                a.loc = a.employer
                self._begin(a, t0, "work", a.employer, w.shifts.closes_at(a.shift, t0))
            elif evening:
                self._begin(a, t0, "idle", a.home, t0 + 1 + r.randrange(0, 15), why="at home")
            else:
                wake = t0 + a.wake_default
                nxt = w.shifts.next_opening(a.shift, t0) if a.employed and a.shift else None
                if nxt is not None:
                    wake = max(t0 + 1, min(wake, nxt - self.trip_minutes(a, a.home, a.employer) - 45))
                self._begin(a, t0, "sleep", a.home, wake)
        self._schedule_system(t0 - minute_of_day(t0), after=t0)

    def _schedule_system(self, day0: int, after: int | None = None) -> None:
        """Queue the clockwork that is not a person: paydays, rent, audits. On the day the run begins only
        what falls later than the start is queued (so wages are not paid again at six on the first evening:
        the cash people start with stands for them)."""
        def push(t: int, ref: str) -> None:
            if after is None or t > after:
                self._push(t, "sys", ref)

        push(day0 + DAY, "midnight")
        for hour in (3, 9, 13, 16, 20, 22):
            push(day0 + hour * 60 + 7, "audit")
        wd = weekday(day0)
        if wd == 4:
            push(day0 + 18 * 60, "payday")
        if wd == 0:
            push(day0 + 8 * 60, "rent")
        if wd == 6:
            push(day0 + 23 * 60 + 55, "settle")

    # ------------------------------------------------------------- primitives
    def _push(self, t: int, kind: str, ref: str) -> None:
        self._qseq += 1
        heapq.heappush(self._q, (t, self._qseq, kind, ref))

    def _rng(self, a: Agent, salt: int = 0) -> random.Random:
        return random.Random(self.seed * 1_000_003 + a.idx * 7919 + a.decisions * 104_729 + salt)

    def balance(self, account: str) -> int:
        return self.bal[account]

    def lives_outside(self, a: Agent) -> bool:
        return self.world.premises[a.home].type == "gateway"

    def trip_minutes(self, a: Agent, src: str, dst: str) -> int:
        """Door to door, including the journey beyond the district for
        people whose home is outside it."""
        minutes = self.world.walk_minutes(src, dst)
        if src != dst and self.lives_outside(a) and a.home in (src, dst):
            minutes += int(self.world.number("travel.away_minutes"))
        return minutes

    def home_meal_price(self, a: Agent) -> int:
        """What a meal at home costs. Free where board is already paid for:
        living in at work, or living outside the district (covered by the
        household share taken on payday)."""
        w = self.world
        if a.home == a.employer or w.premises[a.home].type == "gateway":
            return 0
        return w.amount("price.meal_home")

    def housekeeping_due(self, a: Agent) -> int:
        """The stand-in for a household that is not modelled yet: a share of
        what is left of the week's wage after the person's own keep."""
        w = self.world
        if a.household:                              # a household of their own (lw/household.py), no longer a stand-in
            return hand_over(a, self)["handed"]
        if a.home == a.employer:
            return int(a.wage * w.number("share.household_live_in"))
        if w.premises[a.home].type == "gateway":
            spare = a.wage - 6 * w.amount("price.fare_return")
            return int(max(0, spare) * w.number("share.keep_commuter"))
        spare = a.wage - a.rent - 21 * w.amount("price.meal_home")
        return int(max(0, spare) * w.number("share.household_renter"))

    def _housekeeping(self, a: Agent, t: int) -> None:
        if not a.household:
            amount = min(self.housekeeping_due(a), max(0, self.bal[a.id]))
            self.transfer(t, a.id, "pool:household", amount, "housekeeping")
            return
        due = hand_over(a, self)
        amount = min(due["handed"], max(0, self.bal[a.id]))
        self.transfer(t, a.id, "pool:household", amount, due["what"])
        if keeps_others(a):                          # was it enough? Both answers are logged, and remembered
            short = max(0, due["need"] - amount)
            if due["made_up"] and amount == due["handed"]:
                self.note(t, "made_up", a, {"gave_up": due["made_up"], "short": short})
            if short:
                self.note(t, "family_short", a, {"short_by": short, "kept": max(0, self.bal[a.id])})
            self._day_counts["families_kept_in_full" if not short else "families_short"] += 1

    def transfer(self, t: int, payer: str, payee: str, amount: int, reason: str) -> None:
        if amount <= 0:
            return
        self.bal[payer] -= amount
        self.bal[payee] += amount
        self._lseq += 1
        self._ledger.append((self._lseq, t, payer, payee, amount, reason))

    def note(self, t: int, kind: str, a: Agent | None, data: dict | None = None, place: str | None = None) -> None:
        self._eseq += 1
        self._events.append((self._eseq, t, kind, a.id if a else None,
                             place if place is not None else (a.loc if a else None),
                             json.dumps(data or {}, sort_keys=True)))
        self._day_counts[kind] += 1
        if a is not None and kind in NOTABLE and self._memory_keep:      # the person remembers it (lw/record.py)
            a.memory.append({"t": t, "kind": kind, "data": data or {}})
            if len(a.memory) > self._memory_keep:
                del a.memory[0]

    def _needs(self, a: Agent, t: int) -> None:
        """Bring hunger, fatigue and drink up to date for the time that has passed."""
        hours = (t - a.needs_t) / 60.0
        if hours <= 0:
            return
        kind = a.act.get("kind")
        asleep = kind == "sleep"
        a.hunger = min(100.0, a.hunger + hours * (HUNGER_ASLEEP if asleep else HUNGER_AWAKE))
        rate = FATIGUE_ASLEEP if asleep else (FATIGUE_WORK if kind == "work" else FATIGUE_AWAKE)
        a.fatigue = max(0.0, min(100.0, a.fatigue + hours * rate))
        if a.drink:
            a.drink = max(0.0, a.drink - hours * self._wears_off)
        if a.wants and not asleep:
            in_company = kind in ("drink", "attend")
            for want, rise, ease, leaning in self._wants:
                if in_company and ease:
                    a.wants[want] = max(0.0, a.wants[want] - hours * ease)
                else:
                    a.wants[want] = min(100.0, a.wants[want] + hours * rise * lean(a, leaning))
        a.needs_t = t

    def _begin(self, a: Agent, t: int, kind: str, place: str, until: int, **extra) -> None:
        until = max(int(until), t + 1)
        a.act = {"kind": kind, "t0": t, "t1": until, "place": place, **extra}
        self._day_minutes[kind] += until - t
        if self.timeline is not None:
            self.timeline[a.id].append((t, until, kind, extra.get("from", place), place, extra.get("what", "")))
        self._push(until, "agent", a.id)

    # ----------------------------------------------------------------- referee
    def _apply(self, a: Agent, intent: dict, t: int) -> bool:
        """Try to carry out one intent. True if it started (or needed nothing)."""
        w = self.world
        do = intent["do"]

        if do == "move":
            dest = intent["to"]
            if dest == a.loc:
                return True
            if a.loc == a.home and self.lives_outside(a) and not intent.get("in_district"):
                # first the journey in from home; the walk through the streets follows
                a.plan.insert(0, {**intent, "in_district": True})
                self._begin(a, t, "idle", a.loc, t + int(w.number("travel.away_minutes")), why="travelling in")
                return True
            minutes = w.walk_minutes(a.loc, dest)
            self.note(t, "depart", a, {"to": dest, "minutes": minutes})
            self._begin(a, t, "walk", dest, t + minutes, **{"from": a.loc})
            return True

        if do == "work":
            casual = bool(intent.get("casual"))
            if not casual and (not a.employed or a.loc != a.employer):
                return False
            if not casual and a.shift:
                began = w.shifts.opened_at(a.shift, t)
                if began is not None and a.flags.get("shift_begun") != began:
                    a.flags["shift_begun"] = began
                    if t - began > 15 and began > self.t0:      # a shift already running when the run began is not late
                        # The cause is the morning that went wrong for this very shift, if there was one. A late
                        # arrival with no cause is an engine fault: the soak fails on it.
                        cause = a.woke if a.woke and a.woke.get("for_shift") == began else None
                        self.note(t, "late_for_work", a, {"minutes": t - began, "cause": (
                            {k: cause[k] for k in ("why", "minutes", "pints", "tiredness")} if cause else None)})
                        a.late_this_week = True
                        self._dock(a, t, t - began)
            self._begin(a, t, "work", a.loc, intent["until"], casual=casual)
            return True

        if do == "sleep":
            if a.loc != a.home:
                return False
            self.note(t, "sleep", a, {"until": intent["until"]})
            a.woke = None                             # a new night: the last getting-up is done with
            self._begin(a, t, "sleep", a.loc, intent["until"])
            return True

        if do == "idle":
            self._begin(a, t, "idle", a.loc, intent["until"], why=intent.get("why", ""))
            return True

        if do == "draw":                             # take from what they have put by; nothing else happens
            return self._draw(a, t, int(intent["amount"]), str(intent.get("for", "a meal"))[:40])

        if do == "arrange":                          # ask someone they know to meet for a drink on a named evening
            a.flags["arranged"] = t
            b, place, when = self.agents.get(intent.get("with")), intent.get("at"), int(intent.get("when", 0))
            if (b is None or b.visit is not None or b.id == a.id or b.id not in getattr(self, "knows", {}).get(a.id, ())
                    or place not in w.premises or w.premises[place].type != "pub" or not (t < when <= t + 14 * DAY)
                    or "promise.accept" not in w.c or w.closes_at(place, when) is None):
                return True
            stay = int(w.number("promise.stay_minutes"))
            def at_work(p) -> bool:                  # on shift at the hour, or due on before the evening is out
                if not p.shift:
                    return False
                nxt = w.shifts.next_opening(p.shift, when)
                return w.shifts.is_open(p.shift, when) or (nxt is not None and nxt < when + stay + 60)
            free = (not at_work(a) and not at_work(b)
                    and not any(p["state"] in ("made", "going") and abs(p["when"] - when) < 4 * 60 for p in b.promises + a.promises))
            agrees = self._rng(a, salt=7307).random() < w.number("promise.accept") * lean(b, "sociable") * self.regard(b.id, a.id) / 50.0
            if free and agrees and b.mind != "external":           # the referee's dice on the friend's own character
                # (a friend with an outside mind would have to be asked, not thrown for: not built yet)
                self._pseq += 1
                until = when + stay
                for p, q in ((a, b), (b, a)):
                    p.promises.append({"id": f"p{self._pseq}", "with": q.id, "at": place, "when": when, "until": until, "state": "made"})
                    self.note(t, "arranged", p, {"with": q.name, "at": w.premises[place].name, "when": when})
            return True

        if do == "ask_help":                         # ask someone they know, who is with them, for the price of a meal
            a.flags["asked_help"] = t
            b = self.agents.get(intent.get("of"))
            meal = w.amount("price.meal_home")
            if (b is None or b.visit is not None or b.loc != a.loc or b.id not in getattr(self, "knows", {}).get(a.id, ())
                    or b.act.get("kind") == "sleep" or not b.leanings):
                return True
            amount = int(w.number("help.meals")) * meal
            can = self.balance(b.id) - amount >= w.number("help.lender_keeps_meals") * meal
            thinks = max(0.3, min(1.5, self.regard(b.id, a.id) / 50.0))      # a friend who keeps their word is lent to sooner
            will = self._rng(a, salt=5519).random() < w.c["help.chance"][int(round(b.leanings["neighbourly"] * 2))] * thinks
            if can and will:                         # the referee's dice, on the lender's own neighbourliness
                self.transfer(t, b.id, a.id, amount, "lent to someone they know")
                a.owes.append({"to": b.id, "amount": amount})
                self.note(t, "was_helped", a, {"by": b.name, "amount": amount})
                self.note(t, "helped", b, {"whom": a.name, "amount": amount})
            return True

        if do == "eat":
            place, key = intent["at"], intent["meal"]
            if a.loc != place:
                return False
            at_home = place == a.home
            price = self.home_meal_price(a) if (at_home and key == "price.meal_home") else w.amount(key)
            staff = key == "price.staff_meal" and place == a.employer
            if not (at_home or staff):
                closes = w.closes_at(place, t)
                if closes is None or closes < t + 30:
                    self.note(t, "found_closed", a, {"wanted": "a meal"})
                    return False
            if self.balance(a.id) < price:
                self.note(t, "could_not_pay", a, {"wanted": "a meal", "price": price})
                return False
            payee = "pool:provisions" if at_home else f"biz:{place}"
            self.transfer(t, a.id, payee, price, "food for a meal at home" if at_home else "meal")
            a.hunger = max(0.0, min(a.hunger - MEAL_RELIEF, 15.0))    # a proper meal fills you
            self.note(t, "meal", a, {"price": price, "where": "home" if at_home else "out"})
            self._begin(a, t, "eat", place, t + (20 if staff else 30))
            return True

        if do == "drink":
            place = intent["at"]
            closes = w.closes_at(place, t) if a.loc == place else None
            if closes is None:
                if a.loc == place:
                    self.note(t, "found_closed", a, {"wanted": "a drink"})
                return False
            pint = w.amount("price.pint_mild")
            minutes = min(int(intent["minutes"]), closes - t)
            pints = max(1, min(4, round(minutes / 35)))
            pints = min(pints, self.balance(a.id) // pint)
            if pints < 1 or minutes < 10:
                return False
            self.transfer(t, a.id, f"biz:{place}", pints * pint, f"{pints} pint(s) of mild")
            again = bool(a.flags.get("pub"))            # already in a pub tonight: this is one more
            a.flags["pub"] = True
            why = [str(x)[:60] for x in (intent.get("why") or [])][:3]          # the mind's own reasons, if it gave any
            self.note(t, "pub_visit", a, {"pints": pints, "spent": pints * pint, **({"why": why} if why else {}),
                                          **({"round": True} if again else {})})
            # Someone who is in the house they promised to be in, at the hour, is keeping their promise, whether
            # the routine sent them or an outside mind simply went.
            wait = int(w.number("promise.wait_minutes", 25))
            due = next((p for p in a.promises if p["state"] in ("made", "going") and p["at"] == place
                        and p["when"] - 30 <= t <= p["when"] + wait), None)
            if due:
                due["state"] = "going"
            self._begin(a, t, "drink", place, t + minutes, pints=pints, **({"promise": due["id"]} if due else {}))
            return True

        if do == "attend":
            place, what = intent["at"], intent.get("what", "")
            if a.loc != place:
                return False
            until = intent["until"]
            if what == "show":
                closes = w.closes_at(place, t)
                seat = w.amount("price.theatre_gallery")
                if closes is None or self.balance(a.id) < seat:
                    return False
                until = min(until, closes)
                self.transfer(t, a.id, f"biz:{place}", seat, "gallery seat")
                a.flags["show"] = True
            else:
                closes = w.closes_at(place, t)
                if closes is None:
                    return False
                until = min(until, closes)
                if what in ("", "church"):
                    a.flags["church"] = True
            if until <= t + 5:
                return False
            self.note(t, "attend", a, {"what": what})
            self._begin(a, t, "attend", place, until, what=what)
            return True

        if do == "seek_work":
            place = intent["at"]
            if a.loc != place:
                return False
            a.flags["sought_work"] = True
            chance = w.number("chance.casual_work_market")
            if self._rng(a, salt=7).random() < chance:
                self.note(t, "casual_work_found", a, {})
                self._begin(a, t, "work", place, t + int(w.number("casual.shift_hours") * 60), casual=True)
            else:
                self.note(t, "casual_work_none", a, {})
                self._begin(a, t, "idle", place, t + 20, why="turned away at the market")
            return True

        raise ValueError(f"unknown intent {do!r}")

    # -------------------------------------------------------------- the loop
    def _wake(self, a: Agent, t: int) -> None:
        """An agent's current activity has ended. Finish it and start the next."""
        if a.act.get("t1") != t:
            return                                  # a stale queue entry
        self._needs(a, t)
        act = a.act
        w = self.world
        leaving_district = False
        if act["kind"] == "walk":
            a.loc = act["place"]
            self.note(t, "arrive", a, {})
            if a.loc == a.home and self.lives_outside(a):
                leaving_district = True
                fare = w.amount("price.fare_return")
                if self.balance(a.id) >= fare:
                    self.transfer(t, a.id, "pool:transport", fare, "fares home and back")
        elif act["kind"] == "work" and act.get("casual"):
            pay = w.amount("wage.casual_day")
            self.transfer(t, f"biz:{a.loc}", a.id, pay, "casual day's pay")
            self.note(t, "casual_pay", a, {"pay": pay})
            self._pay_back(a, t)
        elif act["kind"] == "drink":
            a.drink += act.get("pints", 0)          # what they have had now tells on them, and wears off by the hour
            if a.wants:
                a.wants["drink"] = max(0.0, a.wants["drink"] - act.get("pints", 0) * w.c["want.drink"]["ease_per_pint"])
            if act.get("promise"):
                self._promise_end(a, act["promise"], t)
        elif act["kind"] == "sleep" and not act.get("on") and self._getting_up(a, t):
            return                                  # the body had its say: they sleep on
        a.act = {}
        if leaving_district:
            self._begin(a, t, "idle", a.loc, t + int(w.number("travel.away_minutes")), why="travelling home")
            return

        if a.mind == "external" and not a.plan:
            from .brainslot import build_request
            self.pending[a.id] = build_request(self, a, t)
            return

        for _ in range(8):
            if not a.plan:
                a.decisions += 1
                a.plan = self.brain.next_intents(a, self, t, self._rng(a))
            intent = a.plan.pop(0)
            if not self._apply(a, intent, t):
                a.plan = []
            if a.act:
                return
        self.note(t, "stuck", a, {})
        self._begin(a, t, "idle", a.loc, t + 30, why="could not decide")

    def regard(self, a_id: str, b_id: str) -> float:
        """What a thinks of b, 0 to 100: it starts middling, rises when b keeps their word and falls when they do not."""
        return self._regard.get((a_id, b_id), self.world.c["promise.regard"]["start"] if "promise.regard" in self.world.c else 50.0)

    def _regard_move(self, a_id: str, b_id: str, what: str) -> None:
        if "promise.regard" in self.world.c:
            self._regard[(a_id, b_id)] = max(0.0, min(100.0, self.regard(a_id, b_id) + self.world.c["promise.regard"][what]))

    def _promise_end(self, a: Agent, pid: str, t: int) -> None:
        """Someone has kept an arrangement and their evening there is over. Did the friend come? Kept on both
        sides, regard rises; if the friend never set out, this one was left waiting, and thinks the less of them."""
        mine = next((p for p in a.promises if p["id"] == pid), None)
        if mine is None or mine["state"] != "going":
            return
        mine["state"] = "kept"
        other = self.agents[mine["with"]]
        theirs = next((p for p in other.promises if p["id"] == pid), None)
        if theirs is not None and theirs["state"] in ("going", "kept"):
            self._regard_move(a.id, other.id, "kept")
            self.note(t, "kept_word", a, {"with": other.name})
        else:
            self._regard_move(a.id, other.id, "broken")
            self.note(t, "let_down", a, {"by": other.name})

    def saved(self, a: Agent) -> int:
        """What a person has put by, in farthings: kept apart from the purse they spend from."""
        return self.bal[f"saved:{a.id}"]

    def _draw(self, a: Agent, t: int, amount: int, what_for: str) -> bool:
        amount = min(amount, self.saved(a))
        if amount <= 0:
            return False
        self.transfer(t, f"saved:{a.id}", a.id, amount, "drawn from what was put by")
        self.note(t, "drew_savings", a, {"amount": amount, "for": what_for})
        return True

    def _pay_back(self, a: Agent, t: int) -> None:
        """Money has come in: pay back what was lent, as far as it can be spared (two plain meals are kept)."""
        keep = 2 * self.world.amount("price.meal_home")
        for n, debt in enumerate(list(a.owes)):
            if self.balance(a.id) - debt["amount"] < keep:
                break
            if "promise.repay_chance" in self.world.c and a.leanings and (
                    self._rng(a, salt=8101 + n).random() >= self.world.c["promise.repay_chance"][int(round(a.leanings["steady"] * 2))]):
                if not debt.get("put_off"):          # they could pay, and do not: the lender thinks the less of them
                    debt["put_off"] = True
                    self._regard_move(debt["to"], a.id, "broken")
                    self.note(t, "put_off", a, {"to": self.agents[debt["to"]].name, "amount": debt["amount"]})
                continue
            self.transfer(t, a.id, debt["to"], debt["amount"], "paid back")
            self.note(t, "repaid", a, {"to": self.agents[debt["to"]].name, "amount": debt["amount"]})
            if not debt.get("put_off"):
                self._regard_move(debt["to"], a.id, "kept")
            a.owes.remove(debt)

    def _getting_on(self, a: Agent, t: int) -> None:
        """Payday, the week's wage in hand and the housekeeping handed over. Character works both ways
        (Gus, 4 December 2026): debts to neighbours are paid back; a run of weeks without lateness may earn the
        steady a rise; the careful put something by. Every figure is the pack's, and every one a guess."""
        w = self.world
        if not a.leanings or "save.share" not in w.c:
            return
        self._pay_back(a, t)
        a.good_weeks = 0 if a.late_this_week else a.good_weeks + 1
        a.late_this_week = False
        if (a.good_weeks >= w.number("work.rise_after_weeks")
                and self._rng(a, salt=6151).random() < w.number("work.rise_chance") * lean(a, "steady")):
            rise = max(4, int(a.wage * w.number("work.rise_share")) // 4 * 4)       # to the nearest penny
            a.wage += rise
            a.good_weeks = 0
            self.note(t, "rise", a, {"by": rise, "wage": a.wage})
        meal = w.amount("price.meal_home")
        spare = self.balance(a.id) - a.rent - a.arrears - 14 * meal
        put_by = int(spare * w.c["save.share"][int(round(a.leanings["thrift"] * 2))]) if spare > 0 else 0
        if put_by > 0:
            self.transfer(t, a.id, f"saved:{a.id}", put_by, "put by")
            self.note(t, "put_by", a, {"amount": put_by, "saved": self.saved(a)})

    def _dock(self, a: Agent, t: int, minutes_late: int) -> None:
        """What lateness costs: pay for the time lost, by the quarter-hour, taken off on payday; and for a
        while afterwards the person is on their guard. (How employers really treated lateness in 1927 is not
        known: the pack's two figures are guesses.)"""
        w = self.world
        if "work.dock_by_minutes" not in w.c or not a.wage or not a.shift:
            return
        week = self._shift_minutes.get(a.shift)
        if week is None:                             # the length of this shift's working week, counted once
            week, s = 0, t - minute_of_day(t)
            for _ in range(60):
                opens = w.shifts.next_opening(a.shift, s - 1) if not w.shifts.is_open(a.shift, s) else s
                if opens is None or opens >= t - minute_of_day(t) + 7 * DAY:
                    break
                ends = w.shifts.closes_at(a.shift, opens)
                week += ends - opens
                s = ends + 1
            self._shift_minutes[a.shift] = week
        step = int(w.number("work.dock_by_minutes"))
        lost = -(-minutes_late // step) * step        # each begun quarter-hour counts
        pay = min(a.wage - a.docked, int(a.wage * lost / max(week, 1)))
        if pay > 0:
            a.docked += pay
            a.careful_until = t + int(w.number("work.careful_days")) * DAY
            self.note(t, "docked", a, {"minutes": lost, "pay": pay})

    def _getting_up(self, a: Agent, t: int) -> bool:
        """The body's say in getting up. True if the person sleeps on instead.

        Stage one of the character engine (docs/character_engine.md). A person means to get up at t. The
        referee throws seeded dice once: the chance of sleeping through rises with the drink still telling on
        them and with how short of sleep they are; someone with a great deal of drink still on them may be too
        ill to get up at all. The mind has no say in it. Every figure is the pack's (`body.`), and what
        happened is logged with its cause, so that a late arrival at work can say why."""
        w = self.world
        if "body.oversleep.base_chance" not in w.c:
            return False
        r = self._rng(a, salt=4409)
        tired = max(0.0, a.fatigue - w.number("body.rested_below"))
        if a.drink >= w.number("body.laid_up.pints_left") and r.random() < w.number("body.laid_up.chance"):
            lo, hi = w.number("body.laid_up.hours_least"), w.number("body.laid_up.hours_most")
            why, minutes = "laid up", int(60 * (lo + (hi - lo) * r.random()))
        else:
            chance = (w.number("body.oversleep.base_chance") + w.number("body.oversleep.per_pint_left") * a.drink
                      + w.number("body.oversleep.per_point_tired") * tired)
            if a.leanings:                               # the steady have their ways of getting up; the easy-going less so
                chance *= 1.0 + w.number("body.oversleep.steady_scale", 0.0) * (0.5 - steady_now(a, t))
            if a.household.get("someone_at_home"):       # and a wife, a mother or the household of the house gets a person up
                chance *= w.number("body.oversleep.someone_at_home", 1.0)
            chance = min(w.number("body.oversleep.most_chance"), chance)
            if r.random() >= chance:
                return False
            lo, hi = w.number("body.oversleep.minutes_least"), w.number("body.oversleep.minutes_most")
            why, minutes = "slept through", int(r.triangular(lo, hi, lo))      # most sleep on a little, few for long
        shift = None                                 # the shift they were getting up for, if any
        if a.employed and a.shift:
            shift = w.shifts.opened_at(a.shift, t)
            if shift is None:
                shift = w.shifts.next_opening(a.shift, t)
        a.woke = {"why": why, "minutes": minutes, "pints": round(a.drink, 1), "tiredness": round(a.fatigue),
                  "meant": t, "for_shift": shift}
        cause = {k: a.woke[k] for k in ("why", "minutes", "pints", "tiredness")}
        self.note(t, "laid_up" if why == "laid up" else "overslept", a, cause)
        if shift is not None:                        # will they miss the whole of it?
            ends = w.shifts.closes_at(a.shift, max(shift, t))
            if ends is not None and t + minutes + self.trip_minutes(a, a.home, a.employer) >= ends:
                self.note(t, "stayed_away", a, {"shift_began": shift, "cause": cause})
                a.late_this_week = True
        self._begin(a, t, "sleep", a.loc, t + minutes, on=True)
        return True

    def submit(self, agent_id: str, intents: list[dict]) -> None:
        """Hand in an external mind's decision for a waiting agent."""
        a = self.agents[agent_id]
        req = self.pending.pop(agent_id)
        t = req["t"]
        a.plan = list(intents)
        a.decisions += 1
        for _ in range(8):
            if not a.plan:
                break
            intent = a.plan.pop(0)
            if not self._apply(a, intent, t):
                self.note(t, "refused", a, {"intent": intent.get("do")})
                a.plan = []
            if a.act:
                return
        self._begin(a, t, "idle", a.loc, t + 15, why="intent not possible")

    def run_until(self, t_end: int) -> str:
        """Advance the world to t_end. Returns 'done', or 'waiting' if an
        external mind owes a decision (the clock stops until it is submitted)."""
        self.start()
        while self._q and self._q[0][0] <= t_end:
            if self.pending:
                return "waiting"
            t, _seq, kind, ref = heapq.heappop(self._q)
            assert t >= self.t, "time ran backwards"
            self.t = t
            if kind == "agent":
                self._wake(self.agents[ref], t)
            else:
                self._system(ref, t)
        if self.pending:
            return "waiting"
        self.t = max(self.t, t_end)
        return "done"

    # --------------------------------------------------------- the clockwork
    def _system(self, what: str, t: int) -> None:
        w = self.world
        if what == "audit":
            from .invariants import check_all
            self.violations.extend(check_all(self, t))
        elif what == "payday":
            for a in self.agents.values():
                if a.employed and a.wage:
                    self.transfer(t, f"biz:{a.employer}", a.id, a.wage - a.docked, "week's wages")   # less what lateness cost
                    a.docked = 0
                    self._housekeeping(a, t)
                    self._getting_on(a, t)
            self.note(t, "payday", None, {})
        elif what == "rent":
            for a in self.agents.values():
                if not a.rent:
                    continue
                due = a.rent + a.arrears
                short = due - max(0, self.balance(a.id))
                if short > 0:                         # what was put by is for a week like this
                    self._draw(a, t, short, "the rent")
                paid = min(due, max(0, self.balance(a.id)))
                self.transfer(t, a.id, f"landlord:{a.home}", paid, "week's rent")
                a.arrears = due - paid
                if a.arrears:
                    self.note(t, "rent_arrears", a, {"owing": a.arrears})
            self.note(t, "rent_day", None, {})
        elif what == "settle":
            for acct in sorted(self.bal):
                if acct.startswith(("biz:", "landlord:", "pool:")):
                    b = self.bal[acct]
                    if b > 0:
                        self.transfer(t, acct, EXTERNAL, b, "week's takings banked")
                    elif b < 0:
                        self.transfer(t, EXTERNAL, acct, -b, "week's shortfall met from outside trade")
            self.note(t, "settle", None, {})
        elif what == "midnight":
            from .invariants import check_all
            self.violations.extend(check_all(self, t))
            self._close_day(t)
            for a in self.agents.values():
                a.flags = {k: v for k, v in a.flags.items() if k in ("break_at", "no_food_until", "shift_begun")}
            self._schedule_system(t)

    def _close_day(self, t: int) -> None:
        persons = [a for a in self.agents.values() if a.visit is None]      # visitors for an occasion are not counted
        cash = sorted(self.bal[a.id] for a in persons)
        stats = {
            "day": day_index(t) - 1,
            "events": dict(sorted(self._day_counts.items())),
            "median_cash": cash[len(cash) // 2] if cash else 0,
            "broke": sum(1 for c in cash if c < self.world.amount("price.meal_home")),
            "people": len(persons),
            "very_hungry": sum(1 for a in persons if a.hunger >= 90),
            "in_arrears": sum(1 for a in persons if a.arrears > 0),
            "late_for_work": self._day_counts.get("late_for_work", 0),
            "slept_through": self._day_counts.get("overslept", 0),
            "stayed_away": self._day_counts.get("stayed_away", 0),
            "sleep_hours_per_person": round(self._day_minutes.get("sleep", 0) / 60 / max(1, len(persons)), 2),
            "work_hours_per_worker": round(self._day_minutes.get("work", 0) / 60 / max(1, sum(1 for a in persons if a.employed)), 2),
        }
        if stats["day"] < 0:
            self.lead_in = stats          # the hours before 1 January are not a whole day: kept apart from the daily figures
        else:
            self.daily.append(stats)
        self._day_counts = defaultdict(int)
        self._day_minutes = defaultdict(int)
        self.flush()

    def flush(self) -> None:
        if self._events:
            self.world.store.write_events(self._events)
            self._events = []
        if self._ledger:
            self.world.store.write_ledger(self._ledger)
            self._ledger = []
        self.world.store.commit()

    # ------------------------------------------------------------- reporting
    def where(self, a: Agent, t: int) -> tuple[float, float]:
        """Latitude and longitude of a person at time t (the current activity only)."""
        w = self.world
        act = a.act
        if act.get("kind") == "walk":
            p_from, p_to = w.premises[act["from"]], w.premises[act["place"]]
            span = max(1, act["t1"] - act["t0"])
            path = w.street.route(p_from.junction, p_to.junction)
            return w.street.point_on_route(path, (t - act["t0"]) / span)
        p = w.premises[a.loc]
        return p.lat, p.lon

    def purse(self, a: Agent) -> str:
        return money.fmt(self.bal[a.id])
