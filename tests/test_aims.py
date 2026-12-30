"""The note he keeps of his plan, and who his diary is written to (Gus, 20 December 2026, 20:09)."""
import json
import re

from lw import aims, diary, feedback as fb, mind
from lw.arrival import arrive
from lw.build import build
from lw.clock import DAY
from lw.diary import StandInDiarist
from lw.talk import StandInAuthor

GUS = "gus-1927"


def _events(store, t1):
    db = store.db
    return [dict(zip(("seq", "t", "kind", "actor", "place", "data"), r))
            for r in db.execute("SELECT seq, t, kind, actor, place, data FROM event WHERE t < ? ORDER BY seq", (t1,))]


def test_his_note_is_kept_in_the_log_shown_at_every_choice_after_and_handed_back_by_a_replay():
    """His own mind writes the note at the day's end; it is an event of that day, it is on him, his next choices are
    shown it before anything else about himself, and a replay of the day ends with the same note and the same log."""
    store, world, eng = build()
    gus = arrive(eng)
    out = mind.run_with_mind(eng, DAY, mind.StandInMind(), "STAND-IN", author=StandInAuthor())
    assert out["stopped"] is None and gus.aims is None
    got = aims.bring_up_to_date(eng, world, store, gus, eng.t0, DAY, StandInDiarist(), "STAND-IN")
    eng.flush()
    assert got and gus.aims["text"].startswith("WHERE THINGS STAND") and gus.aims["t"] == DAY - 1
    events = _events(store, DAY)
    last = events[-1]
    assert last["kind"] == "aim" and last["actor"] == GUS and json.loads(last["data"])["text"] == gus.aims["text"]
    lived = diary.as_lived(store, world, eng, gus, eng.t0, DAY)
    assert "your note of your plan" in lived[-1]                 # his diary is written knowing it

    shown = []

    class Watching(mind.StandInMind):
        def decide(self, standing, request):
            shown.append(request)
            return super().decide(standing, request)

    mind.run_with_mind(eng, DAY + 9 * 60, Watching(), "STAND-IN", author=StandInAuthor())
    assert shown, "he made no choice on the second morning"
    you = shown[0]["you"]
    assert next(iter(you)) == "your_plan" and you["your_plan"] == {"note_you_wrote": "last night", "text": gus.aims["text"]}

    store2, world2, eng2 = build()
    arrive(eng2)
    again = fb.replay(eng2, DAY, events)
    assert again["stopped"] is None
    cols = [c[1] for c in store.db.execute("PRAGMA table_info(ledger)")]
    payments = [dict(zip(cols, r)) for r in store.db.execute("SELECT * FROM ledger WHERE t < ? ORDER BY rowid", (DAY,))]
    assert fb.differs(store2, -10 ** 9, DAY, events, payments) is None
    assert eng2.agents[GUS].aims == {"t": DAY - 1, "text": gus.aims["text"]}


def test_a_note_that_cannot_be_read_leaves_the_one_he_had():
    class Empty:
        def ask(self, standing, content):
            return {"entry": "", "usage": {}, "cost_usd": 0.0}

    store, world, eng = build()
    gus = arrive(eng)
    aims.keep(eng, gus, "THE LONG GAME: as it stood.", eng.t0)
    eng.flush()
    assert aims.bring_up_to_date(eng, world, store, gus, eng.t0, eng.t0 + 60, Empty(), "STAND-IN") is None
    assert gus.aims["text"] == "THE LONG GAME: as it stood."


def test_his_diary_is_written_to_gus_and_the_asks_tell_him_nothing_of_the_world():
    """Gus, 8 December: he knows Gus reads his diary. The asks hand him no year, name or event (standing rule 4):
    what he knows of the century is mind.md's to say."""
    assert "Gus" in diary.ASK and "nobody but yourself" not in diary.ASK
    for ask in (diary.ASK, aims.ASK):
        assert not any(ch.isdigit() for ch in ask.replace("{date}", "").replace("{words}", ""))
        for word in ("war", "crash", "television", "film", "BBC", "strike"):
            assert not re.search(rf"\b{word}\b", ask, re.I), word
