# The feedback loop: Gus says what was him, and his mind comes closer

Gus, 12 December 2026, 23:17: "we should have a feedback loop, where i give my feedback on what Gus did on each day,
so that over time 1927 Gus gets closer aligned with what i would do given XYZ scenario - build that in".

Built 12 December (`lw/feedback.py`, `tools/feedback.py`, `tests/test_feedback.py`). Nothing here holds
anything of his private repo: his words, the moments and the checks are kept there, under `feedback/`.

## What it does

1. **Each morning Gus reads the diary and says what was him and what was not,** in any words, by voice or typed: in
   the box under the day on his dashboard (job 38), which keeps his words in its store (`feedback/day-N`) and sends
   them to his Living Worlds chat; the chat reads them there (`db_list` `feedback` on the dashboard) and runs the
   steps below, putting each drafted line on the dashboard as a question for his yes (rule 13). He can still say it
   in any chat with both repos.
2. **His words are kept as he said them,** each tied to the moment of the day he means (or to the day as a whole),
   with his verdict: *me*, *partly*, *not me*, or *world* (about the world or someone else, not his mind).
3. **Where he says "not me" or "partly", a line for his mind is drafted and shown to him word for word.** On his yes
   it goes into `mind.md` under its section, with a row in `mind-notes.md` saying which of his words it came from and
   when he said yes. 1927 Gus has it from the next day's run. A day already run is never changed.
4. **Every moment he has marked is asked again of the mind as it is now,** and a judge says whether the new choice
   goes the way he said. The share that does, over the weeks, is the measure of "closer aligned". A moment he marked
   "me" counts as much as one he marked "not me": the check keeps what is already him as well as mending what is not.

How a moment can be asked again: each saved day is replayed from the whole save before it, with that day's own
choices and words handed back in order. By standing rule 6 that gives the same day, to the last event, and the
replay holds exactly what his mind was shown at each choice. The replay is compared with the day's history event by
event; if the two differ, that day's moments are marked not exact and are never asked again. Tried on the real day 1
on 12 December: 72,539 events and 16,253 payments, the same to the last; 39 choices, each recovered.

## The morning, step by step (for the chat Gus talks to)

The loop writes only to the private repo, not to this one, so it is not a ledger job: rule 11 does not stop it,
and it stops nothing. Steps 1 to 4 and 6 work in any chat with both repos side by side; step 5 needs the key, so it
runs in his Living Worlds chat. STORE below is the clone of `living-worlds-gus`.

1. **Keep the day's moments:** `python tools/feedback.py moments STORE N` for each day he is talking about. It
   writes the numbered list of his choices (`feedback/moments/day-NN.md`). The whole save a day is replayed from is
   kept for the last three days only, so run this each morning for the day just read, even if he says nothing.
2. **Keep what he says.** For each thing he says, find the moment in the list and
   `python tools/feedback.py add STORE N M7 "not me" "his words" --instead "what he says he'd have done"`. His words
   exactly, never tidied into yours. If it is not clear which moment he means, ask him once; a remark about the
   whole day takes `-` for the moment. Say back to him in one line what was kept.
3. **About the world, not him** (*world*): that is a catch for the builder. By rule 12 it becomes a trap in
   `docs/BUILD_LOG.md`, Part 2, in the next save of this repo, in words that hold nothing from the private repo
   (trap 55: his words about his mind and his family stay private).
4. **A line for his mind.** For each *not me* or *partly*, and for a run of *me* that shows something the mind does
   not yet say, draft one line:
   - how he thinks or what he does, said generally, so that it holds wherever he is, as the rest of his mind is
     written (`mind-notes.md` says how it was made). The scene stays in the feedback as the case;
   - in his words wherever they carry (`--standing "his words"`); a drafted line is `--standing "my reading"`;
   - never a person, place, year of the century or price of the world, and nothing about 1927 he would not know
     (standing rule 4; the tool refuses the first four and says why). Never words for his family (standing rule 2:
     no words or thoughts are written for anyone alive today).
   Keep it: `python tools/feedback.py draft STORE "How you decide" "the line" --cases F4,F6` (add
   `--replaces "a bullet of mind.md, word for word"` to reword a line where it stands). The checks run now, and the
   draft waits in `feedback/feedback.md` under "Waiting for his yes", so any chat can pick it up. Show him the exact
   line and the section it goes under, in the chat, never on a page of this repo (trap 55). **Only on his yes:**
   `python tools/feedback.py apply STORE --draft D1 --approved "Gus, 13 Dec 09:14: yes"`. If he changes the words,
   draft them again. If he says take one out later: `strike STORE A3 --approved "..."` (a reworded line goes back).
