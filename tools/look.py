"""Make a 'look pack': what a person sees when they look at the simulation, without reading any code.

A reviewer standing in for Gus starts from this, because Gus's own catches have come from looking at
the page and at people's days (docs/gus_feedback.md). The pack is made the same way every time, so
nothing in it is chosen by hand:

  info.txt                 what the project says about itself (python -m lw.cli info)
  page_as_it_opens.png     the viewing page as it first opens, with Saturday 1 January 1927 loaded
  page_0000.png ... 2300   the same page with its time slider at 00:00, 03:00, 08:00, 13:00, 19:00, 23:00
  person_100_day.txt etc.  the day of three people picked by position in the list (100, 500, 900),
                           as printed by the diary command for 1 January

Run from the repo:      python tools/look.py
Run on an old copy:     python tools/look.py --repo /path/to/a/copy --out /path/to/a/copy/_look

It needs Playwright with its Chromium. It writes only inside --out (default: _look/ in the repo, which
git ignores) and does not touch viewer/data.json. The hours and the three positions are fixed on purpose:
changing them for one review would be choosing what the reviewer sees.
"""
import os
import sys

# tools/queue.py has the same name as a standard-library module, and Python puts this folder first on
# its search path when a script in it is run. Take the folder off before anything else is imported, or
# loading the browser driver runs the verification-queue builder in place of the library.
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]

import argparse  # noqa: E402
import shutil  # noqa: E402
import socket  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

HOURS = [(0, "0000"), (180, "0300"), (480, "0800"), (780, "1300"), (1140, "1900"), (1380, "2300")]
PEOPLE = [100, 500, 900]
README = (
    "This folder was made by tools/look.py, a fixed script. It is not part of the project and nothing\n"
    "here was chosen by hand.\n\n"
    "info.txt                 what the project says about itself (python -m lw.cli info)\n"
    "page_as_it_opens.png     the viewing page (viewer/index.html) as it first opens, Saturday 1 January 1927 loaded\n"
    "page_0000.png ... 2300   the same page with its time slider set to 00:00, 03:00, 08:00, 13:00, 19:00, 23:00\n"
    "person_100_day.txt etc.  the day of three people, picked by position in the list (100, 500, 900),\n"
    "                         as printed by the project's own diary command for 1 January\n"
    "export_log.txt           what the export command printed\n"
)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    repo = os.path.abspath(args.repo)
    look = os.path.abspath(args.out or os.path.join(repo, "_look"))
    served = os.path.join(look, "page")
    os.makedirs(served, exist_ok=True)

    def run(cli_args, out):
        r = subprocess.run([sys.executable, "-m", "lw.cli", *cli_args], cwd=repo, capture_output=True, text=True)
        with open(os.path.join(look, out), "w") as f:
            f.write(r.stdout)
            if r.returncode != 0:
                f.write("\n[the command failed]\n" + r.stderr[-2000:])
        return r.returncode

    run(["info"], "info.txt")
    shutil.copy(os.path.join(repo, "viewer", "index.html"), os.path.join(served, "index.html"))
    failed = run(["export", "--days", "0", "--out", os.path.join(served, "data.json")], "export_log.txt")
    for p in PEOPLE:
        failed = run(["diary", "--person", str(p), "--day", "0"], f"person_{p}_day.txt") or failed

    from playwright.sync_api import sync_playwright
    port = free_port()
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                              cwd=served, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    errors = []
    try:
        time.sleep(1.0)
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1500, "height": 950})
            page.on("pageerror", lambda e: errors.append(str(e)[:300]))
            page.goto(f"http://127.0.0.1:{port}/index.html")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1500)
            page.screenshot(path=os.path.join(look, "page_as_it_opens.png"))
            for minute, label in HOURS:
                page.evaluate(
                    """(m) => { const s = document.getElementById('time'); s.value = m;
                                s.dispatchEvent(new Event('input', {bubbles: true}));
                                s.dispatchEvent(new Event('change', {bubbles: true})); }""", minute)
                page.wait_for_timeout(500)
                page.screenshot(path=os.path.join(look, f"page_{label}.png"))
            browser.close()
    finally:
        server.terminate()
    shutil.rmtree(served, ignore_errors=True)

    with open(os.path.join(look, "README.txt"), "w") as f:
        f.write(README + ("\nThe page reported errors: " + "; ".join(errors) + "\n" if errors else ""))
    print(f"look pack in {look}: {len(HOURS) + 1} pictures of the page, {len(PEOPLE)} people's days"
          + (f"; the page reported {len(errors)} error(s)" if errors else "")
          + ("; a command failed, see the files" if failed else ""))
    return 1 if (failed or errors) else 0


if __name__ == "__main__":
    sys.exit(main())
