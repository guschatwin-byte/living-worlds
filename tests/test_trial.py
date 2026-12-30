"""The test days and the five numbers Gus asked for (ledger job 77; tools/trial.py).

Gus, 30 December 2026: the same question to the same person (none); places visited more than three times in a day
with nothing new (none); refusals a day (under five, each with a reason, none repeated); true things in each diary
that are not in his mind file, each with its source (at least one); times someone came to him, and whether his note
names a person and a next step.
"""
import importlib.util
import json
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def _trial():
    spec = importlib.util.spec_from_file_location("trial_under_test", os.path.join(REPO, "tools", "trial.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _e(t, kind, data=None, actor="gus-1927", place="here"):
    return {"t": t, "kind": kind, "actor": actor, "place": place, "data": data or {}}


def test_each_of_the_five_numbers_counts_what_it_says():
    trial = _trial()
    names, places = {"p1": "Ada Finch", "p2": "Bert Lowe"}, {"here": "The Bell", "there": "The Works"}
    good = [
        _e(600, "arrive"), _e(601, "said", {"to": "p1", "words": "Who takes people on at the works round the corner?"}),
        _e(602, "found", {"title": "Television Ltd at Motograph House", "true": "Mr Baird has his apparatus there.",
                          "source": "seven-dials-baird-plaque", "by": "Ada Finch"}),
        _e(700, "arrive", place="there"), _e(701, "asked_for_work", {"of": "Bert Lowe", "of_id": "p2", "outcome": "come_back"}, place="there"),
        _e(800, "said", {"to": "gus-1927", "words": "A word with you.", "unasked": True}, actor="p1"),
        _e(1400, "aim", {"text": "WHERE THINGS STAND: a turn at the works.\nWHO: Ada Finch told me of Motograph House.\n"
                                 "NEXT: see Bert Lowe at the works at eleven; call at Motograph House."}),
    ]
    n = trial.numbers(good, names, places, "You are Gus. Television is being invented about now.", "Ada told me of Motograph House.")
    assert all(trial.passes(n).values()), n
    assert n["true_things_new_to_him"]["which"][0]["in_his_diary"] is True and n["came_to_him"]["n"] == 1
    # a find whose naming words are all in his mind file already is not counted as new to him
    assert trial.numbers(good, names, places, "television ltd at motograph house: baird and his apparatus", "")["true_things_new_to_him"]["n"] == 0

    bad = [
        _e(600, "arrive"), _e(601, "said", {"to": "p1", "words": "Is there any kitchen work going here for a steady man?"}),
        _e(602, "asked_for_work", {"of": "Ada Finch", "of_id": "p1", "outcome": "no"}),
        _e(660, "said", {"to": "p1", "words": "Is there any kitchen work going here for a steady man today?"}),
        _e(661, "asked_for_work", {"of": "Ada Finch", "of_id": "p1", "outcome": "no"}),
        *[_e(700 + 10 * i, "arrive") for i in range(4)],                       # back to the Bell four more times, for nothing
        _e(800, "refused", {"intent": "work"}), _e(810, "refused", {"intent": "bet", "why": "nobody there is taking bets today"}),
        _e(820, "refused", {"intent": "bet", "why": "nobody there is taking bets today"}),
        _e(1400, "aim", {"text": "WHERE THINGS STAND: nothing.\nNEXT: more."}),
    ]
    n = trial.numbers(bad, names, places, "", "")
    p = trial.passes(n)
    assert not any(p.values()), (n, p)
    assert n["same_question_to_same_person"]["n"] == 2                          # the second asking, and the same words again
    assert n["places_gone_round"]["which"] == ["The Bell: 5 times, 2 of them for nothing"]
    assert n["turned_away"] == {"n": 3, "without_a_reason": 1, "repeated": 1}
    # what he said on an earlier day is remembered: the same words to the same person the next day are caught
    before = {}
    trial.numbers(bad[:2], names, places, "", "", before)
    again = trial.numbers([_e(2000, "said", {"to": "p1", "words": "Is there any kitchen work going here for a steady man?"})], names, places, "", "", before)
    assert again["same_question_to_same_person"]["n"] == 1


def test_the_test_days_run_in_a_world_made_new_and_change_nothing_in_his_store(tmp_path):
    trial = _trial()
    store = str(tmp_path / "store")
    subprocess.run(["git", "init", "-q", "-b", "main", store], check=True, env=ENV)
    with open(os.path.join(store, "mind.md"), "w") as f:
        f.write("STAND-IN\n")
    subprocess.run(["git", "-C", store, "add", "-A"], check=True, env=ENV)
    subprocess.run(["git", "-C", store, "commit", "-q", "-m", "a store"], check=True, env=ENV)
    assert trial.errand(store, "stand-in") is None                              # nothing asked, nothing run
    os.makedirs(os.path.join(store, "live"))
    with open(os.path.join(store, "live", "trial.json"), "w") as f:
        json.dump({"id": "t1", "days": 1, "most": 1.0}, f)
    old = os.environ.copy()
    os.environ.update(ENV)
    try:
        said = trial.errand(store, "stand-in")
    finally:
        os.environ.clear()
        os.environ.update(old)
    assert "test days t1 run" in said and not os.path.exists(os.path.join(store, "live", "trial.json"))
    result = json.load(open(os.path.join(store, "trials", "t1.json")))
    (day,) = result["days"]
    assert day["date"] == "Sat 1 Jan 1927" and set(day["passes"]) == {"1", "2", "3", "4", "5"} and result["spent"] == 0
    assert day["numbers"]["choices"] > 10 and "stopped" not in day
    words = open(os.path.join(store, "trials", "t1.md")).read()
    assert "1. The same question to the same person" in words and "How each is counted" in words
    assert not os.path.exists(os.path.join(store, "days"))                      # none of it is one of his days
    # a run cut off twice is not begun a third time: his credit is not spent hour after hour
    with open(os.path.join(store, "live", "trial.json"), "w") as f:
        json.dump({"id": "t2", "days": 1, "tries": 2}, f)
    assert trial.errand(store, "stand-in") is None and not os.path.exists(os.path.join(store, "trials", "t2.json"))
    os.remove(os.path.join(store, "live", "trial.json"))
    assert sorted(os.listdir(store)) == [".git", "live", "mind.md", "trials"]
