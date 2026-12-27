"""Gus's dashboard: 1927 Gus's file (ledger jobs 24 and 26).

Gus, 13 December 2026: "Create a dashboard where i can see all the stuff i need to see regarding the simulation and
link it to the various chats"; then, the same morning: "all i see is actionable or helps tell the story of whats going
on in the simulation or how i can help ... i want to follow along as its unfolding as if the story is presenting
itself to me ... When i need to help you with the build or i want to make some changes, i will let you know or you can
give me a heads up that you need my attention".

    python tools/dashboard.py ../living-worlds-gus /tmp/dashboard/index.html

It reads, from the private store beside this repo, each saved day's date, his diary's entry and what was genuine,
what he had in his purse at the end of the day and the last place he was seen; where he went (his departures and
arrivals in the day's history, drawn on the district's streets from the pack, job 50); and the marks Gus has given
his days.
From this repo it reads only the short list of what needs Gus (the "In short" list at the top of section 1 of
`docs/FOR_GUS.md`) and the link to his Living Worlds chat. Nothing of the build is shown.

What it never copies from the store: the diary's basis, his thoughts, the account, `mind.md`, or the words of Gus's
feedback. The page carries his diary, so it is published only as Gus's own private artifact and is never written into
this repo (trap 55): the output path must be outside it.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
REPO = os.path.dirname(_HERE)
sys.path.insert(0, REPO)
from lw.diary import GENUINE, long_date, plain_why  # noqa: E402

# The poster's lettering: Metropolitan Line, an open revival (SIL OFL 1.1) of Edward Johnston's Underground lettering
# of 1916. It is fetched once into a cache outside this repo, never committed (downloaded material stays out), and
# inlined into the page; without it the page falls back to Gill Sans or the system's sans.
FONT_REPO = "https://github.com/googlefonts/railway-sans"
FONT_FILE = "MetropolitanLine-Regular.woff2"
FONT_CACHE = os.environ.get("LW_FONT_CACHE") or os.path.join(os.path.expanduser("~"), ".cache", "living-worlds")


def now_london() -> datetime:
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/London"))
    except Exception:                                   # London keeps Greenwich time in winter
        return datetime.now(timezone.utc)


def plain(md: str) -> str:
    """Markdown to plain words: no emphasis marks, code marks or links."""
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    md = md.replace("**", "").replace("`", "")
    md = re.sub(r"(?<!\w)\*(?!\s)([^*]+?)\*(?!\w)", r"\1", md)
    return re.sub(r"\s+", " ", md).strip()


# ---- the private store: his days --------------------------------------------------------------------------------

def entry_of(diary: str) -> str:
    """His entry and nothing else: no heading, no note above it, nothing below it (the genuine list, or, in the
    diaries written before 13 December, what it rests on)."""
    body = []
    for i, row in enumerate(diary.split("\n")):
        if i == 0 and row.startswith("# "):
            continue
        if row.startswith("## ") or row.strip() == "---":
            break
        if not any(b.strip() for b in body) and re.fullmatch(r"\*[^*].*[^*]\*", row.strip()):
            continue                                    # the old note above the entry
        body.append(row)
    return "\n".join(body).strip()


def genuine_of(diary: str) -> list[dict]:
    """What was genuine in a day, as his diary marks it under the entry; for the diaries written before 13 December,
    from the marks they gave in what it rests on."""
    out, seen = [], set()
    if "\n---\n" in diary:
        for row in diary.split("\n---\n", 1)[1].splitlines():
            m = re.match(GENUINE + r" (.+?): (a real .+?)\s*$", row.strip())
            if m and m.group(1) not in seen:
                seen.add(m.group(1))
                out.append({"name": m.group(1), "why": m.group(2)})
        return out
    for row in diary.split("## What it rests on", 1)[-1].splitlines() if "## What it rests on" in diary else []:
        m = re.search(r"\[(real [^\]]*)\]\s*$", row)
        if not m:
            continue
        why = m.group(1).split("; all else")[0].replace("real place", "genuine place").replace("real name", "genuine name")
        body = row[:m.start()]
        for pat in (r"\d\d:\d\d  at (.+?)\s*$", r"\d\d:\d\d  he says to (.+?): ", r"\d\d:\d\d  (.+?) answers",
                    r"\d\d:\d\d  (.+?) gives no answer"):
            g = re.search(pat, body)
            if g:
                name = g.group(1).replace(" (placeholder)", "")
                if name not in seen:
                    seen.add(name)
                    out.append({"name": name, "why": plain_why(why.replace(", not yet checked against a source",
                                                                          ", not yet checked"))})
                break
    return out


def seen_of(account: str) -> str | None:
    """The last place he was seen that day, from the plain account's "at" lines (never its thoughts)."""
    last = None
    for row in account.splitlines():
        m = re.match(r"\w{3} \d{1,2} \w{3} \d{4} \d\d:\d\d  at (.+?)\s*$", row)
        if m:
            last = m.group(1).replace(" (placeholder)", "")
    way = re.fullmatch(r"Out of the district by (.+)", last or "")
    return f"Going out by {way.group(1)}" if way else last


