"""Asking for work, and work that carries on from day to day (ledger job 35).

Gus, 13 December 2026, on his dashboard: "Make it real" (job 21 (b), option A): asking someone in charge for work is
a step the referee decides with seeded dice, by kind of place, day and hour; the author only writes the words to fit.
Gus, 17 December 2026: once he is taken on, "that job would persist ongoing. As long as the person offering the job
offered him more than one day's work, he'd be able to go back there the next day and get ... another day's work, and
then potentially work his way up in there, depending on who he's working for and how charitable they are or how good
he is at the job."

How it runs (standing rule 3: the mind says what he means to do; the referee decides what happens):

1. **Asking.** His mind asks someone here for work (`{"do": "ask_for_work", "to": id, "say": "..."}`). The referee
   looks at who was asked. Someone who does not work here cannot take anyone on. Someone who works here but does not
   take people on (the pack's `hire.<kind of place>`, `by`) can say who does, and whether they are in. The one who
   takes people on decides by seeded dice: the chance is the pack's for that kind of place, leaning on the hour (busy,
   quiet or shut), the day of the week, whether the place is short of one of its own people just then, how many times
   he has asked that person today, how tired he looks and how much drink is on him, how neighbourly the keeper is,
   and what the keeper already thinks of him. If the one asked cannot take him on but the one who can is about the
   place, not out front, they may go and fetch him (the pack's `hire.fetched`, job 45, Gus of 17 December: "act on
   it"); then the keeper answers as if asked himself. The answer is one of three: set to work now, told to come back at the
   start of the next busy spell, or no. The author is told which, and writes words that fit it and promise no more.
2. **Work.** A turn he has been given is his: he goes there at the hour and works (`work`), and is paid at the end
   with a meal where the pack says one goes with it. Late, or leaving early, is logged.
3. **Asked back.** At the end of a turn the keeper judges it by dice: begun on time, not too tired, sober, done
   properly or not. Done properly, he is likelier to be told to come back the next day at the same hour; not, he may
   be told that will do. A neighbourly keeper is kinder; a steady one minds lateness more.
4. **Kept on.** After some days running done properly, a keeper may keep him on regular: the same hours every day the
   place opens but Sunday, the first wage on the pack's ladder for that kind of place, paid on Friday with everyone
   else's. Weeks on regular without being late or missing a day may bring the next step up the ladder.
5. **Both sides (standing rule 10).** Wrong: no work, turned away for asking too often, a turn missed and the offer
   gone, late and judged for it, docked, let go, trade slack and a hand let go through no fault of his. Right: taken
   on, fed, asked back, kept on, paid weekly, stepped up. All from the same seeded dice, every figure in the pack and
   graded (`hire.`, source `work-and-beyond`).

What he is told is all he knows of it: what was said to him, and in his own record what he was agreed (`agreed`).
Nothing here is a fact about anyone: who the keeper is, and what they think, is the simulation's.
"""
from __future__ import annotations

from . import money
from .character import lean
from .clock import DAY, fmt, hhmm, minute_of_day, weekday

SUNDAY = 6


def config(w, pid: str) -> dict | None:
    return w.c.get("hire." + w.premises[pid].type)


def _on_duty_here(eng, s, pid: str, t: int) -> bool:
    return s.loc == pid and s.act.get("kind") == "work"


def takers(eng, pid: str, t: int) -> list:
    """The people of this place who can take a man on, those at work here now first."""
    cfg = config(eng.world, pid)
    if not cfg:
        return []
    out = [s for s in eng._staff.get(pid, ()) if s.job in cfg["by"]]
    return sorted(out, key=lambda s: (not _on_duty_here(eng, s, pid, t), s.idx))


def short_handed(eng, pid: str, t: int) -> bool:
    """Is one of the place's own people due at work now, and not at work here?"""
    for s in eng._staff.get(pid, ()):
        if eng.on_duty(s, t) and not _on_duty_here(eng, s, pid, t):
            return True
    return False


