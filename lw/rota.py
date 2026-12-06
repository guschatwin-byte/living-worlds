"""Rotas: who of a place's people is due when (docs/serving.md, section 7; ledger job 7, 6 December 2026).

Each worker used to be handed one shift from their job's list, the first person of each job always the first
shift. At a dining room that put the keeper, the cook and the waitress all on the early shift: nobody was due
after two, and nobody at all on a Sunday. Here a place that must have someone due whenever it is open (the kinds
listed under `rota.cover` in the pack) and whose people's shifts leave an open hour uncovered gets a rota of its
own: its opening hours each day are cut into turns no longer than the pack allows; each person works so many days
a week, with days off falling where the most people are free; a person keeps the same turn all week, and where a
day off leaves a turn empty someone moves to it, so long as they still get their rest. No dice are thrown: the
same pack always gives the same rota (standing rule 6).

Every figure is in the pack under `rota.`, graded as a guess (standing rule 5).
"""
from __future__ import annotations

from collections import defaultdict

from .clock import DAY

WEEK = 7


def _open_spans(world, pid: str) -> list[list[tuple[int, int]]]:
    """The place's opening hours for each day of the week, Monday first. A place that never shuts is taken to run
    from `rota.day_starts` to the same time next day."""
    rule = world.hours_rule(pid)
    week = world.hours.rules[rule]
    if week is None:
        start = int(world.number("rota.day_starts"))
        return [[(start, start + DAY)] for _ in range(WEEK)]
    return [list(week[wd]) for wd in range(WEEK)]


def _covered(world, people, spans) -> bool:
    """Is every open quarter-hour of the week inside somebody's shift as handed out?"""
    for wd in range(WEEK):
        for a, b in spans[wd]:
            for m in range(a, b, 15):
                t = ((wd - 5) % WEEK) * DAY + m           # minute 0 of the run is the start of Saturday 1 January
                if not any(p.shift and world.shifts.is_open(p.shift, t) for p in people):
                    return False
    return True


def _turns(spans, longest: int, lead: int, handover: int) -> list[list[tuple[int, int]]]:
    """Cut one day's opening hours into turns. A day short enough for one person is one turn, even if it is in
    two parts (a split turn, as a restaurant's lunch and dinner). Otherwise each part is cut into equal turns no
    longer than `longest`, each later one starting `handover` minutes before the one before it ends. Everyone
    due first comes `lead` minutes before the doors open."""
    if not spans:
        return []
    if sum(b - a for a, b in spans) <= longest:
        return [[(max(0, spans[0][0] - lead), spans[0][1])] + list(spans[1:])]
    out = []
    for a, b in spans:
        k = -(-(b - a) // longest)
        step = (b - a) / k
        for i in range(k):
            s = int(round(a + i * step)) - (lead if i == 0 else handover)
            out.append([(max(0, s), int(round(a + (i + 1) * step)))])
    return out


def _interleave(people):
    """Staff in turn by job (keeper, cook, waitress, keeper, ...), so that each turn gets a mix."""
    by_job = defaultdict(list)
    order = []
    for p in sorted(people, key=lambda p: p.idx):
        if p.job not in by_job:
            order.append(p.job)
        by_job[p.job].append(p)
    out = []
    while any(by_job.values()):
        for job in order:
            if by_job[job]:
                out.append(by_job[job].pop(0))
    return out


def make_rotas(agents, world) -> dict:
    """Give each place in `rota.cover` whose people's shifts leave an open hour uncovered a rota. Each of its
    people gets a weekly pattern of their own, registered with the world's shifts as 'rota:<place>:<person>'.
    Returns a report: places given a rota, and any turn left with nobody because the place has too few people."""
    if "rota.cover" not in world.c:
        return {"places": 0, "short": []}
    cover = set(world.c["rota.cover"])
    longest = int(world.number("rota.turn_hours_most") * 60)
    days = int(world.number("rota.days_a_week"))
    lead = int(world.number("rota.lead_minutes"))
    handover = int(world.number("rota.handover_minutes"))
    rest = int(world.number("rota.rest_hours_least") * 60)
    staff = defaultdict(list)
    for a in agents:
        if a.employer and a.visit is None:
            staff[a.employer].append(a)
    report = {"places": 0, "short": []}
    for pid in sorted(staff):
        if world.premises[pid].type not in cover:
            continue
        people = staff[pid]
        spans = _open_spans(world, pid)
        if _covered(world, people, spans):
            continue
        turns = [_turns(spans[wd], longest, lead, handover) for wd in range(WEEK)]
        people = _interleave(people)
        n = len(people)
        # Days off: each person works `days` days at most; a day off falls where most people are free for the
        # turns that day needs, then on a day with fewer turns, then in turn round the week.
        off = [set() for _ in people]
        free = [n] * WEEK
        for i, p in enumerate(people):
            open_days = [wd for wd in range(WEEK) if turns[wd]]
            for _ in range(max(0, len(open_days) - days)):
                wd = max((d for d in open_days if d not in off[i]),
                         key=lambda d: (free[d] - len(turns[d]), -len(turns[d]), -((d - i) % WEEK)))
                off[i].add(wd)
                free[wd] -= 1
        # Turns: each person keeps the same turn all week where the day has it; a turn left empty takes someone
        # from the fullest turn, if they still get their rest either side.
        on = [[None] * WEEK for _ in people]
        most = max(len(t) for t in turns)
        for wd in range(WEEK):
            T = len(turns[wd])
            if not T:
                continue
            for i in range(n):
                if wd in off[i]:
                    continue
                usual = (i % most) * T // most          # the same part of the day, on a day with fewer turns
                for k in sorted(range(T), key=lambda k: (abs(k - usual), k)):
                    on[i][wd] = k
                    if _rested(i, wd, k, on, turns, rest):
                        break
                else:
                    on[i][wd] = None                    # no turn that day leaves them their rest: a day off instead
        for wd in range(WEEK):
            T = len(turns[wd])
            for k in range(T):
                if any(on[i][wd] == k for i in range(n)):
                    continue
                counts = [sum(1 for i in range(n) if on[i][wd] == j) for j in range(T)]
                for j in sorted(range(T), key=lambda j: -counts[j]):
                    if counts[j] < 2:
                        break
                    mover = next((i for i in range(n) if on[i][wd] == j and _rested(i, wd, k, on, turns, rest)), None)
                    if mover is not None:
                        on[mover][wd] = k
                        break
                if not any(on[i][wd] == k for i in range(n)):
                    report["short"].append((pid, wd, k))
        for i, p in enumerate(people):
            name = f"rota:{pid}:{p.idx}"
            world.shifts.rules[name] = [list(turns[wd][on[i][wd]]) if on[i][wd] is not None else [] for wd in range(WEEK)]
            p.shift = name
        report["places"] += 1
    return report


def _rested(i, wd, k, on, turns, rest) -> bool:
    """Would person i, moved to turn k on day wd, still have `rest` minutes off before and after it?"""
    start, end = turns[wd][k][0][0] + wd * DAY, turns[wd][k][-1][1] + wd * DAY
    for d in (wd - 1, wd + 1):
        dd = d % WEEK
        j = on[i][dd]
        if j is None:
            continue
        s2, e2 = turns[dd][j][0][0] + d * DAY, turns[dd][j][-1][1] + d * DAY
        if d < wd and start - e2 < rest:
            return False
        if d > wd and s2 - end < rest:
            return False
    return True
