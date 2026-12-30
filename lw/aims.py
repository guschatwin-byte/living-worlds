"""The note he keeps of his plan (ledger job 56; Gus, 20 December 2026, 20:09: "We really need to put a stronger focus
on the fact that this 1927 Gus knows he's from the future ... He should have more purpose ... trying to strategise how
he maximises his life in that time").

Until now each of his choices was made from the moment in front of him and the last few notable things that had
happened to him. Nothing carried what he was working towards from one hour to the next, so he lived as a man looking
for his next meal. Now, at the end of each day and before his diary, his own mind brings one short note up to date:
the long game, what he has learnt, and what to do next. The note is his and nobody else's:

- it is written by his mind (`mind.md` whole, as always), from his note as it stood and his day as he lived it, which
  is the log and nothing else (standing rule 3). The ask tells him nothing about the world or what is to come
  (standing rule 4): what he knows of the century is in `mind.md`, which is Gus's file;
- it is kept in the log as an `aim` event, with what the call cost, and on him (`Agent.aims`), so the saved day
  carries it and a replay hands it back word for word (standing rule 6; `lw/feedback.py`);
- every choice he makes from then on is shown it, first among what he knows of himself (`your_plan` in
  `lw/brainslot.py`). What he does about it is his; whether it comes off is the referee's.

30 December 2026 (ledger job 74; Gus, after the independent review: "Change the nightly note so it stops asking for
'the line of work'"): the ask used to have him write THE LONG GAME ("the line of work, the kind of people, the kind of
place"), which had him copy the same line about wireless and film from night to night, with a mistake about the BBC
that a man had corrected on his first morning. It now asks where things stand from what he has been told and seen, who
matters and what each has given him, and what is next, each naming a person or a place.

If the mind cannot be reached when the note is due, the day is still saved and he keeps the note he had.
Nothing here throws dice or reads a clock.
"""
from __future__ import annotations

from .clock import DAY, fmt

ASK = ("It is the end of {date}. Before your diary, you bring the note you keep for yourself up to date: the note "
       "you read over each morning and carry in your head all day.\n"
       "You are out of your own time, and nobody here knows what you know about where the world is going. A bed and a "
       "meal are only the floor. The note says how you mean to make the most of this life, from what has actually "
       "happened to you here.\n"
       "Write it in your own words, in under {words} words, in three short parts:\n"
       "WHERE THINGS STAND: what is open to you tonight that was not open this morning, and what has closed. Go by "
       "what people have told you and what you have seen, over anything you supposed before you came: where the two "
       "differ, you were wrong, so say what you now know.\n"
       "WHO: the two or three people who matter most to you here just now, by name, what each has told or given "
       "you, and what each could still do for you or you for them.\n"
       "NEXT: the two or three things to do tomorrow, each naming a person or a place and why now; nothing you "
       "have already tried and been refused, unless something has changed.\n"
       "Keep to what you really know and to what has happened to you, and name only people and places from your own "
       "days. Do not carry a line over from the old note because it was there: keep it only if it is still true and "
       "still useful. Below is your note as it stood this morning, then your day as you lived it. Write the note "
       "and nothing else.\n\n")


def in_words(a, t: int) -> dict:
    """His note as his own mind is shown it at each choice."""
    days = t // DAY - a.aims["t"] // DAY
    when = "last night" if days <= 1 else f"{days} nights ago"
    return {"note_you_wrote": when, "text": a.aims["text"]}


def keep(eng, a, text: str, t: int, cost: dict | None = None) -> None:
    """Put the note on him and in the log. `cost` is what the call cost, as the log holds it."""
    a.aims = {"t": t, "text": text}
    eng.note(t, "aim", a, {"text": text, **(cost or {})})


def bring_up_to_date(eng, world, store, a, t0: int, t1: int, writer, standing: str) -> dict | None:
    """Have his own mind write the note for the day t0 to t1, and keep it. Returns what the call cost, or None if
    it could not be read (he keeps the note he had)."""
    from .diary import as_lived
    date = fmt(t1 - 1)[:-6]
    words = int(world.number("aim.words"))
    was = a.aims["text"] if a.aims else "(You have not written one yet. This is the first.)"
    lived = as_lived(store, world, eng, a, t0, t1)
    got = writer.ask(standing, ASK.format(date=date, words=words) + "YOUR NOTE THIS MORNING\n" + was
                     + "\n\nYOUR DAY\n" + "\n".join(lived))
    text = (got.get("entry") or "").strip()
    if not text or got.get("unfinished"):
        return None
    keep(eng, a, text[:int(world.number("aim.longest"))], t1 - 1,
         {"usage": got.get("usage", {}), "cost_usd": got.get("cost_usd", 0.0)})
    return got
