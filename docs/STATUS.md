# Living Worlds: where the build stands

Updated 1 December 2026 (night), after 21 streets were read from the printed directory and the pack was checked against them. This file is the
current state in plain English. The numbers below come from
`reports/soak_30_days.json` and `python -m lw.cli info`.

## What exists now

A working simulator kernel with **no AI in it**, which is your own build order:
world first, minds later.

- **A world database.** Every place, price, wage and person is a record that
  carries a source and an evidence grade. The database refuses anything without both.
- **Rules that run in code.** The clock (with real sunrise and sunset), money in
  pounds, shillings, pence and farthings, walking along streets, opening hours,
  shifts, wages on Friday, rent on Monday, hunger and sleep.
- **A referee.** People say what they intend; the engine decides what happens
  and logs it. A man with no money is refused a pint. A pub empties at closing time.
- **The slot for an AI mind.** When a person with an outside mind has to decide,
  the clock stops and the engine writes out only what that person could see:
  where they are, who is in the room, what is open nearby, what is in their
  purse. Built and tested with a stand-in; no AI is connected yet.
- **The first district:** London WC2 on 1 January 1927. Covent Garden, the
  Strand, Seven Dials and the edge of Soho. 224 premises, 1,459 people.
- **A page to watch it:** [WC2, January 1927](https://claude.ai/artifact/VNNZ3uTqRZVeaJS21YpUCV).
  Two days are loaded: Saturday 1 January and Friday 7 January (payday), on the
  surveyed street map.

## The bars it cleared

Thirty simulated days, 1,459 people, 343,619 events, 90,406 payments, 15 seconds to run.

| Bar | Result |
|---|---|
| Money conserved to the farthing | Held |
| Nobody spends money they do not have | Held |
| Everyone in exactly one place, doing one thing | Held |
| Nobody a customer in a place that is shut | Held |
| Late for work | 0 times in 30 days |
| Same seed gives the same history | Yes |
| A different seed gives a different history | Yes |
| Rule violations in 30 days | 0 |
| Automated tests | 46 of 46 pass |
| Pub list audit: two independent readings of the transcription agree on every pub taken from it | Yes, all 113 |
| Pubs on the streets read so far: sign and number agree with the printed page | 44 of 45 (the other is printed under its owner's name, not its sign) |
| Door positions: a sample of 30, each within 25 metres of its true door, or inside its outline for a building over 50 metres across | **Not met: 23 of 30** in the blind check; 26 of 30 on the same sample after nine streets were read from the directory (`docs/position_check.md`). Not re-run since; a fresh blind sample is due once more streets are read. |

Lateness earned its place as a bar: the first runs had hundreds of people late
every day, which exposed four separate mistakes in how routines handled time.

## What is real, and what is not

| | Count | Standing |
|---|---|---|
| Pubs | 114 | 113 from a transcription of the 1927 Post Office Directory, audited (two independent readings of the transcription agree, `docs/pub_audit_1927.md`). **Now being checked against the printed street pages:** 45 found so far, sign and number agreeing for 44; 15 of the 45 read at high zoom. The printed page has corrected the transcription twice and supplied one pub it had lost (below). 69 pubs are on streets still to read. |
| Corrections from the printed page | 4 | (1) Horse & Groom, 25 Whetstone park: the page prints Hugh Algernon Dowding; the transcription had Mrs Mary Eklizh Garrod. (2) The page puts a Mrs E. Mary Garrod at a second Horse & Groom, 22 Whitcomb street, which the transcription lacks: added, so 114 pubs. (3) Globe Tavern, Bow street: Benjamin Foley, not Roley. (4) Trafalgar square: the page prints Union of South Africa on the east side and no hotel, so Morley's Hotel (in the pack from memory) is replaced. All four read at high zoom. |
| Open disagreements with the printed page | 2 | Freemasons Arms, Long acre: page prints Levy & Franks Ltd, transcription Modern Inns & Taverns Ltd (both firms). King's Head, 264 Strand: the street page prints it as Carrs' Restaurant under the same owner (read at low zoom). |
| Lyons Corner Houses | 2 | Documented in your 1926 research doc |
| Other premises (theatres, hotels, stations, churches, offices) | 87 | 13 now documented: their names read on the printed page at high zoom (Royal Opera House, Coliseum, New Theatre, Duke of York's, Winter Garden, Bow Street court and police station, St Martin-in-the-Fields, National Gallery, National Portrait Gallery, Odhams Press, Stanfords, Union of South Africa). 37 more were seen on the page at low zoom only and wait for a second reading. The remaining 37 are on streets not yet read; all 74 unraised ones are still from general knowledge. |
| Placeholder premises (dining rooms, rooms to let, coffee stalls) | 14 | Invented so people can eat and sleep. To be replaced from the street directory. |
| Ways out of the district | 7 | A modelling device for people who live elsewhere |
| People | 1,459 | 77 are real: the publicans the 1927 pub list names as licensees, by Gus's decision of 1 December to use real people. Only the name and the house are from the source; age, wage, home and behaviour are invented and marked so. The other pubs are held by firms, or by someone already keeping another house, and keep an invented publican. Everyone else is still invented. |
| Street network | 2,031 points, 60 km, 385 named streets | Surveyed centre-lines from OpenStreetMap. A modern survey: not yet reconciled with a 1927 map. |
| Doors placed from the map | 141 | By house number (37), a numbered neighbour (14), or because the same place or its site is on the map today (90). In the check, house numbers were within 11 metres and ordinary surviving buildings within 13. |
| Doors placed from the printed 1927 directory | 35 | Between the cross streets it marks, on its side of the road. Against 30 numbered doors already known from the map it was 3 to 44 metres out, 27 of them within 25 metres (middle value 11). Weak for very large unnumbered buildings. |
| Doors still placed from memory | 41, plus the 7 ways out | 50 to 160 metres out in the check. Each needs its street read in the directory. |
| Streets read from the printed directory | 21 of about 90 | The first nine at low zoom (Strand, Charing Cross road with its west side unfinished, Chandos, Whitcomb, St Martin's and Savoy streets, Savoy court and hill, Whetstone park). Read on the night of 1 December with numbers and names zoomed where recorded: Long acre, Drury lane, Bedford street, Bedfordbury, Bow street, St Martin's lane and place, Trafalgar square, Tower street; and at low zoom: Coventry street, Covent garden, Shaftesbury avenue. 274 entries recorded, 121 with a named occupier. |
| Assumptions behind the positions | 34 | 10 street renamings and 24 matches to a place's present name, all from general knowledge and all in the verification queue |
| Prices and wages checked against a source | 8 | Pint of mild and bitter, the 4-lb loaf, four wage rates, the Corner House's hours |
| Prices, wages, hours and templates not yet checked | 144 | In the verification queue |
| Stand-ins | 13 | For things not yet modelled, such as households |

The full work list is `docs/verification_queue.md` (394 lines).

## What the run shows, and what it does not

Averages over the 30 days: people sleep 8.2 hours a night, those in work put in
50 hours a week, eat 2.3 meals a day, and make about 111 pub visits a day
between them. About 49 times a day someone goes without a meal they wanted,
mostly the 60 men with no regular work who depend on casual mornings at the market.

**None of this has been checked against a period statistic.** The figures show
the machine is coherent. They do not yet show it is 1927.

## What is simplified or missing

- **No households.** No wives at home, children or dependants. A share of each
  wage leaves the purse on payday as a stand-in.
- **No welfare or credit.** No dole, poor relief, pawnshop, casual ward or tick
  at the shop. Your research doc has checked facts on several of these, ready to build.
- **The district has no visitors.** Only people who work or live here appear, so
  theatres and pubs are far emptier than they were.
- **People who live outside vanish at the edge** for a fixed 35 minutes each way.
- **Staff numbers are placeholders.** The Savoy has 48 staff here.
- **Pub hours are from memory** of the 1921 Licensing Act. The market pubs'
  early-morning licences are not modelled.
- **No weather, illness, crime or police work.** No conversation, and nobody's
  circle of acquaintance changes.
- **About fifteen behaviour numbers still sit in the code** (how fast hunger
  builds, how often people go to the pub). They are unvalidated and move into the
  graded pack next.

## Reaching the outside world

The code is on GitHub at `guschatwin-byte/living-worlds` (private). Gus's
standing instruction of 1 December: tested work is saved straight to `main`.
He also confirmed WC2 as the first district that day.

For a chat in the Claude app, the list of allowed sites is set in a browser at
claude.ai, under Settings > Capabilities, and a running chat picks up a change
within a minute or so. (The cloud environment settings on the Claude Code page
are a different list and do not govern these chats.) Tested on 1 December:

| Site | For | Result |
|---|---|---|
| `pubwiki.co.uk` | Pub directory | Works. Used for the audit. |
| `api.openstreetmap.org` | Street map | Works. Used for the street network and door positions. The district is fetched in eight small tiles. |
| `api.parliament.uk` | Hansard | Works. Its index lists no sitting days for January 1927, which fits Parliament being in recess; to be confirmed when the daily spine is built. |
| `digital.nmla.metoffice.gov.uk` | Daily weather reports | Works, including the archive pages reached through `metoffice.access.preservica.com`. Not yet used. |
| `overpass-api.de`, `overpass.private.coffee` | Street map | Not usable: the first cuts the connection, the second times out. Not needed now. |
| `www.visionofbritain.org.uk` | 1921 census | Allowed, but the connection is cut before any data arrives. |
| `www.worldradiohistory.com`, `genome.ch.bbc.co.uk` | Wireless listings | Allowed, but the sites themselves refuse automated visitors (403). |

Map data (c) OpenStreetMap contributors, under the Open Database Licence. The
downloaded tiles and the saved directory pages are kept outside the repo.

Still not possible from here: seeing the viewer page rendered.

## What I need from you

Nothing at present. Gus's decisions of 1 December: carry on reading the directory
overnight; very large buildings have their own rule (correct if the reference point
is inside the building's outline).

Gus bought the 1927 directory (Volume 1) on 1 December and uploaded it to the
chat. Its publisher has locked text-copying, so it is read as page images and
never unlocked; the file stays outside the repo. A later session will need it
uploaded again, because the copy lives only in that session's workspace.

## Next loops, each with a bar

| Loop | Bar |
|---|---|
| Street geometry from surveyed data | Network **done 1 December**. Door bar (a sample of 30 premises each within 25 metres of its true door, or inside the outline of a building over 50 metres across) **not met: 23 of 30** blind, 26 of 30 after the first nine streets. |
| The printed street directory | Every street in the district read twice (once at high zoom), with the two readings agreeing; every numbered door placed from it; real occupiers wired into the population. 21 streets read so far; 45 of 114 pubs checked against the page. |
| Directory audit | **Done 1 December.** Two independent readings agree on every WC2 pub; D and P complete |
| Verification queue | Under 20 items left, none a visitor would notice |
| Population from the 1921 census | District job mix within 5 points of the census |
| Households and welfare | A family of five's weekly budget balances against a real 1926 budget |
| The daily spine for January | Weather, wireless and headlines for every day, each sourced |
| Minds | Gus first, then whoever is within two links of him |
