# The character engine: options put to Gus (4 December 2026)

Gus, 4 December, 06:33: "we're starting to get to the place where we need to work out how we get the NPC's to
behave like they have agency. For instance, the fact no-one is late for work on New Years day is not realistic.
Likelihood is that people would be hungover for example. I want you to really think about how we can build this
character engine. Dont just go with the first thing you come up with, this is a key part of the project so it's
vital we get it right. Give me some options and we'll decide"

This page sets out what a person was in the engine on the morning of 4 December, what agency would need, the
options, what I would choose and why, and what Gus had to decide. Where a line is my judgement and not something
measured or read, it says so. **Section 0 says what Gus decided and what has been built since.**

## 0. Decisions, and what is built

**Gus, 4 December, 20:16**, answering the five questions of section 8: "1. Go with the staged route you suggested
2. Cast and author 3. Yes 4. Agree 5. Yes bring forwards". **And at 20:29:** "When stage one is saved, carry
straight on. Give everyone traits and competing wants, then households, then plans and promises they try to keep.
Test and save after each."

So: the staged route; a language model for a cast, and as author; the real people the directory names get an
invented character like anyone else; the bar "nobody is late" is retired for the bars of section 6; households come
forward. **One reading of mine:** I have taken "author" as the middle course of option F (dice draw the skeleton
from graded proportions, the model writes the words around it for people who need them). If Gus meant the model to
write every person outright, that is a different build; neither is started.