4b. **Twin Lab 1927, both ways** (jobs 44 and 46; Gus, 17 December, 22:13). Twin Lab 1927 is his private artifact
   `bbdece3e-f727-49fa-9c6d-be55cef20a06`; a chat with the artifact tools reads and writes its data as him
   (`db_whoami` gives UID; everything is under `data/users/UID/lab/`).
   - **From the lab:** `db_list` `data/users/UID/lab/forrun` (one document per twin, rewritten after every
     situation he plays). Write its `examples` to `STORE/examples.md` whole, in place of what is there; the mind
     reads it beside `mind.md` (job 44). Each line in its `confirmed` is a line he said yes to in the lab: draft it
     (`--standing "his words"`, section by its sense) and apply it with `--approved "Gus, <its at>, confirmed in
     Twin Lab 1927"`, unless `mind.md` already says it. Each line in `removed` is a line of `mind.md` he took out
     in the lab: put it to him on his dashboard before striking anything.
   - **Into the lab:** for each moment he marks *not me* or *partly*, `db_write` a document
     `data/users/UID/lab/inbox/F<n>` (the case's id): `{at, from, area, title, place, cast, beats, ask, state, run,
     ran}` in Twin Lab's scene form (`js/world1927.js` in the artifact: places shop, street, home, work, cafe,
     transport; areas survive, work, edge, secret, risk, ambition, people, authority, family, feeling, daily,
     knowledge), stopping at the moment he chose, with `ran` what 1927 Gus did. Only what 1927 Gus could see then
     goes in the scene. The lab plays inbox moments first, two a day. F2 is the first (17 December).
5. **Check it** (his Living Worlds chat): `python tools/feedback.py check STORE`, then test 1,
   `python tools/mind_check.py`, because a new line must not loosen his hindsight (10 December). The check costs about
   two cents a moment on Sonnet 5.5 (a guess from day 1's calls) and stops at $2 unless told otherwise
   (`--max-usd`, the builder's figure).
6. **Save:** `python tools/feedback.py save STORE "what changed" --push`. Refused between 03:00 and 05:30, while the
   nightly run pushes to the same branch. With live calls on (job 60) the live run pushes there every hour, a few
   minutes after seven past: if the push is refused because main has moved, `git pull --rebase` in STORE and push
   again (the live run writes only under `live/` and `days/`).
7. **Tell him, in two lines:** what went into his mind, the share now against the days themselves, and what it cost.
   `python tools/feedback.py score STORE` prints both tables.

## What it is checked against

- **His words of 12 December, 23:17** (above): his feedback, each day, to bring the mind closer to what he would do.
- **What the mind is given** (8 December, 21:02): `mind.md` whole, `mind-notes.md` never. His feedback lives in
  `feedback/` and is never given to the mind; only a line he said yes to reaches it, through `mind.md`.
- **`mind.md` is his file** (10 December) and **"show me the exact words before I decide"** (11 December): `apply`
  refuses without his yes in `--approved`, and the yes is written beside the line in `mind-notes.md`. A draft waiting
  for his yes is kept in the private repo, never quoted in this one (trap 55).
- **How his mind was made** (`mind-notes.md`, named only: trap 55): a line says how he thinks, as the rest of it does;
  the scene stays in the feedback.
- **Standing rule 4:** the tool refuses a line that names a person or place of the world, a year of the century or a
  price, unless a name or year is already his own in `mind.md`.
- **Standing rule 6:** the replay is the engine's own, with its own seed; `lw/feedback.py` reads no clock and throws
  no dice. A replay that differs from the day's log is not used.
- **"A fix never rewrites a day I've read"** (6 December): a line reaches only the days not yet run.
- **His hindsight** (10 December): test 1 runs after every change to his mind.
- **Rule 10, both sides:** his *me* marks are kept and checked as well as his *not me*.
- **Spend where it earns it** (4 December, 23:16): the judge runs on the same model as his mind, because judging
  whether a choice is him is the point of the loop; every check reports its cost and stops at a limit.
- **The order the private notes keep:** the record first (here `feedback/feedback.md`, as `interview.md` is for the
  interview), then `mind.md`, then `mind-notes.md`.
- **Privacy:** his words, the moments and the checks stay in the private repo (`mind-notes.md`: what can name his
  family never goes into the public repo; trap 55).

## What it does not do, and what to watch

- **One asking per moment.** A single answer can go either way, so one check says little; the trend over several
  says more. Asking each moment twice would halve the noise and double the cost.
- **The judge is a model reading his words.** It can misjudge. Each check's report shows every case, so he can
  overrule it.
- **His own marks lean to what stands out.** He will mention what was wrong more than what was right, so his
  day-by-day marks are a rough measure; the checks are the steadier one.
- **Moments only within three days.** After that the whole save a day is replayed from has gone (his rule of
  11 December keeps the last few). Cases from such a day are kept and can still shape his mind; they are not checked.
- **`mind.md` grows a line at a time.** If it gets long or lines start to pull against each other, the lines can be
  merged into the page, with his yes. Nothing does that yet.
- **The check asks only past moments.** Whether the mind carries what it learnt into new situations shows in his
  marks on the days that follow.
- **1927 Gus is not told he is being corrected.** He is simply a little more like Gus from the next day. That is my
  reading of "closer aligned"; letters from 2026 would be a different thing, and belong with the telephone idea.
