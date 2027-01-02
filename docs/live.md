# Live calls: his day is played as it happens, and Gus decides the turning points (ledger job 60)

Gus, 20 December 2026, 21:45, in a project chat: "I'm wondering if we merge the digital twin work with the simulation
and the decisions that 1927 Gus makes are run through as though they are twin builder scenarios. This way, I am
dictating what actions the 1927 gus takes and then we see how the simulation evolves around him, based on the decisions
i make. We can run the exercise of allowing 1927 Gus to make a decision as well, but we hold it back until i have made
my own decision. The plan being, that over time my answer and thwe 1927 gus would get more alike until i decide that
they are close enough that i can leave 1927 Gus to act without my interruption". At 21:52: "the calls should land
throughout the day as they happen. This should go live as of now and the alignment resolution can be acheived ahead of
the 1st January go live date." At 21:55: "make it so that everything runs on one platform. so i can answer whats
needed. I can answer my actions for scenes and read 1927 Gus' diary".

## What it does

- **His day is played through Gus's own day.** The world's clock keeps to Gus's, one hundred years behind: the day
  being played and the date it is played on are set in the store (`live/on.json`), and every hour or so
  `tools/live.py step` plays the day on to the minute that matches now. At midnight the day is closed exactly as the
  nightly run closed one: his note of his plan, the whole save, his diary, the day's history.
- **At a turning point the world stops and asks Gus.** His mind decides as always (the same call, shown only what he
  can see). That answer is sealed. His mind is then asked once more to put the moment in plain words and set out two
  other ways he might honestly have gone, one more careful and one bolder. The three go to Gus's dashboard in an
  order that does not give his own away, with what is in his pocket and how hungry and tired he is.
- **Gus taps one, or says it his own way.** That is what 1927 Gus sets out to do; the referee still decides what
  happens. If Gus has not answered when the wait runs out, the sealed answer goes through and the call is marked his.
- **Everything else he decides himself,** as before: a day holds dozens of choices and Gus chose three taps a day.
- **The log keeps both.** The choice is a `mind_choice` like any other, with `call` beside it: who decided, how,
  whether it was what he would have done anyway, and his own sealed answer when it was not. How often the two agree
  is counted from the closed calls, area by area, and shown on his dashboard.
- **He learns from it.** Each call Gus settled differently from his sealed answer is kept for his mind in
  `live/learnt.md` in the private store (the moment, his first thought, what he did; the newest twenty), and his mind
  is given that file after `mind.md` and `examples.md` from his next choice on. It holds only his own days.
- **Leaving it to him is Gus's call.** `left_to_him` in `live/on.json` lists the areas where no call is made any more.
  Nothing puts an area there but Gus's word ("until i decide that they are close enough").

## What counts as a turning point (the pack, `live.*`, all graded)

| Figure | Now | Whose |
|---|---|---|
| Calls a day, at most | 3 | Gus ("three taps a day", 20 December) |
| The wait before his own answer goes through | 3 hours of Gus's clock | The builder's; asked, and left to the builder |
| Least time between calls | 2 hours of the world's clock | A guess |
| Calls of one area a day | 1 | A guess |
| A step's area and weight | asking for work, a letter, pawning, a bet, going beyond the district: 3; a bed, redeeming, arranging to meet, the market call-on: 2; talk, asking the way, a paper: 1 | Guesses |
| Weight needed for a call | 2 | A guess |
| Standing about | an hour or more, between seven in the morning and ten at night, counts as a call (area: waiting) | A guess, from his words on waiting at doors |

The areas are work, money, risk, wider (beyond the district), people and waiting: as near to Twin Lab 1927's twelve as
the world's steps can show. **Not caught:** a choice about his secret, his family or authority shows only in what he
says, and nothing reads his words for it yet. If the world has fallen more than the wait behind Gus's clock (he
answered late, or a step was missed), a turning point goes through without a call, so the day catches up.

## Where everything is

- `lw/live.py`: what a turning point is, when a call is due, the desk that opens and closes calls, the asks put to
  his mind, the tape, the score. No clock, no dice.
- `lw/mind.py`: `run_with_mind(..., desk=)`; `ways` and `told` on the mind and its stand-in.
- `tools/live.py`: the step, Gus's answer, the switch, the board. Its top says what each file under `live/` in the
  private store holds. Nothing of a call is ever written in this repo (trap 55).
- **A day is not saved half-way.** Each step starts from the last whole save and plays the day again from its tape
  (his choices and the words said to him so far), which costs nothing and is the same day to the last event
  (standing rule 6; a test holds it). If the code or pack has changed since the day began and the tape no longer
  plays back, the step runs from a copy of the commit the day began with, so a fix reaches the next day. The copy is put beside
  his store, as the repo is, because that code finds his mind next to itself; a copy in the temporary folder found
  nothing, and the run stopped at 20:09 on 23 December (job 66). A day's tape is what was logged after its save: a choice made at the stroke of
  midnight belongs to the day before, whose save carries it (job 84: day 2 stopped at 00:09 on 2 January 2027
  when such a choice was on its tape too).

## The two scheduled tasks

