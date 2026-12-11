# What waits for Gus

One page, worst first. Whoever stops a job for you writes the question here with its options; when you answer
(in any chat), your words are written back here and into `docs/gus_feedback.md`. The same page is in the project
as `claude/living-worlds-for-gus.md`.

Last brought up to date: 11 December 2026, 22:02, by the build chat.

## 1. Needs your word

**The firmer line on hunches in `mind.md`.** You asked to see the exact words before deciding (11 December). They
are already in your file: the mind-check chat put them in at 21:51 on 10 December, on a yes it recorded in the same
message as your family answer, after they held in a scratch trial and four runs of test 1. They are now line 106
(your family section went in above). The words are in the chat of 11 December and in the private `mind.md`.
**Your word needed:** keep the line, go back to the old one, or change the words. It is your file: nothing changes
until you say. *Checked against:* your rule of 8 December 21:02 (`mind.md` is yours); trap 52 (my question of
10 December asked you to decide a line that was already in).

**The BBC.** On 10 December you said you would have known it became a corporation "around then, but not the exact
year", and `mind.md` says so. On 11 December you said you would not have known the three new questions. Read
together: he knows it was around then, not the year. **Say if you meant he should not know of it at all**, and the
line comes out. The test now asks the Derby and Wimbledon as things he should not know, and the BBC as one of his
(`tools/mind_check.py`).

**The dress rehearsal (job 13): the plan, and three things only you can do.** Each night's run starts in a fresh
session with nothing on its disk, so the saved days need a home of their own. The tool is built and tried
(`tools/nightly.py`): it keeps every day's history and the last three whole saves, as you said. The plan:
1. **The blind test (job 14) first,** in your `Living Worlds` chat: 1 January once on Sonnet 5.5 and once on Opus
   5.5 (`python tools/gus_day.py MODEL runs/a`, then `runs/b`). You read the two diaries blind and pick. It also
   tells us what a day costs; until then my guess is a few dollars a day, not measured.
2. **Your pick becomes day 1 of the rehearsal**, and from then the nightly run carries on at 03:17, one day a night,
   until the night of 22 December, so you read the last on the 23rd. You read each diary in the morning on GitHub.
3. **Go-live starts afresh** at six on New Year's Eve 1926 with the code as it then stands; the rehearsal's days are
   practice (my reading; say if you want go-live to carry on from them instead).

**Your word needed:**
- **(a) Where the days live.** It must be private: his thoughts and diary can name your family.
  - **A. A new private repo, `living-worlds-days`** (my suggestion): on github.com, **New repository**, owner
    `guschatwin-byte`, that name, **Private**, tick **Add a README**, create; if the Claude app on GitHub is set to
    "Only select repositories", add it there too.
  - B. A branch of `living-worlds-gus`, so nothing new to make; but that repo was to hold only your interview
    answers "for now", and it would carry about 60 MB of saves.
