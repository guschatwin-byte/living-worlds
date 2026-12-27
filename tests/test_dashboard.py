"""Gus's dashboard (ledger jobs 24 and 26): his story and what needs him, nothing of the build; his diary's entry
and nothing else from the store; never written into this repo."""
import gzip
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(REPO, "tools", "dashboard.py")


def _store(root):
    """A stand-in store: day 1 in the diary's old form, day 2 in its form from 13 December. What must never reach
    the page is marked SECRET."""
    one, two = root / "days" / "day-01", root / "days" / "day-02"
    one.mkdir(parents=True)
    two.mkdir(parents=True)
    (one / "diary.md").write_text(
        "# His diary: Sat 1 Jan 1927\n\n*Written by his own mind at the end of the day, from the day's log.*\n\n"
        "**Sat 1 Jan 1927, night**\n\nFirst words of his diary.\n\n## What it rests on\n\n"
        "- Sat 1 Jan 1927 18:00  at The Coal Hole  [real place, not yet checked against a source]\n"
        "- Sat 1 Jan 1927 18:05  (thinking) SECRET-BASIS  [his mind's]\n\n## The check\n\nSECRET-CHECK\n",
        encoding="utf-8")
    (one / "account.txt").write_text(
        "Sat 1 Jan 1927 18:00  at The Coal Hole\nSat 1 Jan 1927 18:05  (thinking) SECRET-THOUGHT\n"
        "Sat 1 Jan 1927 21:00  at Dining rooms, Strand (placeholder)\n\nEnds with 3s 4d in his purse.\n"
        "Mind and author calls: 4; cost $0.0636; tokens {}.\n", encoding="utf-8")
    (two / "diary.md").write_text(
        "# Sunday 2 January 1927\n\nKnackered.\n\nThen Savoy Hill.\n\n---\n\n"
        "✦ British Broadcasting Corporation, Savoy Hill: a real place, named in Post Office London Directory, 1927  \n"
        "\nWho he spoke to:\n\n- Albert Pike: clerk at British Broadcasting Corporation, Savoy Hill\n"
        "- ✦ A. Mansi: dining room keeper at A. Mansi, dining rooms\n",
        encoding="utf-8")
    (two / "diary-basis.md").write_text("# What his diary rests on\n\nSECRET-BASIS\n", encoding="utf-8")
    (two / "account.txt").write_text(
        "Sun 2 Jan 1927 09:36  at British Broadcasting Corporation, Savoy Hill\nSun 2 Jan 1927 09:40  (thinking) SECRET-THOUGHT\n"
        "Sun 2 Jan 1927 09:41  at Out of the district by Waterloo Bridge\n\nEnds with 2s 4d in his purse.\n"
        "Mind and author calls: 4; cost $0.0636; tokens {}.\n", encoding="utf-8")
    gate, bbc = "gateway-home-beyond-the-district-via-waterloo-bridge", "broadcaster-british-broadcasting-corporation-savoy-hill"
    rows = [("gus-1927", "came_back", gate, 2010, {"by": "Waterloo Bridge"}),     # day 2: where he went, and one thought
            ("gus-1927", "depart", gate, 2012, {"to": bbc, "minutes": 4}),
            ("gus-1927", "arrive", bbc, 2016, {}),
            ("gus-1927", "mind_choice", bbc, 2020, {"thought": "SECRET-THOUGHT"}),
            ("gus-1927", "depart", bbc, 2021, {"to": gate, "minutes": 4}),
            ("gus-1927", "arrive", gate, 2025, {}),
            ("someone-else", "arrive", bbc, 2879, {})]
    with gzip.open(two / "history.jsonl.gz", "wt", encoding="utf-8") as f:
        for seq, (actor, kind, place, t, data) in enumerate(rows):
            f.write(json.dumps({"event": {"actor": actor, "data": json.dumps(data), "kind": kind, "place": place,
                                          "seq": seq, "t": t}}) + "\n")
    (root / "mind.md").write_text("SECRET-MIND\n", encoding="utf-8")
    fb = root / "feedback"
    fb.mkdir()
    (fb / "feedback.md").write_text("# Feedback\n\n## Waiting for his yes\n\n- **D1** SECRET-FEEDBACK line\n\n"
                                    "## How close: his own marks, day by day\n\n| Day | me | partly | not | world |\n"
                                    "|---|---|---|---|---|\n| 1 | 2 | 1 | 0 | 1 |\n", encoding="utf-8")
    return root


