"""The daily feedback loop (lw/feedback.py, tools/feedback.py; Gus, 12 December 2026, 23:17). Everything here runs on
the stand-ins: no key, no cost, and nothing of his private repo."""
import json
import os
import subprocess
import sys

import pytest

from lw import feedback as fb
from lw import mind
from lw.arrival import arrive
from lw.build import build
from lw.clock import DAY
from lw.talk import StandInAuthor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}

STAND_IN_MIND = """# Stand-in

## How you decide

- You get context first.

## Rules and authority

You respect rules, and bend them.

## Your day

- Tea first.
"""
STAND_IN_NOTES = "# Notes\n\n## Where each part comes from\n\n| a | b |\n|---|---|\n\n## Kept out of the mind, and why\n\n- nothing\n"


def _history(store):
    """The day's events and payments as tools/nightly.py keeps them: everything before midnight at its end."""
    db = store.db
    events = [dict(zip(("seq", "t", "kind", "actor", "place", "data"), r))
              for r in db.execute("SELECT seq, t, kind, actor, place, data FROM event WHERE t < ? ORDER BY seq", (DAY,))]
    cols = [c[1] for c in db.execute("PRAGMA table_info(ledger)")]
    payments = [dict(zip(cols, r)) for r in db.execute("SELECT * FROM ledger WHERE t < ? ORDER BY rowid", (DAY,))]
    return events, payments


@pytest.fixture(scope="module")
def first_day():
    """1927 Gus's first evening and day with the stand-in mind, and what his mind was shown at each choice."""
    store, world, eng = build()
    arrive(eng)
    shown = []

    class Watching(mind.StandInMind):
        def decide(self, standing, request):
            shown.append(request)
            return super().decide(standing, request)

    out = mind.run_with_mind(eng, DAY, Watching(), "STAND-IN", author=StandInAuthor())
    assert out["stopped"] is None and out["calls"] > 5
    events, payments = _history(store)
    return events, payments, shown


def test_a_replayed_day_is_the_same_day_and_gives_back_what_his_mind_was_shown(first_day):
    """Standing rule 6: the same seed and the same choices give the same history. Replayed with the day's own choices
    and words, the day is the day in the log to the last event and payment, and at each choice the replay holds
    exactly what his mind was shown then: that is what lets a moment be asked again."""
    events, payments, shown = first_day
    store, world, eng = build()
    arrive(eng)
    out = fb.replay(eng, DAY, events)
    assert out["stopped"] is None
    assert fb.differs(store, -10 ** 9, DAY, events, payments) is None
    assert out["seen"] == shown
    ms = fb.moments(world, eng, events, out["seen"])
    assert [m["n"] for m in ms] == list(range(1, len(shown) + 1))
    assert all(m["did"] and m["seen"]["t"] == m["t"] for m in ms)
    assert "Charing Cross Station" in ms[0]["where"]


def test_a_replay_that_is_not_the_same_day_says_so(first_day):
    """If the day cannot be replayed as it was (the code changed in a way that touches it), the replay says so
    rather than handing back moments his mind was never shown."""
    events, payments, _ = first_day
    moved = [dict(e) for e in events]
    first = next(e for e in moved if e["kind"] == "mind_choice")
    first["t"] += 1
    store, world, eng = build()
    arrive(eng)
    assert "the day made it at" in fb.replay(eng, DAY, moved)["stopped"]
    changed = [dict(e) for e in events]
    later = [e for e in changed if e["kind"] == "mind_choice"][-1]
    d = json.loads(later["data"])
    d["intents"] = [{"do": "idle", "until": later["t"] + 7, "why": "not what he did"}]
    later["data"] = json.dumps(d)
    store, world, eng = build()
    arrive(eng)
    out = fb.replay(eng, DAY, changed)
    assert out["stopped"] or fb.differs(store, -10 ** 9, DAY, events, payments)


def test_a_line_for_his_mind_says_how_he_thinks_and_never_names_the_world():
    """Standing rule 4: the mind is told nothing it could not know. A line from his feedback may not name a person or
    place of the world, a year of the century or a price; a name already in mind.md is his own."""
    store, world, eng = build()
    real = next(p.name for p in world.premises.values() if p.type == "pub" and len(p.name) > 8)
    bad = fb.problems_with(f"Never drink at {real} after 1927; a pint there is 7d.", STAND_IN_MIND, world, eng)
    assert any(real in x for x in bad) and any("1927" in x for x in bad) and any("price" in x for x in bad)
    assert fb.problems_with("When you're skint, you ask people who work somewhere before you spend.", STAND_IN_MIND, world, eng) == []
    assert fb.problems_with(f"You remember {real}.", STAND_IN_MIND + f"\n{real}\n", world, eng) == []


