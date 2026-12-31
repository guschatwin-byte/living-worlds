"""His budget for a month (tools/budget.py; ledger job 81; Gus, 30 December 2026: "I need it to fit into the $100
budget each month"). Everything here runs on the stand-ins or on figures written by the test: no key, no cost."""
import datetime as dt
import importlib.util
import json
import os
import subprocess

import pytest

from lw import mind

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
UTC = dt.timezone.utc
CFG = {"on": True, "budget": {"usd_a_month": 100.0, "first": "claude-opus-5-6", "then": "claude-sonnet-5-5"}}


def _load(name):
    spec = importlib.util.spec_from_file_location(f"{name}_tool_81", os.path.join(REPO, "tools", f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


budget = _load("budget")


@pytest.fixture(autouse=True)
def _a_git_name(monkeypatch):
    """The step under test commits in a scratch store as the process itself, and GitHub's machine has no git name set
    (the judge, 31 December 2026: both saves of job 81 were red there and green here)."""
    for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(k, "t")


def _store(tmp_path, cfg=None):
    store = str(tmp_path / "store")
    subprocess.run(["git", "init", "-q", "-b", "main", store], check=True, env=ENV)
    os.makedirs(os.path.join(store, "live"))
    if cfg:
        with open(os.path.join(store, "live", "on.json"), "w") as f:
            json.dump(cfg, f)
    subprocess.run(["git", "-C", store, "add", "-A"], check=True, env=ENV)
    subprocess.run(["git", "-C", store, "commit", "-q", "--allow-empty", "-m", "empty"], check=True, env=ENV)
    return store


def test_each_day_has_its_share_and_the_cheaper_model_plays_out_a_day_that_has_used_it(tmp_path):
    store = _store(tmp_path)
    first = dt.datetime(2027, 1, 1, 9, 7, tzinfo=UTC)
    p = budget.plan(CFG, store, first, "claude-sonnet-5-5")
    assert p["model"] == "claude-opus-5-6" and p["share_today"] == 2.9 and p["days_left"] == 31     # 90 over 31 days
    budget.add(store, first, "day", "day 1", 2.95, "claude-opus-5-6")
    p = budget.plan(CFG, store, first.replace(hour=15), "claude-sonnet-5-5")
    assert p["model"] == "claude-sonnet-5-5" and "used its share" in p["why"]                        # not stopped: played on, cheaper
    budget.add(store, first.replace(hour=20), "day", "day 1", 0.40, "claude-sonnet-5-5")
    nxt = budget.plan(CFG, store, dt.datetime(2027, 1, 2, 0, 7, tzinfo=UTC), "claude-sonnet-5-5")
    assert nxt["model"] == "claude-opus-5-6" and nxt["share_today"] == round((90 - 3.35) / 30, 2)    # a dear day shrinks the rest
    assert budget.plan({"on": True}, store, first, "claude-sonnet-5-5") == {"model": "claude-sonnet-5-5", "why": ""}   # no budget: as asked


def test_the_month_cannot_be_overspent_and_a_new_month_begins_again(tmp_path):
    store = _store(tmp_path)
    budget.add(store, dt.datetime(2027, 1, 20, 12, 0, tzinfo=UTC), "day", "day 20", 98.2, "claude-opus-5-6")
    p = budget.plan(CFG, store, dt.datetime(2027, 1, 21, 9, 7, tzinfo=UTC), "claude-sonnet-5-5")
    assert p["model"] is None and "is spent" in p["why"]
    assert budget.room_for_tests(CFG, store, dt.datetime(2027, 1, 21, 9, 7, tzinfo=UTC)) == 0
    feb = budget.plan(CFG, store, dt.datetime(2027, 2, 1, 0, 7, tzinfo=UTC), "claude-sonnet-5-5")
    assert feb["model"] == "claude-opus-5-6" and feb["month"] == 0 and feb["days_left"] == 28      # the API's month: midnight UTC


def test_test_days_and_exams_are_paid_from_the_part_kept_back(tmp_path):
    store = _store(tmp_path)
    now = dt.datetime(2027, 1, 5, 10, 0, tzinfo=UTC)
    assert budget.room_for_tests(CFG, store, now) == 10.0 and budget.room_for_tests({"on": True}, store, now) is None
    budget.add(store, now, "day", "day 5", 12.0, "claude-opus-5-6")
    budget.add(store, now, "test", "test days x", 6.0, "claude-opus-5-6")
    assert budget.room_for_tests(CFG, store, now) == 4.0                                           # his days do not eat it
    assert budget.plan(CFG, store, now.replace(day=6), "x")["share_today"] == round((90 - 12) / 26, 2)   # nor tests his days
    assert not budget.add(store, now, "day", "day 5", 0.0)                                         # nothing spent, nothing written
    assert len(budget.entries(store)) == 2


def test_only_a_priced_model_can_be_set_to_play_him(tmp_path):
    store = _store(tmp_path, {"on": True, "anchor": {"day": 1, "date": "2027-01-01"}})
    tool = os.path.join(REPO, "tools", "budget.py")
    bad = subprocess.run(["python", tool, "set", store, "--usd", "100", "--first", "no-such-model", "--then", "claude-sonnet-5-5"],
                         capture_output=True, text=True, env=ENV)
    assert bad.returncode == 1 and "NOTHING SET" in bad.stdout
    ok = subprocess.run(["python", tool, "set", store, "--usd", "100", "--first", "claude-opus-5-6", "--then", "claude-sonnet-5-5"],
                        capture_output=True, text=True, env=ENV)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    with open(os.path.join(store, "live", "on.json")) as f:
        cfg = json.load(f)
    assert cfg["budget"] == CFG["budget"] and cfg["anchor"]["day"] == 1                            # the rest of it is left as it was
    assert not subprocess.run(["git", "-C", store, "status", "--porcelain"], capture_output=True, text=True).stdout


def test_the_step_plays_him_with_the_model_his_budget_allows_and_writes_down_what_it_spent(tmp_path, monkeypatch):
    live_tool = _load("live")
    store = _store(tmp_path, {**CFG, "anchor": {"day": 1, "date": "2027-01-01"}})
    played = []

    def play(model, store_, now, cfg, local, keep):
        played.append(model)
        folder = os.path.join(store_, "live", "day-01")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "tape.jsonl"), "a") as f:                                    # one more choice, and a sealed call
            f.write(json.dumps({"seq": len(played), "t": 600, "kind": "mind_choice", "actor": "gus-1927", "place": "x",
                                "data": {"cost_usd": 1.5, "call": {"cost_usd": 0.25}}}) + "\n")
        return {"day": 1, "said": "day 1 played"}

    monkeypatch.setattr(live_tool, "play", play)
    monkeypatch.setattr(live_tool, "board", lambda *_a, **_k: {})
    at = lambda h: dt.datetime(2027, 1, 1, h, 7, tzinfo=UTC)                                        # noqa: E731
    for hour in (9, 10, 11):
        code, said = live_tool.step("claude-sonnet-5-5", store, at(hour), False, 3, False, [])
        assert code == 0, said
    assert played == ["claude-opus-5-6", "claude-opus-5-6", "claude-sonnet-5-5"]                    # $3.50 by 11: past the day's $2.90
    assert "used its share" in said
    spent = budget.entries(store)
    assert [e["usd"] for e in spent] == [1.75, 1.75, 1.75] and spent[-1]["model"] == "claude-sonnet-5-5"   # each step's own, once
    assert not subprocess.run(["git", "-C", store, "status", "--porcelain"], capture_output=True, text=True).stdout

    budget.add(store, at(12), "day", "day 1", 95.0)
    subprocess.run(["git", "-C", store, "commit", "-qam", "spent"], check=True, env=ENV)
    code, said = live_tool.step("claude-sonnet-5-5", store, at(13), False, 3, False, [])
    assert code == 1 and "NOTHING PLAYED" in said and len(played) == 3                               # the month is spent: no call is made
    assert not subprocess.run(["git", "-C", store, "status", "--porcelain"], capture_output=True, text=True).stdout