**The order of work** (Gus's, 20:29): (1) bodies that fail; (2) traits and competing wants; (3) households;
(4) plans and promises; then the first mind and the author.

| Stage | Standing |
|---|---|
| 1. Bodies that fail | **Built and saved 4 December** (below). |
| 2. Traits and competing wants | **Built and saved 4 December** (below), with both sides of standing rule 10. |
| 3. Households | **Built and saved 4 December** (below). The others in a household are counted, not simulated. |
| 4. Plans and promises | **Built and saved 4 December** (below). Longer aims (saving for something, a better place) are not built. |

**Still to come, in Gus's order of 20:16:** the first mind for a cast, and the author. Neither is started.

**Star signs (job 16, built 17 December):** a person's birthday and sign shift the shares their seven leanings are
drawn against when they are made; nothing else. `docs/star_signs_built.md`. From day 10 the running world has them
too: a save made before them takes them when it is picked up, once (job 53).

### Stage one as built

- **Drink tells and wears off.** Each pint counts once it is drunk and wears off at 0.4 of a pint an hour.
- **A morning can go wrong.** When a person means to get up, the referee throws seeded dice once. The chance of
  sleeping through is 1 in 200 for someone rested and sober, and rises with each pint still telling and with each
  point of tiredness left. Most sleep on a short while (15 to 150 minutes, leaning short). With two and a half
  pints still telling, a person may be too ill to get up for four to seven hours. The mind has no say in any of it.
- **Every lateness has its cause.** A late arrival carries the morning that caused it: why, by how long, the drink
  and the tiredness. A late arrival with no cause is an engine fault, and the thirty-day check fails on it.
- **A person remembers.** The last twelve notable things that happened to them are kept in their own record, each
  one an event the referee logged. A mind is told its own and nobody else's, and how the drink is telling on it.
- **Thirteen figures, all in the pack** (`body.`, `record.`), all graded as modelling choices under a new source,
  `character-engine`. None has a source: how often people overslept or stayed away in 1927 is not known.

**What the run showed when stage one was saved** (seed 1927, thirty days; stage two has since changed the figures): 778 times someone sleeps through, 217 late arrivals, every one
with its cause, nobody missing a whole shift. **On 1 January 95 people sleep through and 37 are late for work**,
against 16 to 35 sleeping through and 0 to 16 late on other days. Of the 95, 71 are short of sleep after the night
out, 3 have drink still telling, and 23 have no reason but chance.

**What it does not yet show, plainly:** it is tiredness, not drink, that makes New Year's morning. Nobody in the
engine drinks more than three or four pints, which is not a hangover. Heavy nights need people who are fond of
drink and friends who say "one more", and that is stage two. Who is late is still luck: everyone wants the same
things.

### Stage two as built: traits and competing wants

- **Seven lasting leanings**, each low, middling or high, drawn once for every person by seeded dice from shares in
  the pack: steady, sociable, fond of drink, careful with money, devout, home-loving, neighbourly. The shares are
  the same for men and women, young and old, and every trade, which is certainly wrong and is in the queue.
- **Three wants that rise and ease:** company, a change, a drink. They build through the waking day (faster for
  the sociable and for those fond of drink) and ease in a pub, a church or a crowd.
- **An evening is weighed, not thrown for.** The pull of the pub (the wants, the day of the week, a friend asking,
  a night such as New Year's Eve) against what holds a person back (a thin purse, an early start, devoutness, being
  a woman in 1927) and the pull of home (more for the home-loving, more when tired). Dice then choose, favouring
  the stronger. Every visit logs its two main reasons.
- **Friends ask, and friends keep you there.** Someone going for a drink asks along the people they know who are
  with them. In the pub, one more is weighed again at the bottom of each glass.
- **Lateness costs.** Pay is docked by the quarter-hour, and for a fortnight afterwards the person is on their guard.

**Standing rule 10 (Gus, 4 December, 20:50 and 21:02): realism covers both sides.** What stage two lets go wrong
and what it lets go right:

| | Can go wrong | Can go right |
|---|---|---|
| At work | Sleeping through and being late, more for the least steady and after a heavy night; pay docked. | The steady are seldom late. Four weeks running without lateness may earn a rise: 40 people got one on 28 January, 22 of them among the steadiest. |
| At home | Rent unpaid; a meal gone without. | The careful put money by each payday (the most careful have a middle figure of 16s 5½d saved after four weeks, the least careful nothing) and draw on it for the rent or a meal. |
| Among friends | One more because friends are there: about one evening in fifteen runs to five pints or more. A loan not yet paid back (2 at the end of the month). | A friend's asking brings company (1,669 evenings began that way). Someone short of a meal is lent the price of one by a person they know, 95 times in the month, and 90 of those were paid back when money next came in. |

On most days nothing much happens to most people: 870 mornings go wrong in thirty days among 4,325 people.

**What the run showed when stage two was saved** (seed 1927, thirty days; households have since changed the figures). About 550 people are in a pub on an average evening (about 950 on
a Friday, 370 on a Monday); it was about 630 before character, and the weights were set to land near that, which
was itself a guess. Men who are neither sociable nor fond of drink spend 0.4 evenings a week in a pub; men who are
both, 1.8. Women, 0.45 against men's 1.2. The least steady men are late 12 times per 100 in the month, the
steadiest 2.4. **New Year's morning: 100 sleep through and 49 are late; 25 have drink still telling on them, 73
are short of sleep, 9 are too ill to get up.** On 31 December 131 people had five pints or more. Meals gone
without fell from 55 a day to 48.

**Bars** (all in the thirty-day check): a person's second week is more like their own first than a stranger's
(0.43 evenings' difference against 0.65); people differ for reasons that are theirs (1.74 evenings a week against
0.42); society holds over the month; every lateness has a cause; same seed, same history.

**How rule 10 was checked:** by the table above, each cell counted from the run, and by tests of both sides
(lateness docked; a rise earned by good weeks and not after a late one; savings by carefulness; a meal lent by
someone who knows the borrower and could spare it, and paid back).

**Not built, and queued:** nobody is sacked, however often late; nobody turns up early or works harder than
another (getting on is only the absence of lateness); the unemployed cannot save, having no payday; a loan is
always paid back when money comes (whether a person keeps their word belongs to stage four).

### Stage three as built: households

- **Everyone has a household**, drawn by seeded dice of its own. Whether a person is single, married or widowed
  follows their age and sex by the 1921 census of England and Wales (Table 39); the number of children at home
  follows the parent's age (Table 71). For working women the census gives all women, so the shares are weighted by
  my guess at how many of each kind worked. The single live in at work, with their parents, or in lodgings.
  1,883 men are married; 386 women are married and 126 widowed; 1,697 people have children at home.
- **Where the directory prints "Mrs" or "Miss"** before a real person's name it is kept: 22 are single, and 92 are
  married or widowed, the dice choosing which, since the directory does not say. Everything else about a real
  person's household is invented, like their character, and the page says so.
- **The others are counted, not simulated.** A wife at home, the children and the parents do not walk the streets,
  shop or speak. What the household changes is the person.
- **Payday.** The old stand-in (a flat share of every wage leaving the purse) is gone. Someone with others to keep
  hands over a share of what is spare, more if home-loving, and it is set against what the household needs (10s
  for a wife, 4s 6d a child, and for those beyond the district 12s rent and 5s for their own food: guesses). The
  single pay board to their mother or their lodgings, or send something home.
- **Getting up.** Someone with a wife, a mother or the household of the house to get them up sleeps through less.
- **Evenings.** A family is something to go home to, more for the home-loving; someone alone in lodgings has less
  to stay in for.

**Standing rule 10: what households let go wrong and what they let go right.**

| | Can go wrong | Can go right |
|---|---|---|
| At home | The housekeeping falls short of what the family needs: 228 households of 2,338 every payday, the low-paid with children. Those who are not home-loving keep their pocket money while it does (452 short weeks among 481 such family men in four paydays). | 2,110 households are kept in full every payday. **Family first:** 174 people a week give up pocket money to make the housekeeping up to what the family needs. All of them are middling or high in home-lovingness; the least home-loving never do. |
| At work | Someone on their own sleeps through 21 times per 100 in the month. | Someone with a wife, a mother or the house to get them up, 11 times. Lateness in the district fell from 289 to 223 in the month. |
| Among friends | Single men in lodgings spend 1.6 evenings a week in a pub and have the money for it. | Family men spend 1.0; the most home-loving of them 0.5, at home. |

**How rule 10 was checked:** each cell counted from the thirty-day run, and tests of both sides (who makes the
housekeeping up and who lets it fall short; who sleeps through; who spends evenings in the pub).

**What is not built, and queued:** wives, children and parents as people (so shops still have no customers and
nobody is at home when the wage-earner is out); anything happening to a family (a birth, an illness, a death); a
real budget (the need is four guessed figures; the Households and welfare loop was to check a family's budget
against a real one of 1926); marriages between people who are both in the simulation; kin who live apart. The
single keep far more of their wage than they did under the stand-in and have little to spend it on, so their
purses grow: that is a gap in what there is to buy, not a finding.

### Stage four as built: plans and promises

- **A week has a shape.** About one person in seven (622) has a standing evening each week with a friend at a pub,
  drawn by seeded dice for people in work who know each other and are both free that evening.
- **Friends make arrangements.** Leaving a pub where a friend is drinking, a person may fix another evening with
  them. They ask; the referee's dice, on the friend's own sociability and regard, say whether the friend agrees.
  An outside mind can ask in the same way, and what is agreed becomes a plan the engine carries out (the bar set
  for the phone line on 2 December; tested).
- **A person tries to keep a promise.** When it is time to set out, their steadiness and their regard for the
  friend are weighed against tiredness, an early start and a thin purse, and the dice choose, favouring the
  stronger. **Work comes first:** nobody leaves a shift or is made late for one by a promise.
- **Regard.** What one person thinks of another starts middling. A kept word raises it; a friend left waiting, or
  a loan put off, lowers it. Regard tells on who is asked along, who is lent to and who will agree to meet again.
- **A debt is a promise.** Whether a loan is paid back when money comes in now depends on steadiness.

**Standing rule 10: what promises let go wrong and what they let go right** (thirty days, seed 1927).

| | Can go wrong | Can go right |
|---|---|---|
| Among friends | A word broken 346 times: too tired (145), short of money (82), could not get away (60), without the price of a drink (38), an early start (21). A friend left waiting 317 times, who thinks the less of them for it. | A person turned up as promised 3,821 times, and 3,504 of those met the friend as arranged. The steadiest keep 96 promises in 100, the least steady 83. 799 new arrangements were made over a glass. |
| At home and with neighbours | A loan that could have been paid was put off 34 times, and the lender thinks the less of the borrower. | A loan was paid back 118 times, and the lender thinks the more of them. |
| At work | Nothing new: a promise never makes anyone late (the thirty-day check caught 22 such cases while this was being built, and the rule that work comes first was added because of it). | Nothing new. Getting on is still only the absence of lateness. |

**The whole engine after four stages** (seed 1927, thirty days). About 590 people are in a pub on an average
evening (it was about 630 before any of this, at a flat chance). 689 mornings go wrong and 255 people arrive
late, each with its cause; 63 times someone is too ill to get up. **New Year's morning: 75 sleep through, 9 more
are too ill to get up, and 40 are late; 23 have drink still telling on them and 56 are short of sleep.** 54
people earn a rise on 28 January. Meals gone without: 49 a day, against 55 before.

**How rule 10 was checked:** each cell counted from the thirty-day run, and tests of both sides (a promise kept
and a promise broken, with its reason; a friend left waiting thinks the less of the one who did not come; a loan
put off costs regard; what is arranged is carried out).

**Not built, and queued:** longer aims (saving for something, looking for a better place); a day planned in the
morning beyond the promises due that day; promises to family (home for Sunday dinner), since nobody is at home to
be let down; arrangements anywhere but a pub; two outside minds arranging with each other (the second would have
to be asked, not thrown for); forgiveness (regard only moves by kept and broken words).

## 1. What a person is today (measured 4 December, seed 1927)

| | Today | How I know |
|---|---|---|
| What makes two people differ | Job, shift, home, wage, rent, age, sex, a local pub, churchgoer yes or no, a usual getting-up time. Two barmen on one shift differ in nothing else. | The person record, `lw/agents.py`. |
| What a person feels | Hunger and tiredness. Nothing else. | The same. |
| What yesterday leaves behind | Money in the purse and rent owed. No memory of anything. | The same; the day's notes are wiped at midnight. |
| How free time is chosen | A flat chance, the same for everybody, by day of the week. | `lw/brain.py`, section 5. |
| Why nobody is ever late | A person works back from the start of the shift to a getting-up time, and the engine wakes them on that minute, every time. Lateness cannot happen. | `lw/brain.py`, lines 81 to 90. |
| What drink does | It costs money and time. It changes nothing else. On the evening of 31 December 1,063 people had a drink: 238 had one pint, 455 two, 370 three, nobody more. | `lw/engine.py`, line 275; counted from the event log. |
| Who a person knows | Everyone has a circle (middle value seven people). It is never consulted when deciding anything. | Counted; searched `lw/brain.py` and `lw/engine.py`. |
| How often a person decides | About eleven times a day: 46,868 decisions a day across the 4,325. | Counted over days 0 to 6. |

## 2. What agency needs (my framing, not a source)

1. **Differences that last.** Two people in the same spot choose differently, for reasons that are theirs.
2. **Yesterday matters today.** A late night, a warning from the foreman, a quarrel, a win: each changes what comes next.
3. **Wants that pull against each other.** One more with the lads against the early shift. Without a conflict there is nothing to choose.
4. **Stakes.** The world and other people answer back: docked pay, a cold shoulder, a sore head.

Today's engine has none of the four. Each option below is judged by how many it supplies.

## 3. There are two decisions, not one

### Decision 1. How deep does the coded character go?

**A. Bodies that fail.** Keep today's routine. Add what the body carries overnight (drink taken, short sleep,
being poorly) and let the engine make mornings go wrong by seeded dice weighted on it: sleeping through, a slow
start, staying away.
*New Year's morning:* some of the 1,063 who drank and the 902 who were out past midnight are late, and the log
says why. *Supplies:* part of 2 and 4. *Size:* small, one long run. *Weakness:* it is not agency. Everyone still
wants the same things, so who is late is luck. I would treat it as the first rung of B, not as a place to stop.