def test_a_line_goes_in_under_its_section_and_can_come_out_again():
    text = fb.insert_line(STAND_IN_MIND, "How you decide", "You ask before you walk.")
    assert text.index("- You ask before you walk.") < text.index("## Rules and authority")
    assert text.index("- You get context first.") < text.index("- You ask before you walk.")
    para = fb.insert_line(STAND_IN_MIND, "Rules and authority", "You keep your word.")
    assert "bend them.\n\n- You keep your word.\n" in para
    assert fb.strike_line(text, "You ask before you walk.") == STAND_IN_MIND
    worded = fb.replace_line(STAND_IN_MIND, "You get context first.", "You find out what's going on first.")
    assert "- You find out what's going on first." in worded and "context" not in worded
    assert fb.replace_line(worded, "You find out what's going on first.", "You get context first.") == STAND_IN_MIND
    with pytest.raises(KeyError):
        fb.replace_line(STAND_IN_MIND, "Not there.", "x")
    with pytest.raises(KeyError):
        fb.insert_line(STAND_IN_MIND, "No such section", "x")
    with pytest.raises(ValueError):
        fb.insert_line(text, "Your day", "You ask before you walk.")


def test_the_score_counts_partly_as_half_and_the_judge_works_both_ways():
    """Rule 10's both sides: a case he marked 'me' counts as much as one he marked 'not me'. The check keeps what is
    already him as well as mending what is not."""
    assert fb.score(["his way", "partly", "not his way", None]) == {"his way": 1, "partly": 1, "not his way": 1,
                                                                     "unread": 1, "share": 50}
    assert [fb.as_first_run(v) for v in ("me", "partly", "not me")] == ["his way", "partly", "not his way"]
    j = fb.StandInJudge()
    talk, walk = [{"do": "talk"}], [{"do": "move"}]
    assert j.judge({"gus said": {"verdict": "me"}}, talk, talk)["result"] == "his way"
    assert j.judge({"gus said": {"verdict": "me"}}, talk, walk)["result"] == "partly"
    assert j.judge({"gus said": {"verdict": "not me"}}, talk, talk)["result"] == "not his way"
    assert j.judge({"gus said": {"verdict": "not me"}}, talk, walk)["result"] == "his way"


def _tool(*args):
    r = subprocess.run([sys.executable, "tools/feedback.py", *map(str, args)], capture_output=True, text=True, cwd=REPO, env=ENV)
    return r.returncode, r.stdout + r.stderr