def _busy(cfg: dict, t: int) -> bool:
    m = minute_of_day(t)
    return any(a * 60 <= m < b * 60 for a, b in cfg["busy"])


def _turn_from(eng, pid: str, cfg: dict, start: int) -> tuple[int, int]:
    """A turn of the pack's length from `start`, ended by closing time if the place shuts sooner."""
    end = start + int(float(cfg["hours"]) * 60)
    closes = eng.world.closes_at(pid, start)
    if closes is not None and start < closes < end:
        end = closes
    return start, end


def next_busy(eng, pid: str, cfg: dict, after: int) -> tuple[int, int] | None:
    """The next busy spell to start no sooner than `after`, on a day other than Sunday when the place is open then."""
    w = eng.world
    day0 = after - minute_of_day(after)
    for d in range(8):
        for a, _b in cfg["busy"]:
            s = day0 + d * DAY + int(a * 60)
            if s < after or weekday(s) == SUNDAY or not w.is_open(pid, s):
                continue
            turn = _turn_from(eng, pid, cfg, s)
            if turn[1] - turn[0] >= 60:
                return turn
    return None


def same_hours_next(eng, pid: str, turn: list, after: int) -> tuple[int, int] | None:
    """The same hours as `turn`, on the next day after `after` that is not a Sunday and the place is open."""
    w = eng.world
    start_m, length = minute_of_day(turn[0]), turn[1] - turn[0]
    day0 = after - minute_of_day(after)
    for d in range(0, 8):
        s = day0 + d * DAY + start_m
        if s <= after or weekday(s) == SUNDAY or not w.is_open(pid, s):
            continue
        return s, s + length
    return None


def chance(eng, a, b, pid: str, cfg: dict, t: int) -> tuple[float, list[str]]:
    """The chance the keeper finds him something, now or later, and the reasons it leans as it does."""
    w = eng.world
    p, why = float(cfg["chance"]), []
    if not w.is_open(pid, t):
        p *= w.number("hire.shut")
        why.append("the place is shut")
    elif _busy(cfg, t):
        why.append("a busy hour")
    else:
        p *= w.number("hire.quiet_hours")
        why.append("a quiet hour")
    day = w.c["hire.weekday"][weekday(t)]
    if day != 1.0:
        p *= day
        why.append("a busy day" if day > 1 else "a slack day")
    if short_handed(eng, pid, t):
        p *= w.number("hire.short_handed")
        why.append("short of one of their own")
    asked = a.flags.get("asked_work", {}).get(b.id, 0)
    if asked:
        p *= w.number("hire.asked_again") ** asked
        why.append(f"asked {asked} time{'s' if asked > 1 else ''} already today")
    tired_at, tired = w.c["hire.tired"]
    if a.fatigue >= tired_at:
        p *= tired
        why.append("he looks done in")
    pints, drunk = w.c["hire.drink"]
    if a.drink >= pints:
        p *= drunk
        why.append("drink on him")
    kind = lean(b, "neighbourly")
    if kind != 1.0:
        p *= kind
        why.append("a kind keeper" if kind > 1 else "a hard keeper")
    from . import edge                                   # jobs 47: the paper, a letter, and how he looks
    if edge.advertised_today(eng, a, pid, t):
        p *= float(w.c["edge.paper"]["advertised_factor"])
        why.append("they are advertising for a hand")
    for factor, reason in (edge.letter_at_the_door(eng, a, pid, t), edge.looks_factor(eng, a)):
        if reason:
            p *= factor
            why.append(reason)
    regard = eng.regard(b.id, a.id) / 50.0
    if abs(regard - 1.0) > 0.01:
        p *= regard
        why.append("thinks well of him" if regard > 1 else "thinks the less of him")
    return min(0.95, p), why


def pay_of(w, cfg: dict) -> int:
    return money.parse(str(cfg["pay"]))


