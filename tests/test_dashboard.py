"""Gus's dashboard (ledger job 24): it reads the store's figures and never its words, and never writes into this repo."""
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(REPO, "tools", "dashboard.py")


def _store(root):
    """A stand-in store with one day; the words that must never reach the page are marked SECRET."""
    day = root / "days" / "day-01"
    day.mkdir(parents=True)
    (day / "diary.md").write_text(
        "# His diary: Sat 1 Jan 1927\n\n*Written by his own mind at the end of the day, from the day's log.*\n\n"
        "SECRET-ENTRY words of his diary.\n\n## What was genuine\n\n"
        "- ✦ The Coal Hole: genuine place: Post Office London Directory, 1927\n\n"
        "## What it rests on\n\n- 18:00  at The Coal Hole  ✦ genuine place\n- 18:05  he thinks: SECRET-THOUGHT\n",
        encoding="utf-8")
    (day / "account.txt").write_text(
        "Sat 1 Jan 1927\n18:05  he thinks: SECRET-THOUGHT\nEnds with 3s 4d in his purse.\n"
        "Mind and author calls: 4; cost $0.0636\n", encoding="utf-8")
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


def test_the_dashboard_has_the_days_figures_and_none_of_their_words(tmp_path):
    store = _store(tmp_path / "store")
    out = tmp_path / "page" / "index.html"
    r = _run(store, out)
    assert r.returncode == 0, r.stdout + r.stderr
    page = out.read_text(encoding="utf-8")
    assert "SECRET" not in page                          # no diary, thought, mind.md or feedback words
    data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1))
    day = data["days"][0]
    assert (day["n"], day["date"], day["purse"], day["calls"], day["cost"]) == (1, "Sat 1 Jan 1927", "3s 4d", 4, 0.0636)
    assert day["genuine"] == [{"name": "The Coal Hole", "why": "genuine place: Post Office London Directory, 1927"}]
    assert day["diary"].endswith("days/day-01/diary.md")  # linked, not copied
    assert data["next"] == "Sunday 2 January 1927"
    assert data["feedback"]["waiting"] == 1 and data["feedback"]["marks"][0]["me"] == 2
    assert data["jobs"] and any(j["n"] == 24 for j in data["jobs"])
    assert "__DATA__" not in page and "__BUILT__" not in page and "__JOHNSTON__" not in page


def test_the_dashboard_is_never_written_inside_this_repo(tmp_path):
    store = _store(tmp_path / "store")
    out = os.path.join(REPO, "viewer", "dashboard-test-output.html")
    r = _run(store, out)
    assert r.returncode == 1 and "refused" in r.stdout
    assert not os.path.exists(out)
