"""Gus's dashboard of the simulation (ledger job 24; Gus, 13 December 2026: "Create a dashboard where i can see all
the stuff i need to see regarding the simulation and link it to the various chats so i can action and view things in
a more user friendly way. Stylise the dashboard so it fits with the 1927 theme").

    python tools/dashboard.py ../living-worlds-gus /tmp/dashboard/index.html

It reads this repo (the ledger, the page of what waits for Gus, the judge's reports) and the private store beside it
(each saved day's date, purse, what the minds cost and what was genuine; the feedback loop's counts), and writes one
page from `viewer/dashboard.html`. The page is published as Gus's private artifact (docs/dashboard.md says which, and
how to bring it up to date). Its scheduled-task cards are live: the page asks his Claude Code Remote connector itself.

What it never copies from the store: his diary's or his account's words, his thoughts, `mind.md`, or the words of his
feedback (the store is private: his thoughts and diary can name his family). It links to them on GitHub instead.
Nothing it writes goes into this repo (trap 55): the output path must be outside it.
"""
from __future__ import annotations

import base64
import html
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
OWNER = "guschatwin-byte"
ENGINE_URL = f"https://github.com/{OWNER}/living-worlds/blob/main/"
STORE_URL = f"https://github.com/{OWNER}/living-worlds-gus/blob/main/"
GENUINE = "\u2726"
# The posters' lettering: Metropolitan Line, an open revival (SIL OFL 1.1) of Edward Johnston's Underground lettering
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