def spoke_of(diary: str) -> list[dict]:
    """Who he spoke to and what each does, as his diary lists it under the entry (ledger job 20; diaries written
    before 21 December have no such list)."""
    if "\n---\n" not in diary or "\nWho he spoke to:\n" not in diary:
        return []
    out = []
    for row in diary.split("\nWho he spoke to:\n", 1)[1].splitlines():
        m = re.match(r"- (" + GENUINE + r" )?(.+?): (.+?)\s*$", row.strip())
        if m:
            out.append({"name": m.group(2), "does": m.group(3), "g": bool(m.group(1))})
        elif row.strip():
            break
    return out


def days_of(store: str) -> list[dict]:
    out = []
    base = os.path.join(store, "days")
    for d in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        m = re.fullmatch(r"day-(\d+)", d)
        if not m:
            continue
        folder = os.path.join(base, d)
        read = lambda name: open(os.path.join(folder, name), encoding="utf-8").read() if os.path.exists(os.path.join(folder, name)) else ""
        diary, account = read("diary.md"), read("account.txt")
        date = re.search(r"^# (?:His diary: )?(.+)$", diary, re.M)
        short = date.group(1).strip() if date else ""
        if not date and account.strip():
            g = re.match(r"(\w{3} \d{1,2} \w{3} \d{4})", account.strip().splitlines()[0])
            short = g.group(1) if g else ""
        purse = re.search(r"Ends with (.+?) in his purse", account)
        out.append({"n": int(m.group(1)), "long": long_date(short), "purse": purse.group(1) if purse else None,
                    "seen": seen_of(account), "entry": entry_of(diary), "genuine": genuine_of(diary),
                    "spoke": spoke_of(diary),
                    "paper": "scrap"})       # what he writes on: a scrap until he owns a notebook (build, job 28)
    return out


def marks_of(store: str) -> list[dict]:
    """The marks Gus has given his days (how many moments were him, partly, not him), never his words."""
    path = os.path.join(store, "feedback", "feedback.md")
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    marks = []
    if "## How close: his own marks, day by day" in text:
        part = text.split("## How close: his own marks, day by day", 1)[1].split("\n## ", 1)[0]
        for row in part.splitlines():
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if len(cells) == 5 and cells[0].isdigit():
                n = [int(c) if c.isdigit() else 0 for c in cells[1:]]
                marks.append({"day": int(cells[0]), "me": n[0], "partly": n[1], "not": n[2]})
    return marks


# ---- where he went: his day on the map (ledger job 50) ------------------------------------------------------------
# Gus, 17 December: "have a map that shows where Gus went that day, like a tracer that i can watch play out so i can
# see where he was, where he hung out etc". It reads only his departures and arrivals in each day's history (and his
# going out of the district for the night and coming back), and the district's streets and places from the pack:
# never his thoughts, what he said, or anyone else's day.

GENUINE_GRADES = ("documented", "unverified", "approximate", "testimony", "lore")     # marked ✦ (standing rule 2)
GUS = "gus-1927"


def _world():
    from lw.build import build as build_world
    store, world, _ = build_world()
    centre = store.meta("pack")["centre"]
    lat0, lon0 = centre["lat"], centre["lon"]
    import math
    k = math.cos(math.radians(lat0))
    xy = lambda lat, lon: [round((lon - lon0) * 111320 * k), round(-(lat - lat0) * 110540)]    # metres; north up
    return world, xy


def streets_of(world, xy) -> dict:
    """The district's streets as one drawing, and the names of the longest of them, to set along them."""
    J = {j: xy(*ll) for j, ll in world.street.junctions.items()}
    parts, length, longest = [], {}, {}
    for a, b, name in world.street.segments:
        (x1, y1), (x2, y2) = J[a], J[b]
        parts.append(f"M{x1} {y1}L{x2} {y2}")
        d = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        if name:
            length[name] = length.get(name, 0) + d
            if d > longest.get(name, (0,))[0]:
                longest[name] = (d, x1, y1, x2, y2)
    labels = []
    import math
    for name in sorted(length, key=length.get, reverse=True)[:16]:
        d, x1, y1, x2, y2 = longest[name]
        if d < 90:
            continue
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        if ang > 90:
            ang -= 180
        elif ang < -90:
            ang += 180
        labels.append([name, round((x1 + x2) / 2), round((y1 + y2) / 2), round(ang)])
    xs = [p[0] for p in J.values()]
    ys = [p[1] for p in J.values()]
    return {"d": "".join(parts), "labels": labels, "box": [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]}


