# Who is serving, and meals in working hours

Built 6 December 2026, as the first job in the ledger. Gus, that day at 18:34: "start on the two faults as the
first job in the ledger. Add a bar that sees an open shop or pub with nobody serving. Make the fix work both ways,
as rule 10 asks."

## 1. The two faults

Found by the reviewers of 4 December (`docs/gus_feedback.md`, section 5) and measured again before this work, over
the first week of January (`python tools/helpers/measure_serving.py`, which looks every five minutes):

| | Before | After |
|---|---|---|
| Open shops with nobody serving, of every time one was looked at | 6.7 in 100; at worst 844 of the 884 at once | never |
| Open pubs with nobody serving | 4.7 in 100; at worst 219 of the 220 at once | never |
| Meals eaten at the two invented coffee stalls | 16,666 in the week, a quarter of all meals | see the status page |
| The directory's own eating places with a customer who does not work there, on a weekday | 5 to 27 of 247 | see the status page |

**Why it happened.** Everyone at work was asked what to do next at the same minutes (four hours into the shift,
then four hours on), everyone was equally hungry, and everyone chose the cheapest place first, of which there were
two. Nothing told anyone that a shop needs somebody in it.

## 2. What was built

**The engine knows who is serving.** A person is serving when they are at their own place of work and working,
or eating at their post. The engine keeps a count for every place with staff of its own. When an open place has
nobody serving, the spell is written to the log when it ends (`unattended`), with how long and why:

- **left their post**: someone who had come in for the shift is not serving. This is the fault.
- **late or absent**: those due have not come in. Each of them has a cause of their own in the log (slept
  through, laid up), which the lateness bar already holds them to. The shop simply opened late.
- **nobody due**: no one of the staff has a shift at that hour. The rota and the opening hours disagree.

**The referee's rule.** The last one serving at an open place may work on, or eat at their post. If any mind asks
for anything else (to walk off, to sit down in the back, to stand idle) the referee refuses and the log says so
(`kept_at_post`). Walking out for good is not modelled, because nobody can yet be sacked for it.

**A customer needs someone to serve them.** Nobody is sold a meal or a pint in a place with staff of its own
where none of them is serving (`nobody_serving`), and nobody is seated where every seat is taken (`found_full`).
Someone who finds a place full gives it a miss for a week, and if they are out from work goes on to the next
place while there is time to be back.

**When people stop to eat.**

- *In shops*, by the Shops Act: dinner between 11.30 and 2.30 and tea between 4 and 7. Each person has a time of
  their own inside those hours, drawn by seeded dice for each day. This is the only part that rests on a source,
  and it was read at second hand (the source's note says how).
- *Everywhere else*, by hunger, and how hungry a person lets themselves get differs from person to person and
  day to day. Before, it was one figure for everybody.
- If the only others who could mind the place are out at their own meal, a person works on and looks again in a
  quarter of an hour (`waited_for_cover`). If there is nobody else at all, they eat at their post
  (`ate_at_post`).

**Where they eat.** Where the house feeds its staff, there, as before. Otherwise either what they brought from
home (likelier for the careful, and for those with someone at home to put it up; it costs what a meal at home
costs) or out. Someone eating out weighs the walk, the price, their own liking for each place (which does not
change, so a person has a usual place) and whether someone they know is eating there now. Tea in a shop is taken
on the premises.

**Going home to eat.** Someone hungry and away from home whose evening is their own goes home to eat, unless they
are too hungry to wait. This was added because dinner at a sensible hour left shop people hungry again at seven,
and without it they bought a second meal out every evening before going home.

## 3. Both ways (standing rule 10)

Everything below comes from the same rules and seeded dice. Nothing is staged. The counts are on the status page.

| | What it lets go wrong | What it lets go right |
|---|---|---|
| **At work** | A dinner that waits because a workmate is out. A counter kept alone when a workmate is late or ill, with dinner eaten standing at it. A shop that opens late because both its people were late. | Workmates cover for each other, so an open shop or pub is never left. The directory's own dining rooms have customers, which is their keepers' living. |
| **At home** | Nobody at home to put up a dinner, so it is bought out and costs twice as much. | A dinner carried from home; the careful do it oftener and keep the difference. Supper at home, already paid for, and not a second meal bought out. |
| **Among friends** | The place a friend eats at is dearer or further than the one a person would choose alone. A usual place found full. | A meal eaten where someone they know is eating: it eases the want of company a little. |

**Not built, and queued:** the sack for walking out; a shop shutting for the dinner hour; a meal stood to a
friend; credit at a dining room.

## 4. The bar

In the thirty-day soak (`serving` in `reports/soak_30_days.json`; `serving_bar` in `lw/measures.py`): **no shop
or pub is left with nobody serving**, meaning no spell whose reason is "left their post" or "nobody due". A shop
or pub that opened late because its people were late or absent is counted and reported, not failed.

A test makes two people stand idle in an open shop and checks that the bar then fails, so the bar is known to
see what it is for.

**What the bar does not cover.** It is held for shops and pubs, as Gus asked. The engine sees every kind of place,
and the soak reports the rest: dining rooms above all, which stand open with nobody due for a large part of every
day, because every keeper works the early shift only, the cook and the waitress each draw early or late by
chance, and nobody at all is due on a Sunday. The Corner Houses on a Saturday afternoon are the same fault. That
is a job of its own (rotas), on the ledger and on the page of what waits for Gus.

## 5. What rests on what

| Thing | Standing |
|---|---|
| Dinner between 11.30 and 2.30 and tea between 4 and 7, in shops | **Approximate.** The Shops Act's meal intervals, read as search excerpts of a Commons debate of 1911, a borough health report and the consolidating Act of 1950; the 1912 Act itself was not opened. Whether small shops kept to it in 1927 is not known. A shop where only the keeper's family served was outside the Act. |
| That tea was a meal, and what it cost | A guess. |
| How hungry a person gets before stopping; how long a workmate is waited for | Guesses. |
| How many carried their dinner, and who | A guess. No source found. |
| How a person chooses where to eat out | A guess. |
| How many can eat at once in each kind of place | Guesses. No plan or licence read. |
| That a shop had a keeper and one assistant | A guess, from before this work. With only two people, "in turn" is as simple as it can be. |

## 6. What changed for everyone, because of this

Moving dinner to the middle of the day and adding tea changes more than the shops: more meals are eaten in a day,
more money goes on food, and evenings begin differently. Every figure the status page quotes was measured before
and after (`tools/helpers/measure_*.py`) and corrected.
