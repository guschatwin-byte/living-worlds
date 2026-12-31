# Rules for any Claude session working in this repo

This is Gus's simulator of London one hundred years ago. He does not write
code. What he sees is 1927 Gus's story and what needs him, and nothing else (his
ruling of 13 December 2026: "Any checks or rules are for your own reference and not
something i need to be aware of"). Write to him briefly, in plain English and British
spelling: what happened in the world, what needs his word (the question and its
options, in a line or two), or that what he asked for is done. Checks, rules, grades,
tests, saves and how the build works stay in the repo (save messages, the build log,
the judge's reports) unless he asks for them. Never tell him something is done or true
that is not; where something he must decide is uncertain, say so in a few words.

## Standing rules

1. **Nothing enters the world database without a source and an evidence grade.**
   The store enforces this. Do not weaken it. If you only believe something,
   grade it `unverified` with the `general-knowledge` source so it lands in the
   verification queue.
2. **Real places and real names.** Gus's decision of 1 December 2026: use the real
   people the sources name (licensees, shopkeepers, occupiers), not invented
   stand-ins. A name, trade and address read from a source are graded from that
   source. Everything else about such a person (age, habits, wages, what they say
   and do) is invented and must be graded `synthetic`. In what Gus reads (his diary, his account of the day, the
   map page), only what is genuine is marked, with what says so (✦), and anything unmarked is the simulation's: his
   ruling of 13 December 2026, in place of "shown as invented": "Instead, mention when something is genuine - this
   is more interesting." The grades in the store are unchanged (rule 1).

   **Invented is allowed, on three conditions (Gus's decision A of 30 December 2026, in place of "nothing is staged"
   and "the engine never invents"):** "invented is allowed if it is plausible for 1927, is marked as invented, and
   stays fixed once said." So a person he speaks to may give him a name, a fact about their own workplace or patch, or
   a small favour that no source holds: each is logged as invented (graded `synthetic`), is kept (`Engine.said_true`),
   and is shown again to the one who said it and to those who work where they do, so that it stays true and agrees with
   what the world already holds. (Handing it to whoever else speaks of the same thing is not built: job 82.) **Real public figures still get no invented words or
   actions.** "They may be named, and true, sourced facts said about them by others. Where a real figure is the point
   of a place, invented staff front it." Where the sources name nobody, invented people still fill in.

   **One exception, by Gus's ruling of 6 December 2026: people who became notable later.** A real person who
   first became known after 1 January 1927 is in the simulation like anyone else until the first thing they are
   known for. That takes in people alive on that day with nothing yet known of them, people born after it, and
   people alive today. Until then, their character is matched as closely as it can be to what is known of them,
   and what they do is whatever the simulation makes of it: all of it invented and graded `synthetic`, and left
   unmarked like the rest. For anyone alive today one limit holds whatever the dice bring: no crime, cruelty, scandal or
   sexual matter is attached to their name, and no words or thoughts are written for them. The limit on sexual
   matter covers anyone while they are a child in the world, living or dead, real or invented. From the first
   thing they are known for, they do only what the record says, as any real public figure does. So that each of
   them reaches it, the referee may weight its seeded dice for that person; inside the world it looks like
   chance. Apart from a real reported event happening on its date (Gus's decision of 2 December 2026), that is
   the only steering there is. It works through the dice, never by handing anyone words or a scene; its weights
   are figures in the pack, with grades; the same seed still gives the same history; and each time the dice
   are weighted, the log says for whom and towards what.
3. **The referee decides.** Minds return intents. The referee decides what
   happens from rules and seeded dice, and what is invented under rule 2 goes through it:
   logged, marked, and fixed. Reports and diaries are written from the
   event log, never the other way round. (Until 30 December 2026 this rule began "The engine never invents";
   Gus's decision A changed it.)
4. **A mind sees only what its person could perceive.** External minds get the
   request built by `lw/brainslot.py` and nothing else. Do not hand a mind the
   database, the ledger, or anything about the future. A person remembers their own days: Gus's decision B of
   30 December 2026, "His mind may be given a record of his own days. That is what he would remember"
   (`lw/own.py`: what he has done today, a line for each earlier day, and what he has said to each person and
   been told, from the log).
   **What Gus says of one day is an example, not a rule (his decision C of 30 December 2026):** "My remarks on a
   single day no longer go into mind.md as standing rules. They go in as examples of one moment." `mind.md` says
   who he is; a remark on a day goes beside it as a moment, told as one.
5. **Numbers belong in the pack, with grades.** Do not add prices, wages or
   hours to code. (About fifteen behaviour numbers still sit in `lw/brain.py`,
   `lw/engine.py` and `lw/world.py`; moving them into the pack is queued.)
6. **Same seed, same history.** No wall-clock time and no unseeded randomness
   anywhere in `lw/`.
7. **The bars stay green.** Before every commit run `python -m pytest -q` and
   `python -m lw.cli soak --days 30`. A commit that fails either is not done.
8. **Say what is real.** When data changes, regenerate
   `docs/verification_queue.md` with `python tools/queue.py` and update the
   counts in `docs/STATUS.md`.
9. **Keep the build log.** Gus's instruction of 3 December 2026, so that the next
   district is quicker than the first. Read `docs/BUILD_LOG.md` before starting
   work on a district. Every save that changes the method (a new source, a new
   rule or chosen figure, a mistake found, a tool added) adds a dated entry to its
   log, with the time the work started and stopped, and changes its playbook or
   its list of traps if the next district should do something differently. Say in
   the entry what was checked and what was not.
10. **Realism covers both sides.** Gus's instruction of 4 December 2026. Real people
   do well as well as badly: they turn up early, work hard and get on, save, help a
   neighbour, keep their word, put family first, and on most days nothing much
   happens. Whenever a change adds behaviour, traits, wants or events, write down
   what it lets go wrong and what it lets go right, at work, at home and among
   friends. If either list is empty, build the missing side in the same piece of
   work, unless Gus has asked for one side only; if it cannot be built yet, tell Gus
   and queue it. Both sides come from the same rules and seeded dice (rule 3), with
   their figures in the pack and graded (rule 5). Balance means what the sources
   support, not an even split, and nothing is staged to even things up.
   The build-log entry says how this was checked (not the report to Gus: his ruling of 13 December).
11. **Read the ledger first.** Gus's yes of 6 December 2026. Before anything else, read `docs/LEDGER.md`. If a
   job there is in hand and it is not yours, stop and change nothing. Otherwise take the next waiting job in
   Gus's order, mark it in hand with who you are and the time, and write its state again at every hand-over and
   when it is saved. Save with `python tools/save.py`, which runs the bars of rule 7 and refuses on a red one.
   Whatever waits for Gus goes on `docs/FOR_GUS.md`, with options, and as one plain line in the "In short" list at the
   top of its section 1, which is all his dashboard shows him; his answers are written back there and, in
   his words, into `docs/gus_feedback.md`.
12. **Every piece of work is checked against the rules, and shows it.** Gus's yes of 10 December 2026, after a
   question was put to him that rule 10 had already answered: "every decision that you make should be based on
   the rules we're laying out." Before starting a job, and before putting anything to Gus, read these standing
   rules and his recorded decisions (`docs/gus_feedback.md`). Nothing goes to Gus that they already answer.
   Every save message carries a section that begins `Checked against:` and names each standing rule and
   decision the work leans on, with how it holds; `tools/save.py` refuses a save without one. Every question on
   `docs/FOR_GUS.md` says what it was checked against. Every mistake Gus catches becomes a trap in Part 2 of
   `docs/BUILD_LOG.md`, with the rule it leaves, in the same save. The judge (`.claude/agents/judge.md`), which
   did not do the work, reads every save against the rules and files its own report in `reports/judge/`. A list
   shows the rules were read, not that they were kept: that is the judge's job, and Gus's.
13. **Ask Gus on his dashboard, and act on what he answers there.** Gus's instruction of 13 December 2026: "ensure
   this is a permanent feature where anything you need from me, you put in here for me to answer and you action it off
   the back of it"; and, the same hour: "Stop confusing me with too much information going across different chats.
   Super simple." Anything that waits for Gus is put to him as a question on his dashboard (`docs/dashboard.md`,
   "Questions"): one decision, in plain words, with a few answers to tap and the suggested one marked "my pick", written
   to the dashboard's `questions` with `db_write`, in the same piece of work that puts it on `docs/FOR_GUS.md` (which
   stays the record, with what each was checked against, rule 12). No job numbers, rules or file names in the question.
   In a chat, ask Gus only what blocks the work in front of you, in a line or two; the rest goes on the dashboard. Every
   chat, after reading the ledger, reads the dashboard's `answers` and his `feedback` on each day (`db_list`), and a chat woken by the dashboard's
   "Send my answers to Claude" does so first: each answer not yet acted on is Gus's word. Write it back (rule 11: his
   words into `docs/gus_feedback.md`, the answer onto `docs/FOR_GUS.md`), do what it settles (taking a job on the
   ledger if it is work), and mark the question done on the dashboard with one plain line of what was done. A chat
   with the artifact tools that finds a day in his store newer than his dashboard shows brings the page up to date
   first (`docs/dashboard.md`, "Bringing it up to date"), without being asked (trap 73).

