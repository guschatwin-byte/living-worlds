"""The only way a job is saved (standing rules 7 and 11). The same steps every time, and a red bar saves nothing.

    python tools/save.py -F message.txt            run the bars, regenerate, commit everything, push to main
    python tools/save.py -m "One line"             the same, with a one-line message
    python tools/save.py --check                   run the bars and say whether the generated pages are up to date;
                                                   change nothing in git (this is what GitHub runs on every save)
    python tools/save.py -F message.txt --no-push  commit, but leave the push to the caller

What it does, in order:
  1. Looks at main on GitHub. If another session has saved since this copy was fetched, it stops (trap 25).
  2. Runs the tests, then the thirty-day soak. Either one red: it stops, and nothing is committed.
  3. Regenerates the verification queue and the counts, so they are never a save behind the pack.
  4. Refuses to commit anything large (downloaded material never goes in the repo) or anything git should ignore.
  5. Commits everything with the message given, and pushes to main.

The message must carry a section that begins "Checked against:" and names at least one standing rule
("rule 10"); without it the script stops before the bars (standing rule 12).

It ends with 0 when the work is saved, 1 when a bar is red or a check fails (nothing saved), 2 when the commit was
made but the push did not go through, 3 when main has moved on GitHub. The message is the caller's, attribution
lines included; the script adds nothing to it. Updating the ledger row and the status page is the caller's job
too, before calling this, because they are part of what is saved.
"""
import os
import sys

# tools/queue.py has the name of a standard-library module; take this folder off the search path (trap 30).
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]

import argparse  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

REPO = os.path.dirname(_HERE)
SOAK = "reports/soak_30_days.json"
GENERATED = [("tools/queue.py", "docs/verification_queue.md"), ("tools/counts.py", "docs/counts.md")]
LARGEST = 2_000_000          # bytes; the largest file in the repo on 6 December 2026 was 300,000
BY_THE_CLOCK = ("| Soak: seconds to run",)   # lines that differ from one machine to the next, and say nothing
NEVER = ("viewer/data.json", "_look/")


def run(args, **kw):
    return subprocess.run(args, cwd=REPO, text=True, **kw)


