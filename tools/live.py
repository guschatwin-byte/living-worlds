"""The live run (ledger job 60; Gus, 20 December 2026: "the calls should land throughout the day as they happen").

His day is played as it happens: the world's clock keeps to Gus's own, one hundred years behind, and this tool is run
every hour or so. Each time it plays the day on from where it stood to the minute that matches now. At a turning
point it stops, keeps 1927 Gus's own answer sealed, and leaves a call for Gus (`lw/live.py`). The next time it is run
it picks the day up at that same moment with Gus's answer, or with the sealed one if the wait has run out.

    python tools/live.py step MODEL STORE [--push] [--now ISO]     play the day on to now
    python tools/live.py answer STORE ID --pick N | --words "..."   keep Gus's answer to the open call (N: 0, 1 or 2)
    python tools/live.py on STORE --date YYYY-MM-DD [--day N]       switch live calls on: day N is played on that date
    python tools/live.py off STORE                                  switch them off (the nightly run is then needed again)
    python tools/live.py board STORE                                what his dashboard should show, as JSON

STORE is a clone of the private store (`living-worlds-gus`). Everything this writes is there, under `live/`, never in
this repo (trap 55: the calls hold his thoughts):

    live/on.json            whether live calls are on, which day is played on which date, the areas left to 1927 Gus
    live/day-NN/tape.jsonl  the day so far: his choices and the words said to him, in order
    live/day-NN/pin.json    the code and pack the day was begun with
    live/call.json          the call that is open, with his sealed answer (gone once it is closed)
    live/answers/ID.json    Gus's answer to a call, as his dashboard gave it
    live/calls.jsonl        every call that has closed
    live/learnt.md          the moments Gus settled differently from 1927 Gus's first thought, as his mind is given them
    live/now.json           the day being played, and where he is and what he is doing as of the last step
    live/board.json         what his dashboard shows: the open call without the sealed answer, the day's closed
                            calls, and `tally`: how often the two agreed, area by area, the day, and where he is now

A day is not saved half-way. Each step starts from the last whole save and plays the day again from its tape, the
choices and words so far handed back in order, which costs nothing and by standing rule 6 is the same day to the last
event; only what is new is asked of his mind. When the day reaches midnight it is closed exactly as the nightly run
closes one (`tools/night.py` `close_day`, `tools/nightly.py`): his note of his plan, the whole save, his diary, the
day's history.

If the code or the pack has changed since the day was begun and the tape no longer plays back the same, the step is
run again from the save the day was begun with (a copy of that commit, put beside his store, where that code finds his
mind: job 66), so a fix reaches the next day and never the middle of one Gus has already made choices in.
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
REPO = os.path.dirname(_HERE)
sys.path.insert(0, REPO)

from lw import checkpoint, live, mind  # noqa: E402
from lw.clock import DAY, fmt  # noqa: E402
from lw.feedback import Diverged, ReplayAuthor, ReplayMind  # noqa: E402

LONDON = ZoneInfo("Europe/London")
GUS = live.GUS
SHOWN = 12                      # closed calls kept on the board


def _load(name: str):
    import importlib.util                        # tools/ is kept off sys.path (trap 30): load a neighbour by its path
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


night, nightly = _load("night"), _load("nightly")
git = nightly.git


# ---------------------------------------------------------------- the store's files

def _path(store: str, *parts: str) -> str:
    return os.path.join(store, "live", *parts)


def _read(path: str, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _write(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def _lines(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def _iso(now: dt.datetime) -> str:
    return now.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _saves(store: str, local: bool) -> tuple[str, list[int]]:
    """Where the whole saves are read from (GitHub's `saves` branch, or this clone's once a day has been closed in
    this run, or where there is no GitHub to ask), and the days there."""
    ref = None
    if not local:
        try:
            git(store, "fetch", "-q", "origin", "saves")
            ref = "FETCH_HEAD"
        except RuntimeError:
            ref = None
    if ref is None:
        try:
            git(store, "rev-parse", "--verify", "-q", "refs/heads/saves")
            ref = "refs/heads/saves"
        except RuntimeError:
            return "", []
    names = git(store, "ls-tree", "--name-only", ref).split()
    return ref, sorted({int(n[4:n.index(".")]) for n in names if n.startswith("day-") and n.endswith(".json.gz")})


def _unpack(store: str, ref: str, day: int, work: str) -> None:
    import gzip
    for part in nightly.PARTS:
        name = f"day-{day:02d}{part}"
        blob = subprocess.run(["git", "-C", store, "show", f"{ref}:{name}.gz"], capture_output=True, check=True).stdout
        with open(os.path.join(work, name), "wb") as f:
            f.write(gzip.decompress(blob))


def _replace_saves(store: str, ref: str, work: str, day: int, keep: int) -> list[int]:
    """As tools/nightly.py `replace_saves`, but carrying the earlier saves over from wherever this run read them
    (`ref`), so two days closed in one run keep both."""
    import gzip
    earlier = []
    if ref:
        names = git(store, "ls-tree", "--name-only", ref).split()
        earlier = sorted({int(n[4:n.index(".")]) for n in names if n.startswith("day-") and n.endswith(".json.gz")})
    kept = [d for d in earlier if d < day][-(keep - 1):] if keep > 1 else []
    entries = []
    for d in kept:
        for part in nightly.PARTS:
            name = f"day-{d:02d}{part}.gz"
            entries.append(f"100644 blob {git(store, 'rev-parse', f'{ref}:{name}')}\t{name}")
    for part in nightly.PARTS:
        name = f"day-{day:02d}{part}"
        with open(os.path.join(work, name), "rb") as f:
            packed = gzip.compress(f.read(), 6, mtime=0)
        entries.append(f"100644 blob {git(store, 'hash-object', '-w', '--stdin', input=packed)}\t{name}.gz")
    tree = git(store, "mktree", input=("\n".join(sorted(entries, key=lambda e: e.split("\t")[1])) + "\n").encode())
    commit = git(store, "commit-tree", tree, "-m", f"The last {len(kept) + 1} whole saves, to day {day}")
    git(store, "update-ref", "refs/heads/saves", commit)
    return kept + [day]


def _push(store: str, saves: bool) -> None:
    """Push the store. If main has moved (Gus's answer came in meanwhile, or his feedback), bring it in and try again:
    nothing else writes under live/ but answers, so the two never touch the same file."""
    for attempt in range(3):
        try:
            git(store, "push", "-q", "origin", "HEAD:main")
            break
        except RuntimeError:
            if attempt == 2:
                raise
            git(store, "pull", "-q", "--rebase", "origin", "main")
    if saves:
        git(store, "push", "-q", "--force", "origin", "saves:saves")


# ---------------------------------------------------------------- what his dashboard shows

def _long_date(t: int) -> str:
    from lw.diary import long_date
    return long_date(fmt(t)[:-6])


def card(c: dict) -> dict:
    """A call as his dashboard shows it. While it is open, nothing says which of the three ways is his own."""
    out = {"id": c["id"], "day": c["day"], "n": c["n"], "date": _long_date(c["t"]), "clock": fmt(c["t"])[-5:].replace(":", "."),
           "area": c["area"], "title": c["title"], "situation": c["situation"], "place": c["place"],
           "place_type": c["place_type"], "state": c["state"], "opts": [c["ways"][k]["say"] for k in c["order"]],
           "created": c["created"], "expires": c["expires"], "status": "closed" if c.get("result") else "open"}
    r = c.get("result")
    if r:
        out["result"] = {"by": "you" if r["by"] == "gus" else "him", "how": r["how"],
                         "chose": c["order"].index(r["pick"]) if r.get("pick") in c["order"] and r["by"] == "gus" else None,
                         "his": c["order"].index("own"), "same": r.get("same"),
                         **({"words": c["words"]} if c.get("words") else {})}
        out["closed"] = c.get("closed")
    return out


def board(store: str, now: dt.datetime | None = None) -> dict:
    cfg = _read(_path(store, "on.json"), {})
    closed = _lines(_path(store, "calls.jsonl"))
    open_call = _read(_path(store, "call.json"))
    cards = [card(c) for c in closed[-SHOWN:]] + ([card(open_call)] if open_call else [])
    now_is = _read(_path(store, "now.json"), {})
    anchor = cfg.get("anchor") or {}
    day = now_is.get("day") or ({"n": anchor["day"], "date": _long_date((anchor["day"] - 1) * DAY), "played_on": anchor["date"]} if anchor else None)
    score = live.score(closed)
    tally = {"kind": "tally", "on": bool(cfg.get("on")), "areas": score, "left_to_him": cfg.get("left_to_him", []),
             **({"day": day} if day else {}), **({"him": now_is["him"]} if now_is.get("him") else {})}
    return {"on": bool(cfg.get("on")), "calls": cards, "score": score, "left_to_him": cfg.get("left_to_him", []), "tally": tally}


DOING = {"sleep": "asleep", "work": "at work", "eat": "eating", "drink": "having a drink", "away": "out of the district"}


def him_now(world, eng, gus, t: int, waiting: bool) -> dict:
    """Where 1927 Gus is and what he is doing at the minute the step stopped, for the front of his dashboard: the
    place, a few plain words, his purse. Never what he thinks or says."""
    from lw import money
    from lw.brainslot import _way_name, as_seen
    act = gus.act or {}
    kind = act.get("kind", "")
    place = as_seen(_way_name(world.premises[gus.loc].name)) if gus.loc in world.premises else ""
    if waiting:
        doing = "waiting on your word"
    elif kind == "walk":
        to = act.get("place")
        doing = "on his way" + (f" to {as_seen(_way_name(world.premises[to].name))}" if to in world.premises else "")
    elif kind == "idle":
        doing = "talking with someone" if act.get("why") == "talking" else "biding his time"
    elif kind == "attend":
        doing = f"at {act.get('what') or 'what is on'}"
    else:
        doing = DOING.get(kind, "about his day")
    return {"clock": fmt(t)[-5:].replace(":", "."), "place": place, "doing": doing, "purse": money.fmt(eng.balance(gus.id))}


# ---------------------------------------------------------------- one day, played on

class _Tape(live.Then):
    """The tape, then the real mind; remembers if the tape did not play back as the day it was."""

    diverged = None

    def decide(self, standing, request):
        try:
            return super().decide(standing, request)
        except Diverged as e:
            self.diverged = str(e)
            raise


class _TapeAuthor(live.ThenAuthor):
    diverged = None

    def write(self, req):
        try:
            return super().write(req)
        except Diverged as e:
            self.diverged = str(e)
            raise


def _spent(store_db, t0: int, t1: int) -> dict:
    """What the day's minds cost, from the log (a day played in steps is not paid for twice: the tape is free)."""
    calls, spent = 0, 0.0
    usage = {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}
    for (data,) in store_db.execute("SELECT data FROM event WHERE t >= ? AND t < ? AND kind IN "
                                    "('mind_choice', 'replied', 'no_reply')", (t0, t1)):
        d = json.loads(data)
        calls += 1
        spent += (d.get("cost_usd") or 0.0) + ((d.get("call") or {}).get("cost_usd") or 0.0)
        for k in usage:
            usage[k] += (d.get("usage") or {}).get(k, 0)
    return {"calls": calls, "cost_usd": round(spent, 4), "usage": usage, "stopped": None}


def play(model: str, store: str, now: dt.datetime, cfg: dict, local: bool, keep: int) -> dict:
    """Play the day after the last whole save on to the minute that matches `now`. Returns what happened:
    {"day", "said", "closed_day", "error", "diverged"}."""
    from lw.arrival import arrive
    from lw.build import build
    ref, days = _saves(store, local)
    work = tempfile.mkdtemp(prefix="live-")
    try:
        if days:
            _unpack(store, ref, days[-1], work)
            try:
                db, world, eng = checkpoint.load(work)
            except checkpoint.MapChanged as e:
                return {"day": days[-1] + 1, "error": f"NOTHING RUN: {e}"}
            gus, start, day = eng.agents[GUS], eng.t, days[-1] + 1
        else:
            db, world, eng = build()
            gus, start, day = arrive(eng), eng.t0, 1
        from lw import person                        # his birthday and age, from the pack, to a day saved before he had them (job 63)
        person.give(world, gus, start)
        end = day * DAY
        anchor = cfg["anchor"]
        midnight = dt.datetime.combine(dt.date.fromisoformat(anchor["date"]) + dt.timedelta(days=day - anchor["day"]),
                                       dt.time(0), tzinfo=LONDON)
        now_t = (day - 1) * DAY + int((now - midnight).total_seconds() // 60)
        if now_t <= start:
            return {"day": day, "said": f"day {day} begins at {fmt(start)[-5:]} on {(midnight + dt.timedelta(minutes=start - (day - 1) * DAY)).date()}; nothing to play yet"}
        target = min(now_t, end)

        folder = _path(store, f"day-{day:02d}")
        made = checkpoint._code_and_pack()
        pin = _read(os.path.join(folder, "pin.json"))
        tape = _lines(os.path.join(folder, "tape.jsonl"))
        choices = [{"seq": e["seq"], "t": e["t"], "place": e["place"], "data": e["data"]} for e in tape if e["kind"] == "mind_choice"]
        replies = [{"t": e["t"], "by": e["actor"], "kind": e["kind"], "data": e["data"]} for e in tape if e["kind"] != "mind_choice"]

        open_call = _read(_path(store, "call.json"))
        if open_call and open_call["day"] != day:
            open_call = None
        answer = _read(_path(store, "answers", f"{open_call['id']}.json")) if open_call else None
        expired = bool(open_call) and now >= dt.datetime.fromisoformat(open_call["expires"].replace("Z", "+00:00"))
        desk = live.Desk(world, day, open=open_call, answer=answer, expired=expired, now_t=now_t,
                         left_to_him=cfg.get("left_to_him", ()))

        try:
            his_mind, author, standing = mind.for_run(world, model)
        except (mind.MindUnavailable, OSError, KeyError) as e:
            return {"day": day, "error": f"NOTHING PLAYED: his mind is not to be had ({e})"}
        tm, ta = _Tape(ReplayMind(choices), his_mind), _TapeAuthor(ReplayAuthor(replies), author)
        run = mind.run_with_mind(eng, target, tm, standing, author=ta, desk=desk)
        if tm.diverged or ta.diverged:
            return {"day": day, "diverged": tm.diverged or ta.diverged, "pin": pin, "made": made}
        if not run["stopped"] and (tm.replay.left or ta.replay.left) and not run["waiting"]:
            return {"day": day, "diverged": f"{len(tm.replay.left)} choices and {len(ta.replay.left)} replies of the tape were not asked for",
                    "pin": pin, "made": made}

        # what the step leaves behind: the tape so far, the calls it closed, the call it opened
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "tape.jsonl"), "w", encoding="utf-8") as f:
            for e in live.tape_of(db, start, end):
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
        if not pin or pin.get("made_with") != made:
            _write(os.path.join(folder, "pin.json"), {"made_with": made, "commit": git(REPO, "rev-parse", "HEAD"), "at": _iso(now)})
        _write(_path(store, "now.json"), {"day": {"n": day, "date": _long_date((day - 1) * DAY), "played_on": midnight.date().isoformat()},
                                          "him": him_now(world, eng, gus, run["t"], bool(run["waiting"]))})
        said = []
        if desk.closed:
            with open(_path(store, "calls.jsonl"), "a", encoding="utf-8") as f:
                for c in desk.closed:
                    f.write(json.dumps({**c, "closed": _iso(now)}, ensure_ascii=False) + "\n")
                    said.append(f"call {c['id']} closed ({c['result']['by']}, {c['result']['how']})")
            if os.path.exists(_path(store, "call.json")):
                os.remove(_path(store, "call.json"))
            text = live.learnt(_lines(_path(store, "calls.jsonl")), int(world.number("live.learnt_kept")))
            if text:                                 # his mind has it from his next choice on (lw/mind.py LEARNT)
                with open(_path(store, "learnt.md"), "w", encoding="utf-8") as f:
                    f.write(text)
        if desk.opened:
            wait = dt.timedelta(minutes=world.number("live.wait_minutes"))
            _write(_path(store, "call.json"), {**desk.opened, "created": _iso(now), "expires": _iso(now + wait)})
            said.append(f"call {desk.opened['id']} opened at {fmt(desk.opened['t'])[-5:]} ({desk.opened['area']})")
        if run["stopped"]:
            return {"day": day, "error": f"STOPPED at {fmt(run['t'])[-5:]}: {run['stopped']}", "said": "; ".join(said), "kept": True}
        if run["waiting"]:
            return {"day": day, "said": "; ".join(said) or f"day {day} waits for Gus at {fmt(run['t'])[-5:]}", "waiting": True}
        if target < end:
            return {"day": day, "said": "; ".join(said + [f"day {day} played to {fmt(target)[-5:]}"])}

        # midnight: the day is closed as the nightly run closes one
        closed = night.close_day(model, db, world, eng, gus, start, end, work, _spent(db.db, start, end), standing)
        nightly.write_history(store, work, day)
        kept = _replace_saves(store, ref, work, day, keep)
        return {"day": day, "closed_day": True, "said": "; ".join(said + [closed.replace(work, "the day"),
                f"the store has day {day}'s history, and whole saves of days {', '.join(map(str, kept))}"])}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _pin_tree(store: str, sha: str) -> str:
    """Where the copy of the day's own code goes: beside his store, as the repo itself is. That code finds his mind, and
    the files kept beside it, next to itself (`lw/mind.py`), not through the store it is handed; a copy in the temporary
    folder found nothing there, and every step failed from 20:09 on 23 December (ledger job 66)."""
    return os.path.join(os.path.dirname(os.path.abspath(store)), f".lw-pin-{sha[:12]}")


