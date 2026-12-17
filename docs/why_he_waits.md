# Why 1927 Gus waits at doors (ledger job 45)

Gus, 15 December 2026: the Gus in the world "just isn't right ... acting like too much of a wimp ... just a 1927
person without money". Gus, 17 December, 22:13, in the Twin Lab chat: act on finding and fixing what teaches him to
wait. This page is the audit, from the code and from days 1 to 6 as run. It says what is fixed and what is queued.

## What the days show

- Days 4 to 6: most of each day spent waiting for a keeper who never came out (the yard door at the Strand dining
  rooms; Girling's back door; the Hotel Cecil's "ask for Mr Pike"). Asked again and again, he was told the same.
- Every one of the six diaries has him telling himself not to get ahead of himself, as a reason to hold back
  (trap 77).
- No day has him use what he knows is coming, sell or pawn anything, bet, read a paper, write to anyone of standing
  after day 3, or go beyond the few streets around him except to sleep.

## Causes, in the order they weigh (my reading of the code; not measured)

1. **His weakness read as a warning.** `mind.md` asked him to play his weakness; the mind took it as a caution and
   repeated it nightly. *Fixed 17 December* (A7, A8, his yes 22:12): it shows only after a run of real wins, only in
   what he does, and is never a reason to hold back.
2. **The one who hires is out of reach.** Asking anyone but the keeper gets "not my say", and the keeper in the back
   at his book was reported as "not in", while 1927 Gus cannot tell which man in the room is the keeper (people he
   does not know are shown as "a man"). So asking again and waiting were the only moves. *Fixed (job 45)*: the one
   asked may fetch the keeper if he is about the place (`hire.fetched`, a guess, both sides in its note), and he then
   answers as if asked; fetched or not, the answer says so plainly, and a fetched keeper becomes known to him.
3. **Nothing to do with an edge.** The intents are move, eat, drink, work, sleep, idle, the market call-on, ask for
   work, talk, take a bed, attend, arrange and go beyond. There is no way to buy and read a newspaper, sell or pawn
   something, place a bet, write and post a letter, or call at an office to see someone. A man whose strength is
   ideas and an edge has only a kitchen to ask at. *Fixed (job 47, 17 December; `docs/edge.md`)*: a paper, a
   letter, the pawnbroker, a bet, and offices, the BBC, a press and the big shops to ask at.
4. **A world six minutes wide.** He is shown only places within a six-minute walk (`nearby`, twenty at most), so the
   newspapers, film companies, offices and markets a little further off never come into his head. *Fixed (job 48)*: landmarks shown at any
   distance, and he can ask the way to anything and knows it afterwards.
5. **Waiting is a cheap move.** `idle` with a reason is always there, and with little else open it wins. This should
   ease once 2 to 4 are in; no rule should push him either way (standing rule 3).
6. **Words that only deflect.** Before job 35 the author was told nobody may offer work, so everyone pointed at
   someone else. Job 35 (17 December) has the referee decide; days 1 to 6 ran before it.

## What both sides look like (standing rule 10)

Fetching the keeper lets go right: a hearing from the one who decides, taken on, known to the keeper next time. It
lets go wrong: half the time the keeper is too busy and he is told so; fetched, the keeper may still say no, and asking
again still counts against him (`hire.asked_again`).