def agreed_words(eng, a, t: int) -> list[dict]:
    """What he has been agreed, as he was told it: for his own mind."""
    w, out = eng.world, []
    for pid, rec in sorted(a.taken_on.items()):
        line = {"at": pid, "place": w.premises[pid].name, "doing": rec["task"]}
        if rec["step"] == 0:
            line["terms"] = f"casual, {money.fmt(rec['pay'])} a turn" + (" and a meal" if rec["meal"] else "")
        else:
            line["terms"] = (f"kept on regular as {rec['role']}, {money.fmt(rec['wage'])} a week, paid on Friday, "
                             f"{hhmm(minute_of_day(rec['hours'][0]))} to {hhmm(minute_of_day(rec['hours'][1]))} "
                             "every day the place opens but Sunday")
        if rec.get("next"):
            s, e = rec["next"]
            line["next_turn"] = f"{fmt(s)} until {hhmm(minute_of_day(e))}"
        out.append(line)
    return out


def _new_record(b, pid: str, cfg: dict, w, t: int) -> dict:
    return {"place": pid, "boss": b.id, "step": 0, "role": "casual hand", "task": cfg["task"],
            "pay": pay_of(w, cfg), "meal": bool(cfg.get("meal")), "wage": 0, "hours": None, "next": None,
            "days": 0, "good": 0, "since": t, "weeks_good": 0, "late_week": False, "missed_week": 0,
            "owed": 0, "turn_late": False}


def _terms(w, rec: dict) -> str:
    if rec["step"] == 0:
        return f"{rec['task']}, for {money.fmt(rec['pay'])}" + (" and a meal" if rec["meal"] else "")
    return f"{rec['task']} as {rec['role']}, on his week's wage"


