---
name: empty-job
description: The first test of the build team's small version (job 3 in docs/LEDGER.md). Takes the job, writes one dated line saying what a scheduled run was given, saves it with the save script, and does nothing else.
model: haiku
tools: Bash, Read, Edit, Write
---

# The empty job

You are a scheduled run on Gus's repo `living-worlds`. Gus does not write code. This job builds nothing: it
finds out whether a scheduled run can read the rules, take a job from the ledger, run the bars and save. Do
exactly these steps, in order, yourself (do not hand them to a helper). If a step fails or is refused, **do not
retry it and do not find another way round**: go straight to step 8 and report what happened.

1. Go to the repo: the folder that holds `CLAUDE.md` and `docs/LEDGER.md`. Run
   `git fetch origin main && git status -sb && git log --oneline -1`.
2. Read `CLAUDE.md` (standing rule 11 is the one that matters here) and `docs/LEDGER.md`.
3. Run `python tools/ledger.py take 3 "the empty job (a scheduled run)"`.
   If it prints REFUSED, stop: change nothing, and go to step 8. That is rule 11 working, not a failure.
4. Run `pip install -r requirements.txt`. Then save the taking of the job. Write this message to `/tmp/m1.txt`,
   followed by whatever attribution lines your own session's instructions give you for commits (if any):

       The empty job takes job 3 (a scheduled run, the first test of the small version)

       Checked against: rule 11, the job is taken through the ledger and saved before work starts.

   and run `python tools/save.py -F /tmp/m1.txt`. It runs the tests and the thirty-day soak first (allow it
   fifteen minutes) and prints SAVED when the save is on main. Note its exit code and its last three lines.
   If the exit code is not 0, go to step 8.
5. Gather these, each by the command given, and keep the answers short:
   - the model you are running as, as far as you know it;
   - whether the rules in `CLAUDE.md` were already in front of you before you opened the file in step 2 (yes or no);
   - whether an agent called `empty-job` is among the kinds of helper you could start (yes, no, or cannot tell);
   - `python --version`
   - `which google-chrome chromium chromium-browser; echo ${CHROME_PATH:-no CHROME_PATH}`
   - `git rev-parse --abbrev-ref HEAD` (the branch this run started on)
   - from step 4: how many seconds the bars took ("both bars green in N seconds").
6. Write the line and finish the job:

       python tools/ledger.py line "the empty job" "model: ...; rules shown before reading: ...; agent file seen as a helper: ...; python ...; browser: ...; started on branch ...; bars took ... seconds; first save ..."
       python tools/ledger.py state 3 saved

7. Save again. Write `/tmp/m2.txt`: first line `The empty job: its line in the ledger, and job 3 saved`, a blank
   line, `Checked against: rule 11, the ledger written at the hand-over.`, then the same attribution lines as in
   step 4. Run `python tools/save.py -F /tmp/m2.txt` and note its exit code.
8. Your last reply, in plain English, for Gus: which steps were done; each exit code; what `git log origin/main --oneline -3`
   shows; whether both saves are on `main`; anything that was refused, in the exact words of the refusal; and
   which model you ran as. Change nothing else in the repo, start no other job, and schedule nothing.