**B. A character sheet and competing wants.** Each person gets half a dozen lasting leanings (say: steady,
sociable, fond of drink, careful with money, devout, home-loving) and a few wants that rise and fall (company,
amusement, rest, drink, duty, worry about money). When free, each thing they could do is scored against their own
wants and leanings, and seeded dice choose, favouring the best. A friend asking counts, so the circle of
acquaintance starts to matter. Bodies fail as in A. Every choice logs its two or three main reasons.
*New Year's morning:* who was out, how much they drank and whether they got in now follow from who they are. The
steady man with a sore head clocks in. The easy-going one whose mates kept him out does not, is warned, and is
more careful the next Friday.
*Supplies:* 1, 2, 3 and most of 4. *Size:* medium, perhaps three or four long runs (my estimate). The thirty-day
check might take minutes where it takes 40 seconds (my estimate). *Weaknesses:* people live in the moment, with no
plans and no promises. It brings thirty to fifty new numbers (how common each leaning is, how much each want
weighs), every one a stand-in until a source replaces it. It needs tuning, and a new kind of check that society
does not drift somewhere silly over a month (everyone sacked, everyone drunk). This is the family of method that
life-simulation games use (general knowledge).

**C. Habits, promises and aims, on top of B.** People keep a week (the club on Tuesday, the pictures on
Saturday, mother's on Sunday), make arrangements with each other (meet at the Lamb at eight) and hold a few longer
aims (clear the arrears, save for a suit, find a better place). The day is planned in the morning and planned
again when something gets in the way. Breaking an arrangement costs standing with that person.
*New Year's morning:* he is late, is docked for it, and still turns up at his sister's as promised.
*Supplies:* all four, and it is the only option in which two people act together. *Size:* large. *Weaknesses:*
the most to build; and most promises and duties in 1927 were to family, which the simulation does not have yet,
so much of it should wait for households. **One slice cannot wait:** keeping a promise. The phone-line bar
already says that anything Gus's character agrees to becomes a plan the engine carries out, and a person with a
mind will want to make arrangements with people who have none.

### Decision 2. Where does a language model come in?

**None.** Everything in code. Cheapest and wholly repeatable, but nobody can hold a conversation, which the plan
for minds needs.

**D. A cast with minds, a crowd without.** A few people (Gus's character first, then those he deals with) have a
language model choosing their intentions for the day and speaking for them; code carries out the routine. Everyone
else runs on A, B or C. Anyone can be given a mind at the moment a minded person speaks to them, because the model
is handed that person's own sheet, state and diary, the diary written from the event log. This is the Minds loop
already in the plan. What it asks of the character engine: **one person record that both kinds of mind read and
write.** It also needs every reply recorded so that a run can be played again (standing rule 6 would then read
"same seed and same recorded replies, same history"), and a guard against the model's modern knowledge and manners
(standing rule 4). A cast of twenty deciding 20 to 100 times a day is 400 to 2,000 calls a day (my estimate).

**E. A language model for everybody.** Possible in 2026, and I would not do it. (i) *Scale:* 46,868 decisions a
day, and one request is already 4,829 characters before any personality or memory is added: somewhere between 55
and 100 million tokens for each simulated day (my estimate from those two measured figures). (ii) The thirty-day
check, which now takes 40 seconds and has caught every engine fault so far, would need 1.4 million calls. (iii) A
run could no longer be repeated from its seed. (iv) Nothing would make the population behave like 1927 and not like
2026. For reference: Stanford's town of 25 such characters in 2023 took thousands of dollars and several days for
two simulated days (the paper's own statement, found by search on 4 December; prices have fallen since and I have
not checked by how much). A 2025 system, AgentSociety, ran over ten thousand such agents; a 2026 survey says it
needed distributed computing and stricter control of what the agents may do (search results; the papers were not
read).

**F. A language model writes each person once; code plays them.** One call per person writes a sheet, a week of
habits, a few aims and a short life, kept in the pack and marked invented. *For:* far more variety than dice
give, at a one-off cost of 4,325 calls; a ready briefing if the person later gets a mind. *Against:* the model,
not a source, would then decide what share of the district are drinkers or chapel-goers, and nothing says its mix
is right (my judgement: such models favour colourful people); it invites modern attitudes; and it attaches a lot
of invented detail to the real people the directory names. *A middle course:* dice draw the skeleton from
proportions in the pack, each graded; the model writes the words around that skeleton, and only for someone who
needs them (a cast member, or a person Gus opens on the page).

## 4. Considered and set aside

- **People as statistics.** Draw each person's day from tables of what people of their kind did at each hour.
  It would be the easiest to defend on evidence, and it gives no reasons: a man is late because a table said so.
  That is the opposite of what was asked. The tables are still wanted, as the yardstick for B (section 7).
- **Written incidents** (a row with the landlord, a child taken ill) dealt out by dice. Useful later as things
  that happen to people; as the engine itself it comes close to staging scenes, which standing rule 2 forbids.

## 5. What I would choose, and why (Gus decides)

**B as the base, reached through A, with the promise-keeping slice of C early; D for the cast on the same person
record; F only in its middle course; not E.**

- A alone gives lateness and not agency.
- C first would build plans for people who have no families.
- B is the least that supplies all four things in section 2, runs for all 4,325, and stays repeatable and cheap
  enough to keep the thirty-day check.
- What Gus's character will actually meet is a person's record (who they are, what happened to them, whom they
  know), more than the method that picked their evening. So the record is the thing to get right first, and it is
  the same under B, C and D.

In order: (1) the person record and what the body carries overnight (A); (2) leanings, wants, friends asking, and
consequences at work (B); (3) promises; (4) the first mind (D); (5) habits and aims with households (C).

## 6. Bars I would propose

"Late for work: 0" has done its job (it caught four engine faults) and would be retired. In its place:

1. **Cause.** Every lateness, absence or missed meal has a cause in the log that a diary can state.
2. **Difference.** Two people with the same job and shift do not live the same week.
3. **Sameness.** One person's second week is more like their own first week than like a stranger's.
4. **Society holds.** Thirty days without drifting somewhere silly.
5. **The yardstick.** For named hours, the numbers in pubs, at shows, in church and out of doors agree with a
   sourced figure or description (the bar already proposed for this loop).
6. **Same seed, same history**, as now.

## 7. What is not known

- **How often people were late or stayed away in 1927**, on New Year's morning or any other. I have no source.
  My inference, from general knowledge only: with work scarce and no protection, the penalties were sharp, so it
  was uncommon but not nil. The rate would be a guess in the pack until a source is found.
- **What the leanings should be and how common each was.** The obvious yardstick is the New Survey of London Life
  and Labour, volume 9, "Life and Leisure" (1935; its existence and subject confirmed by search on 4 December).
  Not read. Its fieldwork is a few years after 1927.
- **How long each option takes to build.** The sizes above are estimates.

## 8. For Gus to decide

1. **Depth:** A, B or C; or the staged route in section 5.
2. **The language model:** the cast only (D); as an author too (F, or its middle course); or everybody (E).
3. **Real people.** Do the people the directory names get an invented character like anyone else, including an
   unflattering one (a real licensee drawn by the dice as fond of drink)? Or a plainer sheet? It would be marked
   invented either way.
4. **Retiring "nobody is late"** for the bars in section 6.
5. **Households:** whether to bring them forward, since a person without a household is half a character.