## Layout

- `lw/` the engine. `packs/wc2_1927/` the first district. `tests/` the tests.
- `viewer/` the page that plays a day back. `viewer/data.json` is generated; do not commit it.
- `docs/LEDGER.md` the job ledger (rule 11); `python tools/ledger.py` takes a job, sets its state and adds a
  hand-over line, so nobody edits its table by hand. `docs/FOR_GUS.md` the one page of what waits for Gus.
  `.claude/agents/` the steps of a job a scheduled run does (the empty job is the first). `tools/save.py`
  the only way a job is saved; `.github/workflows/bars.yml` has GitHub run the same bars on every save.
- `docs/STATUS.md` the current state, written for Gus. `docs/verification_queue.md` the work list.
- Gus's dashboard: `tools/dashboard.py` builds it from `viewer/dashboard.html`, the store (his diary's entries, his
  purse, where he was last seen, where he went each day (places and times only), what he writes on (a scrap, or a notebook he bought), what was genuine, who he spoke to and what they do, Gus's marks; never the diary's basis, his thoughts, the account,
  `mind.md` or Gus's feedback words; his own handwriting, `hand/hand.woff2`, if the store has it) and the "In short" list
  of `docs/FOR_GUS.md`, to a path outside the repo, and it is
  published over his private artifact with `viewer/thumb.png`, its picture (the logo Gus chose, `viewer/logo.png`).
  It shows nothing of the build. When he says "Refresh the dashboard", follow
  `docs/dashboard.md`.
