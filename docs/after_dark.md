# London after dark (ledger job 58)

Gus, 20 December 2026: "build 1, 2 & 3". Until now nobody was in the street from closing time until the market
porters walked in after three, and nobody who did not live or work here came in except on New Year's Eve.

## What is built (`lw/afterdark.py`), and what it rests on

| | What happens | Rests on |
|---|---|---|
| The evening's crowd | Monday to Saturday, a share of the district's 1,700 visitors (the people who came in for New Year's Eve) come in again by the way they live, are in a theatre from about half past seven to about eleven, and afterwards some go on: to supper, a coffee stall, a square or a station. All are gone by about half past midnight. | **Every figure is a guess** (`night.audience`): 6 in 10 of the visitors on a weeknight, 9 in 10 on Saturday; 3 in 10 to a station, 2 in 10 to supper, 1 in 10 to a square, 8 in 100 to a stall. The real audiences were many times larger. |
| Constables on their beats | The constables of Bow Street parade for a quarter of an hour, then walk one of six rounds of fixed points (the squares, stations, stalls, theatres, hotels, the market, churches), standing three to eight minutes at each. They come in for their meal and to report off. One man always minds the station. A constable asked the way nearly always knows. | **Every figure is a guess** (`beat`). No source for the Metropolitan Police's beats, points or reliefs in 1927 has been read. |

Measured on a Monday (3 January): at 20:30, 1,020 visitors in the theatres; at 23:20, 369 visitors still about
(194 at Tube stations, 80 in the squares, 68 at the stalls, 20 at Charing Cross, 7 at supper) and some 400 people
walking; at 00:30 the visitors are gone; in the small hours one to five constables are standing at a point at any minute, and others are walking between them.
Sunday has no crowd: the theatres are shut.

**In a world already running** both work without a fresh start, because neither needs a new person or place: tried on
a copy of the saved day 9 with a stand-in mind (the crowd first comes on the second evening after the change, since
the next day's clockwork is already wound when the day turns).

## Both sides (standing rule 10)

- Goes right: a stranger out late finds people about, and a constable to ask the way of who knows his ground.
- Goes wrong: nothing new yet. Nobody is moved on, questioned or taken in charge, and a crowd brings no pickpocket:
  there is still no crime in the world. Queued with police work.

## Not built, and why

- **Cabs and their ranks, and keepers at the coffee stalls.** Both need new people, and a rank is a new place; a world
  already running cannot take those without a carry-over or a fresh start (`lw/checkpoint.py`). They wait on Gus's
  word about go-live (docs/FOR_GUS.md).
- Supper after the play is thin (a handful a night): most dining rooms are shut by then and the pack has seven
  restaurants. The visitors still carry no money and buy nothing.
- No matinee audience, no night buses or trams, no clubs, no market pubs' early licences.
- The crowd is the same 1,700 people most nights. A fresh start could make more.