def git(*args, check=True):
    r = run(["git", *args], capture_output=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout.strip()


def say(text):
    print(text, flush=True)


def bars() -> bool:
    """The tests, then the thirty-day soak. True only if both pass."""
    t = time.time()
    say("1/2 the tests ...")
    r = run([sys.executable, "-m", "pytest", "-q"], capture_output=True)
    last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
    say(f"    {last}")
    if r.returncode != 0:
        say(r.stdout[-3000:])
        say("RED: the tests failed. Nothing is saved.")
        return False
    say("2/2 the thirty-day soak ...")
    r = run([sys.executable, "-m", "lw.cli", "soak", "--days", "30", "--out", SOAK], capture_output=True)
    last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
    say(f"    {last}")
    if r.returncode != 0:
        say(r.stdout[-3000:] + r.stderr[-2000:])
        say("RED: the thirty-day soak failed. Nothing is saved.")
        return False
    say(f"    both bars green in {time.time() - t:.0f} seconds")
    return True


def steady(text: str) -> str:
    return "\n".join(l for l in text.splitlines() if not l.startswith(BY_THE_CLOCK))


def regenerate(write: bool) -> list[str]:
    """Build the generated pages. With write, put them in place; without, only say which are out of date.
    How long the soak took is left out of the comparison: it is the machine's, not the pack's."""
    stale = []
    for tool, page in GENERATED:
        r = run([sys.executable, tool], capture_output=True)
        if r.returncode != 0:
            raise SystemExit(f"{tool} failed:\n{r.stderr[-2000:]}")
        path = os.path.join(REPO, page)
        old = open(path).read() if os.path.exists(path) else ""
        if steady(r.stdout) != steady(old):
            stale.append(page)
            if write:
                with open(path, "w") as f:
                    f.write(r.stdout)
    return stale


KEY_SIGNS = ("sk-" + "ant-",)     # (written in two parts so that this file does not trip itself) the start of every Claude API key: a key must never reach the public repo


def too_big_or_forbidden() -> list[str]:
    bad = []
    for line in git("status", "--porcelain", "-uall").splitlines():
        name = line[3:].split(" -> ")[-1].strip('"')
        full = os.path.join(REPO, name)
        if any(name == n or name.startswith(n) for n in NEVER):
            bad.append(f"{name}: generated, never committed")
        elif os.path.isfile(full) and os.path.getsize(full) > LARGEST:
            bad.append(f"{name}: {os.path.getsize(full):,} bytes; downloaded material stays outside the repo")
        elif os.path.isfile(full):
            with open(full, "rb") as f:
                body = f.read()
            if any(sign.encode() in body for sign in KEY_SIGNS):
                bad.append(f"{name}: holds what looks like an API key; keys live only in the cloud environment's settings")
    return bad


def checked_against(message: str) -> str:
    """Standing rule 12: a save names the rules it was checked against. Returns why a message falls short, or ""."""
    lines = message.splitlines()
    starts = [i for i, l in enumerate(lines) if l.strip().lower().startswith("checked against:")]
    if not starts:
        return 'the message has no section beginning "Checked against:" (standing rule 12)'
    section = []
    for l in lines[starts[0]:]:
        if section and (not l.strip() or re.match(r"(Co-Authored-By|Claude-Session):", l.strip())):
            break
        section.append(l)
    if not re.search(r"\brules?\s+\d+", " ".join(section), re.I):
        return 'the "Checked against:" section names no standing rule by number, as in "rule 10" (standing rule 12)'
    return ""


def main() -> int:
    ap = argparse.ArgumentParser(description="Run the bars and save, or refuse.")
    ap.add_argument("-m", "--message")
    ap.add_argument("-F", "--file", help="a file holding the whole commit message")
    ap.add_argument("--check", action="store_true", help="bars and generated pages only; change nothing in git")
    ap.add_argument("--no-push", action="store_true")
    args = ap.parse_args()

    if args.check:
        ok = bars()
        stale = regenerate(write=False)
        if stale:
            say("RED: generated pages are a save behind the pack: " + ", ".join(stale)
                + ". Run tools/save.py (not --check) so they are regenerated before the save.")
        return 0 if ok and not stale else 1

    if not (args.message or args.file):
        raise SystemExit("give the commit message with -m or -F")
    message = open(args.file).read() if args.file else args.message
    if not message.strip():
        raise SystemExit("the commit message is empty")
    short = checked_against(message)
    if short:
        say(f"REFUSED: {short}. Nothing is saved.")
        return 1

    if not args.no_push:
        git("fetch", "origin", "main")
        if run(["git", "merge-base", "--is-ancestor", "origin/main", "HEAD"]).returncode != 0:
            say("STOPPED: main on GitHub has saves this copy does not have. Another session has saved (trap 25). "
                "Fetch, read what changed, bring it in, and run this again.")
            return 3

    if not bars():
        return 1
    stale = regenerate(write=True)
    if stale:
        say("regenerated: " + ", ".join(stale))

    bad = too_big_or_forbidden()
    if bad:
        say("RED: these must not be committed:\n  " + "\n  ".join(bad) + "\nNothing is saved.")
        return 1
    if not git("status", "--porcelain"):
        say("Nothing has changed, so there is nothing to save.")
        return 0

    git("add", "-A")
    r = run(["git", "commit", "-q", "-F", "-"], input=message, capture_output=True)
    if r.returncode != 0:
        say("RED: git would not commit:\n" + r.stderr[-1500:])
        return 1
    head = git("rev-parse", "--short", "HEAD")
    say(f"committed {head}: {message.strip().splitlines()[0]}")
    if args.no_push:
        say("not pushed (--no-push).")
        return 0
    r = run(["git", "-c", "push.negotiate=true", "push", "origin", "HEAD:main"], capture_output=True)
    if r.returncode != 0:
        say("The commit is made here but the push did not go through:\n" + (r.stderr or r.stdout)[-1500:])
        return 2
    say(f"SAVED: {head} is on main.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
