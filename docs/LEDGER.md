# Job ledger

**Read this first.** Standing rule 11: every session that works on this repo reads this page before anything
else, and writes to it at every hand-over. It says which job is in hand, who has it, and what comes next, so
that two sessions never work on one repo at once and a job that was cut off is not lost.

Begun 6 December 2026, at Gus's word, as the first part of the small version of the build team
(`claude/living-worlds-build-team.md` in the project).

## How it is kept

1. **One job is in hand at a time.** If a job below is *in hand* and it is not yours, stop and change nothing
   (standing rule 11): not this page either. Say in your own reply or run report that you stopped, and why. A
   line written here by a session that has stopped would itself be a save to main under the feet of the session
   that has the job.
2. **Jobs are taken in Gus's order,** the top *waiting* job first. A reviewer may put a job ahead of his order
   only by saying why on `docs/FOR_GUS.md` (his answer of 6 December).
3. **To take a job:** `python tools/ledger.py take N "who you are"`, which refuses if any job is in hand, then
   save that before starting. `python tools/ledger.py state N saved` (or `waiting`, `parked`, `dropped`,
   `"with Gus"`) when it changes, and `python tools/ledger.py line "who" "what"` for a line under "Hand-overs".
   The tool reads the clock itself: no time is written by hand, or ahead (trap 37).
4. **At every hand-over** (taken, stopped for Gus, parked, saved, dropped) write the state, the time and what was
   spent. Time always; tokens where they are known (a helper reports its own; a chat cannot measure itself).
5. **A job is saved only by `python tools/save.py`,** which runs the bars and refuses on a red one (rule 7).
   A job is done when the bars pass; what Gus has not yet looked at goes on `docs/FOR_GUS.md` (his answer of
   6 December).
6. **Anything only Gus decides stops the job:** set it to *with Gus*, put the question on `docs/FOR_GUS.md`
   with options, and take the next job that is not blocked.
7. **A job in hand for more than a day with no save has probably been cut off** (trap 33). A session that finds
   one still stops and changes nothing, and says so in its report: rule 11 has no exception. Gus parks it, or
   tells a session to. (Until 6 December, 19:48, this page told whoever found it to park it, which rule 11 does
   not allow. Whether a session may do so after a day is asked on `docs/FOR_GUS.md`.)

The states: **waiting** (not started), **in hand** (someone is on it), **with Gus** (stopped for his word),
**parked** (stopped for another reason, said in the notes), **saved** (done: bars passed, on main), **dropped**.

## Jobs

| # | Job | State | Who has it | Since | Spent | Notes |
|---|---|---|---|---|---|---|
| 2 | The first mind for a cast, and the author | with Gus | | 6 Dec, 19:40 | | Next in Gus's order (4 and 6 December). It cannot start until he has answered three things on `docs/FOR_GUS.md`: what "author" means, which model a mind runs on and how it is paid for, and who is in the first cast. |
| 3 | The empty job: one agent file and one scheduled run that writes a dated line under "Hand-overs" | saved |  | 6 Dec, 20:17 |  | Waits on his yes to the model proposed on `docs/FOR_GUS.md`. Nothing is scheduled. Gus, 6 December, 19:37: "yes to Haiku 5.5. Run it once, after job 1 is saved, not while a job is in hand." Its steps are in .claude/agents/empty-job.md. One run is set once the save that carries this line is on main; the time is told to Gus in chat. |
| 4 | The judge on its own schedule | with Gus |  | 6 Dec, 19:49 |  | Gus, 6 December, 18:34: "Leave the judge until the two faults are mended." Needs his word, its model and its hour. The two faults are mended, so it can go ahead at his word. |
| 6 | A private repo for the source pictures | with Gus | | 6 Dec, 18:34 | | Gus: "Hold the private repo until I have checked the seller's terms. If it goes ahead, store the page pictures, not the 316 MB file." |
| 7 | Rotas: every kind of place has someone due to serve whenever it is open, with days off taken in turn | with Gus | | 6 Dec, 19:40 | | Found by the new bar while job 1 was done: dining rooms stand open with nobody due for 43 in 100 of their hours, and nobody is due anywhere on a Sunday. Not in his order yet: where it goes is asked on `docs/FOR_GUS.md`. |

## Saved

| Job | Saved | Save | Spent |
|---|---|---|---|
| Job 5: standing rule 2's exception, in Gus's final words of 19:37. With it: rule 11 and this page made to agree (his word), the ledger tool, and the empty job's steps | 6 December, 19:49 (handed to the save) | the save after `8ccb414` | 19:48 to 19:49; tokens not measured |
| Job 1: the two faults mended (a workplace eating at one minute, mostly at invented stalls; open shops and pubs with nobody serving), with a bar that sees an open shop or pub with nobody serving, both ways as rule 10 asks. `docs/serving.md` | 6 December, 19:40 | `8ccb414`, on main at 19:47 | 18:55 to 19:40; tokens not measured |
| The save script's two other stops tried, and GitHub's own run of the bars | 6 December, 18:52 | `9b62f89` | 18:45 to 18:55; tokens not measured |
| The ledger, the page of what waits for Gus, standing rule 11 and the save script | 6 December, 18:45 | `3f88ab3` | 18:35 to 18:45; tokens not measured |
| Gus's eight answers recorded; the small version proposed | 6 December, 16:25 | `507fcec` | 16:05 to 16:25 |
| Bruce House takes men only | 6 December, 16:05 | `2b50206` | 15:25 to 16:05 |
| Gus's rulings of 6 December recorded | 6 December, 15:25 | `5b153fa` | 15:14 to 15:25 |

Earlier work is in `docs/BUILD_LOG.md`, part 4.

## Hand-overs

Newest last. One line each: London time, who, what.

- 2026-12-06 18:45, the build chat: ledger begun and saved (`3f88ab3`). Job 1 taken. Jobs 3, 5 and 6 are with Gus.
- 2026-12-06 18:55, the build chat: GitHub's check added. Job 1 still in hand, not yet started on.
- 2026-12-06 19:00, the build chat: GitHub's first run of the bars, on `9b62f89`, ended green after seven minutes (run 47687950230).
- 2026-12-06 19:40, the build chat: job 1 saved. Nothing is in hand. Jobs 2, 3, 5, 6 and 7 are with Gus; job 4 waits on his word, its model and its hour.
- 2026-12-06 19:49, the build chat: job 3 is now waiting. Gus, 6 December, 19:37: "yes to Haiku 5.5. Run it once, after job 1 is saved, not while a job is in hand." Its steps are in .claude/agents/empty-job.md. One run is set once the save that carries this line is on main; the time is told to Gus in chat.
- 2026-12-06 19:49, the build chat: job 4 is now with Gus. The two faults are mended, so it can go ahead at his word.
- 2026-12-06 19:49, the build chat: job 5 (rule 2) handed to the save, with rule 11 and this page made to agree. Nothing is in hand. Job 3, the empty job, is waiting for its one run.
- 2026-12-06 20:08, the empty job (a scheduled run): took job 3.
- 2026-12-06 20:17, the empty job: model: claude-haiku-5-5 as configured (Haiku 5.5; the serving model not confirmed); rules shown before reading: yes (CLAUDE.md was in front of the run before step 2); agent file seen as a helper: yes (empty-job is among the agent kinds offered); python 3.13.18; browser: google-chrome at /usr/bin/google-chrome, CHROME_PATH set to that path; started on branch main; bars took 505 seconds; first save exit 0, on main as 11e8e87
- 2026-12-06 20:17, the empty job (a scheduled run): job 3 is now saved.