- Live calls (job 60, `docs/live.md`): his day is played through Gus's own day by `tools/live.py step`, every hour,
  and at a turning point the world stops and asks Gus on his dashboard; 1927 Gus's own answer is sealed and goes
  through if Gus does not answer in time. What a turning point is and when a call is due are in `lw/live.py`, their
  figures in the pack under `live.`. Calls, his answers and the day's tape live in the private store under `live/`,
  never here (trap 55). A change to `lw/` or the pack reaches a live day only from the next day on, unless the day so
  far still plays back the same from its tape. While live calls are on, nothing else runs a day: do not run
  `tools/nightly.py` against his store. The fresh start of 1 January 2027 (job 62) and the exam that puts his settled
  moments to other models (`tools/exam.py`, job 69) are in the same tool; `docs/live.md` says how.
- His budget (job 81, `docs/live.md`): Gus's budget for a month and the two models that may play him are in his store
  (`live/on.json`), every step writes what it spent to `live/spend.jsonl`, and `tools/budget.py` paces the month. Before
  asking for test days or an exam, run `python tools/budget.py show STORE` and tell Gus what it will cost from the
  figures of the last run, not from a guess (trap 94).
- The people around him (job 70, `docs/circle.md`): up to ten of those he deals with most think of him once a day, as
  themselves, and may do one thing about it, through the referee (`lw/circle.py`, figures in the pack under `circle.`).
  They are asked with the author's model and brief beside it (`lw/talk.py`), from a request `lw/brainslot.py` builds.