def place_name(p) -> str:
    if p.type in ("gateway", "beyond"):
        return "Out of the district by " + p.name.split(" via ")[-1]
    return p.name.replace(" (placeholder)", "")


def trail_of(path: str, world, xy) -> dict | None:
    """His day as stays and walks, from the day's history: where he was, from when to when, and the streets he
    walked between (the engine's own route between the two doors)."""
    import gzip
    if not os.path.exists(path):
        return None
    lo, hi, mine = None, None, []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            e = row.get("event") or row.get("payment") or {}
            t = e.get("t")
            if t is not None:
                lo = t if lo is None else min(lo, t)
                hi = t if hi is None else max(hi, t)
            if row.get("event") and e.get("actor") == GUS and e.get("kind") in ("depart", "arrive", "went_beyond", "came_back"):
                data = e.get("data")
                data = json.loads(data) if isinstance(data, str) and data.startswith("{") else (data or {})
                mine.append((e["t"], e["kind"], e.get("place"), data))
    if not mine:
        return None
    places, index = [], {}

    def at(pid):
        if pid not in world.premises:
            return None
        if pid not in index:
            p = world.premises[pid]
            index[pid] = len(places)
            places.append({"n": place_name(p), "xy": xy(p.lat, p.lon), "g": p.grade in GENUINE_GRADES,
                           **({"off": True} if p.type in ("gateway", "beyond") else {})})
        return index[pid]

    legs, here, since, walk = [], None, lo, None
    for t, kind, pid, data in mine:
        if kind == "depart":
            if here is None:
                here = pid
            if at(here) is not None and t > since:
                legs.append({"s": [since, t], "p": at(here)})
            walk = (t, pid)
        elif kind == "arrive":
            if walk and at(walk[1]) is not None and at(pid) is not None:
                a, b = world.premises[walk[1]], world.premises[pid]
                pts = [xy(a.lat, a.lon)] + [xy(*world.street.junctions[j]) for j in world.street.route(a.junction, b.junction)] + [xy(b.lat, b.lon)]
                slim = [pts[0]]
                for q in pts[1:]:
                    if q != slim[-1]:
                        slim.append(q)
                legs.append({"w": [walk[0], t], "a": at(walk[1]), "b": at(pid), "pts": slim})
            here, since, walk = pid, t, None
        elif kind == "came_back":
            if here is None:
                here, since = pid, lo
        elif kind == "went_beyond":
            here = pid
    if here is not None and at(here) is not None and hi is not None and hi + 1 > since:
        legs.append({"s": [since, hi + 1], "p": at(here)})
    return {"from": lo, "to": hi + 1, "places": places, "legs": legs}


def bought_of(path: str) -> list[str]:
    """What he bought that day, from his own "bought" events in the day's history and nothing else (ledger job 28:
    from the day he owns a notebook, his diary is kept in it)."""
    import gzip
    if not os.path.exists(path):
        return []
    out = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            e = json.loads(line).get("event") or {}
            if e.get("actor") == GUS and e.get("kind") == "bought":
                data = e.get("data")
                data = json.loads(data) if isinstance(data, str) and data.startswith("{") else (data or {})
                out.append(str(data.get("what", "")))
    return out


# ---- this repo: what needs Gus, and where to answer ---------------------------------------------------------------

def asks_of() -> list[str]:
    """The "In short" list at the top of section 1 of docs/FOR_GUS.md: one plain line for each thing that needs him."""
    text = open(os.path.join(REPO, "docs", "FOR_GUS.md"), encoding="utf-8").read()
    part = text.split("## 1. Needs your word", 1)[-1].split("\n## ", 1)[0]
    if "**In short**" not in part:
        return []
    block = part.split("**In short**", 1)[1].split("\n\n", 2)
    rows = "\n".join(block[:2]).splitlines()
    return [plain(r.strip()[2:]) for r in rows if r.strip().startswith("- ")]


def home_chat() -> str:
    """His Living Worlds chat, as the ledger's hand-overs name it; else the chat that wrote there last."""
    text = open(os.path.join(REPO, "docs", "LEDGER.md"), encoding="utf-8").read().split("## Hand-overs", 1)[-1]
    last, home = None, None
    for row in text.splitlines():
        m = re.match(r"- \d{4}-\d\d-\d\d \d\d:\d\d, (.+?) \(claude\.ai/code/(session_\w+)\): ", row.strip())
        if m:
            last = m.group(2)
            if re.search(r"living worlds chat", m.group(1), re.I):
                home = m.group(2)
    sid = home or last
    return f"https://claude.ai/code/{sid}" if sid else "https://claude.ai/code"