def _pinned(pin: dict, store: str, argv: list[str]) -> int:
    """Run this step again with the code and pack the day was begun with."""
    sha = pin["commit"]
    tree = _pin_tree(store, sha)
    if not os.path.isdir(tree):
        try:
            git(REPO, "cat-file", "-e", sha + "^{commit}")
        except RuntimeError:
            git(REPO, "fetch", "-q", "--depth=1", "origin", sha)
        git(REPO, "worktree", "add", "-q", "--detach", tree, sha)
    return subprocess.run([sys.executable, os.path.join(tree, "tools", "live.py"), *argv, "--pinned"]).returncode


def step(model: str, store: str, now: dt.datetime, push: bool, keep: int, pinned: bool, argv: list[str]) -> tuple[int, str]:
    cfg = _read(_path(store, "on.json"))
    if not cfg or not cfg.get("on"):
        return 0, "live calls are off; nothing played"
    if git(store, "status", "--porcelain"):
        return 1, f"NOTHING PLAYED: the store {store} has changes not saved"
    said, code, saves, local = [], 0, False, False
    for _ in range(4):                               # a day that has ended is closed, and the next one begun
        got = play(model, store, now, cfg, local, keep)
        if got.get("diverged"):
            pin = got.get("pin")
            if pin and pin.get("made_with") != got.get("made") and not pinned:
                return _pinned(pin, store, argv), f"the code has changed since day {got['day']} was begun; played with the code it was begun with"
            return 1, f"NOTHING PLAYED: day {got['day']} did not play back from its tape as it was ({got['diverged']}). For the builder."
        if got.get("said"):
            said.append(got["said"])
        if got.get("error"):
            said.append(got["error"])
            code = 1
        if not got.get("closed_day"):
            break
        saves = local = True
    _write(_path(store, "board.json"), board(store, now))
    git(store, "add", "live")
    if git(store, "status", "--porcelain"):
        git(store, "commit", "-q", "-m", "Live: " + ("; ".join(said) or "nothing new")[:200])
    if push:
        _push(store, saves)
    return code, "; ".join(said) + ("; pushed" if push else "; not pushed")