1. **"Living Worlds: the nightly run"** (`trig_01QfoVTrVbwXnrBemKEy2bVn`; the name is kept because his dashboard finds
   it by name). In his Living Worlds environment, which holds the key; Sonnet 5.5, a fresh session each time, as he
   chose for the nightly run. From 20 December it runs every hour, at seven minutes past, and its command is
   `python tools/live.py step claude-sonnet-5-5 ../living-worlds-gus --push`. It has no connectors, so it cannot reach
   his dashboard: it leaves `live/board.json` in the store, with the calls and a `tally` (how often the two agreed, the
   day being played, and where he is and what he is doing as of that step: `live/now.json`).
2. **"Living Worlds: his calls"** (made 20 December from the project chat). Every hour from 06:27 to 23:27, and at once
   when Gus answers on his dashboard (the page starts it). It has the artifact tools and no key. It carries the board
   to his dashboard (`calls` in the page's store), tells his phone when a new call has landed, carries his answers
   (`replies`) back to the store with `python tools/live.py answer`, and then starts the first task so the world moves
   on at once. Its prompt is below.

So a call reaches Gus within about twenty minutes of the step that found it, and his answer moves the world on within
a few minutes if the page's start goes through, within the hour if it does not.

**The fresh start for go-live** (ledger job 62; Gus, 20 December, 22:20: "Jan 1st is the full launch"). The date is in
`live/on.json`, set with `python tools/live.py fresh STORE --date 2027-01-01 --push`. The first step on 31 December that
finds the rehearsal's last day (30 December, day 19) closed sets the rehearsal aside whole: its days, calls and answers
under `rehearsal/` in the store, its last whole saves on the branch `rehearsal-saves`, and what Gus said of its days under
R01, R02 and so on, so that no day, call or remark of the new run is taken for an old one (a new call is named
`live-d01-1`). The front of his dashboard then says he arrives at six. From six that evening, Gus's time, he arrives at
Charing Cross in a world made new, and New Year's Eve is lived as Gus's own goes. If the rehearsal's last day could not be
closed by six, it is set aside as it stands. **What goes with him:** `mind.md` and nothing of the rehearsal. (As built on 27 December the
moments Gus settled went too, told as things he was asked to picture, with names taken out, `live/pictured.md`. Since job
74, 30 December, none goes: `live.pictured_kept` is 0, the first of the two ways Gus's words offered.) How alike the two
are goes on counting from the rehearsal. His first live diary is there on the morning of
2 January. **A guard with it:** if the whole saves cannot be read, or do not match the days in the store, a step now plays
nothing and says so; before, it would have begun him again from his arrival and written over days Gus has read.

**The exam** (`tools/exam.py`, ledger job 69). If the store asks for one (`live/exam.json`), the hourly step sits it once the
day is played on, since only that environment has the key: the moments Gus settled by a tap, put to each model named, from
`mind.md` alone and again with what he has taught (never the answer to the one being asked). The result is in the
store, `exams/`. It changes nothing: which model plays him is Gus's to choose.

*The first, 27 December* (seven moments, each put three times; $1.33). From his page alone: Sonnet 5.5 took Gus's way 13
times in 21, Sonnet 5.6 11, Opus 5.6 9. With what he has taught: 13, 13 and 14. Chance is 7, and always taking the bolder
way would score 12. So neither newer model knows him better from the page; Opus 5.6 gained most from his answers; all of
them are still a little more careful than he is; and with seven moments none of these gaps is more than chance can give.

**If live calls are switched off** (`python tools/live.py off STORE --push`), the first task plays nothing, and the
old command (`python tools/nightly.py claude-sonnet-5-5 ../living-worlds-gus --push`, once a night) is needed again.

## On his dashboard (one place: Gus, 21:55)

The call sits at the top of his dashboard, above his questions and his diary: a photograph for the kind of place, the
moment, what is in his pocket (with today's money), the three ways, "None of these: say it your way" with Speak where
the app offers it, and when he goes his own way if left. Once closed it leaves the page (Gus, 27 December: "I don't need to see the
earlier moments on the dashboard"; job 67); what came of it is in his diary. Beside it: how often he would have done as Gus did, by area. `docs/dashboard.md` has the store's
shape. Twin Lab 1927 is left as it is; its practice scenes are no longer where the day's three taps go.

## The carrier's prompt

Kept on the task itself. In short: clone both repos; copy `live/board.json` into the dashboard's `calls` (each call
under its id, the tally under `tally`), never touching `replies`; push a notice to his phone for a call not yet
announced; write the board's `tally` to `calls/tally` as it is; for each reply to the call that is open, run `tools/live.py answer ... --push`; then start the first task
and, a few minutes on, carry the board across once more.

## Checked, and not checked

**Checked (20 December):** the tests (`tests/test_live.py`, on the stand-ins): calls are off until switched on; a day
does not begin early; a call keeps his own answer sealed, on the board too; a tap, his own words and an unanswered
call each settle as they should and the log keeps both answers; three a day at most, spread over areas; a day played
in a dozen steps plays back as one day, to the last event and payment; a call his mind cannot put in words goes
through as his own, and words of Gus's that cannot be turned into steps are asked again until the wait runs out. The page with a stand-in store at phone
width: the call, a tap, the answer written and the carrier started, no script errors.

**Not checked:** a step with the real mind (the key is only in his Living Worlds environment): what the three ways
read like, whether the careful and bold ways are really different courses, and what his own words turn into, are all
unseen until the first live day. The two tasks working together. The page's start of the carrier inside claude.ai
(his dashboard's other start, of his answers, has failed before: job 40). What a day costs: each call adds one call
to his mind for the three ways, and one more when Gus answers in his own words.

## 30 December 2026: possible ways, and calls on what is at stake (ledger job 75)

Gus, after the independent review: "Check each option is possible before it reaches me: the bet on day 14 and the room on
day 15 were both refused. Call me on stakes, not on the type of step."

- **Possible.** `live.possible` follows each way's steps against the world as it stands before the call is opened. His
  own way impossible: no call, he tries and learns why. Another way impossible: his mind is asked once more, told why;
  still impossible: no call.
- **Stakes.** `live.weigh` no longer goes by the kind of step. A call is made when the steps would spend a third of his
  purse or more, bet a real share of it, pawn something, miss a turn he has been given, be the first asking of a person
  or the first letter to a place, take him away for a night, or answer someone who has come up to him. Figures: the
  pack's `live.stakes`, guesses. Each call carries its `stake` in a few words.
- Three a day at most and two hours apart still hold. The spread over areas does not.

## 30 December 2026: test days (ledger job 77)

`python tools/trial.py ask STORE ID --days 2 --push` leaves `live/trial.json` in his store; the next hourly step plays
that many days in a world made new, with his real mind and no calls to Gus, and leaves `trials/ID.md` and `ID.json`: the
five numbers Gus set on 30 December, how each is counted, and the diaries' words. Nothing is written to his days.
`python tools/trial.py count STORE` gives the same five for the live days in his store and how many days running all
five have passed. It is not called the launch until that is three.

**The results** (in his store, `trials/`): on 30 December the model in use, Sonnet 5.5, ran two days at 16:18 ($1.88)
and passed all five on neither; Opus 5.6 ran the same days at 18:20 ($4.13), passed all five on its first, and was cut
off part-way through its second when the API account reached its month's limit. One day each: thin. The four further
days on Sonnet 5.5 that Gus chose at 17:08 have not been run: the account refuses until the month turns.

## 30 December 2026: his budget for a month (ledger job 81)

Gus, 30 December, 23:27: "Well I need it to fit into the $100 budget each month". Until then nothing counted what was
spent; the account's own limit was the only stop, and it stopped everything the evening before he was due.

- **His store says what he may spend and who plays him** (`live/on.json`, under `budget`):
  `python tools/budget.py set STORE --usd 100 --first claude-opus-5-6 --then claude-sonnet-5-5 --push`. Both models
  must have a price in the pack. With no budget set, the model the step was started with plays him, as before.
- **Everything spent is written down as it is spent** (`live/spend.jsonl`, one line a step: when, on what, how much,
  which model): a day's steps from what its tape gained, its diary and note when it closes, test days and exams when
  they run. A fresh start leaves the record where it is.
- **Each step asks which model may play him** (`tools/budget.py` `plan`; the pack's `live.budget`, guesses). A tenth of
  the month is kept back for test days and exams and as room for a day that runs over. Each day's share is what is left
  of the rest, divided by the days left in the month. The first model plays him while the day has not used its share;
  the cheaper one plays out a day that has, so he is never stopped for a dear day; a dear day makes the later shares
  smaller. Once the month has spent all but a fiftieth nothing is played, and his dashboard says so. A month is the
  API's: it turns at midnight UTC.
- **Test days and exams are paid from the part kept back**, never spend more than is left of it, and wait in his store
  if less than fifty cents is left. A test day with no model named is played by the model that plays him.
- **When his mind is refused** (the account's limit, no credit) his dashboard says "stopped: the account that pays for
  his mind has refused, so he waits" in place of what he is doing. The step changes nothing else, and the first step
  that is not refused plays on from where he stood: at the fresh start, from his arrival.
- `python tools/budget.py show STORE` says where the month stands.

**Not counted:** a reply of his mind that could not be read (paid for, left off the tape); the diary of a day closed by
a step that ran the day's own older code. Both are cents. **Not seen:** anything else spent on the same account. On
30 December the store accounted for about $20 of a month the account called spent (`docs/FOR_GUS.md`).

**Checked:** six tests (`tests/test_budget.py`): the shares and the change of model, the month's end and the new month,
the kept-back part, that only a priced model can be set, the step choosing the model and writing down each step's
spending once, and a refused mind at his arrival leaving the store clean until the step that plays his evening late;
the bars. **Checked since (1 January, 00:09):** the first real step with the budget set played his first evening with
Opus 5.6 and wrote one line of what it spent ($0.26 against a day's share of $2.90). **Not checked:** whether a day on Opus 5.6 keeps inside its share (its first test day cost about $2.60 against a share
of $2.90, and his days grow dearer as he has more to remember).