def head(folder: str) -> str:
    r = subprocess.run(["git", "-C", folder, "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "unknown"


def plain(md: str) -> str:
    """Markdown to plain words: no emphasis marks, code marks or links."""
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    md = md.replace("**", "").replace("`", "")
    md = re.sub(r"(?<!\w)\*(?!\s)([^*]+?)\*(?!\w)", r"\1", md)
    return re.sub(r"\s+", " ", md).strip()


def shorten(text: str, most: int = 260) -> str:
    """The first sentences of `text`, up to about `most` characters."""
    if len(text) <= most:
        return text
    cut = text[:most]
    end = cut.rfind(". ")
    return (cut[:end + 1] if end > most // 3 else cut.rsplit(" ", 1)[0] + " ...").strip()


# ---- the private store: the saved days and the feedback loop --------------------------------------------------

def _long_date(short: str) -> str:
    try:
        return datetime.strptime(short, "%a %d %b %Y").strftime("%A %-d %B %Y")
    except ValueError:
        return short


def _genuine_of(diary: str) -> list[dict]:
    """What was genuine in a day, from its diary: the list a diary has had since 13 December, or, for the days
    written before, the marks it then gave ("real place", "real name, trade and address")."""
    if "## What was genuine" in diary:
        part = diary.split("## What was genuine", 1)[1].split("\n## ", 1)[0]
        out = []
        for row in part.splitlines():
            m = re.match(r"- " + GENUINE + r" (.+?): (genuine .+)$", row.strip())
            if m:
                out.append({"name": m.group(1), "why": m.group(2)})
        return out
    seen = {}
    rests = diary.split("## What it rests on", 1)[-1]
    for row in rests.splitlines():
        m = re.search(r"\[(real [^\]]*)\]\s*$", row)
        if not m:
            continue
        why = m.group(1).split("; all else")[0].replace("real place", "genuine place").replace("real name", "genuine name")
        body = row[:m.start()]
        name = None
        for pat in (r"\d\d:\d\d  at (.+?)\s*$", r"\d\d:\d\d  he says to (.+?): ", r"\d\d:\d\d  (.+?) answers",
                    r"\d\d:\d\d  (.+?) gives no answer"):
            g = re.search(pat, body)
            if g:
                name = g.group(1)
                break
        if name:
            seen.setdefault(name.replace(" (placeholder)", ""), why)
    return [{"name": n, "why": w} for n, w in seen.items()]


def days_of(store: str) -> list[dict]:
    out = []
    base = os.path.join(store, "days")
    for d in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        m = re.fullmatch(r"day-(\d+)", d)
        if not m:
            continue
        folder = os.path.join(base, d)
        diary = open(os.path.join(folder, "diary.md"), encoding="utf-8").read() if os.path.exists(os.path.join(folder, "diary.md")) else ""
        account = open(os.path.join(folder, "account.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(folder, "account.txt")) else ""
        date = re.search(r"^# His diary: (.+)$", diary, re.M)
        if not date:
            date = re.search(r"^(\w{3} \d{1,2} \w{3} \d{4})", account.strip().splitlines()[-3] if account.strip() else "")
        purse = re.search(r"Ends with (.+?) in his purse", account)
        calls = re.search(r"Mind and author calls: (\d+); cost \$([\d.]+)", account)
        short = date.group(1).strip() if date else ""
        out.append({"n": int(m.group(1)), "date": short, "long": _long_date(short),
                    "purse": purse.group(1) if purse else None,
                    "calls": int(calls.group(1)) if calls else None, "cost": float(calls.group(2)) if calls else None,
                    "genuine": _genuine_of(diary),
                    "diary": STORE_URL + f"days/{d}/diary.md", "account": STORE_URL + f"days/{d}/account.txt"})
    return out


def feedback_of(store: str) -> dict:
    """The feedback loop's counts only: how many lines wait for his yes, and his marks day by day."""
    path = os.path.join(store, "feedback", "feedback.md")
    if not os.path.exists(path):
        return {"waiting": 0, "marks": [], "url": None}
    text = open(path, encoding="utf-8").read()
    waiting = 0
    if "## Waiting for his yes" in text:
        part = text.split("## Waiting for his yes", 1)[1].split("\n## ", 1)[0]
        waiting = sum(1 for row in part.splitlines() if re.match(r"- \*\*D\d+\*\*", row.strip()))
    marks = []
    if "## How close: his own marks, day by day" in text:
        part = text.split("## How close: his own marks, day by day", 1)[1].split("\n## ", 1)[0]
        for row in part.splitlines():
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if len(cells) == 5 and cells[0].isdigit():
                n = [int(c) if c.isdigit() else 0 for c in cells[1:]]
                marks.append({"day": int(cells[0]), "me": n[0], "partly": n[1], "not": n[2], "world": n[3]})
    return {"waiting": waiting, "marks": marks, "url": STORE_URL + "feedback/feedback.md"}


# ---- this repo: the ledger, what waits for Gus, the judge -----------------------------------------------------

def jobs_of() -> list[dict]:
    lines = open(os.path.join(REPO, "docs", "LEDGER.md"), encoding="utf-8").read().split("\n")
    start = lines.index("## Jobs")
    out = []
    for row in lines[start:]:
        if row.startswith("## ") and row != "## Jobs":
            break
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) >= 7 and cells[0].isdigit():
            who = re.sub(r"\s*\(claude\.ai/code/\w+\)", "", plain(cells[3]))     # the chat's link is under The chats
            out.append({"n": int(cells[0]), "job": plain(cells[1]), "state": cells[2], "who": who,
                        "since": cells[4], "note": shorten(plain(cells[6]), 220)})
    return out


def chats_of() -> list[dict]:
    """Every chat the ledger names with a link, with the last line it wrote there."""
    text = open(os.path.join(REPO, "docs", "LEDGER.md"), encoding="utf-8").read()
    hand = text.split("## Hand-overs", 1)[-1]
    chats = {}
    for row in hand.splitlines():
        m = re.match(r"- (\d{4}-\d\d-\d\d \d\d:\d\d), (.+?) \(claude\.ai/code/(session_\w+)\): (.+)$", row.strip())
        if not m:
            continue
        when, who, sid, what = m.groups()
        c = chats.setdefault(sid, {"names": [], "url": f"https://claude.ai/code/{sid}"})
        name = re.sub(r"^the ", "", who).strip()
        if name not in c["names"]:
            c["names"].append(name)
        c["last"], c["what"] = when, shorten(plain(what), 200)
    out = [{"name": " · ".join(c["names"]), **{k: c[k] for k in ("url", "last", "what")}} for c in chats.values()]
    return sorted(out, key=lambda c: c["last"], reverse=True)


def waiting_of(jobs: list[dict]) -> dict:
    """What waits for Gus, from section 1 of docs/FOR_GUS.md: the bold heads at its top, each with the start of what
    it says; further down, only a head that names a job the ledger has with him; and the table's open rows."""
    text = open(os.path.join(REPO, "docs", "FOR_GUS.md"), encoding="utf-8").read()
    updated = re.search(r"^Last brought up to date: (.+?)\.?$", text, re.M)
    part = text.split("## 1. Needs your word", 1)[-1].split("\n## ", 1)[0]
    cut = re.search(r"\n(?=\|\s*#\s*\||Items \d|### )", part)          # the top ends at the table or a sub-heading
    top, rest = (part[:cut.start()], part[cut.start():]) if cut else (part, "")
    with_gus = {j["n"] for j in jobs if j["state"] == "with Gus"}
    items = []
    for i, para in enumerate(re.split(r"\n\s*\n", top) + re.split(r"\n\s*\n", rest)):
        para = para.strip()
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)$", para, re.S)
        if not m:
            continue
        if para not in top:
            named = {int(n) for n in re.findall(r"\bjob (\d+)", m.group(1))}
            if not named & with_gus:
                continue
        items.append({"title": plain(m.group(1)).rstrip("."), "text": shorten(plain(m.group(2)))})
    minor = []
    for row in rest.splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0] and cells[0] != "#" and not set(cells[0]) <= {"-"}:
            what = cells[1]
            if what.startswith("**Done") or what.startswith("**Answered") or cells[2].startswith("Parked"):
                continue
            head = re.match(r"\*\*(.+?)\*\*", what)
            minor.append({"title": plain(head.group(1) if head else what).rstrip("."), "options": plain(cells[2])})
    guess = None
    four = text.split("## 4.", 1)[-1].split("\n## ", 1)[0] if "## 4." in text else ""
    g = re.search(r"Its guess at your remark: \"(.+?)\"", four)
    if g:
        guess = g.group(1)
    return {"items": items, "minor": minor, "updated": updated.group(1) if updated else None,
            "url": ENGINE_URL + "docs/FOR_GUS.md", "guess": guess}


def judge_of() -> dict | None:
    folder = os.path.join(REPO, "reports", "judge")
    names = sorted(n for n in os.listdir(folder) if re.fullmatch(r"\d{4}-\d\d-\d\d\.md", n)) if os.path.isdir(folder) else []
    if not names:
        return None
    text = open(os.path.join(folder, names[-1]), encoding="utf-8").read()
    table = text.split("| Save |", 1)[-1].split("\n\n", 1)[0]
    rows = [r for r in table.splitlines() if r.startswith("| `")]
    count = lambda word: sum(1 for r in rows if f"**{word}**" in r)
    return {"date": names[-1][:-3], "saves": len(rows), "holds": count("holds"), "slips": count("slips"),
            "unsure": count("cannot tell"), "url": ENGINE_URL + f"reports/judge/{names[-1]}"}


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


def build(store: str) -> dict:
    days = days_of(store)
    nxt = None
    if days and days[-1]["date"]:
        try:
            nxt = (datetime.strptime(days[-1]["date"], "%a %d %b %Y") + timedelta(days=1)).strftime("%A %-d %B %Y")
        except ValueError:
            pass
    t = now_london()
    jobs = jobs_of()
    return {"built": t.strftime("%-d %B %Y, %H:%M"), "engine": head(REPO), "store": head(store),
            "days": days, "next": nxt, "spent": round(sum(d["cost"] or 0 for d in days), 4),
            "feedback": feedback_of(store), "waiting": waiting_of(jobs), "jobs": jobs, "chats": chats_of(),
            "judge": judge_of(), "repos": {"engine": f"https://github.com/{OWNER}/living-worlds",
                                           "store": f"https://github.com/{OWNER}/living-worlds-gus"}}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    store, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    if out.startswith(REPO + os.sep):
        print("refused: the page holds figures from the private store, so it is never written inside this repo")
        return 1
    data = build(store)
    page = open(os.path.join(REPO, "viewer", "dashboard.html"), encoding="utf-8").read()
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = page.replace("__DATA__", blob).replace("__BUILT__", html.escape(data["built"])).replace("__JOHNSTON__", johnston_css())
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    d = data["days"][-1] if data["days"] else {}
    print(f"wrote {out}: {len(data['days'])} days (last {d.get('date')}), {len(data['jobs'])} jobs, "
          f"{len(data['waiting']['items'])} waiting for Gus, {len(data['chats'])} chats")
    return 0


if __name__ == "__main__":
    sys.exit(main())
