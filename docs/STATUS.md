# Living Worlds: where the build stands

Written 1 December 2026, after the first overnight build. This file is the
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
  Strand, Seven Dials and the edge of Soho. 215 premises, 1,438 people.
- **A page to watch it:** [WC2, January 1927](https://claude.ai/artifact/VNNZ3uTqRZVeaJS21YpUCV).
  Two days are loaded: Saturday 1 January and Friday 7 January (payday).

## The bars it cleared

Thirty simulated days, 1,438 people, 339,002 events, 90,650 payments, 14 seconds to run.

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
| Automated tests | 39 of 39 pass |

Lateness earned its place as a bar: the first runs had hundreds of people late
every day, which exposed four separate mistakes in how routines handled time.

## What is real, and what is not

| | Count | Standing |
|---|---|---|
| Pubs | 105 | Name and address from the 1927 Post Office Directory. One automated reading, not yet audited. Two page ends unreachable (D after "Duke of Clarence", P after "Plume of Feathers"). Position on the street is estimated. |
| Lyons Corner Houses | 2 | Documented in your 1926 research doc |
| Other premises (theatres, hotels, stations, churches, offices) | 87 | Not yet checked. Loaded from general knowledge that they stood there in January 1927. |
| Placeholder premises (dining rooms, rooms to let, coffee stalls) | 14 | Invented so people can eat and sleep. To be replaced from the street directory. |
| Ways out of the district | 7 | A modelling device for people who live elsewhere |
| People | 1,438 | All invented. No real individual. Licensee names in the directory were deliberately not loaded. |
| Street junctions | 53 | Placed from memory, good to perhaps 50 to 100 metres |
| Prices and wages checked against a source | 8 | Pint of mild and bitter, the 4-lb loaf, four wage rates, the Corner House's hours |
| Prices, wages, hours and templates not yet checked | 144 | In the verification queue |
| Stand-ins | 13 | For things not yet modelled, such as households |

The full work list is `docs/verification_queue.md` (289 lines).

## What the run shows, and what it does not

Averages over the 30 days: people sleep 8.2 hours a night, those in work put in
50 hours a week, eat 2.3 meals a day, and make about 108 pub visits a day
between them. About 43 times a day someone goes without a meal they wanted,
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

## What I could not do overnight

- **Create the GitHub repo.** This session's GitHub sign-in cannot create
  repositories. The repo exists in this session and as a zip in the chat.
- **Fetch map and census data.** The workspace can reach only package
  registries and GitHub, which is why street positions are estimates.
- **See the page rendered.** No browser check was available here. I ran the
  page's own script against the real data and it completes every path without
  error, but I have not seen the layout. Tell me if anything looks wrong.

## What I need from you

1. **Create an empty private repo** called `living-worlds` on GitHub. I will push to it.
2. **Decide how I get real data.** Either allow these sites in the cloud
   environment's network settings, or tell me you would rather download files
   yourself: `overpass-api.de` (street geometry), `pubwiki.co.uk` (directory
   audit), `www.visionofbritain.org.uk` (1921 census tables),
   `digital.nmla.metoffice.gov.uk` (daily weather), `www.worldradiohistory.com`
   and `genome.ch.bbc.co.uk` (wireless listings), `api.parliament.uk` (Hansard).
3. **Confirm the district,** and decide whether to buy the 1927 or 1928 Post
   Office street directory. Without it, shops and lodging houses stay placeholders.

## Next loops, each with a bar

| Loop | Bar |
|---|---|
| Street geometry from surveyed data | A sample of 30 premises each within 25 metres of its true door |
| Directory audit | Two independent readings agree on every WC2 pub; D and P complete |
| Verification queue | Under 20 items left, none a visitor would notice |
| Population from the 1921 census | District job mix within 5 points of the census |
| Households and welfare | A family of five's weekly budget balances against a real 1926 budget |
| The daily spine for January | Weather, wireless and headlines for every day, each sourced |
| Minds | Gus first, then whoever is within two links of him |
