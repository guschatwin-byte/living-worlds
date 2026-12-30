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
from .clock import DAY, day_index, fmt, minute_of_day, minute_from, weekday, to_datetime
from .world import World

EXTERNAL = "EXTERNAL"          # the rest of the economy, outside the district

# How fast needs change, in points per hour (0..100 scales).
HUNGER_AWAKE, HUNGER_ASLEEP = 7.0, 2.5
FATIGUE_AWAKE, FATIGUE_WORK, FATIGUE_ASLEEP = 4.4, 5.2, -12.5
MEAL_RELIEF = 48.0

CUSTOMER_ACTS = {"eat", "drink", "attend"}
# What a person carries past midnight of their day's notes: the rest are wiped when the day turns.
KEPT_OVERNIGHT = ("break_at", "no_food_until", "shift_begun", "break_shift", "break_trig", "dinner_at", "tea_at", "dined", "had_tea", "waited", "full")


# What the referee knows how to try, and what each needs (ledger job 12). An outside mind's intent that is not one of
# these, or lacks what it needs, is refused and logged, and the mind is asked again: never a crash, and never the
# routine rules deciding for him.
INTENT_NEEDS = {"move": ("to",), "eat": ("at", "meal"), "drink": ("at", "minutes"), "work": ("until",),
                "sleep": ("until",), "idle": ("until",), "attend": ("at", "until"), "seek_work": ("at",),
                "talk": ("to", "say"), "take_bed": ("at",), "arrange": ("with", "at", "when"), "ask_help": ("of",),
                "draw": ("amount",), "go_beyond": ("by", "until"), "ask_for_work": ("to", "say"),
                "ask_way": ("to", "for"), "buy_paper": ("at",), "write_to": ("at", "say"), "pawn": ("at", "what"),
                "redeem": ("at", "what"), "bet": ("at", "stake", "on"), "collect": ("at",), "beat": ("at", "until"), "buy": ("at", "what")}
WHOLE_MINUTES = ("until", "minutes", "when", "amount")
CLOCK_MINUTES = ("until", "when")           # read as a minute, or as a time the way the request's clock gives it
# Gus, 8 December, the edges: "he cannot die before go-live; if the dice would kill him the run stops and asks Gus".
# Nothing in the simulation yet kills anyone; the day it does, it logs one of these, and the run stops at once.
DEATHS = ("died",)


