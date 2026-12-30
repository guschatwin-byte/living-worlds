"""What he remembers: his own days, and what has passed between him and each person (ledger job 71).

Gus, 30 December 2026, 11:35, after the independent review of the eighteen-day trial: "At every choice show him what he
has done today, and for each person what he has asked and what they answered, across days." And his decision B of the
same message: "His mind may be given a record of his own days. That is what he would remember."

Until now his mind was shown the last hour of talk (`talk.heard_minutes`), the last five notable things, and a note of
160 words he wrote the night before. So on 9 January he walked between the Savoy and the BBC ten times in eighteen
minutes, each time for a reason he had just used; he put one question to one person three and four times; and his
note said for nine days that the BBC "becomes a corporation within a year or two", though a man at its own door had
told him on his first morning that it became one that day.

What is here is his and nobody else's (standing rule 4: a mind sees only what its person could perceive; a man
remembers his own days):

1. **Today so far** (`today`): everything he has done since midnight, in order, each line an event the referee
   logged, in the words of his day's account (`lw/account.py`). A run of the same thing is one line with a count.
2. **His earlier days** (`earlier`): one short line a day, made by rule from that day's events when the day turns:
   where he went and how often, whom he spoke to, what work he asked for and how it went, what he earned and spent on.
3. **Each person** (`people`): who they are, when he last spoke to them, and what he has said to them and what they
   answered, word for word as the log has it (cut to length), across all his days. The words are `Engine.talks`: the
   same record the author is shown, so both sides of a talk remember the same things.
4. **Each place** (`visits_today`): how often he has been in a place today and when last.

Nothing here is invented and nothing throws dice or reads a clock (standing rules 3 and 6): it is the log, kept on
him (`Agent.own`) so that a saved day carries it and a replay hands it back the same. A world made fresh begins with
none of it: he has lived no days there yet.

Every figure is the pack's, under `memory.`, graded as a guess.
"""
from __future__ import annotations

from collections import Counter

from . import money
from .clock import DAY, fmt, hhmm, minute_of_day

SKIP = {"mind_choice", "depart", "aim", "mind_unavailable", "said", "birthday"}     # not things done, or kept elsewhere
QUIET = {"arrive"}                                                                   # folded into the places of a day


def note(eng, a, t: int, kind: str, place: str | None, data: dict) -> None:
    """Keep one of his own events, as the referee logged it. Called from `Engine.note` for a person with an outside
    mind, and for nobody else."""
    if kind in SKIP:
        if kind != "said" or data.get("unasked"):
            return
    own = a.own
    day = t // DAY
    if own.get("day") is not None and day != own["day"] and own.get("today"):
        turn_day(eng, a)
    own["day"] = day
    row = {"t": t, "kind": kind, "place": place, "d": data}
    if kind == "said":                                   # whom he spoke to: the words are kept once, in the talk itself
        row["d"] = {"to": data.get("to")}
    own.setdefault("today", []).append(row)
    most = int(eng.world.number("memory.today_most", 400))
    if len(own["today"]) > most:
        del own["today"][0]