- `docs/BUILD_LOG.md` how a district is built: the playbook, the traps, and the dated log (rule 9).
- `tools/helpers/` the small scripts for reading the directory and checking the placing (see its README).
  They have this workspace's folders written into them.
- `tools/` the builders. `build_streets.py` and `place_premises.py` write the street network and
  `positions.csv` from saved OpenStreetMap tiles; `court_mouths.py` lists the courts the network leaves out, so the directory can still use them as corners; `audit_pubs.py` re-reads the pub directory; `floors.py` gives every shop and eating place a floor by a rule of thumb and checks
  it against the Goad readings in `goad_1888.csv` (`docs/floors.md`); `buildings.py` gives each house its storeys and each
  upstairs place a floor (`docs/buildings.md`); `confirm.py` checks the
  pack against the street pages read so far (`docs/directory_reading.md` says how those are read). Downloaded
  material (map tiles, directory pages) stays outside the repo. Never commit it.
- The run begins at `sim.start` in the pack: six in the evening of 31 December 1926. Minutes before 1 January are
  below nought, so never use 0 or -1 to mean "before everything". An occasion (New Year's Eve is the first) is a set of
  graded lines under `occasion.` in `consts.yaml`; `docs/new_year_1927.md` says what each rests on. The people who come
  in for one are visitors (`Agent.visit`): invented, without money, and never counted with the district's people
  (`Engine.residents`).
- The character engine is built in stages; `docs/character_engine.md` section 0 says what Gus decided and what is
  built. People are meant to be late now: the soak fails if a late arrival has no cause in the log, not if anyone is
  late. Its figures are in the pack under `body.`, `record.`, `leaning.`, `want.`, `choice.`, `work.`, `save.`, `help.`, `household.` and `promise.`, all
  graded as guesses; what a person remembers is in `lw/record.py`, their character and how they choose in
  `lw/character.py`, their household in `lw/household.py` (the others in it are counted, not simulated), what they have promised in
  `lw/promises.py` (work comes before a promise), and the
  measures behind the bars in `lw/measures.py`.
- `docs/gus_feedback.md` what Gus looks for, in his own words, who decides what, and the brief for a reviewer
  standing in for him. `tools/look.py` makes the look pack such a reviewer starts from (the page at set hours and
  three people's days) into `_look/`, which is generated and never committed. A script in `tools/` that loads a
  browser must take `tools/` off Python's search path first, as `look.py` does: `queue.py` there has the name of a
  standard-library module (trap 30).
- A home that took only men, or only women, says so in the pack from a source (`lodgers: men`; Bruce House is the
  first), and the people-maker keeps to it by having people change places, with no new dice (`keep_to_licences` in
  `lw/popsynth.py`). The scripts that measure the figures the status page quotes are `tools/helpers/measure_*.py`:
  run them before and after any change to people and correct the page (trap 35).
- Who is serving: `docs/serving.md`. The engine counts who is serving at every place with staff of its own and
  writes each spell an open place has nobody serving to the log (`unattended`), with why. The last one serving may
  only work on or eat at their post; the referee refuses anything else. The soak fails if a shop or pub is left
  (`serving_bar` in `lw/measures.py`); other kinds of place are reported. Meal figures are in the pack under
  `meal.`; only the dinner and tea hours have a source. A new kind of place needs a rota that covers its hours.
- A door placed from memory must say so: do not grade a hand estimate as survey.
- The 1927 directory PDF has text-copying locked by its publisher. Do not unlock it or extract
  its text layer. Read pages as images (`pdftoppm`), re-read numbers and names at 300 dpi before
  relying on them, and keep the file and page images out of the repo.
