"""Things to find: true places and events in the district, each with what says it is real (ledger job 76).

Gus, 30 December 2026, 11:35, finding 6 of the independent review ("nothing sits behind the doors"): "Make ten true
places or events in the district reachable, with what says they are real. Start with Television Ltd at Motograph House,
which is already in your own reading of the 1927 directory but is not a place he can visit." And what he asked for the
same morning: "stuff in the simulation that I'm not aware of today, that are factually correct ... And I find out
through reading his diary and talking to him."

A find is a true thing about a place in the pack, read from a source and graded (the pack's `finds.yaml`: standing
rule 1). How he comes by one:

1. **The people there know it** (`genuine_for`): whoever writes the words of someone who works at the place, or whose
   patch it lies on (`lw/people.py`), or who is of a trade that would talk of it, is shown the find as `genuine`, and
   may tell him of it, in their own words, when what he asks or the talk gives them a reason.
2. **The referee keeps what he was told** (`told`): the reply says which finds it told him; each is logged (`found`,
   with its source), and is his from then on. He is told it once: what he already has is not shown as new.
3. **Gus sees it marked**: a find in his day is listed among what was genuine (✦), with what says so (`lw/diary.py`).

A figure of history named in a find (Mr Baird at Television Ltd) is never in the world as a person and is given no
words or deeds: the people at the place are invented and front it (standing rule 2, Gus's decision A of 30 December).

Nothing here throws dice or reads a clock (standing rule 6). Both sides (standing rule 10): a find is something to
know, not a gift: what he makes of it is his, and the people at a place can be as short with him as anywhere.
"""
from __future__ import annotations

from .clock import to_datetime


def all_finds(world) -> dict[str, dict]:
    return {k[5:]: v for k, v in world.c.items() if k.startswith("find.")}


def _in_season(f: dict, t: int) -> bool:
    day = to_datetime(t).date().isoformat()
    return (not f.get("from") or day >= str(f["from"])) and (not f.get("until") or day <= str(f["until"]))


def has(a) -> set[str]:
    """The finds he has been told of."""
    return set((a.own.get("found") or {}).keys())


def genuine_for(eng, b, t: int, him=None) -> list[dict]:
    """The true, sourced things this person could tell of: at their own place of work, on their patch, or the talk of
    their trade. Those he has already been told are left out."""
    w = eng.world
    finds = all_finds(w)
    if not finds:
        return []
    centre = b.employer if b.employer in w.premises else b.home
    off_map = centre not in w.premises or w.premises[centre].type in ("gateway", "beyond")
    reach = int(w.number("people.patch_minutes", 4))
    kind = w.premises[b.employer].type if b.employer in w.premises else None
    got = has(him) if him is not None else set()
    rows = []
    for fid, f in sorted(finds.items()):
        if fid in got or f["at"] not in w.premises or not _in_season(f, t):
            continue
        walk = 0 if f["at"] == centre else (10 ** 6 if off_map else w.walk_minutes(centre, f["at"]))
        if f["at"] == b.employer:
            how, rank = "of your own place of work", 0
        elif walk <= reach:
            how, rank = "of a place on your patch", 1
        elif kind and kind in (f.get("also") or ()):
            how, rank = "the talk of your trade", 2
        else:
            continue
        rows.append((rank, walk, fid, {"id": fid, "about": w.premises[f["at"]].name, "true": f["text"], "you_know_it_as": how,
                                       **({"people_of_history_in_it": f["figures"]} if f.get("figures") else {})}))
    rows.sort(key=lambda r: r[:3])
    return [r[3] for r in rows[:int(w.number("finds.shown", 4))]]


def told(eng, b, a, used, t: int) -> list[dict]:
    """The finds a reply told him, as far as they were this person's to tell: each logged once, with its source."""
    w = eng.world
    if not isinstance(used, list):
        return []
    could = {g["id"] for g in genuine_for(eng, b, t, a)}
    finds, out = all_finds(w), []
    for fid in used:
        fid = str(fid)
        if fid not in could or fid in has(a):
            continue
        f = finds[fid]
        row = w.store.db.execute("SELECT source_id, grade FROM const WHERE key = ?", ("find." + fid,)).fetchone()
        a.own.setdefault("found", {})[fid] = {"t": t, "by": b.id}
        from .edge import _learn
        _learn(a, f["at"])                               # he knows where it is from then on
        out.append({"find": fid, "title": f["title"], "true": f["text"], "at": f["at"],
                    "source": row[0] if row else "", "grade": row[1] if row else "", "by": b.name})
    return out


def his(eng, a) -> list[dict]:
    """What he has found out, for his own mind: the true things he has been told, and by whom."""
    finds = all_finds(eng.world)
    out = []
    for fid, x in (a.own.get("found") or {}).items():
        if fid in finds:
            b = eng.agents.get(x["by"])
            out.append({"what": finds[fid]["text"], "told_you_by": b.name if b else "someone"})
    return out
