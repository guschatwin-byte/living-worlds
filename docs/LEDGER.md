# Job ledger

**Read this first.** Standing rule 11: every session that works on this repo reads this page before anything
else, and writes to it at every hand-over. It says which job is in hand, who has it, and what comes next, so
that two sessions never work on one repo at once and a job that was cut off is not lost.

Begun 6 December 2026, at Gus's word, as the first part of the small version of the build team
(`claude/living-worlds-build-team.md` in the project).

## How it is kept

1. **One job is in hand at a time.** If a job below is *in hand* and it is not yours, stop: change nothing,
   and put a line under "Hand-overs" saying who you are and that you stopped.
2. **Jobs are taken in Gus's order,** the top *waiting* job first. A reviewer may put a job ahead of his order
   only by saying why on `docs/FOR_GUS.md` (his answer of 6 December).
3. **To take a job:** set it to *in hand*, with who you are and the London time, and save that before starting.
4. **At every hand-over** (taken, stopped for Gus, parked, saved, dropped) write the state, the time and what was
   spent. Time always; tokens where they are known (a helper reports its own; a chat cannot measure itself).
5. **A job is saved only by `python tools/save.py`,** which runs the bars and refuses on a red one (rule 7).
   A job is done when the bars pass; what Gus has not yet looked at goes on `docs/FOR_GUS.md` (his answer of
   6 December).
6. **Anything only Gus decides stops the job:** set it to *with Gus*, put the question on `docs/FOR_GUS.md`
   with options, and take the next job that is not blocked.
7. **A job in hand for more than a day with no save is taken to have been cut off** (trap 33). Whoever finds it
   sets it to *parked*, says so under "Hand-overs" and on `docs/FOR_GUS.md`, and does not carry on from
   half-done work without reading what was saved. This one is the builder's choice, for Gus to overrule.

The states: **waiting** (not started), **in hand** (someone is on it), **with Gus** (stopped for his word),
**parked** (stopped for another reason, said in the notes), **saved** (done: bars passed, on main), **dropped**.

## Jobs

| # | Job | State | Who has it | Since | Spent | Notes |
|---|---|---|---|---|---|---|
| 2 | The first mind for a cast, and the author | with Gus | | 6 Dec, 19:40 | | Next in Gus's order (4 and 6 December). It cannot start until he has answered three things on `docs/FOR_GUS.md`: what "author" means, which model a mind runs on and how it is paid for, and who is in the first cast. |
| 3 | The empty job: one agent file and one scheduled run that writes a dated line under "Hand-overs" | with Gus | | 6 Dec, 18:34 | | Waits on his yes to the model proposed on `docs/FOR_GUS.md`. Nothing is scheduled. |
| 4 | The judge on its own schedule | waiting | | | | Gus, 6 December, 18:34: "Leave the judge until the two faults are mended." Needs his word, its model and its hour. |
| 5 | Standing rule 2: the exception for people who became notable later | with Gus | | 6 Dec, 18:36 | | Final words shown to him; saved only on his yes. |
| 6 | A private repo for the source pictures | with Gus | | 6 Dec, 18:34 | | Gus: "Hold the private repo until I have checked the seller's terms. If it goes ahead, store the page pictures, not the 316 MB file." |
| 7 | Rotas: every kind of place has someone due to serve whenever it is open, with days off taken in turn | with Gus | | 6 Dec, 19:40 | | Found by the new bar while job 1 was done: dining rooms stand open with nobody due for 43 in 100 of their hours, and nobody is due anywhere on a Sunday. Not in his order yet: where it goes is asked on `docs/FOR_GUS.md`. |

## Saved

| Job | Saved | Save | Spent |
|---|---|---|---|
| Job 1: the two faults mended (a workplace eating at one minute, mostly at invented stalls; open shops and pubs with nobody serving), with a bar that sees an open shop or pub with nobody serving, both ways as rule 10 asks. `docs/serving.md` | 6 December, 19:40 | the save after `9b62f89` | 18:55 to 19:40; tokens not measured |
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