def answer(store: str, call_id: str, pick: int | None, words: str | None, at: str | None, push: bool) -> tuple[int, str]:
    open_call = _read(_path(store, "call.json"))
    if not open_call or open_call["id"] != call_id:
        return 1, f"NOTHING KEPT: {call_id} is not the open call" + (f" ({open_call['id']} is)" if open_call else " (none is open)")
    if os.path.exists(_path(store, "answers", f"{call_id}.json")):
        return 0, f"{call_id} already has his answer; kept as it was"
    if (pick is None) == (not (words or "").strip()):
        return 1, "NOTHING KEPT: give one of --pick or --words"
    if pick is not None and not 0 <= pick < len(open_call["order"]):
        return 1, f"NOTHING KEPT: --pick is 0 to {len(open_call['order']) - 1}"
    _write(_path(store, "answers", f"{call_id}.json"),
           {"id": call_id, **({"pick": pick} if pick is not None else {"words": words.strip()}),
            "at": at or _iso(dt.datetime.now(LONDON))})
    git(store, "add", "live")
    git(store, "commit", "-q", "-m", f"Live: Gus's answer to {call_id}")
    if push:
        _push(store, False)
    return 0, f"his answer to {call_id} is kept" + ("; pushed" if push else "; not pushed")


def switch(store: str, on: bool, date: str | None, day: int | None, push: bool) -> tuple[int, str]:
    cfg = _read(_path(store, "on.json"), {"left_to_him": []})
    if on:
        if day is None:
            _, days = _saves(store, False)
            day = (days[-1] if days else 0) + 1
        cfg = {**cfg, "on": True, "anchor": {"day": day, "date": dt.date.fromisoformat(date).isoformat()}}
    else:
        cfg = {**cfg, "on": False}
    _write(_path(store, "on.json"), cfg)
    _write(_path(store, "board.json"), board(store, dt.datetime.now(LONDON)))
    git(store, "add", "live")
    if git(store, "status", "--porcelain"):
        git(store, "commit", "-q", "-m", "Live calls " + (f"on: day {cfg['anchor']['day']} is played on {cfg['anchor']['date']}" if on else "off"))
    if push:
        _push(store, False)
    return 0, ("live calls are on: day %d is played on %s" % (cfg["anchor"]["day"], cfg["anchor"]["date"])) if on else "live calls are off"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("step")
    s.add_argument("model"), s.add_argument("store")
    s.add_argument("--push", action="store_true"), s.add_argument("--now"), s.add_argument("--keep", type=int, default=3)
    s.add_argument("--pinned", action="store_true", help=argparse.SUPPRESS)
    a = sub.add_parser("answer")
    a.add_argument("store"), a.add_argument("id")
    a.add_argument("--pick", type=int), a.add_argument("--words"), a.add_argument("--at"), a.add_argument("--push", action="store_true")
    o = sub.add_parser("on")
    o.add_argument("store"), o.add_argument("--date", required=True), o.add_argument("--day", type=int), o.add_argument("--push", action="store_true")
    f = sub.add_parser("off")
    f.add_argument("store"), f.add_argument("--push", action="store_true")
    b = sub.add_parser("board")
    b.add_argument("store")
    args = ap.parse_args()
    if args.cmd == "board":
        print(json.dumps(board(args.store), ensure_ascii=False, indent=1))
        return 0
    if args.cmd == "step":
        now = dt.datetime.fromisoformat(args.now) if args.now else dt.datetime.now(LONDON)
        if now.tzinfo is None:
            now = now.replace(tzinfo=LONDON)
        argv = [x for x in sys.argv[1:] if x != "--pinned"]
        if not args.now:
            argv += ["--now", now.isoformat()]
        code, said = step(args.model, args.store, now, args.push, args.keep, args.pinned, argv)
    elif args.cmd == "answer":
        code, said = answer(args.store, args.id, args.pick, args.words, args.at, args.push)
    else:
        code, said = switch(args.store, args.cmd == "on", getattr(args, "date", None), getattr(args, "day", None), args.push)
    print(said)
    return code


if __name__ == "__main__":
    sys.exit(main())