def ask(eng, a, b, pid: str, t: int, words: tuple[float, str] | None = None) -> tuple[dict, str, list | None]:
    """The referee's answer to his asking `b` for work here. Returns what is logged, what the author is told, and the
    turn to start now (if any)."""
    w = eng.world
    cfg = config(w, pid)
    rec = a.taken_on.get(pid)
    asked = a.flags.setdefault("asked_work", {})
    out: dict = {"of": b.name, "of_id": b.id}
    if b.employer != pid:
        out["outcome"] = "not_theirs"
        return out, ("They do not work here and cannot take anyone on, and say so in their own way. They offer him "
                     "no work, no trial and no time to come back."), None
    if not cfg:
        out["outcome"] = "none_here"
        return out, ("Nobody is taken on for odd work at a place like this. They tell him so; they offer him no "
                     "work, no trial and no time to come back."), None
    if rec and rec.get("next") and rec["next"][0] - int(w.number("hire.early_minutes")) <= t < rec["next"][1]:
        out.update(outcome="start", until=rec["next"][1])
        return out, (f"He has come for the work they agreed. He is set to it now ({_terms(w, rec)}) until "
                     f"{hhmm(minute_of_day(rec['next'][1]))}. Their words send him to it, and promise nothing more."), \
            [max(t, rec["next"][0]), rec["next"][1]]
    if rec and rec["step"] > 0:
        out["outcome"] = "works_here"
        nxt = rec.get("next")
        return out, ("He works here already, kept on regular as " + rec["role"] + "."
                     + (f" His next turn is {fmt(nxt[0])}." if nxt else "")
                     + " They say so; they offer nothing more."), None
    if b.job not in cfg["by"]:
        keepers = takers(eng, pid, t)
        out["outcome"] = "ask_the_keeper"
        if not keepers:
            return out, ("They cannot take anyone on themselves, and do not know who here would. They offer him no "
                         "work, no trial and no time to come back."), None
        k = keepers[0]
        out["keeper"] = k.name
        about = k.loc == pid and k.act.get("kind") not in ("sleep", "walk", "away")
        if about and not _on_duty_here(eng, k, pid, t):
            # job 45: the one who takes people on is on the premises but not out front (at his book, in the back).
            # Whoever was asked may go and fetch him, by seeded dice; then he answers as if asked himself.
            if eng._rng(a, salt=3512).random() < float(w.number("hire.fetched")):
                knows = getattr(eng, "knows", None)
                if knows is not None:
                    knows.setdefault(a.id, set()).add(k.id)
                    knows.setdefault(k.id, set()).add(a.id)
                out2, said2, turn2 = ask(eng, a, k, pid, t, words)
                out2.update(fetched_by=b.name, fetched_by_id=b.id, of=k.name, of_id=k.id)
                return out2, (f"{b.name} goes and fetches {k.name}, the {(k.job or '').replace('_', ' ')}, who comes out "
                              f"to him. Write a few words from {b.name} handing him over, then {k.name}'s answer. "
                              + said2), turn2
            out["keeper_is"] = "here, busy in the back"
            return out, (f"They cannot take anyone on themselves. The one who does here is {k.name}, the "
                         f"{(k.job or '').replace('_', ' ')}, who is about the place but busy, and they will not "
                         "fetch him just now. They may say so. They offer him no work, no trial and no time to come back "
                         "themselves."), None
        if _on_duty_here(eng, k, pid, t):
            where = "here now"
        else:
            nxt = w.shifts.next_opening(k.shift, t) if k.shift else None
            where = f"not in; usually in by {hhmm(minute_of_day(nxt))}" if nxt is not None and nxt < t + DAY else "not in today"
        out["keeper_is"] = where
        return out, (f"They cannot take anyone on themselves. The one who does here is {k.name}, the "
                     f"{(k.job or '').replace('_', ' ')}, who is {where}. They may tell him so. They offer him no "
                     "work, no trial and no time to come back themselves."), None
    p, why = chance(eng, a, b, pid, cfg, t)
    if words and words[0] != 1.0:                       # job 73: what he actually said, against who he is asking
        p = min(0.95, p * words[0])
        why.append(words[1])
    asked[b.id] = asked.get(b.id, 0) + 1
    r = eng._rng(a, salt=3511).random()
    out.update(chance=round(p, 3), leaning=why)
    if r < p * float(cfg["now"]) and w.is_open(pid, t):
        turn = _turn_from(eng, pid, cfg, t + int(w.number("talk.minutes")))     # set to it once the few words are said
        if turn[1] - turn[0] >= 60:
            rec = rec or _new_record(b, pid, cfg, w, t)
            rec["boss"], rec["next"] = b.id, list(turn)
            a.taken_on[pid] = rec
            out.update(outcome="now", until=turn[1], pay=rec["pay"], meal=rec["meal"])
            return out, (f"They take him on now: {_terms(w, rec)}, until {hhmm(minute_of_day(turn[1]))}. Their words "
                         "say so plainly and promise no more than that turn."), list(turn)
    if r < p:
        turn = next_busy(eng, pid, cfg, t + int(w.number("hire.come_back_least")))
        if turn:
            rec = rec or _new_record(b, pid, cfg, w, t)
            rec["boss"], rec["next"] = b.id, list(turn)
            a.taken_on[pid] = rec
            out.update(outcome="come_back", at=turn[0], until=turn[1], pay=rec["pay"], meal=rec["meal"])
            return out, (f"They have nothing for him this minute, but tell him to come back at {hhmm(minute_of_day(turn[0]))}"
                         f" on {fmt(turn[0])[:-6]} for {_terms(w, rec)}, until {hhmm(minute_of_day(turn[1]))}. Their "
                         "words give that hour plainly and promise no more than that turn."), None
    out["outcome"] = "no"
    return out, ("They turn him down: there is no work for him. They may be kind or short about it, as their "
                 "character goes, but they offer him nothing, no trial and no time to come back."), None


def start_turn(eng, a, t: int, until: int | None) -> bool:
    """His mind says he works: he may, where he has a turn agreed here, from a little before its hour to its end."""
    w = eng.world
    rec = a.taken_on.get(a.loc)
    if not rec or not rec.get("next"):
        return False
    s, e = rec["next"]
    if not (s - int(w.number("hire.early_minutes")) <= t < e):
        return False
    begin_turn(eng, a, t, rec, until)
    return True


