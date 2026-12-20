"""January 1927, day by day (ledger job 57; Gus, 20 December 2026: "build 1, 2 & 3"; the daily spine of docs/STATUS.md).

The pack's `spine.yaml` holds, for each date, the highest and lowest temperature, what London's morning papers
carried that day, and the football results they carried, each line with its source and grade (standing rule 1).
This turns them into what a person could perceive (standing rule 4):

- the weather, in a few plain words, for anyone out in it today: never the figures, and never tomorrow's;
- the news and the football, only in a paper bought that day (lw/edge.py).

Real public figures in the news did what the record says and nothing more (standing rule 2): the words are the
builder's, made from the source's facts. A date the pack has nothing for gives nothing. No dice, no clock.
"""
from __future__ import annotations

from .clock import to_datetime


def date_of(t: int) -> str:
    return to_datetime(t).date().isoformat()


def weather_words(world, t: int) -> str | None:
    """Today's weather as anyone out of doors would put it, or None where the pack has no reading for the date."""
    row = world.c.get(f"spine.{date_of(t)}.weather")
    feel = world.c.get("spine.feel")
    if not row or not feel:
        return None
    lo, hi = row["min_c"], row["max_c"]
    night = ("a hard frost overnight" if lo <= feel["hard_frost_at"] else
             "a touch of frost overnight" if lo <= feel["frost_at"] else None)
    day = ("mild for the time of year" if hi >= feel["mild_from"] else
           "bitterly cold all day" if hi <= feel["bitter_to"] else
           "raw and cold" if hi <= feel["cold_to"] else "cold, as January is")
    return f"{night}; {day}" if night else day


def paper(world, t: int) -> dict:
    """What the morning papers of the date of `t` carry: {"news": [(key, text)], "football": (key, {...}) or None}."""
    d = date_of(t)
    news = []
    n = 1
    while f"spine.{d}.news.{n}" in world.c:
        news.append((f"spine.{d}.news.{n}", world.c[f"spine.{d}.news.{n}"]))
        n += 1
    key = f"spine.{d}.football"
    return {"news": news, "football": (key, world.c[key]) if key in world.c else None}


def paper_in_words(world, t: int) -> dict:
    """The same for the log and for his mind: the news as lines; the football as its heading and results, the
    longest lists cut to the pack's figure with the London clubs and the first lines kept (they are listed first)."""
    got = paper(world, t)
    out = {}
    if got["news"]:
        out["news"] = [text for _, text in got["news"]]
    if got["football"]:
        f = got["football"][1]
        most = int(world.c["spine.feel"]["football_lines"])
        out["football"] = {"what": f["what"], "results": f["results"][:most]}
    return out


def keys(world, t: int) -> list[str]:
    got = paper(world, t)
    return [k for k, _ in got["news"]] + ([got["football"][0]] if got["football"] else [])
