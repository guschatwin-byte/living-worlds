"""The exam (tools/exam.py; ledger job 69): on the stand-in, with made-up moments, no key and nothing of his store."""
import importlib.util
import json
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
spec = importlib.util.spec_from_file_location("exam_tool", os.path.join(REPO, "tools", "exam.py"))
exam = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exam)


def _call(i, pick, words=None):
    return {"id": f"d01-{i}", "clock": "Sat 1 Jan 1927 10:00", "place": "A pub", "situation": f"Moment {i}.", "order": ["bolder", "own", "safer"],
            "state": {"purse": "5s", "hunger": "full", "tiredness": "fresh"}, **({"words": words} if words else {}),
            "ways": {"own": {"say": f"Own {i}."}, "safer": {"say": f"Safer {i}."}, "bolder": {"say": f"Bolder {i}."}},
            "result": {"by": "gus", "how": "a tap" if pick else "his own words", "pick": pick, "same": pick == "own"}}


def test_an_exam_asked_for_is_sat_marked_and_taken_away(tmp_path, monkeypatch):
    for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(k, "t")
    store = str(tmp_path / "store")
    subprocess.run(["git", "init", "-q", "-b", "main", store], check=True, env=ENV)
    os.makedirs(os.path.join(store, "live"))
    calls = [_call(1, "bolder"), _call(2, "own"), _call(3, None, "say it my way"), _call(4, "bolder")]
    calls.append({**_call(5, "own"), "result": {"by": "him", "how": "no answer in time", "pick": "own", "same": None}})
    with open(os.path.join(store, "live", "calls.jsonl"), "w") as f:
        f.write("\n".join(json.dumps(c) for c in calls) + "\n")
    with open(os.path.join(store, "mind.md"), "w") as f:
        f.write("STAND-IN PAGE\n")
    with open(os.path.join(store, "live", "exam.json"), "w") as f:
        json.dump({"id": "try-1", "models": ["stand-in", "no-such-model"], "most": 1.0}, f)
    subprocess.run(["git", "-C", store, "add", "-A"], check=True)
    subprocess.run(["git", "-C", store, "commit", "-qm", "x"], check=True)
    seen = []
    monkeypatch.setattr(exam.StandIn, "_call", lambda self, st, q: (seen.append((st, q)) or '{"take": 1}', "end_turn",
                                                                  {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}))
    assert "try-1 sat" in exam.errand(store)
    r = json.load(open(os.path.join(store, "exams", "try-1.json")))
    assert r["moments"] == 3 and r["always bolder"] == 2                 # only the taps have a right answer among the three
    got = r["models"]["stand-in"]
    assert got["mind"]["asked"] == 9 and got["mind"]["his"] == 3         # the first way shown is each way once: a third, by chance
    assert "no-such-model" in r["models"]["no-such-model"]["failed"]
    alone, taught = seen[:9], seen[9:]
    assert all(st == "STAND-IN PAGE\n" for st, _q in alone)              # none of his answers with his page alone
    for st, q in taught:                                                 # and never the answer to the moment being asked
        n = q.split("Moment ")[1][0]
        assert f"Moment {n}." not in st and ("say it my way" in st)
    assert not os.path.exists(os.path.join(store, "live", "exam.json")) and exam.errand(store) is None
    assert not subprocess.run(["git", "-C", store, "status", "--porcelain"], capture_output=True, text=True).stdout


def test_it_runs_by_hand_and_finds_the_libraries_own_queue():
    """Trap 30: tools/queue.py has a standard-library module's name, and the thread pool asks for that module."""
    import sys
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "exam.py"), "--help"], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0 and r.stdout.startswith("usage:") and "Verification queue" not in r.stdout
