"""Write the job ledger without editing its table by hand (standing rule 11; docs/LEDGER.md).

    python tools/ledger.py show                         the jobs and their states
    python tools/ledger.py take 3 "who I am"            mark job 3 in hand; refuses if any job is in hand,
                                                        or if job 3 is not waiting
    python tools/ledger.py state 3 saved ["a note"]     set job 3 to saved, waiting, parked, dropped or "with Gus"
    python tools/ledger.py line "who I am" "what"       one dated line under Hand-overs
    python tools/ledger.py add "the job" "a note"       a new job, waiting, numbered after the last
    python tools/ledger.py title 36 "the job"           reword job 36's title (to take out what must not be in a
                                                        public repo, trap 55); the old words are not repeated

It changes docs/LEDGER.md and nothing else: saving is still tools/save.py. Times are London time, read from
the clock when the command runs, never written ahead (trap 37). It ends with 1, and changes nothing, when it
refuses.
"""
import os
import sys
from datetime import datetime, timezone

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]     # trap 30

LEDGER = os.path.join(os.path.dirname(_HERE), "docs", "LEDGER.md")
STATES = ("waiting", "in hand", "with Gus", "parked", "saved", "dropped")
COLUMNS = 7           # number, job, state, who has it, since, spent, notes


def now():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/London"))
    except Exception:                                   # no time-zone data here: London keeps Greenwich time in winter
        return datetime.now(timezone.utc)


def read():
    lines = open(LEDGER).read().split("\n")
    start = lines.index("## Jobs")
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## "))
    jobs = {}
    for i in range(start, end):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if lines[i].startswith("|") and cells and cells[0].isdigit():
            if len(cells) != COLUMNS:
                raise SystemExit(f"job {cells[0]}'s row has {len(cells)} cells, not {COLUMNS}: mend it by hand first")
            jobs[int(cells[0])] = (i, cells)
    return lines, jobs


def write(lines):
    with open(LEDGER, "w") as f:
        f.write("\n".join(lines))


def row(cells):
    return "| " + " | ".join(cells) + " |"


def add_line(lines, who, what):
    text = f"- {now():%Y-%m-%d %H:%M}, {who}: {what}"
    at = lines.index("## Hand-overs")
    last = max(i for i in range(at, len(lines)) if lines[i].startswith("- "))
    lines.insert(last + 1, text)
    return text


def main(argv):
    if not argv or argv[0] == "show":
        _, jobs = read()
        for n, (_i, c) in sorted(jobs.items()):
            print(f"{n}: {c[2]:9} {('[' + c[3] + ', since ' + c[4] + '] ') if c[3] else ''}{c[1][:90]}")
        return 0
    lines, jobs = read()
    if argv[0] == "take" and len(argv) == 3:
        n, who = int(argv[1]), argv[2]
        busy = [k for k, (_i, c) in jobs.items() if c[2] == "in hand"]
        if busy:
            print(f"REFUSED: job {busy[0]} is in hand ({jobs[busy[0]][1][3]}). Rule 11: stop and change nothing.")
            return 1
        if n not in jobs or jobs[n][1][2] != "waiting":
            print(f"REFUSED: job {n} is not waiting" + (f" (it is {jobs[n][1][2]})" if n in jobs else " (no such job)") + ".")
            return 1
        i, c = jobs[n]
        c[2], c[3], c[4] = "in hand", who, f"{now():%-d %b, %H:%M}"
        lines[i] = row(c)
        print(add_line(lines, who, f"took job {n}."))
    elif argv[0] == "state" and len(argv) in (3, 4):
        n, new = int(argv[1]), argv[2]
        if new not in STATES or new == "in hand" or n not in jobs:
            print(f"REFUSED: the state must be one of {[s for s in STATES if s != 'in hand']}, for a job on the ledger (use 'take' to take one).")
            return 1
        i, c = jobs[n]
        who = c[3] or "a session"
        c[2], c[4] = new, f"{now():%-d %b, %H:%M}"
        if new != "with Gus":
            c[3] = "" if new in ("waiting", "saved", "dropped") else c[3]
        if len(argv) == 4:
            c[6] = (c[6] + " " if c[6] else "") + argv[3]
        lines[i] = row(c)
        print(add_line(lines, who, f"job {n} is now {new}." + (" " + argv[3] if len(argv) == 4 else "")))
    elif argv[0] == "add" and len(argv) in (2, 3):
        n = max(jobs) + 1 if jobs else 1
        last_row = max(i for i, _c in jobs.values())
        lines.insert(last_row + 1, row([str(n), argv[1], "waiting", "", f"{now():%-d %b, %H:%M}", "", argv[2] if len(argv) == 3 else ""]))
        print(f"added job {n}")
    elif argv[0] == "title" and len(argv) == 3:
        n = int(argv[1])
        if n not in jobs or not argv[2].strip():
            print(f"REFUSED: job {n} is not on the ledger, or the new words are empty.")
            return 1
        i, c = jobs[n]
        c[1] = argv[2].strip()
        lines[i] = row(c)
        print(add_line(lines, "a session", f"job {n}'s title reworded (the old words are not repeated here)."))
    elif argv[0] == "line" and len(argv) == 3:
        print(add_line(lines, argv[1], argv[2]))
    else:
        print(__doc__)
        return 1
    write(lines)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