def begin_turn(eng, a, t: int, rec: dict, until: int | None = None) -> None:
    w = eng.world
    s, e = rec["next"]
    end = e if until is None else max(t + 15, min(int(until), e))
    late = t - s
    rec["turn_late"] = late > int(w.number("hire.late_minutes"))
    rec["turn_short"] = end < e - int(w.number("hire.late_minutes"))
    rec["turn_began"], rec["turn_fatigue"], rec["turn_drink"] = t, a.fatigue, a.drink
    rec["turn"], rec["next"] = [s, e], None       # the turn is his now: it can no longer be missed
    if rec["turn_late"]:
        eng.note(t, "late_for_turn", a, {"minutes": late, "at": w.premises[rec["place"]].name})
    eng.note(t, "began_turn", a, {"until": end, "task": rec["task"]})
    eng._begin(a, t, "work", rec["place"], end, hire=rec["place"])


def turn_done(eng, a, t: int) -> None:
    """The end of a turn: paid (a casual turn at once, a regular's day towards Friday), fed, and judged."""
    w = eng.world
    pid = a.act.get("hire")
    rec = a.taken_on.get(pid)
    if rec is None:
        return
    worked = t - rec.get("turn_began", t)
    turn = rec.get("turn") or [rec.get("turn_began", t), t]
    planned = max(1, turn[1] - turn[0])
    share = min(1.0, worked / planned)
    biz = f"biz:{pid}"
    if rec["step"] == 0:
        pay = int(rec["pay"] * share) // 4 * 4
        eng.transfer(t, biz, a.id, pay, "a casual turn's pay")
        eng.note(t, "turn_paid", a, {"pay": pay, "at": w.premises[pid].name})
    else:
        day = int(rec["wage"] / 6 * share)
        rec["owed"] += day
    if rec["meal"]:
        a.hunger = max(0.0, a.hunger - 48.0)
        eng.note(t, "fed_at_work", a, {"at": w.premises[pid].name})
    eng._pay_back(a, t)
    rec["days"] += 1
    _judge(eng, a, t, rec, pid)


def _done_properly(eng, a, rec: dict) -> tuple[bool, list[str]]:
    w = eng.world
    p, why = w.number("hire.done_well"), []
    tired_at, tired = w.c["hire.tired"]
    if rec.get("turn_fatigue", 0) >= tired_at:
        p *= tired
        why.append("tired")
    pints, drunk = w.c["hire.drink"]
    if rec.get("turn_drink", 0) >= pints:
        p *= drunk
        why.append("drink on him")
    return eng._rng(a, salt=3533).random() < p, why


def _judge(eng, a, t: int, rec: dict, pid: str) -> None:
    w = eng.world
    boss = eng.agents.get(rec["boss"])
    well, why = _done_properly(eng, a, rec)
    late = rec.get("turn_late") or rec.get("turn_short")
    if late:
        why.append("late" if rec.get("turn_late") else "left early")
    good = well and not late
    rec["good"] = rec["good"] + 1 if good else 0
    if late:
        rec["late_week"] = True
    if boss is not None:
        eng._regard_move(boss.id, a.id, "kept" if good else "broken")
    place = w.premises[pid].name
    if rec["step"] > 0:                             # a regular: tomorrow at the same hours, unless let go
        rec["next"] = list(same_hours_next(eng, pid, rec["hours"], t) or []) or None
        eng.note(t, "turn_judged", a, {"at": place, "well": good, "why": why, "next": rec["next"][0] if rec["next"] else None})
        return
    p = w.number("hire.asked_back") * (lean(boss, "neighbourly") if boss else 1.0)
    if not good:
        p *= 1 - w.number("hire.late_counts") * (lean(boss, "steady") if boss else 1.0)
        if not well:
            p *= 0.5
    r = eng._rng(a, salt=3541)
    if rec["good"] >= int(w.number("hire.regular_after")) and r.random() < w.number("hire.regular_chance") * (lean(boss, "neighbourly") if boss else 1.0):
        cfg = config(w, pid)
        role, wage_key = cfg["ladder"][0]
        nxt = same_hours_next(eng, pid, rec["turn"], t)
        rec.update(step=1, role=role, wage=w.amount(wage_key), hours=list(rec["turn"]),
                   next=list(nxt) if nxt else None, weeks_good=0, owed=0)
        eng.note(t, "kept_on", a, {"at": place, "as": role, "wage": rec["wage"], "next": nxt[0] if nxt else None})
        return
    if r.random() < min(0.95, p):
        nxt = same_hours_next(eng, pid, rec["turn"], t)
        if nxt:
            rec["next"] = list(nxt)
            eng.note(t, "asked_back", a, {"at": place, "next": nxt[0], "until": nxt[1], "well": good, "why": why})
            return
    del a.taken_on[pid]
    eng.note(t, "not_asked_back", a, {"at": place, "well": good, "why": why})