def _run(store, out):
    env = dict(os.environ, LW_DASHBOARD_NO_FONT="1")                # no fetching in the tests
    return subprocess.run([sys.executable, TOOL, str(store), str(out)], capture_output=True, text=True, cwd=REPO, env=env)


def test_the_dashboard_tells_his_story_and_shows_nothing_of_the_build(tmp_path):
    store = _store(tmp_path / "store")
    out = tmp_path / "page" / "index.html"
    r = _run(store, out)
    assert r.returncode == 0, r.stdout + r.stderr
    page = out.read_text(encoding="utf-8")
    assert "SECRET" not in page                          # no basis, check, thought, account, mind.md or feedback words
    data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1))
    one, two = data["days"]
    assert one["entry"] == "**Sat 1 Jan 1927, night**\n\nFirst words of his diary."      # the entry, no note above it
    assert one["genuine"] == [{"name": "The Coal Hole", "why": "a real place (not yet checked)"}]
    assert (one["long"], one["purse"], one["seen"]) == ("Saturday 1 January 1927", "3s 4d", "Dining rooms, Strand")
    assert two["entry"] == "Knackered.\n\nThen Savoy Hill."
    assert two["genuine"] == [{"name": "British Broadcasting Corporation, Savoy Hill",
                               "why": "a real place, named in Post Office London Directory, 1927"}]
    assert (two["long"], two["purse"], two["seen"]) == ("Sunday 2 January 1927", "2s 4d", "Going out by Waterloo Bridge")
    assert one["spoke"] == []                                       # job 20: a diary written before it has no such list
    assert two["spoke"] == [{"name": "Albert Pike", "does": "clerk at British Broadcasting Corporation, Savoy Hill", "g": False},
                            {"name": "A. Mansi", "does": "dining room keeper at A. Mansi, dining rooms", "g": True}]
    assert "Who he spoke to" in page
    assert one["paper"] == two["paper"] == "scrap"                 # while he is skint: a scrap, in pencil
    assert data["next"] == "Monday 3 January 1927"
    assert data["marks"] == [{"day": 1, "me": 2, "partly": 1, "not": 0}]
    assert set(data) == {"run", "built", "built_at", "days", "next", "marks", "asks", "chat", "today", "map"}   # nothing of the build
    assert data["today"] == 68.0                                     # a 1927 pound in today's money, from the pack
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", data["built_at"])
    assert all(isinstance(a, str) and a and "job " not in a.lower() for a in data["asks"])
    assert data["chat"].startswith("https://claude.ai/code")
    for builders in ("ledger", "judge", "examiner", "cost", "$0.", "calls", "checked against", "rule "):
        assert builders not in page.lower().split("<script id=\"data\"")[0], builders
    assert "__DATA__" not in page and "__JOHNSTON__" not in page and "__HAND__" not in page
    assert "font-family:'His hand'" not in page                  # no hand of his in the store yet
    assert (out.parent / "thumb.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"   # the logo, as the page's picture
    assert '<link rel="artifact-thumbnail" href="thumb.png">' in page.encode()[:8192].decode("utf-8", "ignore")


def test_his_own_hand_is_used_when_the_store_has_it(tmp_path):
    store = _store(tmp_path / "store")
    (store / "hand").mkdir()
    (store / "hand" / "hand.woff2").write_bytes(b"wOF2 stand-in")
    out = tmp_path / "page" / "index.html"
    assert _run(store, out).returncode == 0
    assert "font-family:'His hand'" in out.read_text(encoding="utf-8")


def test_the_dashboard_is_never_written_inside_this_repo(tmp_path):
    store = _store(tmp_path / "store")
    out = os.path.join(REPO, "viewer", "dashboard-test-output.html")
    r = _run(store, out)
    assert r.returncode == 1 and "refused" in r.stdout
    assert not os.path.exists(out)


def test_his_questions_are_asked_and_sent_from_the_page_and_nothing_private_is_built_in(tmp_path):
    """Job 31 (standing rule 13): the page reads his questions and keeps his answers in its own store, offers a Speak
    button where the app has dictation, and sends his answers to his Living Worlds chat; the questions themselves are
    never built into the page, so nothing of the private store reaches it that way."""
    store = _store(tmp_path / "store")
    out = tmp_path / "page" / "index.html"
    r = _run(store, out)
    assert r.returncode == 0, r.stdout + r.stderr
    page = out.read_text(encoding="utf-8")
    for hook in ("collection('questions')", "'answers/' + id", "claude.use('dictation')", "'fire_trigger', {trigger_id: t.id, text}", 'Living Worlds: Gus\'s answers',
                 "Send my answers to Claude", "use the microphone on your keyboard", "(none tapped: see his words)", "feedback/day-", 'id="fb"', "Run the feedback loop on it"):
        assert hook in page, hook
    data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1))
    assert "questions" not in data and "answers" not in data
    # Gus, 17 December: only what needs him; no settled answers, no clock (trap 78)
    for gone in ("Settled", "qdone", "clockSvg", 'class="clock"'):
        assert gone not in page, gone
    # Gus, 27 December: "I don't need to see the earlier moments on the dashboard": answered calls leave the page
    for gone in ("Earlier moments", "wirePast"):
        assert gone not in page, gone
    # and, at 08:19, "Yes" to his earlier diary pages going too: only the latest day's page is shown
    for gone in ("Earlier pages", 'id="earlier"'):
        assert gone not in page, gone
    assert "if (Qs.length) slip.hidden = true" in page