# What a step that did not come off was logged as, where the event carries no words of its own: for his own mind.
WHY_IN_WORDS = {"no_room": "there was no bed free", "no_beds_here": "no beds are let there", "found_closed": "it was shut",
                "nobody_serving": "nobody was serving", "found_full": "every seat was taken", "kept_at_post": "he could not leave his post",
                "no_paper_here": "no newspaper is sold there", "no_runner": "nobody there was taking bets",
                "thought_better": "he thought better of it"}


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
        self.read_pack()
        self._regard: dict[tuple[str, str], float] = {}      # what one person thinks of another they know (lw/promises.py)
        self._pseq = 0
        self.bal: dict[str, int] = defaultdict(int)
        self._q: list[tuple] = []
        self._qseq = 0
        self._eseq = 0
        self._lseq = 0
        self._events: list[tuple] = []
        self._ledger: list[tuple] = []
        self.pending: dict[str, dict] = {}        # decisions awaited from external minds ('author:<id>': a reply to them)
        self.talks: dict[tuple, list] = {}        # what has passed between two people, in order, never rewritten (lw/talk.py)
        self.said_true: list[dict] = []           # what people have said of the world that is kept and stays true (lw/people.py, job 72)
        self.circle_acted: dict[str, int] = {}    # when each of the people around him last did anything about him (lw/circle.py)
        self.weighs_words = False                 # whether what he says is judged before the dice (lw/words.py, job 73): set by the run
        self.timeline: dict[str, list] | None = defaultdict(list) if record_timeline else None
        self.daily: list[dict] = []
        self._day_counts: dict[str, int] = defaultdict(int)
        self._day_minutes: dict[str, int] = defaultdict(int)
        self.violations: list[str] = []
        self._started = False
        self.asks_gus: str | None = None          # set if the run must stop and ask Gus (DEATHS)
        # Who is serving where (docs/serving.md). A place with staff of its own is watched while it is open:
        # if nobody of its staff is there and at work, that is written to the log with the reason.
        self._staff: dict[str, list[Agent]] = defaultdict(list)
        for a in agents:
            if a.employer and a.visit is None:
                self._staff[a.employer].append(a)
        self._serving: dict[str, int] = defaultdict(int)     # how many of a place's own people are serving there now
        self._empty: dict[str, tuple[int, int, str]] = {}    # open with nobody serving: since when, until when at most, and why
        self._seated: dict[str, int] = defaultdict(int)      # customers eating in each eating place now

    def read_pack(self) -> None:
        """Read the figures the engine keeps to hand from the pack. Run when the engine is made, and again when a
        saved day is picked up (lw/checkpoint.py), so a corrected figure holds from the next day on."""
        world = self.world
        self._wears_off = world.number("body.drink.wears_off_per_hour", 0.0)     # drink: pints an hour
        self._memory_keep = int(world.number("record.memory_keep", 0))
        # Wants (lw/character.py): how fast each builds through the waking day and how fast company eases it.
        self._wants = [(k, world.c[f"want.{k}"]["rise_per_hour"], world.c[f"want.{k}"].get("ease_per_hour", 0.0), WANT_LEANING[k])
                       for k in WANTS] if "want.company" in world.c else []
        self._shift_minutes: dict[str, int] = {}             # how long each shift's working week is
        self._watched = {pid for pid in world.premises if world.type_of(pid).get("staff")}
        self._seats: dict = dict(world.c["meal.seats"]) if "meal.seats" in world.c else {}
        self._near: dict[str, list] = {}                     # eating places near each place, worked out once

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
            if a.newcomer is not None:               # 1927 Gus (lw/arrival.py): here, with what he brought, and no bed
                if a.newcomer["cash"]:
                    self.transfer(t0, EXTERNAL, a.id, a.newcomer["cash"], "what he arrived with")
                a.bed_until = t0
                self.note(t0, "arrived", a, {"with": a.newcomer["cash"]})
                self._begin(a, t0, "idle", a.loc, t0 + 1, why="just arrived")
                continue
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
                a.flags["shift_begun"] = w.shifts.opened_at(a.shift, t0)
                self._begin(a, t0, "work", a.employer, w.shifts.closes_at(a.shift, t0))
            elif evening:
                self._begin(a, t0, "idle", a.home, t0 + 1 + r.randrange(0, 15), why="at home")
            else:
                wake = t0 + a.wake_default
                nxt = w.shifts.next_opening(a.shift, t0) if a.employed and a.shift else None
                if nxt is not None:
                    wake = max(t0 + 1, min(wake, nxt - self.trip_minutes(a, a.home, a.employer) - 45))
                self._begin(a, t0, "sleep", a.home, wake)
        for pid in sorted(self._watched):
            if not self._serving[pid]:
                self._now_empty(pid, t0)
        self._schedule_system(t0 - minute_of_day(t0), after=t0)

    def _schedule_system(self, day0: int, after: int | None = None) -> None:
        """Queue the clockwork that is not a person: paydays, rent, audits. On the day the run begins only
        what falls later than the start is queued (so wages are not paid again at six on the first evening:
        the cash people start with stands for them)."""
        def push(t: int, ref: str) -> None:
            if after is None or t > after:
                self._push(t, "sys", ref)

        push(day0 + DAY, "midnight")
        w, wd0 = self.world, weekday(day0)
        for pid in sorted(self._watched):                   # each place's opening: is anyone there to serve?
            if w.hours.rules[w.hours_rule(pid)] is None:    # never shuts: looked at when the day turns
                continue
            for a_, _b in w.hours.spans_on(w.hours_rule(pid), wd0):
                push(day0 + a_, "opens:" + pid)
            for a_, _b in w.special_open.get(pid, ()):
                if day0 <= a_ < day0 + DAY:
                    push(a_, "opens:" + pid)
        for hour in (3, 9, 13, 16, 20, 22):
            push(day0 + hour * 60 + 7, "audit")
        if "circle.think_at" in w.c and any(a.mind == "external" for a in self.agents.values()):
            push(day0 + int(w.number("circle.think_at")), "circle")      # the people around him think of him (lw/circle.py)
        if "night.audience" in w.c:                         # tonight's audience is drawn (lw/afterdark.py)
            push(day0 + int(w.c["night.audience"]["decide_at"]), "evening")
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
        if kind in DEATHS and a is not None and a.mind == "external":
            self.asks_gus = f"the dice would kill {a.name} at {t} ({json.dumps(data or {})[:200]}): Gus decides (his rule of 8 December)"
        if a is not None and a.mind == "external":                       # his own days, as he would remember them (lw/own.py)
            from .own import note as own_note
            own_note(self, a, t, kind, place if place is not None else a.loc, data or {})
        if a is not None and kind in NOTABLE and self._memory_keep:      # the person remembers it (lw/record.py)
            a.memory.append({"t": t, "kind": kind, "data": data or {}})
            if len(a.memory) > self._memory_keep:
                del a.memory[0]

    def _needs(self, a: Agent, t: int) -> None:
        """Bring hunger, fatigue and drink up to date for the time that has passed."""
        hours = (t - a.needs_t) / 60.0
        if hours <= 0:
            return
        if a.act.get("kind") == "away":              # beyond the district nothing is simulated, his body included
            a.needs_t = t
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
        serving = (place == a.employer and a.visit is None
                   and ((kind == "work" and not extra.get("casual")) or (kind == "eat" and extra.get("at_post"))))
        self._post(a, place if serving else None, t)
        self._day_minutes[kind] += until - t
        if self.timeline is not None:
            self.timeline[a.id].append((t, until, kind, extra.get("from", place), place, extra.get("what", "")))
        self._push(until, "agent", a.id)

    # ------------------------------------------------------- who is serving
    def _post(self, a: Agent, place: str | None, t: int) -> None:
        """Keep count of who is serving where. A place of work that is open with none of its own people
        serving is unattended; the spell is written to the log when it ends, with the reason."""
        old = a.post
        if old == place:
            return
        a.post = place
        if old:
            self._serving[old] -= 1
            if self._serving[old] == 0:
                self._now_empty(old, t)
        if place:
            self._serving[place] += 1
            if self._serving[place] == 1 and place in self._empty:
                self._end_empty(place, t)

    def _now_empty(self, place: str, t: int) -> None:
        if place not in self._watched or place in self._empty:
            return
        until = self.world.closes_at(place, t)
        if until is not None and until > t:
            self._empty[place] = (t, until, self._why_empty(place, t))

    def _why_empty(self, place: str, t: int) -> str:
        """Why nobody is serving at an open place. 'left their post': someone had begun the shift and is not
        serving. 'late or absent': those due have not come in (each has its own cause in the log, which the
        lateness bar holds them to). 'nobody due': none of the staff has a shift at this hour."""
        w, why = self.world, "nobody due"
        for s in self._staff.get(place, ()):
            began = w.shifts.opened_at(s.shift, t) if s.shift else None
            if began is None:
                continue
            if s.flags.get("shift_begun") == began:
                return "left their post"
            why = "late or absent"
        return why

    def _end_empty(self, place: str, t: int) -> None:
        since, until, why = self._empty.pop(place)
        end = min(t, until)
        if end > since:
            self.note(t, "unattended", None, {"from": since, "minutes": end - since, "why": why,
                                              "kind": self.world.premises[place].type}, place=place)

    def on_duty(self, a: Agent, t: int) -> bool:
        """Is this person's shift on, or are they kept on for an occasion?"""
        w = self.world
        return bool(a.employed and a.shift and (w.shifts.is_open(a.shift, t)
                                                or w.kept_on_until(a.employer, a.shift, t) is not None))

    def last_one(self, a: Agent, t: int) -> bool:
        """Is this person, on duty at their own place of work while it is open, the only one there to serve?
        (Asked when they are between one thing and the next, so they are not themselves counted.)"""
        e = a.employer
        return bool(e and a.loc == e and e in self._watched and not self._serving[e]
                    and self.on_duty(a, t) and self.world.is_open(e, t))

    def cover(self, a: Agent, t: int) -> str:
        """For someone on duty who wants to stop for a meal. 'free': the place is shut, or another of its
        people is serving. 'wait': the others are out at their own meal and will be back. 'alone': there
        is nobody else to serve. Anyone standing in the place can see which it is."""
        if not self.last_one(a, t):
            return "free"
        w = self.world
        back_within = int(w.number("meal.back_within", 75))
        for s in self._staff.get(a.employer, ()):
            began = w.shifts.opened_at(s.shift, t) if s.shift else None
            if s is not a and began is not None and s.flags.get("shift_begun") == began \
                    and t - s.flags.get("break_at", t - DAY) <= back_within:
                return "wait"
        return "alone"

    def someone_serving(self, place: str) -> bool:
        """True unless this is a place with staff of its own and none of them is serving now."""
        return place not in self._watched or self._serving[place] > 0

    def hungry_at(self, a: Agent, t: int, level: float) -> int:
        """The minute at which this person, awake, will be as hungry as that."""
        return t + max(1, int((level - a.hunger) / HUNGER_AWAKE * 60) + 1)

    def eateries_near(self, loc: str) -> list[tuple[int, str, str, int]]:
        """The eating places within a quarter of an hour's walk: minutes, place, the price it charges by,
        and that price in farthings. Nearest first."""
        near = self._near.get(loc)
        if near is None:
            w, near = self.world, []
            for kind, tmpl in sorted(w.types.items()):
                key = tmpl.get("meal")
                if not key:
                    continue
                for pid in w.of_type(kind):
                    walk = w.walk_minutes(loc, pid)
                    if walk <= 15:
                        near.append((walk, pid, key, w.amount(key)))
            near.sort()
            self._near[loc] = near
        return near

    # ----------------------------------------------------------------- referee
    def _apply(self, a: Agent, intent: dict, t: int) -> bool:
        """Try to carry out one intent. True if it started (or needed nothing)."""
        w = self.world
        do = intent["do"]

        # The last one serving at an open place does not walk away from it or sit down in the back: they may
        # work on, or eat at their post. (Walking out is not modelled: nobody can yet be sacked for it.)
        if do in ("move", "eat", "drink", "attend", "idle") and self.last_one(a, t) \
                and not (do == "eat" and intent.get("at_post") and intent.get("at") == a.employer) \
                and not (do == "move" and intent.get("to") == a.loc):
            self.note(t, "kept_at_post", a, {"wanted": do})
            return False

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
            if not casual and not a.employed and a.taken_on:      # a turn he was given by asking (lw/hiring.py)
                from .hiring import start_turn
                return start_turn(self, a, t, intent.get("until"))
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
            if intent.get("waiting") and a.flags.get("waited") != a.flags.get("shift_begun"):
                a.flags["waited"] = a.flags.get("shift_begun")      # once a shift: their dinner waits on a workmate's
                self.note(t, "waited_for_cover", a, {})
            self._begin(a, t, "work", a.loc, intent["until"], casual=casual)
            return True
        if do == "beat":                                  # a constable standing at a point of his round (lw/afterdark.py)
            cfg = w.c.get("beat")
            if not cfg or a.job not in cfg["jobs"] or a.loc != intent.get("at") or not self.on_duty(a, t):
                return False
            self._begin(a, t, "work", a.loc, intent["until"], beat=True, what="on his beat")
            return True

        if do == "take_bed":                         # someone with no home pays for a bed (lw/arrival.py)
            from .arrival import bed_price, beds_free, bed_ends
            place = intent.get("at")
            if a.loc != place or a.bed_until is None:
                return False
            price = bed_price(w, place)
            if price is None:
                self.note(t, "no_beds_here", a, {})
                return False
            if not beds_free(self, place, t):
                self.note(t, "no_room", a, {"wanted": "a bed"})
                return False
            if self.balance(a.id) < price[0]:
                self.note(t, "could_not_pay", a, {"wanted": "a bed", "price": price[0]})
                return False
            self.transfer(t, a.id, f"biz:{place}", price[0], "a bed")
            a.home, a.bed_until = place, bed_ends(t, price[1])
            self.note(t, "took_bed", a, {"price": price[0], "until": a.bed_until})
            self._begin(a, t, "idle", place, t + 1, why="has a bed")
            return True

        if do == "sleep":
            if a.loc != a.home or (a.bed_until is not None and a.bed_until <= t):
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

        if do == "go_beyond":                        # off the map, as people who live outside go (Gus, 8 December);
            from .beyond import go                   # what it costs, and does to him, is lw/beyond.py's (job 34)
            return go(self, a, intent, t)

        if do == "talk":                             # say something to someone here (lw/talk.py); their reply is the author's
            b, said = self.agents.get(intent.get("to")), str(intent.get("say", "")).strip()
            if not self._can_talk(a, b, said):
                return False
            self._talk(a, b, said, t)
            return True

        if do == "ask_for_work":                     # ask someone here for work: the referee decides (lw/hiring.py, job 35)
            from .hiring import ask, begin_turn
            b, said = self.agents.get(intent.get("to")), str(intent.get("say", "")).strip()
            if not self._can_talk(a, b, said):
                return False
            from . import words
            if words.weighed(self, a) and words.dice_wait_on(self, a, b, a.loc, t):
                # Job 73: what he says is judged against who he is asking before the dice are thrown. The clock
                # stops for the judging as it does for a reply; `submit_weigh` then carries the asking through.
                self.pending["weigh:" + a.id] = words.request(self, a, b, said, t, "ask_for_work")
                self._begin(a, t, "idle", a.loc, t + int(w.number("talk.minutes")), why="talking", to=b.id)
                return True
            out, what_happens, turn = ask(self, a, b, a.loc, t)
            self.note(t, "asked_for_work", a, out)
            self._talk(a, b, said, t, what_happens=what_happens)
            if turn:                                 # set to it straight after a few words
                a.plan = [{"do": "work", "until": turn[1]}]
            return True

        if do == "ask_way":                          # ask someone here where to find something (lw/edge.py, job 48)
            from .edge import ask_way
            b, what = self.agents.get(intent.get("to")), str(intent.get("for", "")).strip()
            said = str(intent.get("say", "")).strip() or f"Excuse me, where would I find {what}?"
            if not what or not self._can_talk(a, b, said):
                return False
            out, what_happens = ask_way(self, a, b, what, t)
            self.note(t, "asked_the_way", a, out)
            self._talk(a, b, said, t, what_happens=what_happens)
            return True

        if do in ("buy_paper", "write_to", "pawn", "redeem", "bet", "collect", "buy"):     # lw/edge.py, jobs 47, 28
            from . import edge
            place = intent["at"]
            if do == "buy_paper":
                return edge.buy_paper(self, a, place, t)
            if do == "write_to":
                return edge.write_to(self, a, place, str(intent["say"]), t)
            if do == "pawn":
                return edge.pawn(self, a, place, str(intent["what"]), t)
            if do == "redeem":
                return edge.redeem(self, a, place, str(intent["what"]), t)
            if do == "buy":
                return edge.buy(self, a, place, str(intent["what"]), t)
            if do == "bet":
                return edge.bet(self, a, place, str(intent["stake"]), str(intent["on"]), t)
            return edge.collect(self, a, place, t)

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
            if a.mind == "external" and not (free and agrees and b.mind != "external"):
                self.note(t, "turned_down", a, {"with": b.name, "why": "not free" if not free else "would rather not"})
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
            at_work = place == a.employer
            at_post = bool(intent.get("at_post")) and at_work
            # Their own food: a meal at home, or one carried to work or sent out for and eaten there.
            own_food = key == "price.meal_home" and (at_home or (at_work and (at_post or intent.get("carried"))))
            price = self.home_meal_price(a) if own_food else w.amount(key)
            staff = key == "price.staff_meal" and at_work
            customer = not (own_food or staff)
            if customer:
                closes = w.closes_at(place, t)
                if closes is None or closes < t + 30:
                    self.note(t, "found_closed", a, {"wanted": "a meal"})
                    return False
                if not self.someone_serving(place):
                    a.flags.setdefault("full", {})[place] = t + DAY
                    a.flags["turned_away"] = t
                    self.note(t, "nobody_serving", a, {"wanted": "a meal"})
                    return False
                seats = self._seats.get(w.premises[place].type)
                if seats is not None and self._seated[place] >= seats:
                    a.flags.setdefault("full", {})[place] = t + int(w.number("meal.full_puts_off_days", 1) * DAY)
                    a.flags["turned_away"] = t
                    self.note(t, "found_full", a, {"wanted": "a meal"})
                    return False
            if self.balance(a.id) < price:
                self.note(t, "could_not_pay", a, {"wanted": "a meal", "price": price})
                return False
            payee = "pool:provisions" if own_food else f"biz:{place}"
            self.transfer(t, a.id, payee, price, "food for a meal at home" if at_home
                          else ("food carried to work or sent out for" if own_food else "meal"))
            a.hunger = max(0.0, min(a.hunger - MEAL_RELIEF, 15.0))    # a proper meal fills you
            self.note(t, "meal", a, {"price": price, "where": "home" if at_home else ("work" if (own_food or staff) else "out")})
            extra = {}
            if at_post:
                extra = {"at_post": True, "what": "at their post"}
                self.note(t, "ate_at_post", a, {})
            elif own_food and at_work and not at_home:
                self.note(t, "tea_at_work" if intent.get("tea") else "carried_dinner", a, {})
            if customer:
                extra["seat"] = True
                self._seated[place] += 1
                ease = w.number("meal.company_ease", 0)
                if ease and a.wants:                      # someone they know is eating here too: a meal in company
                    for b_id in sorted(getattr(self, "knows", {}).get(a.id, ())):
                        b = self.agents[b_id]
                        if b.loc == place and b.act.get("kind") == "eat":
                            a.wants["company"] = max(0.0, a.wants["company"] - ease)
                            self.note(t, "ate_with", a, {"whom": b.name})
                            break
            self._begin(a, t, "eat", place, t + (30 if (customer or at_home) else 20), **extra)
            return True

        if do == "drink":
            place = intent["at"]
            closes = w.closes_at(place, t) if a.loc == place else None
            if closes is None:
                if a.loc == place:
                    self.note(t, "found_closed", a, {"wanted": "a drink"})
                return False
            if not self.someone_serving(place):
                a.flags["pub"] = True                     # nobody behind the bar: no drink there tonight
                self.note(t, "nobody_serving", a, {"wanted": "a drink"})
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

        if do == "seek_work":                        # the morning call-on at a market; anywhere else a man asks (ask_for_work)
            place = intent["at"]
            if a.loc != place or w.premises[place].type != "market":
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
        elif act["kind"] == "work" and act.get("hire"):
            from .hiring import turn_done
            turn_done(self, a, t)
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
        elif act["kind"] == "away":
            from .beyond import back
            self.note(t, "came_back", a, back(self, a, t))
        if act["kind"] == "eat" and act.get("seat"):
            self._seated[act["place"]] -= 1
        a.act = {}
        self._post(a, None, t)
        if leaving_district:
            self._begin(a, t, "idle", a.loc, t + int(w.number("travel.away_minutes")), why="travelling home")
            return

        if a.mind == "external":
            if act["kind"] not in ("sleep", "away"):     # someone here may have something to say to him (lw/circle.py)
                from .circle import to_him
                to_him(self, a, t)
        elif a.errand is not None:
            from .circle import at_leisure
            at_leisure(self, a, t)
        if a.mind == "external" and not a.plan:
            from .brainslot import build_request
            self.pending[a.id] = build_request(self, a, t)
            return

        for _ in range(8):
            if not a.plan:
                if a.mind == "external":             # a step was refused: he decides again, not the routine
                    from .brainslot import build_request
                    self.pending[a.id] = build_request(self, a, t)
                    return
                a.decisions += 1
                a.plan = self.brain.next_intents(a, self, t, self._rng(a))
            intent = a.plan.pop(0)
            if not (self._try(a, intent, t) if a.mind == "external" else self._apply(a, intent, t)):
                a.plan = []
            if a.act:
                return
        self.note(t, "stuck", a, {})
        self._begin(a, t, "idle", a.loc, t + 30, why="could not decide")

    def _can_talk(self, a: Agent, b, said: str) -> bool:
        return not (b is None or b is a or b.loc != a.loc or b.act.get("kind") in ("sleep", "walk", "away") or not said
                    or self.world.premises[a.loc].type in ("gateway", "beyond"))

    def _talk(self, a: Agent, b: Agent, said: str, t: int, what_happens: str | None = None,
              landed: str | None = None, begun: bool = False) -> None:
        """He says something to someone here; the author is asked for their reply (lw/talk.py). `what_happens` is the
        referee's ruling the reply must fit, where there is one (asking for work, lw/hiring.py)."""
        from .talk import no_words, request as talk_request
        pair = tuple(sorted((a.id, b.id)))
        req = talk_request(self, a, b, said, t)
        if what_happens:
            req["what_happens"] = what_happens
        if landed:
            req["how_his_words_landed"] = landed
        self.talks.setdefault(pair, []).append({"t": t, "by": a.id, "name": a.name, "words": said[:600], "at": a.loc})
        self.note(t, "said", a, {"to": b.id, "words": said[:600]})
        knows = getattr(self, "knows", None)
        if knows is not None:                    # talking makes them acquainted
            knows.setdefault(a.id, set()).add(b.id)
            knows.setdefault(b.id, set()).add(a.id)
        if no_words(b):                          # standing rule 2: no words for a public figure or anyone alive today
            self.note(t, "no_words", b, {"to": a.id, "why": "standing rule 2"})
        else:
            self.pending["author:" + a.id] = req
        if not begun:
            self._begin(a, t, "idle", a.loc, t + int(self.world.number("talk.minutes")), why="talking", to=b.id)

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
            if not self._try(a, intent, t):
                a.plan = []
            if a.act:
                return
        if self.last_one(a, t):
            self._begin(a, t, "work", a.loc, t + 15)
        else:
            self._begin(a, t, "idle", a.loc, t + 15, why="intent not possible")

    def _try(self, a: Agent, intent, t: int) -> bool:
        """An outside mind's step, tried; if it does not come off, he knows it and why (ledger job 65). Without that
        he stood at the BBC for some eight hours on 12 January, handing in a letter that was refused each time."""
        first = len(self._events)
        done = self._attempt(a, intent, t)
        do = str(intent.get("do", "")).strip().lower() if isinstance(intent, dict) else ""
        about = str(intent.get("at") or intent.get("to") or "") if isinstance(intent, dict) else ""
        rest = [x for x in a.flags.get("not_done", []) if x["t"] // DAY == t // DAY and (x["do"], x["about"]) != (do, about)]
        if not done:
            before = next((x["times"] for x in a.flags.get("not_done", [])
                           if x["t"] // DAY == t // DAY and (x["do"], x["about"]) == (do, about)), 0)
            why = ""
            for _seq, _t, kind, who, _place, data in self._events[first:]:
                d = json.loads(data)
                if who == a.id and not why:
                    why = ("he could not pay for " + str(d.get("wanted", "it")) if kind == "could_not_pay"
                           else d.get("why") or WHY_IN_WORDS.get(kind, ""))
            rest.append({"t": t, "do": do[:40], "about": about[:80], "times": before + 1,
                         "why": why or "it could not be done there and then"})
        if rest or "not_done" in a.flags:
            a.flags["not_done"] = rest[-6:]
        return done

    def _attempt(self, a: Agent, intent, t: int) -> bool:
        """An outside mind's intent, checked before the referee tries it (ledger job 12). Anything a constable would
        stop is refused as his thinking better of it (Gus, 8 December: no arrest until there are police); an intent
        the referee does not know, or one missing what it needs, is refused with the reason; each is logged."""
        do = str(intent.get("do", "")).strip().lower() if isinstance(intent, dict) else ""
        stops = self.world.c.get("edges.constable_stops", ())
        if any(word in do for word in stops):
            self.note(t, "thought_better", a, {"wanted": do[:40], "why": "a constable would stop it"})
            return False
        if do not in INTENT_NEEDS:
            self.note(t, "refused", a, {"intent": do[:40], "why": "not something that can be done here"})
            return False
        missing = [k for k in INTENT_NEEDS[do] if k not in intent or intent[k] in (None, "")]
        if missing:
            self.note(t, "refused", a, {"intent": do, "why": "missing " + ", ".join(missing)})
            return False
        intent = {k: v for k, v in intent.items() if k != "casual"}      # casual pay is the referee's, never a mind's to claim
        intent["do"] = do
        for k in WHOLE_MINUTES:
            if k in intent:
                if k in CLOCK_MINUTES:                  # a time of day his mind may write as the clock gives it (job 20)
                    got = minute_from(intent[k], t)
                else:
                    try:
                        got = int(float(intent[k]))
                    except (TypeError, ValueError):
                        got = None
                if got is None:
                    self.note(t, "refused", a, {"intent": do, "why": f"{k} is not " + ("a minute or a time" if k in CLOCK_MINUTES else "a number")})
                    return False
                intent[k] = got
        if do in ("work", "sleep", "idle", "attend", "go_beyond") and intent["until"] <= t:
            self.note(t, "refused", a, {"intent": do, "why": "that hour has passed"})
            return False
        for k in ("to", "at", "by"):
            if k in intent and k in INTENT_NEEDS[do] and do not in ("talk", "ask_for_work", "ask_way") and intent[k] not in self.world.premises:
                self.note(t, "refused", a, {"intent": do, "why": f"no such place: {str(intent[k])[:40]}"})
                return False
        if do == "eat" and str(intent["meal"]) not in self.world.c:
            self.note(t, "refused", a, {"intent": do, "why": "no such meal"})
            return False
        most = self.world.number("edges.drunk_pints", 0)
        if do == "drink" and most and a.drink >= most:       # one more and a constable would have him
            self.note(t, "thought_better", a, {"wanted": "drink", "why": "drunk and disorderly"})
            return False
        first = len(self._events)
        if not self._apply(a, intent, t):
            # Whatever turned the step away has usually said so itself (no room, could not pay, shut, and so on): it is
            # logged once, there. Only a step turned away in silence is logged here, with the plain reason (job 71;
            # Gus, 30 December 2026: "every refusal carries a plain reason; stop logging letter refusals twice").
            if not any(who == a.id for _s, _t, _k, who, _p, _d in self._events[first:]):
                self.note(t, "refused", a, {"intent": do, "why": self._why_not(a, intent, t)})
            return False
        return True

    def _why_not(self, a: Agent, intent: dict, t: int) -> str:
        """The plain reason a step could not be done, where nothing else has said it: what he would find on trying."""
        w, do = self.world, intent["do"]
        place = intent.get("at") or intent.get("to")
        name = w.premises[place].name if place in w.premises else "there"
        if do in ("eat", "drink", "attend", "take_bed", "seek_work", "buy_paper", "pawn", "redeem", "bet", "collect", "buy") \
                and place in w.premises and a.loc != place:
            return f"he is not at {name}: he must go there first"
        if do == "work":
            rec = a.taken_on.get(a.loc)
            if a.taken_on and not rec:
                where = ", ".join(w.premises[p].name for p in a.taken_on if p in w.premises)
                return f"he has no turn agreed here: his work is at {where}"
            if rec and not rec.get("next"):
                return "he has no turn agreed here just now"
            if rec:
                s, e = rec["next"]
                return (f"his turn here is not until {fmt(s)}" if t < s else "the turn agreed here is over")
            return "nobody has given him work here"
        if do == "sleep":
            return "he has no bed here to sleep in" if a.loc != a.home else "the bed he paid for is no longer his"
        if do in ("talk", "ask_for_work", "ask_way"):
            b = self.agents.get(intent.get("to"))
            if b is None:
                return "there is nobody of that name here"
            if b.loc != a.loc:
                return f"{b.name} is not here"
            if b.act.get("kind") in ("sleep", "walk", "away"):
                return f"{b.name} is " + {"sleep": "asleep", "walk": "on the way out", "away": "away"}[b.act["kind"]]
            if w.premises[a.loc].type in ("gateway", "beyond"):
                return "there is nobody to speak to on the way out of the district"
            return "he said nothing"
        if do == "drink":
            return "he has not the price of a pint" if self.balance(a.id) < w.amount("price.pint_mild") else "there is not time for a drink before they close"
        if do == "attend":
            if w.closes_at(place, t) is None:
                return f"{name} is shut"
            if intent.get("what") == "show" and self.balance(a.id) < w.amount("price.theatre_gallery"):
                return "he has not the price of a seat in the gallery"
            return "it is all but over"
        if do == "seek_work":
            return "men are called on for work at a market, not here"
        if do == "take_bed":
            return "he has a home of his own"
        if do == "go_beyond":
            return "he is not at a way out of the district"
        if do in ("move", "eat", "idle", "beat"):
            return "it could not be done there and then"
        return "it could not be done there and then"

    def submit_weigh(self, key: str, out: dict) -> None:
        """Hand in how his words landed (lw/words.py, job 73). Logged once; then the referee throws its dice with that
        in the scales, and the asking or the letter goes on as it always did."""
        from . import words
        words.settle(self, self.pending.pop(key), out)

    def submit_reply(self, key: str, out: dict) -> None:
        """Hand in the author's words for someone spoken to (lw/talk.py). Logged once, marked invented, never rewritten."""
        req = self.pending.pop(key)
        a, b, t = self.agents[req["speaker"]], self.agents[req["listener"]], req["t"]
        meta = {"by": out.get("model"), "usage": out.get("usage"), "cost_usd": out.get("cost_usd", 0.0)}
        if out.get("reply"):
            self.talks.setdefault(tuple(sorted((a.id, b.id))), []).append({"t": t, "by": b.id, "name": b.name, "words": out["reply"], "at": a.loc})
            extra = {}
            found = []
            if out.get("genuine_told"):                  # true things he was told (lw/finds.py, job 76): kept, with their source
                from .finds import told as finds_told
                found = finds_told(self, b, a, out["genuine_told"], t)
            if "people.patch_minutes" in self.world.c and (out.get("true_now") or out.get("gives")):
                from . import people                     # what they have told and given him: kept, and through the referee (job 72)
                extra = {**({"true_now": out["true_now"]} if out.get("true_now") else {}),
                         **({"gives": out["gives"]} if out.get("gives") else {})}
                kept = people.keep_true(self, b, a, out.get("true_now"), t)
                given = people.give(self, b, a, out.get("gives"), t)
                if kept or given:
                    extra["stands"] = {**({"true": kept} if kept else {}), **given}
            if out.get("genuine_told"):
                extra["genuine_told"] = out["genuine_told"]
            self.note(t, "replied", b, {"to": a.id, "words": out["reply"], "invented": True, **extra, **meta})
            if extra.get("stands"):
                self.note(t, "was_given", a, {"by": b.name, "by_id": b.id, **extra["stands"]})
            for row in found:
                self.note(t, "found", a, row)
        else:
            self.note(t, "no_reply", b, {"to": a.id, "unreadable": out.get("unreadable", "")[:300], **meta})

    def run_until(self, t_end: int) -> str:
        """Advance the world to t_end. Returns 'done', or 'waiting' if an
        external mind owes a decision (the clock stops until it is submitted)."""
        self.start()
        while self._q and self._q[0][0] <= t_end:
            if self.asks_gus:
                return "asks Gus"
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
        if what.startswith("opens:"):
            pid = what[6:]
            if pid in self._empty:                    # nobody came all through the last opening
                self._end_empty(pid, t)
            if not self._serving[pid]:
                self._now_empty(pid, t)
        elif what == "circle":
            from .circle import think
            think(self, t)
        elif what == "evening":
            from .afterdark import evening
            evening(self, t)
        elif what == "audit":
            from .invariants import check_all
            self.violations.extend(check_all(self, t))
        elif what == "payday":
            for a in self.agents.values():
                if a.employed and a.wage:
                    self.transfer(t, f"biz:{a.employer}", a.id, a.wage - a.docked, "week's wages")   # less what lateness cost
                    a.docked = 0
                    self._housekeeping(a, t)
                    self._getting_on(a, t)
            from .hiring import payday as hired_payday
            hired_payday(self, t)                     # those kept on by asking (lw/hiring.py)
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
            for pid in sorted(self._empty):           # spells with nobody serving are written up day by day
                self._end_empty(pid, t)
                if not self._serving[pid]:
                    self._now_empty(pid, t)
            from .hiring import missed
            for a in self.agents.values():
                if a.taken_on:                        # a turn agreed that went by without him (lw/hiring.py)
                    missed(self, a, t)
            self._close_day(t)
            today = to_datetime(t)
            for a in self.agents.values():
                a.flags = {k: v for k, v in a.flags.items() if k in KEPT_OVERNIGHT}
                if a.birthday and a.birthday == [today.month, today.day]:     # a year older today (job 16)
                    if a.age is not None:
                        a.age += 1
                    self.note(t, "birthday", a, {"age": a.age})
            self._schedule_system(t)

    def _close_day(self, t: int) -> None:
        for a in self.agents.values():                                       # his day becomes one of his earlier days (lw/own.py)
            if a.mind == "external" and a.own.get("today") and a.own["today"][0]["t"] < t:
                from .own import turn_day
                turn_day(self, a)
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
