# Star signs as built (ledger job 16)

Gus's idea of 9 December 2026: every person in the world gets a birthday, and with it a sign, and the sign nudges who
they turn out to be. Built 17 December, at his word ("then do star signs"). The code is in `lw/character.py`; the
figures in the pack under `sign.`; the tests in `tests/test_signs.py`. The twelve cards, with each sign's good and
bad sides at work, at home and among friends, are in `docs/star_signs.md`.

## What Gus settled

- A real birthday where one is known; everyone else by dice (9 December).
- A sign leans the dice and never decides: "it's not impossible to get a shy Leo" (10 December).
- Both ends of the coin for every sign (10 December; standing rule 10).
- The size as proposed, and the signs may move the district's shares (13 December). Build before go-live (14 December).

## What is built

1. **A birthday for everyone who lives or works in the district,** drawn by dice of its own from the seed, any day
   of an ordinary year as likely as another (29 February is never drawn; that births were evenly spread through the
   year is a guess). A real birthday goes in the pack under `sign.known_birthdays` with its source; none is known
   yet of anyone the directory names. Visitors for an occasion have none.
2. **The sign that birthday falls under,** by the usual fixed dates (`sign.dates`).
3. **The sign shifts the odds of the seven leanings when the person is made** (`sign.leanings`, `sign.size`): where
   a sign pushes a leaning up, "high" is half as likely again and "low" a third less likely; down, the reverse.
   The dice are the ones that were thrown before; only what they are read against moves. It plays no part in what
   anyone chooses of an evening, except through the leanings it helped set.
4. **People turn a year older on their birthday,** and remember it. Whoever writes their words is told their
   birthday (not their sign: newspaper horoscopes came later, so in 1927 almost nobody knew theirs; a builder's
   note, not checked).

| Leaning | Up in | Down in |
|---|---|---|
| Steady | Taurus, Virgo, Scorpio, Capricorn | Aries, Gemini, Libra, Aquarius, Pisces |
| Sociable | Aries, Gemini, Leo, Libra, Sagittarius | Cancer, Virgo, Scorpio, Capricorn |
| Fond of drink | Taurus, Scorpio, Sagittarius, Pisces | Virgo, Capricorn |
| Careful with money | Taurus, Virgo, Scorpio, Capricorn | Leo, Sagittarius, Pisces |
| Devout | Sagittarius, Capricorn, Pisces | Gemini, Aquarius |
| Home-loving | Taurus, Cancer, Virgo | Aries, Gemini, Sagittarius, Aquarius |
| Neighbourly | Cancer, Leo, Virgo, Libra, Aquarius, Pisces | Aries, Scorpio, Capricorn |

## What it did to the district (measured 17 December, seed as the soak's)

Share of people low, middling and high, before the signs (the pack's shares) and after:

| Leaning | Before | After |
|---|---|---|
| Sociable | 25 / 50 / 25 | 25 / 46 / 29 |
| Fond of drink | 35 / 45 / 20 | 34 / 42 / 24 |
| Neighbourly | 25 / 50 / 25 | 23 / 47 / 30 |
| Careful with money | 25 / 50 / 25 | 25 / 48 / 27 |
| Steady | 20 / 55 / 25 | 21 / 52 / 27 |
| Home-loving | 25 / 50 / 25 | 27 / 49 / 24 |

So the district is a little more sociable, neighbourly and fond of drink than the pack's shares say, as Gus allowed. In the
first fortnight, nights of five pints or more went from under one in ten of the nights anyone drank to 10.1%; the
test that holds heavy nights to be the exception now allows up to 12%.

## What it rests on, and what it does not do

- The traits are the ones popular astrology gives each sign, from general knowledge, graded `unverified`. There is no
  evidence that birth month shapes character: this is a layer Gus chose, not a finding.
- **A world already running takes them when it is picked up (job 53, 20 December).** A save made before the signs
  gives each person the birthday and sign a world made today gives them, and reads their leanings again with the
  sign's shift, once; wants are kept. Until 20 December this page said the running world kept its people as made;
  Gus: "Star sign stuff should be running now" (trap 82). From day 10 the world he reads about has them.
- 1927 Gus has no sign from the dice: his character is his own mind's. His own birthday and age are his answers, in
  the pack (`arrival.birthday`, `arrival.age`), and his mind knows them, but not the year he was born (jobs 36 and 63).
- The rest of each card (how a sign shows at work, at home, among friends) is not simulated. It could be given to
  whoever writes a person's words; Gus has not asked for that.