def test_the_morning_loop_keeps_his_words_puts_a_line_in_only_on_his_yes_and_checks_it(tmp_path):
    """The whole loop on a store made by two stand-in nights: each day's moments are replayed exactly (day 2 from the
    whole save of day 1 on the store's saves branch); his words are kept as he said them; a line goes into mind.md
    only on his yes, never one that names the world, with its row in mind-notes.md; the check asks each moment again
    and says how close it is; a line can be taken out; and it is all saved to the store."""
    remote = tmp_path / "store.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
    for night in (1, 2):
        clone = tmp_path / f"night{night}"
        subprocess.run(["git", "clone", "-q", str(remote), str(clone)], check=True, env=ENV)
        r = subprocess.run([sys.executable, "tools/nightly.py", "stand-in", str(clone), "--push"],
                           capture_output=True, text=True, cwd=REPO, env=ENV)
        assert r.returncode == 0, r.stdout + r.stderr
    store = tmp_path / "store"
    subprocess.run(["git", "clone", "-q", str(remote), str(store)], check=True, env=ENV)
    (store / "mind.md").write_text(STAND_IN_MIND)
    (store / "mind-notes.md").write_text(STAND_IN_NOTES)

    for day in (1, 2):
        code, said = _tool("moments", store, day)
        assert code == 0 and "exact: each can be asked again" in said, said
    assert "**M1**" in (store / "feedback" / "moments" / "day-02.md").read_text()

    assert _tool("add", store, 1, "M1", "me", "yeah that's me")[0] == 0
    assert _tool("add", store, 2, "M2", "not me", "I'd have asked someone first", "--instead", "ask the barman")[0] == 0
    assert _tool("add", store, 2, "-", "world", "nobody spoke like that then")[0] == 0
    assert _tool("add", store, 2, "M2", "maybe", "x")[0] == 2
    assert _tool("add", store, 2, "M999", "me", "x")[0] == 1

    line = "Before you spend, you ask someone who works there."
    code, said = _tool("draft", store, "How you decide", line, "--cases", "F2")
    assert code == 0 and "D1 waits for his yes" in said, said
    assert line not in (store / "mind.md").read_text()
    assert "D1" in (store / "feedback" / "feedback.md").read_text().split("## Waiting for his yes")[1]
    code, said = _tool("draft", store, "How you decide", "Never pay more than 7d.", "--cases", "F2")
    assert code == 1 and "price" in said
    assert _tool("draft", store, "How you decide", line + " Again.", "--cases", "F3")[0] == 2
    code, said = _tool("apply", store, "--draft", "D1")
    assert code == 2 and "exact words" in said
    # Gus, 30 December 2026, decision C: what he says of one day no longer becomes a standing line of mind.md
    code, said = _tool("apply", store, "--draft", "D1", "--approved", "Gus, 13 Dec 09:14: yes")
    assert code == 2 and "decision C" in said and line not in (store / "mind.md").read_text(), said
    # it goes beside his mind as one moment, in his words, once
    code, said = _tool("moment", store, "F2")
    assert code == 0 and "one moment" in said, said
    beside = (store / "examples.md").read_text()
    assert "They are not rules" in beside and "[F2] One moment" in beside
    assert _tool("moment", store, "F2")[0] == 1 and _tool("moment", store, "F999")[0] == 1
    # where his words are plainly about who he is at all times, the line still goes in on his yes
    code, said = _tool("apply", store, "--draft", "D1", "--approved", "Gus, 13 Dec 09:14: yes", "--who-he-is")
    assert code == 0, said
    assert _tool("apply", store, "--draft", "D1", "--approved", "Gus: yes", "--who-he-is")[0] == 1
    assert "D1" not in (store / "feedback" / "feedback.md").read_text().split("## Waiting for his yes")[1].split("##")[0]
    assert f"- {line}" in (store / "mind.md").read_text()
    notes = (store / "mind-notes.md").read_text()
    assert "## From his feedback on his days" in notes and "| A1 | " + line in notes and "Gus, 13 Dec 09:14: yes" in notes
    assert notes.index("## From his feedback") < notes.index("## Kept out of the mind")

    code, said = _tool("check", store, "--stand-in")
    assert code == 0 and "of 2 go his way" in said, said
    checks = [json.loads(x) for x in (store / "feedback" / "checks.jsonl").read_text().splitlines()]
    assert len(checks) == 1 and checks[0]["cases"] == 2 and checks[0]["cost_usd"] == 0 and checks[0]["first_share"] == 50
    record = (store / "feedback" / "feedback.md").read_text()
    assert "yeah that's me" in record and "→ A1" in record and "nobody spoke like that then" in record
    assert "| 2 | 0 | 0 | 1 | 1 |" in record

    assert _tool("strike", store, "A1")[0] == 2
    assert _tool("strike", store, "A1", "--approved", "Gus: take it out")[0] == 0
    assert line not in (store / "mind.md").read_text() and "A1, taken out" in (store / "mind-notes.md").read_text()

    reworded = "You find out what's going on first, without saying so."
    code, said = _tool("apply", store, "How you decide", reworded, "--cases", "F1", "--replaces", "You get context first.",
                       "--approved", "Gus: yes", "--who-he-is")
    assert code == 0, said
    assert f"- {reworded}" in (store / "mind.md").read_text() and "context" not in (store / "mind.md").read_text()
    assert _tool("strike", store, "A2", "--approved", "Gus: put it back")[0] == 0
    assert (store / "mind.md").read_text() == STAND_IN_MIND
    assert _tool("add", store, 1, "M1", "partly", "said elsewhere", "--given", "12 Dec, about 23:00, another chat")[0] == 0
    assert '"given": "12 Dec, about 23:00, another chat"' in (store / "feedback" / "cases.jsonl").read_text()

    code, said = _tool("save", store, "day 1 and 2")
    assert code == 0 and "saved" in said
    log = subprocess.run(["git", "-C", str(store), "log", "--oneline", "-1", "--name-only"], capture_output=True, text=True).stdout
    assert "Feedback: day 1 and 2" in log and "feedback/feedback.md" in log and "mind.md" in log


def test_the_feedback_is_kept_off_the_store_while_the_night_runs():
    """The nightly run pushes to the store's main from 03:17; a push from the feedback then would cost a night."""
    import importlib.util
    from datetime import datetime
    spec = importlib.util.spec_from_file_location("feedback_tool", os.path.join(REPO, "tools", "feedback.py"))
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    assert tool.in_the_night(datetime(2026, 12, 13, 3, 20)) and tool.in_the_night(datetime(2026, 12, 13, 5, 29))
    assert not tool.in_the_night(datetime(2026, 12, 13, 5, 30)) and not tool.in_the_night(datetime(2026, 12, 13, 9, 0))
