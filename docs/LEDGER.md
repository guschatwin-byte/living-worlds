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
| 1 | Mend the two faults the reviewers found: everyone at a workplace eats at the same minute, mostly at invented stalls; shops and pubs stand open with nobody serving. Add a bar that sees an open shop or pub with nobody serving. Both ways, as rule 10 asks. | in hand | the build chat (claude.ai/code/session_017gDuXwGuTgJTQS9cAe3aFC) | 6 Dec, 18:45 | | Gus, 6 December, 18:34: "start on the two faults as the first job in the ledger" |
| 2 | The first mind for a cast, and the author | waiting | | | | Gus's order of 4 December; his answer of 6 December puts it after job 1. "Author" read as: dice draw each person's skeleton and the model writes the words. Not yet confirmed by him. |
| 3 | The empty job: one agent file and one scheduled run that writes a dated line under "Hand-overs" | with Gus | | 6 Dec, 18:34 | | Waits on his yes to the model proposed on `docs/FOR_GUS.md`. Nothing is scheduled. |
| 4 | The judge on its own schedule | waiting | | | | Gus, 6 December, 18:34: "Leave the judge until the two faults are mended." Needs his word, its model and its hour. |
| 5 | Standing rule 2: the exception for people who became notable later | with Gus | | 6 Dec, 18:36 | | Final words shown to him; saved only on his yes. |
| 6 | A private repo for the source pictures | with Gus | | 6 Dec, 18:34 | | Gus: "Hold the private repo until I have checked the seller's terms. If it goes ahead, store the page pictures, not the 316 MB file." |

## Saved

| Job | Saved | Save | Spent |
|---|---|---|---|
| The save script's two other stops tried, and GitHub's own run of the bars | 6 December, 18:55 | the save after `3f88ab3` | 18:45 to 18:55; tokens not measured |
| The ledger, the page of what waits for Gus, standing rule 11 and the save script | 6 December, 18:45 | `3f88ab3` | 18:35 to 18:45; tokens not measured |
| Gus's eight answers recorded; the small version proposed | 6 December, 16:25 | `507fcec` | 16:05 to 16:25 |
| Bruce House takes men only | 6 December, 16:05 | `2b50206` | 15:25 to 16:05 |
| Gus's rulings of 6 December recorded | 6 December, 15:25 | `5b153fa` | 15:14 to 15:25 |

Earlier work is in `docs/BUILD_LOG.md`, part 4.

## Hand-overs

Newest last. One line each: London time, who, what.

- 2026-12-06 18:45, the build chat: ledger begun and saved (`3f88ab3`). Job 1 taken. Jobs 3, 5 and 6 are with Gus.
- 2026-12-06 18:55, the build chat: GitHub's check added. Job 1 still in hand, not yet started on.