def test_where_he_went_is_drawn_from_his_comings_and_goings_and_nothing_else(tmp_path):
    """Job 50: the map. His stays and walks come from his departures and arrivals in the day's history; a day with
    no history has no trail; his thoughts never reach the page."""
    store = _store(tmp_path / "store")
    out = tmp_path / "page" / "index.html"
    r = _run(store, out)
    assert r.returncode == 0, r.stdout + r.stderr
    page = out.read_text(encoding="utf-8")
    assert "SECRET" not in page
    data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1))
    one, two = data["days"]
    assert "trail" not in one                                         # day 1 has no history in the stand-in store
    tr = two["trail"]
    assert [(p["n"], p["g"], p.get("off", False)) for p in tr["places"]] == [
        ("Out of the district by Waterloo Bridge", False, True),
        ("British Broadcasting Corporation, Savoy Hill", True, False)]   # ✦ only for what is genuine
    assert [L.get("s") or L.get("w") for L in tr["legs"]] == [[2010, 2012], [2012, 2016], [2016, 2021], [2021, 2025], [2025, 2880]]
    walks = [L for L in tr["legs"] if "w" in L]
    assert all(len(L["pts"]) >= 2 and all(len(q) == 2 for q in L["pts"]) for L in walks)   # along the streets
    assert (tr["from"], tr["to"]) == (2010, 2880)
    assert data["map"]["d"].startswith("M") and data["map"]["labels"]
    assert 'id="route"' in page and "Play the day" in page


def test_his_diary_is_kept_in_a_notebook_from_the_day_he_buys_one(tmp_path):
    """Job 28: a scrap of paper until the day's history has him buying a notebook; from that day on, his notebook."""
    store = _store(tmp_path / "store")
    three = store / "days" / "day-03"
    three.mkdir()
    (three / "diary.md").write_text("# Monday 3 January 1927\n\nBought a book.\n", encoding="utf-8")
    (three / "account.txt").write_text("Mon 3 Jan 1927 11:00  at Warrington & Co., stationer\n\nEnds with 2s 2d in his purse.\n",
                                       encoding="utf-8")
    four = store / "days" / "day-04"
    four.mkdir()
    (four / "diary.md").write_text("# Tuesday 4 January 1927\n\nWrote it up.\n", encoding="utf-8")
    rows = [("someone-else", "bought", {"what": "notebook", "price": 8}),        # not his: no change
            ("gus-1927", "bought", {"what": "pencil", "price": 4})]
    with gzip.open(store / "days" / "day-02" / "history.jsonl.gz", "at", encoding="utf-8") as f:
        for seq, (actor, kind, data) in enumerate(rows, start=100):
            f.write(json.dumps({"event": {"actor": actor, "data": json.dumps(data), "kind": kind, "place": "x",
                                          "seq": seq, "t": 2500}}) + "\n")
    with gzip.open(three / "history.jsonl.gz", "wt", encoding="utf-8") as f:
        f.write(json.dumps({"event": {"actor": "gus-1927", "data": json.dumps({"what": "notebook", "price": 8}),
                                      "kind": "bought", "place": "x", "seq": 1, "t": 3600}}) + "\n")
    out = tmp_path / "page" / "index.html"
    r = _run(store, out)
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', out.read_text(encoding="utf-8"), re.S).group(1))
    assert [d["paper"] for d in data["days"]] == ["scrap", "scrap", "notebook", "notebook"]
    assert "his notebook, in pencil" in out.read_text(encoding="utf-8")