def turn_day(eng, a) -> None:
    """Midnight has passed: yesterday becomes one line among his earlier days."""
    own = a.own
    rows = own.get("today") or []
    if rows:
        own.setdefault("earlier", []).append({"day": rows[0]["t"] // DAY, "text": digest(eng, a, rows)})
        keep = int(eng.world.number("memory.days_kept", 60))
        del own["earlier"][:-keep]
    own["today"] = []


def _name(eng, pid: str | None) -> str:
    from .brainslot import PLACEHOLDER, _way_name
    p = eng.world.premises.get(pid)
    return _way_name(p.name.replace(PLACEHOLDER, "")) if p else ""


def _who(eng, pid: str | None) -> str:
    from .account import what_they_do
    b = eng.agents.get(pid)
    return f"{b.name} ({what_they_do(eng.world, b)})".replace(" (placeholder)", "") if b else "someone"


def digest(eng, a, rows: list[dict]) -> str:
    """One day in a line or two, by rule: where, who, what work, what money. Only what the log holds."""
    date = fmt(rows[0]["t"])[:-6]
    places, people = Counter(), Counter()
    order_p, order_w = [], []
    asks, work, other, bed = [], [], [], ""
    for r in rows:
        k, d = r["kind"], r["d"]
        if k == "arrive" and r["place"]:
            if r["place"] not in places:
                order_p.append(r["place"])
            places[r["place"]] += 1
        elif k == "said":
            if d.get("to") not in people:
                order_w.append(d.get("to"))
            people[d.get("to")] += 1
        elif k == "asked_for_work":
            how = {"now": "set to work at once", "come_back": "told to come back for a turn", "no": "turned down",
                   "ask_the_keeper": "told to ask " + str(d.get("keeper") or "whoever takes people on"),
                   "not_theirs": "does not work there", "none_here": "nobody is taken on there",
                   "start": "started the turn agreed", "works_here": "works there already"}.get(d.get("outcome"), "no")
            asks.append(f"{d.get('of')} at {_name(eng, r['place'])}: {how}")
        elif k == "turn_paid":
            work.append(f"a turn at {d.get('at', '').replace(' (placeholder)', '')}, paid {money.fmt(d.get('pay', 0))}")
        elif k == "paid_weekly":
            work.append(f"the week's wages, {money.fmt(d.get('pay', 0))}")
        elif k == "took_bed":
            bed = f"took a bed at {_name(eng, r['place'])}"
        elif k == "wrote_letter":
            other.append(f"wrote to {_name(eng, d.get('to'))}")
        elif k in ("kept_on", "asked_back", "not_asked_back", "let_go", "late_for_turn", "missed_turn", "offered_turn",
                   "placed_bet", "bet_won", "bet_lost", "runner_gone", "pawned", "redeemed", "bought", "bought_paper",
                   "was_helped", "went_beyond", "found", "introduced", "favour"):
            from .account import line
            text = line(eng.world, eng, r["t"], k, a.id, r["place"], d, for_him=True)
            if text:
                other.append(text.split("  ", 1)[-1])
    bits = []
    if order_p:
        bits.append("went to " + ", ".join(_name(eng, p) + (f" ({places[p]} times)" if places[p] > 1 else "") for p in order_p[:14])
                    + (" and elsewhere" if len(order_p) > 14 else ""))
    if order_w:
        bits.append("spoke to " + ", ".join(_who(eng, p) + (f" {people[p]} times" if people[p] > 1 else "") for p in order_w[:10]))
    if asks:
        n = Counter(asks)
        bits.append("asked for work of " + "; ".join(x + (f" ({n[x]} times)" if n[x] > 1 else "") for x in list(n)[:8]))
    if work:
        bits.append("worked: " + "; ".join(work[:4]))
    if other:
        bits.append("; ".join(dict.fromkeys(other[:10])))
    if bed:
        bits.append(bed)
    bits.append(f"ended the day with {money.fmt(eng.balance(a.id))}")
    return f"{date}: " + ". ".join(bits) + "."


def today(eng, a, t: int) -> list[str]:
    """Everything he has done today so far, in order, in plain words; a run of the same thing is one line."""
    from .account import line
    out, last, run = [], None, 0
    for r in a.own.get("today", ()):
        if r["t"] // DAY != t // DAY:
            continue
        if r["kind"] == "said":
            text = f"{fmt(r['t'])}  spoke to {_who(eng, r['d'].get('to'))}"
        else:
            text = line(eng.world, eng, r["t"], r["kind"], a.id, r["place"], r["d"], for_him=True)
        if not text:
            continue
        clock, _, what = text.partition("  ")
        what = what.replace(" (placeholder)", "")
        if what == last:
            run += 1
            out[-1] = f"{first} to {clock[-5:]}  {what} ({run} times)"
        else:
            first, last, run = clock[-5:], what, 1
            out.append(f"{first}  {what}")
    return out[-int(eng.world.number("memory.today_shown", 120)):]


def earlier(eng, a, t: int) -> list[str]:
    """His earlier days here, one line each, oldest first."""
    return [x["text"] for x in a.own.get("earlier", ()) if x["day"] < t // DAY][-int(eng.world.number("memory.days_shown", 30)):]


def visits_today(a, t: int) -> dict[str, dict]:
    """How often he has come into each place today, and when last."""
    out: dict[str, dict] = {}
    for r in a.own.get("today", ()):
        if r["kind"] == "arrive" and r["place"] and r["t"] // DAY == t // DAY:
            v = out.setdefault(r["place"], {"times": 0})
            v["times"] += 1
            v["last"] = hhmm(minute_of_day(r["t"]))
    return out


def exchanges(eng, a, b_id: str) -> list[dict]:
    """What has passed between him and one person, in order: what he said and what they answered, or what they came up
    and said to him."""
    out = []
    for x in eng.talks.get(tuple(sorted((a.id, b_id))), ()):
        if x["by"] == a.id:
            out.append({"when": fmt(x["t"]), "you_said": x["words"], "they_answered": None})
        elif out and "you_said" in out[-1] and out[-1]["they_answered"] is None and not x.get("unasked"):
            out[-1]["they_answered"] = x["words"]
        else:
            out.append({"when": fmt(x["t"]), "they_came_to_you_and_said": x["words"]})
    return out


def _cut(text: str | None, n: int) -> str | None:
    if text is None:
        return "(no answer)"
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def people(eng, a, t: int) -> list[dict]:
    """Everyone he has had words with, those here now first and then the latest: who they are, and what he has asked
    them and been told, across all his days."""
    from .account import what_they_do
    w = eng.world
    here_n, away_n = int(w.number("memory.exchanges_here", 14)), int(w.number("memory.exchanges_away", 6))
    mine, theirs = w.c.get("memory.cut_here", [300, 700]), w.c.get("memory.cut_away", [160, 340])
    rows = []
    for b_id in getattr(eng, "knows", {}).get(a.id, ()):
        b = eng.agents.get(b_id)
        if b is None:
            continue
        ex = exchanges(eng, a, b_id)
        here = b.loc == a.loc and b.act.get("kind") not in ("sleep", "walk", "away")
        last_t = max((x["t"] for x in eng.talks.get(tuple(sorted((a.id, b_id))), ())), default=None)
        n, cut = (here_n, mine) if here else (away_n, theirs)
        shown = []
        for x in ex[-n:]:
            if "you_said" in x:
                shown.append({"when": x["when"], "you_said": _cut(x["you_said"], int(cut[0])),
                              "they_answered": _cut(x["they_answered"], int(cut[1]))})
            else:
                shown.append({"when": x["when"], "they_came_to_you_and_said": _cut(x["they_came_to_you_and_said"], int(cut[1]))})
        rows.append((not here, -(last_t if last_t is not None else -10 ** 9), b.idx, {
            "id": b.id, "name": b.name, "does": what_they_do(w, b).replace(" (placeholder)", ""),
            **({"here_now": True} if here else {}),
            **({"last_spoke": fmt(last_t)} if last_t is not None else {"never_spoken": "you know them by name only"}),
            **({"times_you_have_spoken_to_them": sum(1 for x in ex if "you_said" in x)} if ex else {}),
            **({"earlier_talk_not_shown": len(ex) - n} if len(ex) > n else {}),
            **({"what_has_passed_between_you": shown} if shown else {})}))
    rows.sort(key=lambda r: r[:3])
    return [r[3] for r in rows[:int(w.number("memory.people_shown", 16))]]