def hand_css(store: str) -> str:
    """His own hand, if the store has it (`hand/hand.woff2`, made from a sample of Gus's handwriting): the
    @font-face rule for the diary, inlined. It is kept in the private store only, never in this repo."""
    path = os.path.join(store, "hand", "hand.woff2")
    if not os.path.exists(path):
        return ""
    b64 = base64.b64encode(open(path, "rb").read()).decode("ascii")
    return ("@font-face{font-family:'His hand';font-display:swap;"
            f'src:url(data:font/woff2;base64,{b64}) format("woff2")}}')


def johnston_css() -> str:
    """The @font-face rule for the posters' lettering, or nothing if the font cannot be had."""
    if os.environ.get("LW_DASHBOARD_NO_FONT"):
        return ""
    cached = os.path.join(FONT_CACHE, FONT_FILE)
    if not os.path.exists(cached):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(["git", "clone", "-q", "--depth", "1", FONT_REPO, os.path.join(tmp, "f")],
                               capture_output=True, text=True, timeout=120)
            found = os.path.join(tmp, "f", "fonts", "webfonts", FONT_FILE)
            if r.returncode != 0 or not os.path.exists(found):
                print("note: the Johnston lettering could not be fetched; the page falls back to Gill Sans")
                return ""
            os.makedirs(FONT_CACHE, exist_ok=True)
            shutil.copy(found, cached)
            shutil.copy(os.path.join(tmp, "f", "OFL.txt"), os.path.join(FONT_CACHE, "MetropolitanLine-OFL.txt"))
    b64 = base64.b64encode(open(cached, "rb").read()).decode("ascii")
    return ('@font-face{font-family:Johnston;font-display:swap;'
            f'src:url(data:font/woff2;base64,{b64}) format("woff2")}}')

def today_rate() -> float | None:
    """What a pound of 1927 buys in today's money, from the pack (`money.today_per_1927_pound`, graded there)."""
    import yaml
    row = yaml.safe_load(open(os.path.join(REPO, "packs", "wc2_1927", "consts.yaml"), encoding="utf-8")).get(
        "money.today_per_1927_pound")
    return float(row[0]) if row else None


def build(store: str) -> dict:
    days = days_of(store)
    world = xy = None
    book = False
    for d in days:                                     # where he went each day (job 50)
        path = os.path.join(store, "days", f"day-{d['n']:02d}", "history.jsonl.gz")
        book = book or "notebook" in bought_of(path)   # what he writes on, from the day he buys a notebook (job 28)
        d["paper"] = "notebook" if book else "scrap"
        if os.path.exists(path):
            if world is None:
                world, xy = _world()
            trail = trail_of(path, world, xy)
            if trail:
                d["trail"] = trail
    nxt = None
    if days and days[-1]["long"]:
        try:
            nxt = (datetime.strptime(days[-1]["long"], "%A %d %B %Y") + timedelta(days=1)).strftime("%A %-d %B %Y")
        except ValueError:
            pass
    t = now_london()
    cfg = os.path.join(store, "live", "on.json")          # after the fresh start (ledger job 62): the run's name, so
    run = json.load(open(cfg, encoding="utf-8")).get("run", "") if os.path.exists(cfg) else ""     # what he says of a day is kept apart
    return {"run": run, "built": t.strftime("%-d %B %Y, %H:%M"), "built_at": t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "days": days, "next": nxt,
            "marks": marks_of(store), "asks": asks_of(), "chat": home_chat(), "today": today_rate(),
            "map": streets_of(world, xy) if world else None}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    store, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    if out.startswith(REPO + os.sep):
        print("refused: the page carries his diary from the private store, so it is never written inside this repo")
        return 1
    data = build(store)
    page = open(os.path.join(REPO, "viewer", "dashboard.html"), encoding="utf-8").read()
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = page.replace("__DATA__", blob).replace("__JOHNSTON__", johnston_css()).replace("__HAND__", hand_css(store))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    shutil.copy(os.path.join(REPO, "viewer", "thumb.png"), os.path.join(os.path.dirname(out), "thumb.png"))  # its picture
    d = data["days"][-1] if data["days"] else {}
    print(f"wrote {out} and thumb.png beside it: {len(data['days'])} days (last {d.get('long')}), {len(data['asks'])} things need Gus")
    return 0


if __name__ == "__main__":
    sys.exit(main())