def missed(eng, a, t: int) -> None:
    """At midnight: a turn agreed that has gone by without his coming."""
    w = eng.world
    for pid, rec in list(a.taken_on.items()):
        nxt = rec.get("next")
        if not nxt or nxt[1] > t:
            continue
        boss = eng.agents.get(rec["boss"])
        place = w.premises[pid].name
        if boss is not None:
            eng._regard_move(boss.id, a.id, "broken")
        rec["good"] = 0
        if rec["step"] == 0:
            keep = eng._rng(a, salt=3557).random() < w.number("hire.missed_kept") * (lean(boss, "neighbourly") if boss else 1.0)
            if keep:
                rec["next"] = list(same_hours_next(eng, pid, nxt, t) or []) or None
            if not keep or not rec["next"]:
                del a.taken_on[pid]
            eng.note(t, "missed_turn", a, {"at": place, "kept": bool(keep and rec.get("next"))})
            continue
        rec["missed_week"] += 1
        rec["late_week"] = True
        if rec["missed_week"] >= 2:
            del a.taken_on[pid]
            eng.note(t, "let_go", a, {"at": place, "why": "a second day missed this week", "owed": rec["owed"]})
            if rec["owed"]:
                eng.transfer(t, f"biz:{pid}", a.id, rec["owed"], "wages owed when let go")
            continue
        rec["next"] = list(same_hours_next(eng, pid, rec["hours"], t) or []) or None
        eng.note(t, "missed_turn", a, {"at": place, "kept": True, "docked": True})


def payday(eng, t: int) -> None:
    """Friday: a regular hand is paid what his days came to; a good run of weeks may bring a step up; slack trade may
    let him go."""
    w = eng.world
    for a in eng.agents.values():
        if not a.taken_on:
            continue
        for pid, rec in list(a.taken_on.items()):
            if rec["step"] == 0:
                continue
            place = w.premises[pid].name
            if rec["owed"]:
                eng.transfer(t, f"biz:{pid}", a.id, rec["owed"], "week's wages")
                eng.note(t, "paid_weekly", a, {"at": place, "pay": rec["owed"]})
                rec["owed"] = 0
            rec["weeks_good"] = 0 if (rec["late_week"] or rec["missed_week"]) else rec["weeks_good"] + 1
            rec["late_week"], rec["missed_week"] = False, 0
            boss = eng.agents.get(rec["boss"])
            r = eng._rng(a, salt=3571)
            if r.random() < w.number("hire.slack"):
                del a.taken_on[pid]
                eng.note(t, "let_go", a, {"at": place, "why": "trade slack"})
                continue
            ladder = config(w, pid)["ladder"]
            if (rec["step"] < len(ladder) and rec["weeks_good"] >= int(w.number("hire.step_up_weeks"))
                    and r.random() < w.number("hire.step_up_chance") * (lean(boss, "neighbourly") if boss else 1.0)):
                role, wage_key = ladder[rec["step"]]
                rec.update(step=rec["step"] + 1, role=role, wage=max(rec["wage"], w.amount(wage_key)), weeks_good=0)
                eng.note(t, "stepped_up", a, {"at": place, "as": role, "wage": rec["wage"]})
        eng._pay_back(a, t)