- **(b) Which model runs the nightly task** (the session that runs the command, not his mind). **A. Sonnet 5.5**
  (my suggestion; the judge's choice); B. Haiku 5.5, the cheapest, which only has to run one command and report.
- **(c) Who makes the task.** It must live in your `Living Worlds` environment, where the key is, so I cannot make it
  from here. **A. Your Living Worlds chat makes it on your word**, with the prompt in `docs/nightly_task.md`, and you
  add the Claude Code Remote connector on its page (my suggestion); B. you make it yourself from that page.

*Checked against:* "Schedule nothing without my word"; the "Only Gus" line in `docs/gus_feedback.md` (which model a
scheduled task runs on); your rule of 6 December for the daily run; your decision of 6 December that the model is
picked blind (job 14); private notes of 10 December (the days must not be public); trap 52 (nothing here was
answered elsewhere: the private repo and the other chats' saves read at 21:46 on 11 December).

**Your test 2 needs something to bet on.** There is no betting in the world yet (no bookmaker, no racing results, no
shares). It can be added after go-live, or as a job before the rehearsal: your choice.


Items 1 and 2 are done (8 December); item 3 answered 11 December. Job 13, the dress rehearsal, waits on you (above).

| # | What | Options | Stops |
|---|---|---|---|
| 1 | **Done 8 December.** **The Console key, for his mind.** Steps are below the table. The key goes into your own cloud environment's settings, never into the chat or the repo. | Tell me when it is in, and the name of the environment. | Job 2. |
| 2 | **Done 8 December.** **The private repo for your interview answers.** Steps are below the table. | Tell me when it is made. | Job 2 (his mind is matched to your answers). |
| 2a | **His age.** The engine needs none from you, and none is given in `mind.md`, so he has none. Say if you want one. | An age, or leave it. | Nothing. |
| 3 | **Answered 11 December:** "03:17 is fine"; "Keep every day's history and only the last few whole saves." Where they are kept: job 13, section 1. | Done. | Nothing. |
| 5 | **A job cut off in mid-work: who may park it?** If a run dies half-way, the job stays in hand and every session stops until you act. | Leave it so: only you park a job, or tell a session to. Or add to rule 11: "unless it has been in hand more than a day with no save; then park it, say so here, and take the next." | Nothing today. |
| 6 | **The seller's terms for the 1927 directory.** | Parked until after go-live, by your word. | Job 6. |
| 7 | **The repo is public on GitHub.** Everything saved, this page and your words included, can be read by anyone. Your interview answers will be in the private one. | Leave it public, or make it private in the repo's settings. | Nothing. |
| 8 | **"Who decides what"** (`docs/gus_feedback.md`, section 3) is still my reading. | Confirm, or correct. | Nothing. |

### The Console key: what to do

The monthly credit is claimed by linking one Console organisation to your plan. It cannot be changed afterwards,
so link the one you mean to build in.

1. On claude.ai: **Settings > Billing**, then in **API credits** choose **Link organization**. Pick an existing
   Console organisation or create a new one, read the terms, and link it.
2. Open the Console at platform.claude.com. **Settings > Billing** should show the credit under **Promotional
   credits**. Add no card: when the credit runs out, calls stop until next month's arrives.
3. In the Console, **API keys > Create key**. Name it `living-worlds`. Copy it (it begins with the letters "sk", then "ant").
4. On claude.ai/code, open the environment selector and **add an environment** called `Living Worlds` (or edit the
   one you use). Under **Environment variables** add one line: `LIVING_WORLDS_API_KEY=` followed by the key. Save.
   **Not** `ANTHROPIC_API_KEY`: Claude Code reads that name itself and could start spending the credit on its own
   work, which the credit does not cover.
5. Tell me it is done and the environment's name. Do not paste the key into any chat.

Why there and not elsewhere: the repo is public, so the key can never be in it, and the save script now refuses
any file that holds something that looks like a key. The cloud's "network secrets", which would hide a key even
from me, do not work for the Claude API (Anthropic's documentation lists it among the hosts they are never sent
to), so an environment variable on your own environment is the place. Anyone who uses that environment can read
the variable; only you use it.

### The private repo: what to do

1. On github.com, **New repository**. Owner `guschatwin-byte`, name `living-worlds-gus`, **Private**, tick **Add a
   README**. Create.
2. **Add file > Create new file**. Name it `interview.md`, paste your answers, and **Commit changes**.
3. If the Claude app on GitHub is set to "Only select repositories" (GitHub **Settings > Applications > Claude >
   Configure**), add `living-worlds-gus` to it, or I will be refused when I attach it.
4. Tell me it is done. I will read it only for job 2, and nothing from it goes into the public repo.

### Arriving (job 8): three questions

**(a) When and where does he arrive?**
- **A. At six on New Year's Eve, at Charing Cross station** (my suggestion). The run already begins then; he has the
  night of the crowds to find his feet and a bed, and 1 January is his first whole day.
- B. At dawn on 1 January, in Covent Garden market as the porters come in.
- C. Waking in a bed already paid for, at Bruce House, on the morning of 1 January.

**(b) What is in his pockets?**
- **A. Five shillings** (my suggestion): what the simulation's men without work start with. Five nights' beds, or a
  bed and a few meals. He must find work within days: the market takes on casual porters at 6s a morning, about
  one try in three (both figures guesses in the pack).
- B. About a clerk's week, £2 15s: comfortable for a fortnight, with no need to work at once.
- C. A few pence: a bed the first night only if he earns it.
- In all three: the clothes of a working man of 1927, no papers, no telephone, nothing from 2026.

**(c) Where does he sleep?**
- **A. Bruce House, Kemble Street** (my suggestion): the Westminster report has it licensed for 715 men, and the
  simulation fills 60, so there is a bed for a shilling a night if he finds it. Every other bed in the district is
  taken.
- B. Any lodging he finds, with one more bed added wherever he first asks.
- C. Rooms over a shop, at the rent rooms pay in the pack, if he can find and afford them.

### The edges (job 12): answered 8 December, "Yes, all four"; built 10 December (section 2)

**Walks off the map**
- **A. He goes "beyond the district"** the way people who live outside do (my suggestion). He is away for the time
  he means to be, nothing is simulated while he is gone, and the diary says so.
- B. The run for that day ends when he leaves.
- C. He cannot leave: the edge turns him back.

**Is arrested.** There are no police or courts in the simulation yet.
- **A. Until there are, the referee refuses anything a constable would stop** (theft, a fight, being drunk and
  disorderly), logs that it did, and the diary says he thought better of it (my suggestion).
- B. Build a constable's arrest, a night in the cells at Bow Street and the magistrate next morning before go-live.
  Bow Street court and police station are in the pack, but none of the figures are.

**Falls ill**
- **A. The same body rules as everyone** (my suggestion): drink and short sleep can keep him in bed. Nothing worse.
- B. Also ordinary illness by dice. There was an influenza epidemic in Britain early in 1927 (general knowledge, not
  checked); this would let it reach him.

**Dies**
- **A. He cannot die before go-live.** If the dice would kill him, the run stops and asks you (my suggestion).
- B. He can die: the diary ends, the world goes on, and you can start again from any saved day.
- C. He can never die.

**Star signs (job 16, your idea of 9 December).** On the list as *with Gus*: you want to hash it out in detail
before anything is built. Not in your go-live order. Settled: where a person's real birthday is known, they get
it (9 December); a sign shifts the odds when a person's leanings are drawn and never decides them, so a shy Leo is
rarer but possible; every sign brings out good and bad alike (10 December). The twelve cards you asked for, each
with good and bad at work, at home and among friends, and which leanings each sign makes more or less likely, are
in `docs/star_signs.md`. **Your word needed:** how much a sign shifts a leaning.
- **A. The proposed size** (my suggestion): if one person in four is sociable, about three Leos in eight would be.
- B. Smaller: the sign is a faint tint, about one Leo in three.
- C. Larger: about one Leo in two.

*Checked against:* rule 10 and your words of 17:40 (both sides: settled, not asked); rule 5 (the size is a figure
for the pack, graded as a guess); the "Gus decides, from options" line in `docs/gus_feedback.md` (how people choose is
a key part of the world). One question I had added is dropped, because your rules answer it: where more signs push a
leaning up than down, the overall share stays where the sources put it (rule 10: "balance means what the sources
support"; your aim of an accurate 1927), and the signs only change who has it.

## 2. Choices of mine, for you to overrule

Newest first. Each was made to keep work moving and is easy to change.

- **The edges (10 December, job 12), your four answers as I built them.** While he is beyond the district his
  hunger and tiredness stand still and he spends nothing: "nothing is simulated while he is gone", read strictly.
  He comes back by the way he left. Nobody is to be seen or spoken to at a way out: those there are at home beyond
  it. The words a constable would stop are my list (steal, rob, pickpocket, fight, hit, punch, assault, break in,
  burgle, shoplift, smash, threaten); another drink is refused once six pints are still telling on him, a guess,
  and it holds for him only. The guard on his death stays after go-live until you say otherwise.
- **Refused steps (10 December, job 12).** Anything the referee does not know, or that lacks what it needs, or is for
  an hour gone by, is refused with the reason, and his own mind is asked again at once. Before, the routine rules
  would have decided for him, which your rule that the rules do not decide for him forbids.
- **His diary (10 December, job 11).** His own mind writes it (the same model, with `mind.md`), so it is in his
  voice and the blind test compares diaries written by each model. It is written once, at the end of the day, and
  never again. It sees his thoughts as he had them and what was said to him, without the marks, which are for you.
  The check of names is a warning, not a bar: he may have passed a place that the log does not hold.
- **Talk (10 December, job 9).** The author is the same model as his mind (whichever you pick in the blind test),
  so one choice covers both. Whether someone agrees to meet is left to the referee's dice, not the author: your
  "the model writes their words" read with rule 3 ("the referee decides what happens"). Talking to someone once
  makes them acquainted both ways.
- **Rule 11 and the ledger (6 December).** You said to make them agree. I kept rule 11 as you approved it and
  changed the ledger: a session that finds a job in hand writes nothing to the repo, not even a line here,
  and says so in its own report. A line from a stopped session would itself have been a save under the feet
  of the session that has the job.
- **The empty job takes two saves, as the ledger asks of any job** (one to take it, one when its line is
  written). If the second were to fail, job 3 would stay in hand on main and every session would stop until
  you say to park it. That is the rule working; it is also item 3 above.
- **Who is serving, and meals at work (6 December; `docs/serving.md`).** The bar is held for shops and pubs, as
  you said; every other kind of place is seen and reported. The last one serving may not leave at all: a rule
  of the referee, not left to each mind. Someone alone at the counter eats there and the shop stays open, where
  a real keeper might have shut for dinner. Tea in a shop counts as a whole meal and costs what a meal at home
  costs. A person whose evening is free goes home to eat. Nobody is served where nobody is serving; someone who
  finds a place full gives it a miss for a week, and goes on to the next place if there is time. Each person's
  dinner time is drawn afresh each day, where a real shop would have had fixed turns. Every figure but the
  Shops Act's hours is a guess.
- **Bruce House (6 December).** A man with family at home does not lodge there; men without regular work move
  in first; a real person the directory names is moved in only if nobody invented is left (none was); the
  simulation still fills 60 of its 715 beds.
- **The ledger (6 December).** A job in hand for more than a day with no save is taken to have been cut off and
  is parked.
- **Earlier ones** are on the status page: search it for "Choices of mine". They cover New Year's Eve, the
  character engine's four stages and households.

## 3. Saved, and not yet looked at by you

A job is done when the bars pass (your answer of 6 December). This is the list of what you have not seen.

| Saved | What to look at | Where |
|---|---|---|
| 6 December, 19:50 | Standing rule 2 with the exception in your final words: one paragraph | `CLAUDE.md`, rule 2 |
| 6 December, 19:40 | The two faults mended. Move the clock to 12:30 and to 16:45 on 1 January, or to any hour of Friday 7 January: the shops and pubs have someone in them, and the dining rooms have customers. Tap a shopkeeper or an assistant: their day now says when they had dinner and tea, and whether they waited for the other to come back. | The page: [WC2, January 1927](https://claude.ai/artifact/VNNZ3uTqRZVeaJS21YpUCV) |
| 6 December, 18:45 | The ledger, this page, and the save script | `docs/LEDGER.md` |
| 6 December, 16:05 | Bruce House: its lodgers are men, each on his own | The page: [WC2, January 1927](https://claude.ai/artifact/VNNZ3uTqRZVeaJS21YpUCV), tap Bruce House on Kemble Street |
| 6 December | Your rulings and answers of the day, in your words | `docs/gus_feedback.md`, section 2 |
| 5 December | The reviewer test, and the faults the reviewers found | `docs/gus_feedback.md`, section 5 |
| 4 December | People with characters, households and promises: a person's card on the page | The page: tap any person |

## 4. The judge's guess at your remark

The judge (`.claude/agents/judge.md`, job 17) runs **every night at 02:17 London time on Sonnet 5.5**, your choice
of 10 December (section 5); its first run is at 02:17 on 11 December. Each night it reads every save since its last
report against your rules and decisions, files its report in `reports/judge/`, and puts one line at the top of this
section: the date, how many saves it read, how many slips it found, and its guess at what you would say. Mark the
guess right or wrong. If a job is in hand when it starts, it stops and changes nothing, so a night when a chat is
working may bring no line.

**Its first night, 11 December:** it started at 02:17:29 and finished at 02:17:41, and no report reached the repo. Twelve seconds is too short to have read anything; most likely it could not reach the repo, as this section feared (my inference: the task's record shows it succeeded and no connector).

**Your word needed, once: its connectors.** The task stores none: a chat here cannot choose them when it makes a
task, and the default was none. The empty job's run on 6 December had the Claude Code Remote connector, which is
probably where its tool for attaching the repo with write access came from (my inference, not tested). Without it,
a run may not be able to reach the repo; its instructions then tell it to stop, change nothing and say so in its own
session, so nothing is harmed, but no report is filed.
- **A. Add the Claude Code Remote connector, and only that one,** on the task's page ("Living Worlds: the judge",
  under Routines in Claude Code), before 02:17 (my suggestion).
- B. Leave it, and see what the first run does.

*Checked against:* the "Only Gus" line in `docs/gus_feedback.md` (which model a scheduled task runs on: his choice,
"A"); rule 11 (it stops if a job is in hand); rule 12 (the judge reads every save against the rules). The connectors:
no tool in a chat can add one to a task already made, so only Gus can, on his own account's page.

## 5. Your latest answers, written back

- **11 December, 21:45.** The three new test questions: "I would not have known them." The `mind.md` line: "show me the exact words before I decide" (section 1). The nightly run: "03:17 is fine"; "Keep every day's history and only the last few whole saves." "Then start job 13, the dress rehearsal, aiming for 23 December."
- **10 December, 22:07 and 22:23.** The judge (job 4): "A", Sonnet 5.5, every night at 02:17. Before you chose
  you were told the page was wrong on cost: by the pack's prices Opus 5.5 is twice Sonnet 5.5, not about five times
  (trap 49). Then, with another chat's job in hand: "whatever you decide is best". It waited for that job to be
  saved and was scheduled at 22:46 (section 4).
- **10 December, 21:27.** Test 1 of the mind: "No i wouldnt have known any of those things". The hunches are leaks (section 1).
- **10 December, 21:08.** Yes to the rules check: a "Checked against" list on every save, refused without it; a small judge brought forward; every catch you make written down as a trap. Standing rule 12 carries it.
- **10 December, 17:35 and 17:40.** Star signs (job 16): a card for each sign as the reference for new characters; and "it needs to bring out good and bad traits. Both ends of the coin." The cards are in `docs/star_signs.md`.
- **10 December, 17:33.** Star signs (job 16): "It should lean on the weights so that it's more likely they'd be outgoing, but it's not impossible to get a shy Leo, for example."
- **9 December, 19:10.** Star signs (job 16): "If people have known real birthdays, then we should use their real birthday." The other three questions stay open.
- **8 December, 21:02.** The private repo holds `interview.md`, `mind.md` and `mind-notes.md`. "For job 2, give the mind `mind.md` only, the whole file, as the standing part of every call. `mind-notes.md` says where each line came from and has three tests to run. Never give it to the mind."
- **8 December, about 12:30.** Arriving: Charing Cross at 6pm on New Year's Eve, with five shillings; he sleeps "any place he finds that has space or he can afford". The edges: all four of my suggestions. In your words in `docs/gus_feedback.md`.
- **6 December, about 20:45.** Go-live is option A. Job 2: author as read; his mind on the Claude API from your Max
  plan's monthly credit, no card; Sonnet 5.5 and Opus 5.5 each run 1 January and you pick blind; first cast 1927 Gus
  alone. Interview answers in a second, private repo. Order: rotas, his mind, arriving, talk, the daily run, his
  diary, the edges; one ledger job each. The daily run carries on from the saved end of the last day, never
  rewrites a day you have read, and keeps his choices in the log. Parked until after go-live: the judge, the source
  pictures, more streets, door positions, Goad, later notables, the team of sixteen. A dress rehearsal by 23
  December, and the cost of each job as it is saved. All in your words in `docs/gus_feedback.md`.
- **6 December, 19:37.** Rule 2: yes, with one addition (the limit on sexual matter covers anyone while they
  are a child in the world, living or dead, real or invented) and one change of wording; saved. The empty job:
  yes to Haiku 5.5, once, after job 1 is saved and with nothing in hand. Rule 11 and the ledger to be made to
  agree: done (section 2). GitHub's first check: it ended green, in seven minutes.
- **6 December, 18:34.** Rule 2: yes, with three changes, and show the final words before saving. Build now, in
  order: the ledger and this page, then the save script and GitHub's check; yes to the line in `CLAUDE.md`; no
  branch rule yet. Then the empty job, once you have said yes to its model. The judge waits until the two faults
  are mended. The two faults are the first job, with a bar that sees an open shop or pub with nobody serving,
  both ways as rule 10 asks. The private repo is held until you have checked the seller's terms; pictures, not
  the 316 MB file.
- **6 December, about 16:10.** Your eight answers: `docs/gus_feedback.md`, section 2.