def test_a_mind_that_is_refused_does_not_spoil_his_arrival(tmp_path, monkeypatch):
    """30 December 2026: the API account reached its month's limit the evening before he was due ("You will regain
    access on 2027-01-01 at 00:00 UTC"). The steps of that evening must leave the store as it was, and the first step
    of the new month must play his New Year's Eve from his arrival, late but whole."""
    live_tool = _load("live")
    store = _store(tmp_path)
    assert live_tool.switch(store, True, "2027-01-01", 1, False)[0] == 0
    real = live_tool.mind.for_run

    class Refused(mind.StandInMind):
        def decide(self, standing, request):
            raise mind.MindUnavailable("the API refused the call (400): You have reached your specified API usage limits")

    def refused(world, model):
        _m, author, standing = real(world, model)
        return Refused(), author, standing

    monkeypatch.setattr(live_tool.mind, "for_run", refused)
    for now in ("2026-12-31T18:20:00", "2026-12-31T21:20:00"):
        code, said = live_tool.step("stand-in", store, dt.datetime.fromisoformat(now).replace(tzinfo=live_tool.LONDON), False, 3, False, [])
        assert code == 1 and "STOPPED" in said and "usage limits" in said
        assert not subprocess.run(["git", "-C", store, "status", "--porcelain"], capture_output=True, text=True).stdout
        assert not live_tool._lines(os.path.join(store, "live", "day-01", "tape.jsonl"))            # nothing of his is on the tape
        assert not os.path.isdir(os.path.join(store, "days"))
        with open(os.path.join(store, "live", "now.json")) as f:
            assert json.load(f)["him"]["doing"] == live_tool.HELD_UP                                # Gus sees why nothing moves

    monkeypatch.setattr(live_tool.mind, "for_run", real)
    code, said = live_tool.step("stand-in", store, dt.datetime(2027, 1, 1, 0, 20, tzinfo=live_tool.LONDON), False, 3, False, [])
    assert code == 0, said
    tape = live_tool._lines(os.path.join(store, "live", "day-01", "tape.jsonl"))
    assert tape and min(e["t"] for e in tape) < 0                                                   # his New Year's Eve, from his arrival
    with open(os.path.join(store, "live", "now.json")) as f:
        seen = json.load(f)
    assert seen["day"]["n"] == 1 and seen["him"]["doing"] != live_tool.HELD_UP
    midnight = dt.datetime(2027, 1, 1, tzinfo=live_tool.LONDON)
    assert live_tool._day_shown(1, -173, 7, midnight) == {"n": 1, "date": "Friday 31 December 1926", "played_on": "2027-01-01"}
    assert live_tool._day_shown(1, -173, -300, midnight)["played_on"] == "2026-12-31"              # on time: the evening before
    assert live_tool._day_shown(1, 20, 20, midnight) == seen["day"] == {"n": 1, "date": "Saturday 1 January 1927", "played_on": "2027-01-01"}
