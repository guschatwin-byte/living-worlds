# Living Worlds: build log and playbook

Begun 3 December 2026 at Gus's request, so that the next district can be built faster than WC2 was.
It has four parts: **the playbook** (what to do, in order, for a new district), **the traps** (each
mistake made on WC2 and the rule it left behind), **what WC2 cost**, and **the log** (what was done, by day).

**How this is kept.** Standing rule 9 in `CLAUDE.md`: every save that changes the method (a new source,
a new rule or figure, a mistake found, a tool added) adds a dated entry to the log at the foot, and
changes the playbook or the traps if the next district should do something differently because of it.
From 3 December each entry says when the work started and stopped, because that is the one thing the
history of WC2 cannot tell us (see "What WC2 cost").

Where a line below is my judgement and not something checked, it says so.

---

## Part 1. The playbook: building a district, in order

### 0. What is already done and carries over

| Thing | Standing |
|---|---|
| The engine, its rules, the tests (52 on 3 December), the 30-day soak, the viewer | Carry over as they are. |
| The 1927 directory (Volume 1, a PDF Gus bought on 1 December) | One file serves every district it prints. Its street section runs alphabetically across PDF pages 13 to 617 and has already given streets in WC2, W1, WC1 and SW1. Whether it reaches a given outer district is not checked: look for one of that district's streets first. It lives only in a chat's workspace and must be uploaded again to each new chat. |
| Its page numbers | PDF page = printed page minus 83, for the street section. |
| The 1927 pub list | The transcription covers all London: 3,235 entries with a postal district, on 40 pages. `tools/helpers/crawl1927.py` saves them again in minutes; `tools/audit_pubs.py` reads them. |
| The allowed sites | Set once at claude.ai, Settings > Capabilities; a running chat picks up a change in about a minute. The list that works is in `docs/STATUS.md` under "Reaching the outside world". |
| The helper scripts | In `tools/helpers/`, with a README. |
| Gus's decisions | Real names from the sources; nothing staged; the district is the rectangle of the map; a pub inside the map goes in whatever its postal district; a very large building is placed correctly if the point is inside its outline; tested work is saved straight to `main`. |

**Not yet ready to carry over:** eleven of the twelve tools, six of the helpers, the engine's default and
the tests have `packs/wc2_1927` written into them. The first job for a second district is to make the pack's folder a setting.
(Checked by search on 3 December; not yet done.)

### 1. Fix the box before anything else

1. Draw the rectangle with Gus on a map, and choose it so that the main streets are whole. WC2's west
   edge was moved once (3 December, to take in Regent Street). Because the box is a rectangle and streets
   slant, that one change brought in 117 more named streets and 31 pubs, and exposed two faults.
2. Write the four numbers into `tools/osm.py`. If the box grows later, add a block of tiles; never
   re-fetch the old ones (`BLOCKS` in that file).
3. List, before reading anything: streets whose name occurs twice inside the box (King street, Covent
   Garden, and King street, St James's), and streets that run on past the edge (Oxford street,
   Tottenham Court road). Both cost time on WC2 because they were found late.

### 2. Sources: read the terms first, then ask for the sites

Do this before building on a source. What WC2 found:

| Source | Use | Terms and limits | Result |
|---|---|---|---|
| Post Office London Directory 1927, Volume 1 (S&N Genealogy Supplies; listed at £12.45 on 1 December, from an earlier chat's search; what Gus paid is not recorded) | Streets, numbers, occupiers | The publisher has locked text-copying. It is never unlocked and its text layer is never pulled out. Pages are viewed as pictures and read by eye; file and pictures stay outside the repo. | The backbone. 101 streets read. |
| pubwiki.co.uk, 1927 public-house list | Pub signs, addresses, licensees | A volunteer transcription. Needs its own audit. | 220 pubs; 19 corrections from the printed page. |
| OpenStreetMap (`api.openstreetmap.org`) | Street network, house numbers, today's buildings | Open Database Licence; credit "(c) OpenStreetMap contributors". Fetch in small tiles. The Overpass servers were not usable. | Works. A survey of today, not of 1927. |
| Google Places | Reference points for the blind door check only | The points are never kept in the repo, only the distances. | Two checks of 30. It appears to make mistakes of its own (the Bath House, Dean street, is believed to be one). |
| Goad's insurance plans, 1888-89 (Wikimedia Commons, British Library scans) | Storeys, use, notes on upstairs; a check on sides and numbering | Marked public domain. Full-size files and the search API refuse the workspace (429); use the 1,920-point size, one every four seconds. The titles come from the ordinary search page, `Special:MediaSearch` (search `"Insurance Plan of London Vol. IX;"`), which answers when the API does not. | 54 pictures fetched 3 December, and again in a new workspace the same morning. Trial: `docs/goad_trial.md`. Floors check: `docs/floors.md` (29 houses). |
| Goad's plans, 1923-57 (The London Archives, LCC/VA/GOAD) | The same, nearer our date | On paper; open to visitors. Not found online. | Not seen. |
| Hansard (`api.parliament.uk`), Met Office daily weather reports | The daily spine | Reachable. | Not yet used. |
| Findmypast (1921 census), Ancestry (electoral registers) | People | **On hold**: their terms do not allow building the pack from their records (read 2 December by another chat; see Decisions of 2 December in `docs/STATUS.md`). | Not used. |
| British Newspaper Archive | Local news | Personal use allowed; one open question about sign-in (same place). | Not used. |
| Vision of Britain, World Radio History, BBC Genome | Census tables, wireless | Allowed, but the connection is cut or the site refuses automated visitors. | Not usable from the workspace. |
| Overseas papers that printed London cables: Papers Past (New Zealand), Trove (Australia) | What London's papers reported, when the London papers themselves cannot be reached | Free to read. Papers Past articles come up through web search and can be read. Trove refuses automated readers: only its one-line summaries show in search results, and Gus must open an article himself. | Used on 4 December for New Year's Eve (`docs/new_year_1927.md`). A lead, to be confirmed on a London paper. |

Ask Gus for every site in one go, with the exact host names. Requests from the workspace carry no
personal details (a contact name in a request was stopped by a safety check on 3 December).

### 3. The street network

`python tools/osm.py CACHE --fetch`, `python tools/build_streets.py CACHE`, `python tools/court_mouths.py CACHE`.

Then look for three things the WC2 network had: a break of a few metres in a street's line (now joined
if under 60 metres); two streets of one name (points over 250 metres from the rest are taken as another
street); courts the network leaves out (used as corners only; nobody walks them yet).

### 4. The reading list, before any reading

On WC2 the pages were found street by street from estimates, and only 101 of the 502 named streets on
today's map have been read. For the next district (my judgement, not yet tried):

1. Make the header contact sheets for the whole street section once (`tools/helpers/headers.py`).
2. List every named street in the box from the network, and find each one's page. Streets renamed since
   1927 will not be found under today's name: note them as they turn up.
3. Read in page order, in batches of about twelve small streets; give a long street a batch of its own.

### 5. Pubs

1. `python tools/audit_pubs.py CACHE` for the district's own postal district: two independent readings
   must agree. (The first reading of WC2, by an AI page reader, missed 8 of 113 because it could not
   follow the continuation pages for D and P. A plain parser found them.)
2. `python tools/map_pubs.py PUBCACHE OSMCACHE --add` for pubs of other districts inside the box. It
   checks, roughly, that a pub lies in the district its entry gives; those lines are from general knowledge.
3. A pub on a street not yet read is placed from today's map and stays **unconfirmed** until its street
   is read. The Crown, Brewer street, was 250 metres out that way.

### 6. Reading a street (the full method is `docs/directory_reading.md`)

1. Low zoom (95 dpi) for the layout only: columns, sides, the cross streets in bold italic.
2. **Every name and number that is written down is read at 250 dpi**, and a doubtful letter or digit at
   420. At low zoom a 45 was read as 40 and Anstiss as Austins; at 250 an E was read as an H.
3. Record the street in `street_directory_1927.yaml`: from, to, each side with its compass label, its
   runs of numbers and its corners in printed order, then the entries. A side's label must point away
   from the street's line; a test fails otherwise.
4. **Write down every entry, not only shops and pubs** (my judgement, from hindsight). On WC2 the
   offices, agents and makers were mostly left out at first, and the question of who was upstairs then
   needed exactly those entries. Reading a page twice costs more than writing it down once.
5. Run `python tools/helpers/lay.py "Street name"` at once: it shows whether each printed corner was
   found on the map. A corner that has changed its name goes in `cross_street_names.csv`, with how it
   is known.
6. A street that runs past the box's edge gets `runs_on_to` or `runs_on_from` (metres to its printed end)
   so that its houses are spread over the true length and those outside are dropped.
7. Read once is not finished. A second reading by a fresh pass is owed for every street; on WC2 it has
   not yet been done.

### 7. After every batch: the same twelve steps

```
python tools/map_pubs.py PUBCACHE OSMCACHE --add
python tools/directory_premises.py
python tools/floors.py                  # a floor for every shop and eating place; joins goad_1888.csv
python tools/buildings.py               # after place_premises the first time: storeys and floor levels (docs/buildings.md)
python tools/place_premises.py OSMCACHE
python tools/confirm.py                 # then read `git diff packs/.../premises.yaml` for wrong raises
python tools/audit_pubs.py PUBCACHE
python -m pytest -q
python -m lw.cli soak --days 30 --out reports/soak_30_days.json
python tools/queue.py > docs/verification_queue.md
python tools/counts.py > docs/counts.md
python tools/coverage.py
```

After any change to who people are, where they live or how they behave, run the
`tools/helpers/measure_*.py` scripts (four since 6 December; `measure_serving.py` is the one for meals, breaks
and shifts) before and after it and correct every figure on the status page that moved (trap 35).

Then bring `docs/STATUS.md` and the job's row in `docs/LEDGER.md` up to date, save with
`python tools/save.py -F message.txt` (from 6 December the only way a job is saved: it runs the bars, regenerates
the queue and the counts, refuses on a red bar, commits and pushes; the message carries the two attribution
lines), and write the status page to the project (read the project's copy first:
another chat may have added to it, and anything it has that the repo lacks is carried in word for word).

### 8. Placing doors: the order of trust

1. A shop or eating place read from the page is placed by the page: between the corners it prints, on
   its side.
2. Anything else: the same place on today's map, then today's house number, then the page, then a
   neighbour, then a hand estimate that says it is one.
3. The page gives way to today's house number only where the page is rough (a side with no corner, or a
   long run with few numbers) **and** the street has kept its numbers.
4. **Find out whether a street has kept its numbers before trusting today's.** Villiers, Rupert and
   Brewer streets and High street, St Giles, have not. `tools/helpers/along.py` shows it.

The figures behind these rules are all chosen, not measured, and are in the queue: a block on today's
map five numbers wide or more gives way to the page; a same-named pub over 150 metres away is another
house; a house number over 120 metres from its street's line is on a namesake; a break under 60 metres
is joined; points of one street name over 250 metres apart are two streets.

### 9. People and shops

`tools/directory_premises.py` makes a premises of each shop or eating place read, kept by the person
the page names. Only name, trade and address are from the source; everything else about the person is
invented and graded `synthetic` (standing rule 2). Staff, hours and wages are guesses in the queue.

`tools/floors.py` then gives each one a floor by a rule of thumb (`docs/floors.md`): an upstairs trade (tailor,
costumier, furrier and seven more) sharing its house with a shop, eating place or pub goes upstairs. It can only see
the entries that were written down, which is one more reason for step 6.4. Where a house has been read on Goad's plan
(`goad_1888.csv`), a failed check acts: too few floors sends the likeliest shop front back to street level; no shop at
street level in 1888-89 leaves the business upstairs but marked doubtful. Read the houses the rule puts someone
upstairs in before trusting the rule in a new district.

`tools/buildings.py` then gives every shop, eating place and pub its storeys and each upstairs place a floor
(`docs/buildings.md`). **For a new district, read a sample of houses on an old plan first, on each kind of street:**
the rule is only the middle of what has been read, and on WC2 the sample (66 houses, all on side streets) left
the main streets untested. About twenty houses per kind of street is my suggestion, not a tested figure.

**Who is looked for, by Gus's rulings of 6 December** (`docs/gus_feedback.md`, section 2). Not the poor by name:
no search of Poor Law, school or court registers. But every district is to have its later notables: people who
were young or not yet born in 1927, or alive with no record until the first thing they are known for, those alive
today included. How they are found, matched to what is known and kept on course is not designed, and the words
for it in standing rule 2 wait on Gus.

### 10. Check the result blind

A sample of 30 drawn with a fixed seed, each looked up in a source the positions did not come from,
before anything is changed in response. The bar is 30 of 30 within 25 metres (or inside the outline of
a large building). WC2's first blind check had 20 of 30 (23 once the large-building rule was agreed);
the second, on a fresh sample, 25 of 30: **the bar is not met.** Do this early and
after every big change; the placer also prints a larger comparison on every run (687 of 802 within 25
metres on 3 December).

### 11. A second map source, if there is one

The King street trial (`docs/goad_trial.md`) suggests reading the Goad sheet beside each street as it
is recorded: it shows the sides, the direction of the numbers and each building's storeys. This is a
suggestion from one street, not yet practice. The online sheets cover central London only and date
from 1886 to about 1904.

**Before trusting a sheet's numbers, find one house that is fixed in both years** (a public house, a hotel, a
church) and check it has the same number. On 3 December the floors check found Old Compton street renumbered
between 1889 and 1927 (the Swiss hotel, no. 21 on the sheet, no. 53 in 1927), while Wardour, Gerrard, Dean and
Macclesfield streets and King street agree. To find a street's sheet, look at the volume's key plan first; reading a
building took one enlarged piece at about twice full size.

### 12. Occasions: what made a night different

Added 4 December with New Year's Eve (`docs/new_year_1927.md`). The order that worked:

1. **Research first, on a page of its own**, one line per report: what it says, which night it is about, where it
   comes from (and whether the report itself was read or only a summary of it), and whether the place is inside the
   map. Reports of other years are evidence of the custom, not of the night; say which is which.
2. **Then the pack, never the code.** Each part of the occasion is one graded line under `occasion.<name>.<part>` in
   `consts.yaml`: what it is, where, from when until when, the chance that one of the district's own people goes,
   how many visitors come, and whether the staff stay on. If no report gives a number, the number is a guess: grade
   it `unverified`, say "guess" in its note, and put it in the queue.
3. **Visitors are invented people of their own kind** (`Agent.visit`): made after everyone else with dice of their
   own, so adding them changes nobody who lives or works in the district; no money; left out of every daily figure
   (`Engine.residents`).
4. **Begin the run before the occasion** (`sim.start`), or everyone starts it in bed.
5. **A mind is told only what is going on where it stands, while it is going on** (`World.going_on`), never what is
   to come (standing rule 4).
6. **Look at the first hours before saving:** who is where at each hour, meals, bedtimes, lateness next morning.
   That is how trap 26 was found.

### 13. A reviewer between Gus's visits

Tested once on WC2 (4 and 5 December; `docs/gus_feedback.md`). Not yet run on a schedule.

1. **Make the look pack with `python tools/look.py`.** The page photographed as it opens and at six set hours of
   1 January, the project's own summary, and three people's days. The hours and the three positions are fixed; do
   not change them for one review, or the builder is choosing what the reviewer sees.
2. **Start a fresh reviewer that has not seen the work being done,** with the brief in `docs/gus_feedback.md`,
   section 6, and Gus's words from section 2. It looks first, then reads the status page's bars, questions and
   plans and asks what each takes for granted about the world.
3. **A reviewer's count is a claim until it is run again.** Check each one in the current run before it goes on
   the status page or into a prompt (one of eight reports had a count that was true of its snapshot and no longer
   true).
4. **It proposes; Gus marks.** Each review ends with its guess at what Gus will say. Where he says otherwise, his
   words go into `docs/gus_feedback.md`, and into a standing rule if he makes it one.
5. **What one review costs:** about 200,000 tokens on the strongest model and about ten minutes.

### 14. Who serves, and when people eat

Added 6 December with the first job in the ledger (`docs/serving.md`).

1. **Before the first run of a new district, check that every opening hour has someone due.** WC2 ran for six
   days with dining rooms open until eight and their keepers gone at two, and nobody saw it until the engine
   counted who was serving. The soak's `serving` report lists every kind of place open with nobody due.
2. **A new kind of place needs three things in the pack:** hours, a rota that covers them with days off taken in
   turn, and, if people eat there, how many it seats (`meal.seats`).
3. **Look for a law before guessing a custom.** The dinner and tea hours came from the Shops Act in one search.
   Read the statute itself where it can be reached; say so where it was read at second hand.
4. **After changing when something happens in a person's day, measure the hours after it too** (traps 38 and 39).
5. **Rotas are built by `lw/rota.py` for the kinds listed under `rota.cover`.** A new kind of place that must have
   someone due whenever it is open goes on that list; the test of rotas then checks every open quarter-hour.

---

### 15. Things to find (added 30 December 2026, job 76)

After the streets are read and the people made, go through the reading once more for what a man from the future would
cross London for: an invention being made, a first of its kind, a firm or a show he would know the name of, a thing
that happened there. Make each a place if it is not one. Write what is true of it in the pack's `finds.yaml`, one
graded line with its source, in words someone working there might use, with any figure of history in it named under
`figures` (never made a person in the world). Check each against a second page where one can be had, and say in the
note which page says what. The people at the place, on its patch and of its trade can then tell of it (`lw/finds.py`).
Ten were written for WC2 in about a quarter of an hour once the places were known; the reading had already found them.

## Part 2. The traps: what went wrong on WC2 and the rule it left

| # | What happened | How it was found | The rule now |
|---|---|---|---|
| 1 | The Crown, Brewer street, was placed 250 metres out from today's no. 14: in 1927 the street began elsewhere. | Reading Brewer street. | Today's house numbers are a guess until the street is read. Check each street for renumbering. |
| 2 | Both sides of High street, St Giles, fell across the road: I had labelled them east and west on a street that runs east-west. | Doors 19 to 22 metres from today's. | A test fails if a side's label runs along its street. |
| 3 | Museum street came out 479 metres long instead of 252: a 24-metre break in the map's line sent it round the block. Four other streets had the same fault unnoticed. | Laying out Museum street. | Breaks under 60 metres are joined. After any change to how lines are traced, run `pathdiff.py` to see every door that moved. |
| 4 | The White Hart, 39 High Holborn, was put on today's White Hart in Drury lane, 750 metres off. | It was held back as doubtful. | A same-named pub over 150 metres from where the number puts ours is another house. |
| 5 | `confirm.py` raised Holborn station on the strength of the Holborn tavern, and the Gaiety Theatre on the strength of a Gaiety cinema. | Reading the diff after the run. | Always read the diff of `premises.yaml` after `confirm.py`. A match on another street needs the same kind. |
| 6 | "76-78" on today's map was taken to include 77, which is across the road. | The Fox & Grapes, 32 metres out. | A range between two even or two odd numbers gives only that kind. |
| 7 | Today's map gives one point for a block such as "100-110". | The White Horse, 100 High Holborn, 41 metres out. | A block five numbers wide gives way to the page. |
| 8 | Widening the box brought a second King street; the code traced one line 1,440 metres through both. | The street's length. | Namesakes are told apart by distance. List them when the box is drawn. |
| 9 | Pubs of Princes street SW1 and Warwick street, Pimlico, were matched to streets of the same names near Regent Street. | Looking at what the run had added: 33 pubs the first time, 31 once mended. | The pub tool checks the postal district, roughly. Undone with `git checkout` before anything was saved. |
| 10 | Names and numbers misread at low zoom. | A second look at high zoom. | Step 6.2 above. |
| 11 | Wilson street was matched to Shelton Street from general knowledge; it is Dryden Street. | Reading Endell street. | Every old street name matched to a new one is an assumption and goes in the queue. |
| 12 | I gave Gus a figure (266 of 385 streets with something on them) that I could not reproduce next day. | Trying to. | Every figure in the status page comes from a tool that can be run again (`counts.py`, `coverage.py`). |
| 13 | The status page kept stale claims after long runs (47 tests, 66 pubs). | Reading it in full. | Read the whole page before a save that follows a long run. |
| 14 | Kingsway Tavern was placed at a guess of where "51 market street" was. No such street is printed in WC2; the page has it on Parker street. | Reading Parker street. | Do not guess where an unknown address is. Leave it unplaced until the page is read. |
| 15 | Morley's Hotel stood in the pack from memory; the 1927 page prints the Union of South Africa there. | Reading Trafalgar square. | A landmark from memory is unverified until its page is read. |
| 16 | A commit message said doors on Drury lane had moved when none had. | Checking the diff afterwards. | Check a claim against the diff before writing it. The status page carries the correction. |
| 17 | Another chat had added decisions to the project's copy of the status page; my write would have wiped them. | The write was refused. | Read the project's copy before writing; carry its additions in word for word. |
| 18 | The first pub reading, by an AI page reader, missed 8 of 113. | A plain parser over the saved pages. | Two independent readings for any list; one of them a plain program where the source allows. |
| 19 | Offices and makers were not written down at first reading. | Gus's question about upstairs, 3 December. | Step 6.4 above. |
| 20 | The helper scripts were kept outside the repo and would have gone with the chat. | Writing this log. | Helpers live in `tools/helpers/`. Only downloaded material stays outside. |
| 21 | The YAML key `no` is read as "false". | Noted in the reading method on 1 December. | The key is `number`. |
| 22 | Time spent was never written down. | Writing this log. | Each log entry gives start and stop times. |
| 23 | The floors tool read '2 to 18' on Wardour street as every number from 2 to 18, so a draper on the east side was put in houses across the road and two hairdressers there were sent upstairs. | Reading Goad's sheet for those houses. | Trap 6 again: on a street with odd and even sides, a range between two even or two odd numbers is that side only. Any new tool that expands a range must use the street's `parity`. |
| 24 | Old Compton street does not carry its 1889 numbers in 1927. | The Swiss hotel: no. 21 on Goad, no. 53 in the directory. | Check a fixed house before using an old sheet's numbers (step 11). |
| 25 | This chat's copy of the repo was a save behind: another chat had built the floors rule that morning in a workspace of its own, and this one did not have it. | Gus asked whether this chat knew of it; the project's pages and a fetch showed it. | Two chats work on one repo. After any pause, fetch `origin/main` and read the project's pages before answering or changing anything. |
| 26 | The run was made to begin at six on 31 December, so minutes before 1 January are below nought; the code used -1 and 0 to mean "before everything". Nobody ate on the first evening, and lateness that evening would have gone uncounted. | The first evening's figures: 6 meals among 4,325 people. | Never use a fixed number to mean "long ago": use the present minute. Look at the first hours of a run after moving its start. A test watches the first evening's meals. The page's code had the same fault (a remainder of a number below nought). |
| 27 | A note in the pack cited a report (watch-night services, 1936) that the research page did not hold: written from memory. | Checking each note against the research page before saving. | A note that names a report must match a line of the research page. Check the notes against it before a save; if the report cannot be found, the note says "general knowledge". |
| 28 | The two squares and the way to St Paul's were counted as doors by three tools and the page, and the 1,700 visitors as people of the district in six places. | The counts changed (1,441 places for 1,438 doors) and a test of meals per head failed. | A new kind of place or person is counted by every tool unless told otherwise: search the tools for `gateway` and for counts of people, and decide for each. |
| 29 | The character engine was asked for and planned through one example of things going wrong (hungover lateness). Stage one lets only mornings go wrong, and the stages after it had no stated aim for people doing well: getting on at work, saving, helping, keeping their word. | Gus, 4 December, 20:51: realism must cover both sides. | Standing rule 10: every change to behaviour lists what it lets go wrong and what it lets go right; the missing side is built in the same piece of work, from the pack's graded figures, never staged. |
| 30 | A new tool, run from `tools/`, printed the whole verification queue and stopped. `tools/queue.py` has the name of a standard-library module, Python looks in a script's own folder first, and the browser driver asks for the library's `queue`. | Running `tools/look.py` for the first time. | A script in `tools/` that loads the browser driver takes its own folder off the search path before importing anything, as `look.py` does. Do not name a tool after a library module. |
| 31 | A test of whether a reviewer would find what Gus found nearly had the answers in it twice over. The first snapshot's status page already recorded his question; and a helper started in the ordinary way is shown today's `CLAUDE.md`, which states four of the five. | Searching each snapshot for the catch before use; asking a helper of each kind what it had been given. | Before testing whether a reviewer will find something, check that neither the folder nor the reviewer's own starting context holds it. |
| 32 | I wrote down how Gus looks from his two most striking catches (both seen on the page) and briefed the reviewers to match. Three of his five catches had come from reading my own reports. | The test: the three the reviewers did not raise were those three. | Before writing down how someone judges, list every case and where each came from. |
| 33 | Three helpers started late in a heavy evening were cut off when the account's five-hour usage limit was reached. They could not be resumed next morning, and what they had used was lost. | The morning after. | Late in a heavy session, start helpers on the strongest model one at a time, or leave them for the morning. |
| 34 | A lodging house put in the pack from general knowledge had 13 women living in it: the people-maker drew homes without asking whom a house took. | A reviewer of the agent map, 6 December, who found the house's licence in the borough's health report. | A home that took only some people says so in the pack (`lodgers: men`), from a source, and the people-maker keeps to it by having people change places, never by throwing new dice. For a new district, look up its common lodging houses in the borough's health report first: each is listed with what it was licensed for. |
| 35 | Two figures quoted in the status page's prose (the midnight crowd, and how many are asleep at half past midnight) had been wrong since 4 December: measured once by hand, and not again when people were given characters. The scripts that measure the other figures lived outside the repo. | Measuring before and after the Bruce House change. | A figure quoted in prose is measured by a script in the repo (`tools/helpers/measure_*.py`); run them before and after any change to people and read the differences. Trap 12 again. |
| 36 | The counts page carries how many seconds the soak took. A check on any other machine would have called the page out of date on every save. | Writing GitHub's check, before it had run once: the first scripted save "regenerated" the counts page over a change from 70 seconds to 66. | A check compares a generated page without its clock lines (`BY_THE_CLOCK` in `tools/save.py`). Keep a machine's own figures out of any page a check compares. |
| 37 | Three time stamps in the new ledger were written a quarter of an hour ahead of the clock: I wrote the time I expected the save to finish. The same slip was made on 5 December. | Reading the clock after the save. | Read the clock (`date -u`; London is on the same time in winter) at the moment a time is written down. Never write a time for something that has not happened yet. |
| 38 | Moving dinner to midday left shop people hungry at seven, and they bought a second meal out every evening before going home: 5,257 pub suppers at a shilling in one week. | Reading where meals were eaten after the first version (`measure_serving.py`), before any test was written. | After changing when something happens in a person's day, measure the hours that follow it, and where the money goes. Here it took two more rules: tea in the shops, and going home to eat when the evening is free. |
| 39 | Giving eating places a number of seats turned 8,885 people away on the first evening of the run: everyone starts equally hungry at six. | Counting `found_full` by day. | When a place is given a limit, look at the first hours of the run, where everyone is alike (trap 26 again). |
| 40 | The opening hours and the rotas never agreed: dining rooms open till eight with their keepers gone at two and nobody due on a Sunday; the late shift's day off is Saturday for everyone at once. It had been so since each kind of place was added. | The engine began counting who is serving, for another fault. | Playbook step 14: check that every opening hour has someone due before the first run. A check that counts one fault often shows the next. |
| 41 | Standing rule 11 said a session that finds a job in hand must "stop and change nothing"; the ledger, written in the same hour by the same hand, told it to add a line saying it had stopped. And the empty job was proposed for a time when a job was in hand, when by rule 11 it would have written nothing. | Gus, reading the two pages, 6 December, 19:37. | Where a page restates a standing rule, quote the rule; do not paraphrase it. Before saving a page of rules, read each line against the standing rules it leans on, and walk one real case through both. The ledger is now written through `tools/ledger.py`, which refuses to take a job while one is in hand. |
| 42 | I told Gus that a dining room's cook and waitress "each draw early or late by chance". They did not: the people-maker hands each job's shifts out by position, so the first of each job always got the first shift, and every dining room's three people were on the early shift. I had described a cause without reading the code that makes it. | Writing the rotas, by reading `lw/popsynth.py`. | Before saying how something is handed out, read the code that hands it out. A pattern that looks like chance may be a rule. |
| 43 | Twice in one evening a save was started in the background and the reply ended; the save was stopped with it and nothing was saved, once without my noticing. | Its output stopped at "the tests" and no process was running. | Run the save script as a background task the chat stays to watch, reading its output until it ends; never end a reply with a save still running. (Until 12 December this said the foreground would do too: a command in the foreground is stopped at ten minutes, and the bars now take longer. Trap 59.) |
| 44 | I began job 8 without first saving my claim on it, though the ledger asks for that. Another session, checking the ledger on main, saw job 8 still waiting. | That session's report. | Take a job with `tools/ledger.py take` and save before starting, even when it means ten minutes of bars. |
| 45 | The mind's first real replies were cut off or empty: I gave a reply 300 tokens in the check and 700 in the run, not knowing the models think before they answer and that the thinking counts. An unreadable reply was then passed over, leaving him to idle. | Gus's test 1, run in his own environment. | A reply's room is a graded figure in the pack (`mind.reply_tokens`); the reason each reply stopped is logged; a reply that cannot be read stops the run. Try any new call to a model once, for real, before building on it. |
| 46 | Four questions on star signs went to Gus; one, whether every sign should bring out good traits as well as bad, was answered by standing rule 10 weeks before. I wrote the questions from what stands out about each sign, not from his rules. | Gus, by voice, 10 December, 17:40: "I don't know how many times I have to tell you." | Standing rule 12: before anything goes to Gus, read the standing rules and his recorded decisions; a question they answer is not asked; each question says what it was checked against. The save script refuses a save whose message has no "Checked against:" list, and the judge reads every save against the rules. |
| 47 | Gus's yes to building the rules check reached this chat from a voice call on its own, "Okay, we'll do it then", without the question it answered. I took it for a yes to the star-sign cards I was making, and nothing of the rules check was started; on the call he was told it was being set up. | Gus asked whether the star signs were finished, four hours later, and the answer had to say the rules check was never begun. | When a yes or a no arrives without its question, ask what it answers before acting on it. Never tell Gus a piece of work has started until a command for it has run. |
| 48 | A saved day could not have been picked up by newer code: anything the engine came to keep after the save (job 9's record of talk, say) would have been missing, and the next night would have stopped with an error. Mending that by reading the world again from today's pack, the first dry run stopped too: the rotas the people-maker writes onto the world are not in the pack. The day files were also read by their fifth and sixth letters, so day 100 would have been taken for day 10. | Building and dry-running the night tool, two nights in a row, 10 December. | Anything kept at run time on the world, the engine or a person must be carried over or filled in by `lw/checkpoint.py` `load`; when a change adds one, dry-run `tools/night.py stand-in` across two nights. Read numbers in file names with a pattern, never by position. |
| 49 | The options put to Gus for the judge's model said Opus 5.5 would cost "about five times" Sonnet 5.5. By the pack's own prices (`mind.price.*`: $4 and $20 a million tokens in and out, against $2 and $10) it is twice. | Another chat checked the page against the pack before he chose, and told him. | A cost put to Gus is worked out from the pack's figures, or from a source read that day, and says which; never from memory (rule 12: checked before it goes to him). |
| 50 | Two chats took a job seven minutes apart (job 10 at 22:02, job 4 at 22:09). A take reaches main only when its save is pushed, after about nine minutes of bars, so each chat read a ledger with nothing in hand. | The second push was refused, as `tools/save.py` is meant to do. That chat stopped and dropped its own unpushed commit, so nothing on main was touched. | A take that is refused is not pushed again: the chat stops (rule 11) and takes the job only once main shows nothing in hand. A chat that means to take a job as soon as another chat's job is saved tells that chat first, where it can. A take that reaches main sooner would need Gus's word on rule 7 (the bars before every commit). |
| 51 | An intent the referee did not know would have stopped the whole run with an error, and a step of his refused partway through a plan was handed to the routine rules, which then chose for him: since job 2, untried because the stand-in mind only asks for what works. | Building the edges, reading the referee for what it does with an intent it refuses. | Everything an outside mind asks for goes through `Engine._try`, which refuses what is unknown, incomplete or out of date with the reason; when his plan runs out or a step is refused, his own mind is asked again. A stand-in that only does what works tests nothing about refusals: test them by hand. |
| 52 | A question put to Gus that another chat already had his answer to: at 22:22 on 10 December I asked him on his page whether the firmer line on hunches should go into `mind.md`, when the mind-check chat had put it in at 21:51 on his yes, and his BBC answer was in the private interview. I wrote from this chat's memory without reading the private repo. | Found by me on 11 December, when he asked to see the words. | Rule 12: before a question about the mind goes to Gus, pull `living-worlds-gus` and read its latest commits; before any question, read the other chats' saves since your last look. |
| 53 | The nightly run (job 10) was built to keep its saved days on its own disk, and my question of 10 December offered to keep them "in the workspace": a scheduled task starts each night in a fresh session, with nothing from the night before. | Found by me on 11 December, building the rehearsal, from the task's own description and the judge's first night. | Anything a scheduled run needs from one night to the next lives in a repository, attached on the task's own page (trap 65); try it from a fresh clone. |
| 54 | A scheduled task made from a code chat with no repo and no project did not show on Gus's Scheduled page, so he could not open it to add the connector it needed; it ran two nights and filed nothing. | Gus, 12 December: "there's no living worlds scheudled task". | Make scheduled tasks from a chat in the Living Worlds project, check the task's connectors and approval setting in the result, and set the model Gus chose after making it (the making tool has no model of its own). |
| 55 | A sentence from Gus's private interview, quoted word for word in the public repo (his feedback page and his own page, 11 and 12 December), against "nothing from it goes into the public repo". It stays in the repo's history (his answer). | The judge's first report, 12 December. | Never quote, paraphrase or describe what `living-worlds-gus` holds in the public repo: name the file only. Where his answer is about what he knew, write back that he answered, and that the answer is kept there. (Not his birthday or age: Gus, 20 December, trap 83.) |
| 56 | Talk (job 9) put two figures in code: five minutes to talk, and an hour for what was heard. | The judge's first report, 12 December. | Rule 5 on every save: search the diff for bare numbers before saving, and name rule 5 in the save's list when figures are involved. |
| 57 | "Schedule nothing without my word" quoted in three saves as Gus's words; it is in none of his recorded words, and he says it is not his rule. | The judge's first report, 12 December. | Quote Gus only from `docs/gus_feedback.md` or his message in front of you; anything else is the builder's reading, and says so. |
| 58 | Counts written in prose and never checked against what they count: "three leanings" where the table shows five, "as many good lines as bad", "the last three, as you said" for his "few", and the status page's stand-ins (93 against the queue's 101). | The judge's first report, 12 December. | Count from the table or the queue in the same save, and say whose figure a number is. |
| 59 | The judge's file told it to run the save in the foreground and wait (step 6, citing trap 43). A command in the foreground is stopped at ten minutes, and the bars now take longer: GitHub's runs of them took about 15 minutes on the saves of 12 December, against 7 to 11 on 10 December, and in this workspace they took 594 seconds on 12 December, 15:51, with the save's own steps after them. The judge's run of 12 December, 14:39, was stopped at the limit (exit 143) with nothing saved, so its report never reached `main`. Its morning run's loss was put down to another save landing first; it may have been the same limit (not known). The nightly task's prompt asked for "a timeout of at least an hour" in the same way. | The judge's run of 14:39, in its own report. | Anything that may run longer than ten minutes (a save, a night) runs as a background task, its output written to a file with its exit code at the end, and the session stays, sleeping a few minutes at a time and reading the file, until it has ended. When the bars grow, look at how long GitHub's runs take. |
| 60 | Talk could promise what the referee could not give. In run A of the blind test a coffee-room keeper's words, written by the author, told him to come round the back and do the pots; the referee refused all five of his tries to work, because work is allowed only at a person's employer or by the market's casual chance, and no rule turns words into a job. The author had decided an outcome, which rule 3 leaves to the referee. Tested only with the stand-ins, which never ask for work. | Gus, 12 December: "In A Gus seemed to find a job at around 13:00 but was unable to work." | Anything a person can offer in words (work, a bed, a meeting) either goes through the referee's rules and seeded dice, with the author told what was decided, or the author is told not to offer it. Read a real run's refusals before calling it sound: each is a place where the words and the world disagree. |
| 61 | The list under his diary ("What it rests on") gave every thought he had, one every 15 to 20 minutes while he waited by a door: 114 lines under diary A, 39 of them thoughts. It had only been read with the stand-in, which thinks in a line. | Gus, 12 December: "The logs in A a far too repetitive and too many words for me to follow along." | What Gus reads is tried on a real run before it is called done, and its length is checked like anything else he is to follow. |
| 62 | His mind was shown more than a man from 2026 could make sense of: his purse as a total in shillings and pence, every place within six minutes' walk by name and price, and every way out of the district with its walking time. Both runs reckoned in shillings and pence from his first minute; run B knew what Lyons was and where a street lay. Rule 4 had been read as what he could see, not what he could understand. | Gus, 12 December: money, street names, Lyons. | Rule 4 covers understanding as well as sight, but Gus settled how (14 December, job 21 (c)): his mind is shown the world as anyone in it is, and `mind.md` and his feedback limit what he understands of it. Try it in test 1: what a coin is worth, the way to a street, what a firm is. |
| 63 | The list Gus reads names each person he speaks to and nothing more, and his mind is told what someone does only while they are at work. | Gus, 12 December: "It should say what the job is of the person he's talking to." | Wherever a person appears in what Gus reads, say what they do, as the pack has it, marked genuine where it is (Gus, 13 December: "mention when something is genuine"); in what a mind is shown, only what could be seen of it. |
| 64 | His mind said the same words about itself aloud, thought after thought, and read as a machine showing its instructions. | Gus, 12 December: "it just comes across robotic." | When a mind keeps repeating the same words about how it goes about things, read the whole run's thoughts for it before showing a diary, and take the wording to Gus: `mind.md` is his, and is changed only with his yes to the exact words. |
| 65 | The nightly task's prompt told it to attach its two repos with add_repo. A session a scheduled task starts has no add_repo and no connectors, so its first night (13 December, 03:17) found nothing to run and did nothing. | Found by me on 13 December, reading that night's session when Gus asked to "check last night". | A scheduled task's repos are attached on the task's own page (claude.ai/code/routines/ID, Repositories), which clones them side by side into `/home/user` before it starts; its prompt checks they are there and stops if not. Try a new task with "Run now" before its first night. |
| 66 | The dashboard was called "in the 1927 style" and rested on nothing checked: a font of 2011 whose own notes say it "suggests" the 1920s, a sunburst clock of my own, colours by eye. One part had a real link to 1927 (Futura, through a free lookalike), and that was luck. | Gus, 13 December: "what were your reference points for this styling being from 1927?" | Anything shown to Gus as of the period, a look as much as a fact of the world, names what it rests on, looked up, and says plainly what is chosen by eye; it is checked before it is shown, not after he asks. |
| 67 | A scratch folder for drafts had its `docs` as a link into the repo's own `docs`, so the dashboard's notes, written "outside" the repo, were in its working tree; `tools/save.py` commits everything, and drafts of `docs/dashboard.md` went into job 23's save and job 24's take-save, before job 24's work was meant to go in (rule 11). Nothing private was in them. | Found by this chat, 13 December, 07:49, when `git status` showed the file as changed, not new. | A draft folder holds copies, never links into the repo. Before every save, read `git status --short` and account for each file in it against the job being saved. |
| 68 | What Gus read was full of the build's workings: his diary carried a note on how it was written, what it rests on and a check; his dashboard carried jobs, chats, costs, the judge and the sources of its own look; his page of questions carried job numbers and "Checked against"; and each chat's report to him listed what was verified and what was not, because the opening of `CLAUDE.md` asked for it. | Gus, 13 December, 08:14: "There's too much informationgiven to me across this project ... Any checks or rules are for your own reference and not something i need to be aware of". | What Gus sees, and what a chat says to him, is 1927 Gus's story and what needs him; checks, rules and how the build works stay in the repo unless he asks (the opening of `CLAUDE.md`). Before anything is shown or said to him: does it tell the story, or need him? If neither, it stays out. |
| 69 | I told Gus to add the "Claude Code Remote" connector to the nightly task on its page, as if he could; it is not among his connectors and the page does not offer it. | Gus, 12 December: "the connector you desccribe doesvnt exist". | Never tell Gus where to click on a page you have not seen: check first (his connectors with ListConnectors, the task with get_trigger, the ledger and his page for what another chat has done since) and say plainly what you could not check. The way that worked, the next morning in another chat: he attached both repos on the task's own page. |
| 70 | What waited for Gus was spread over chats, his page and a separate form, in long messages with links, task ids and options he had to piece together. | Gus, 13 December: "Stop confusing me with too much information going across different chats. Super simple." | Everything that waits for Gus is a question on his dashboard, one decision each, tapped or spoken (standing rule 13); in a chat, a line or two at most. |
| 71 | His dashboard's "Send my answers to Claude" was built on the connector's `send_message`, which no page is given; it failed the first time he pressed it, and the page hid why. | Gus, 13 December: "it couldnt send to the chat. find out why before we go through them". | Before a page uses a capability, read what `describe_capabilities` says of it for that capability, and build only on the tools it says a page gets; a page shows the error's own words when a call fails. |
| 72 | A question on his dashboard used the builder's word: "If a job dies half-way". He had to ask what it meant. | Gus, 13 December, on his dashboard: "What do you mean by a job dying?" | A question on his dashboard says what a thing is in his words before asking about it: no ledger, job, session or rule words unexplained (rule 13). |
| 73 | The evening before, I told Gus: "In the morning, open your dashboard to read day 3", without checking how the page gets a new day. `docs/dashboard.md` already said the nightly run cannot bring it up to date and a chat with the artifact tools must. He opened it and saw nothing new, though day 3 had been saved at 03:19. | Gus, 14 December: "did it happen? My app hasnt updated with anything?" | Before telling Gus where something will appear, check what puts it there (the page's own doc) and whether anything does it without a chat. A step that still needs a chat is made to happen by itself (job 39), or done before he looks; it is never left for him to find missing. |
| 74 | At 08:10 on 15 December I put three lines into his mind on his allow without reading his dashboard's answers again; his yes to a fourth, given at 06:43 that morning, waited a day for the next morning refresh. Nothing was lost, and it reached his mind a night later than it could have. | Found by this chat, 16 December, 04:18, on the morning refresh. | Before acting on his dashboard, read its `answers` again at that moment, not only when the chat woke (rule 13); the morning refresh is a backstop, not the only read. |
| 75 | Nights beyond the district were free and left his body as it was: on days 4 to 6 he went over Waterloo Bridge each night with no bed paid for, and came back at eight with the same money (1s 8d at night, 1s 8d next morning). | Gus, 17 December: "it definitely shouldn't be free. And unless he's walking, he should have to pay for travel." | "Not simulated" never means free or restful: anything a man would pay for or feel off the map is charged and told on his body, from the pack's figures (job 34, `lw/beyond.py`). |
| 76 | The 6s on day 6 came from the market's morning call-on (a guessed 35% chance and a morning porter's pay), given to him in a dining room in the evening, because the referee never checked the place; the guide's "market id" was a note, not a check. His mind could also have claimed a casual day's pay anywhere by writing `"casual": true` into `work`. | Found by this chat on 17 December, answering Gus's question of how he got the money. | A note in the mind's guide is not a rule: the referee checks it. Fields that pay or decide (`casual`) are the referee's and are taken off any intent a mind sends (`Engine._try`). |
| 77 | A line of `mind.md` (its words are kept in `living-worlds-gus`, trap 55) was read by the mind as a warning: all six diaries have him telling himself not to get ahead of himself, as a reason to hold back, while he stood at doors. | Gus, 17 December, 22:09: "we need to amend the weighting you're giving to this 'gets ahead of himself' comment. It's coming up in nearly every conversation." | A flaw in his mind says when it shows and how, never what to beware of; and the diaries are read for a trait turned into advice to himself, which plays as timidity. |
| 78 | His dashboard kept every settled question under "Settled", with what he said and what was done, and a clock on the poster: neither tells the story nor needs him, though job 26 and trap 68 had settled that is all he sees. | Gus, 17 December: "you dont need to display the settled answers, they're cluttering the app"; "the clock is also unecessary". | Before anything goes on his dashboard, ask of it what trap 68 asks: does it tell 1927 Gus's story or need him now? A settled question leaves the page; the record of it is `docs/FOR_GUS.md`. |
| 79 | The nightly run of 18 December was refused by the AI service (403, "Access restricted by network policy"), and the morning refresh told Gus, on his dashboard and here, that the restriction was on the account the key was made on, and asked him to lift it there; he tapped to fix it. The guide for the cloud machines names that very answer: a cloud session refuses a key from another organisation, a Claude Console key included. | Found by this chat at 06:29, reading that guide after Gus's tap, before re-running. | When anything about the cloud machine or its network blocks the work, read its guide (`read_documentation`) before saying what the cause is; a refusal's own words ("Contact IT Administrator") are not a diagnosis. |
| 80 | The judge carried seventeen faults for up to seven nights, his age in the open ledger among them, and said each night that no job was waiting to mend them; every chat in that time read the ledger and his dashboard, and took or refreshed what they asked, but none read the judge's report. | Found by this chat on 20 December, reading the judge's report when Gus asked "any work need doing?" | A chat that takes the next job reads the judge's latest report first; a fault it carries with no job to mend it is queued on the ledger (or put to Gus, if it needs him) before the next job is taken. |
| 81 | His diary was asked for "for nobody but yourself" from the day it was built (10 December), though Gus had said on 8 December that 1927 Gus knows Gus reads it, and again on 14 December that the diary connects him to himself in his own time. Lines went into his mind saying so, and the ask the builder wrote went on contradicting them every night. Nothing carried what he was working towards from one choice to the next either, so each choice was made by a man looking for his next meal. | Gus, 20 December: "it reads like he is just some guy in 1927 that has no job". | **When Gus says who a piece of writing is for or what a person is about, read every ask the builder wrote for that mind, not only his mind's own page: an ask can undo a line.** His diary is written to Gus; he keeps a note of his plan that every choice is shown (`lw/aims.py`); a test holds that the diary's ask names Gus. |
| 82 | Star signs, built on 17 December, shaped only a world made fresh. The builder chose that the running world keep its people as made, and wrote that in the build log and the signs' page, not among the choices for Gus to overrule; so nobody in the world he reads about had a sign. From 18 December the nightly run printed that people started with no birthday, and it was noted, not looked into. | Gus, 20 December: "Star sign stuff should be running now". | A change that shapes people when they are made says whether it reaches his running world. If it does not, either carry it over or put that on `docs/FOR_GUS.md` section 2 as a choice for him to overrule. A warning the run prints is looked into the day it is first seen, or queued on the ledger. |
| 83 | His birthday and age were treated as private from 13 December: kept out of this repo, flagged by the judge for a week, taken out of job 36's title, read at run time from his private store and kept from his own mind. He had never asked for that: on 13 December the builder chose it, because the repo is public, and wrote the choice in the answers table in the column for his words. | Gus, 20 December, about 22:35: "i dont get why yo're being so restrictive on knowledge of his birthday, it literally doesnt matter if its public and it seems like you're adding complexity where its not needed". | Keep private only what Gus has asked to keep so (his interview, the words of his mind's lines, his feedback, his key). A caution of the builder's is written as the builder's, never in the column for his words, and when it adds work it goes on `docs/FOR_GUS.md` section 2 as a choice for him to overrule. |
| 84 | A step the referee refused was written in the log with its reason, and his mind was never told either. With a rule in the letters that one he had not yet asked about barred every other to that place, for ever, he tried the same letter at the same door every quarter of an hour, on two days, was late for one turn and missed another. The log showed the refusals from the first day; no bar or report looked for them. | Gus, 23 December: "Is there something wrong in the build where Gus can’t hand in a letter and gets stuck? He spent several hours outside the bbc trying to hand a letter in?" | Whatever the referee refuses him, he knows, with why, at his next choice. A rule that bars a step says when it lifts. When a step is refused twice running in a day's log, look at it before Gus does. |
| 85 | When the code changed during day 12 (job 65's save), the live step ran the day on again from a copy of the commit it began with, as designed, but put the copy in the temporary folder. That code finds his mind next to itself, not through the store it is handed, so every hourly step from about 20:30 on 23 December failed with his mind not found, and day 12 was not closed at midnight. The fallback had never been run outside a test that used the stand-in mind. | Found by the morning refresh of 24 December (the dashboard had no new day). | A copy of the code run for real goes where the repo sits, beside his store (`_pin_tree` in `tools/live.py`). Before trusting a fallback, run it once against the real store's paths, even with nothing played: a path worked out from the code's own place follows the copy, not the store. |
| 86 | The live step took "no whole save could be read" to mean "he has not arrived yet". One failed fetch of the saves on a day in January would have begun him again from Charing Cross, played a whole day with the real mind, and written over days Gus had read. | Read in the code while building the fresh start (job 62, 27 December); it had never happened. | The absence of a thing is not proof that it was never there. The step now compares the last day in the store with the last whole save and plays nothing if they differ. Where a missing file starts something afresh, make the fresh start its own order, never the way an error looks. |
| 87 | His mind was shown the last hour of talk, five notable things and a 160-word note of his own, and nothing else of his days. On 9 January he walked between the Savoy and the BBC ten times in eighteen minutes; he put one question to one person three and four times a day; and his note carried a mistake about the BBC for nine days that a man had corrected on his first morning. | Found by the independent review of 30 December, not by the builder. | A mind that acts over days is shown its own days: what it has done today, a line for each day before, and what it has asked each person and been told (`lw/own.py`). Before a trial is called a trial, count from the log how often he puts the same thing to the same person and how often he goes back to a place with nothing new. |
| 88 | A step the referee turned away was logged twice, once with its reason and once without (`_attempt` over `_apply`), so 185 refusals were counted where far fewer were tried, and many steps (work before the hour, a bed where he was not standing) were turned away with no reason at all. | The independent review of the 18-day trial that Gus sent on 30 December; checked against the logs and the code by the builder, and it held. | One refusal, one line, always with a plain reason he could act on (`Engine._why_not`); a test tries each silent kind. |
| 89 | Whoever wrote a person's words was told who they were and what had been said, and was forbidden events, places and any name but a workmate's. So nobody he met could tell him anything, and on 5 January the cook who takes people on at the dining rooms said hiring was "for the governor": nothing had told the author who hires. Of twenty thoughts by the ten around him, eighteen were to do nothing, as their brief had told them most people do. | The independent review of the 18-day trial that Gus sent on 30 December; checked against the logs and the code by the builder, and it held. | Whoever speaks for a person is given that person's workplace as the world has it (who takes people on, who works there, what work is given), their patch, and what has already been said and kept; a reply may not contradict them, and what it newly says is kept and stays true (`lw/people.py`, `Engine.said_true`). A brief that says "mostly do nothing" gets nothing. |
| 90 | The referee read nothing he said: asking for work was a roll on the place, the hour and how he looked, and a letter was one roll three ways, so four letters to the BBC came out unread, unread, not liked and liked whatever was in them. A man whose strength is talking was playing a fruit machine, and every review of the dice missed it because each roll was fair. | The independent review of the 18-day trial that Gus sent on 30 December; checked against the logs and the code by the builder, and it held. | Where the mind's own words are the act (an asking, a letter), judge the words against who receives them before the dice, and let that move the odds (`lw/words.py`). The dice keep the last word. |
| 91 | A call was put to Gus on the kind of step (any asking, any letter, any bet, any bed), and the two other ways his mind set out were never tried against the world. So on 14 January Gus chose a bet where nobody was taking bets, and on the 15th a room that could not be had, and each was refused once chosen; and he was called on a shilling flutter and on the fifth knock at one door. | The independent review of the 18-day trial that Gus sent on 30 December; checked against the logs and the code by the builder, and it held. | Before a choice goes to Gus, check every way against the world as it stands (`live.possible`), and call him on what stands to be lost or gained (`live.stakes`), not on what kind of step it is. |
| 92 | Television Ltd was read from the 1927 directory at Motograph House on 3 December and written into the street reading, and for four weeks was not a place: only kinds of place that feed, lodge or employ had been made premises, so the one door in the district behind which his own century was being invented did not exist. Nothing true could be found out by asking, because the people of a place knew nothing of it. | The same review of 30 December; the directory reading of 3 December (`street_directory_1927.yaml`, p.648) had it all along. | When a street is read, anything in it that a man from the future would cross London for is made a place, and what is true of a place is written beside it with its source (`finds.yaml`), so the people there can tell of it. A world is checked for what there is to find, not only for where to eat and sleep. |
| 93 | Adding a place to the pack (Television Ltd, job 76) stopped the day that was being played: a running day cannot take a new map, the step said so and played nothing, and the rehearsal's last day stood still from 14:09 to the next save. The builder's own page said a changed map is refused, and the builder added a place on a day that was live. | The 15:07 step of 30 December played nothing; read by the chat that made the change. | Before a save that adds, removes or re-kinds a place, look whether a day is being played. A day with its pin is now played on with the code and pack it was begun with (`tools/live.py`, job 80), so the map can change under a live day; a day with no pin still cannot be carried over. |
| 94 | Nothing counted what the simulator spent. The builder gave Gus costs from guesses ("about $8", then "$80 to $100 a month"), ran test days on a dearer model, and the API account reached its month's limit at 18:20 on 30 December, the evening before he was due: every step refused until the month turns. | The Opus test days stopped part-way; Gus, 23:27: "Well I need it to fit into the $100 budget each month". | His budget is in his store and every step is paced by it (`tools/budget.py`, job 81); everything spent is written down. Before asking for a paid run, look at what the month has left and give its cost from the last run's figures, as a figure and whose it is. |
| 95 | The store's own records showed about $20 spent in a month the account called spent at "$100": the simulator cannot see the account, only what it spends itself. | Adding up the days' logs, the tests and the exam on 30 December after Gus named his budget. | Where the account and the store disagree, say so to Gus at once with both figures; do not explain the gap by guessing. Only his Console shows what else was spent or which limit was reached. |
| 96 | Both saves of job 81 were green here and red on GitHub's run of the bars: two new tests had the step commit in a scratch store, and GitHub's machine has no git name. The second save was made without looking at the first one's result, and the ledger called the job saved. | The judge's report of 31 December, read with `gh`. | A test that makes anything commit sets the four git names itself (`monkeypatch.setenv`, as `tests/test_exam.py` does). After a save, read GitHub's result for it before the next save and before calling the job done; green here is not green there. |
| 97 | Day 2 of his live run stopped at 00:09 on 2 January 2027 and every step after it played nothing. He had made a choice at the stroke of midnight, the last of day 1: the save of day 1 carried it, but day 2's tape was taken from the log by the clock, from midnight on, so it took that choice too, and no later step, starting from the save, was ever asked for it. The step that made the tape had nothing to play back and saw nothing wrong. | The live step's own report at 04:09, read by the morning refresh; reproduced with the stand-in mind against his store, writing nothing. | A day's tape is what was logged after the day's save, by the log's order, not by the clock: a moment at a boundary belongs to the day whose run logged it. Where two runs meet (a day and the next, a save and a replay), test a moment that falls exactly on the join. |

---

## Part 3. What WC2 cost, as far as the record shows

**Verified from the commit history and `docs/counts.md`:**

- 30 November (evening) to 3 December (morning): 36 saves to `main` before this log, in six bursts of work.
- 101 streets read, 1,830 entries written down, 1,272 with a named occupier; 1,113 shops and eating
  places and 220 pubs on the map; 778 real people. That is 101 of the 502 named streets on today's map
  of the box, so the district is about one-fifth read by count of streets (more by length of frontage,
  since the main streets came first; not measured).
- Outside the repo: about 660 page pictures and enlargements of the directory (93 MB), map tiles (48 MB),
  Goad sheets (55 MB).

**Not known:** how long the reading took. The times of the saves do not measure it: on the morning of
2 December four saves of nineteen streets landed within 32 minutes, which is faster than they can have
been read, so batches were read earlier and saved together (my inference). From now on the log records it.

**Still owed on WC2 before it is a model to copy:** a second reading of every street; the door bar; the
rest of the streets; households; the 150 unchecked prices, wages and hours. The full list is
`docs/verification_queue.md`.

---

## Part 4. The log

Entries before 3 December are rebuilt from the commit history and the status page; the save is named
so each can be checked. Times are London time.

**30 November, evening.** The engine: world database, clock, old money, streets, opening hours,
routines, referee, the slot for a mind. First district from general knowledge and a first reading of
the pub list. (`2c2f26e`, `ccb951d`)

**1 December, morning.** Pub list audited with a plain parser: 113 in WC2, eight more than the first
reading. Street network from OpenStreetMap; doors placed from addresses; first blind door check, 20 of
30. Found where the allowed-sites list lives. (`fe3189b`, `e634ce5`, `5647d2a`)

**1 December, daytime (Gus).** Save to `main`. WC2 first. Bought the 1927 directory. Use the real people
the sources name; stage nothing. Large buildings have their own rule. A pub inside the map goes in.

**1 December, evening.** The directory arrived with text-copying locked, so it is read as pictures.
43 streets read (the first nine at low zoom, which was a mistake: they are owed a second reading).
Doors placed between printed corners. Real licensees keep the pubs. 60 pubs of other districts added.
The first 204 shops and eating places, with their keepers. Rupert street found to be renumbered.
(`b8f8462` to `fc57304`)

**2 December, early morning.** 19 streets, most of them Soho; Wardour street alone gave 99 shops.
D'Arblay, Berwick and Brewer streets read as far as the old west edge. Pubs past the edge set aside.
Wilson street corrected. (`3cd7936` to `d9e5882`)

**2 December, daytime (another chat with Gus).** Local news from the papers and a phone line to 1927
Gus added to the plan. Findmypast and Ancestry put on hold after their terms were read.

**2 December, night, to 00:27 on the 3rd.** 39 streets: 24 small WC2 streets, then High street (St
Giles), High Holborn, New Oxford, Museum and Great Russell streets, the east end of Oxford street and
the south end of Tottenham Court road, and eight more. The wrong-side fault, the round-the-block fault,
the block-point rule and the same-sign rule all date from this night. Courts used as corners. Every pub
then in the pack found on the printed page. Second blind check, 25 of 30. Counts moved into a generated
file. (`40533d2` to `95f55cc`)

**3 December, 06:33 to 06:52.** Gus: include Regent Street; hotels printed like licensed houses stay
hotels; and is every building only its ground floor? The west edge moved: 117 more streets, 31 pubs,
two namesake faults mended before saving. (`893cf72`)

**3 December, 07:02 to 07:16.** Gus asked whether Goad's plans are online. Found: 1888-89 sheets on
Wikimedia Commons; the 1923-57 set on paper at The London Archives. Looked at through Gus's browser
because the workspace could not reach Wikimedia. (`ef95822`)

**3 December, 07:30 to 07:55.** Gus allowed the three Wikimedia sites and asked for this log.
Fetched both Goad volumes (54 pictures; the full-size files and the search API refused, the standard
smaller size worked). Read King street on sheet 189 against the 1927 page: the numbering agrees, every
building has a storey count, nine say something about upstairs (`docs/goad_trial.md`). Helper scripts
moved into the repo. Standing rule 9 added. Lesson for the playbook: a second map source is worth
reading beside the directory, and the pack's folder must become a setting before a second district.

**3 December, 08:06 to 08:30.** Gus chose option (c) for floors: a rule of thumb now, checked against Goad. A new
workspace, so the repo was cloned and both Goad volumes fetched again (the search page `Special:MediaSearch` gave the
titles when the API refused). `tools/floors.py` written: 79 shops upstairs at 71 addresses, every other place at
street level, graded `unverified` with a new source `floor-rule-of-thumb`; the engine loads the floor, a mind is told
when a place is upstairs, and the viewer shows it. Two tests added (50). Goad's plan read at 29 of the 71 addresses,
all in Soho (`packs/wc2_1927/goad_1888.csv`, new source `goad-1888-89`): every building had room; five had no shop at
street level in 1888-89. Found on the way: trap 23 (my own range mistake, mended before saving) and trap 24 (Old
Compton street renumbered). **Checked:** each Goad reading by eye at enlargement; the rule's output by reading every
upstairs row. **Not checked:** the 42 other addresses; whether any 1889 building still stood in 1927; whether the
trade lists are right. (`docs/floors.md`)

**3 December, 23:21 to 23:37.** Gus asked whether this chat knew of the floors rule. It did not until it fetched:
another chat had saved it that morning (trap 25). He then agreed that a failed check against Goad should act.
`check_against_goad` in `tools/floors.py` now sends the likeliest shop front back to street level where the building
had too few floors (nowhere yet), and marks a business doubtful where there was no shop at street level in 1888-89
(six businesses at five addresses). The mark reaches the world database and the viewer, never a mind. Two tests
added (52). The viewer page was republished; it had not been since the morning, so it had not shown floors at all.
Gus also asked for people to behave like people: nobody is out on New Year's morning. Measured (53 of 4,325 awake at
half past midnight, all at work indoors) and added to the plan as a loop of its own; nothing built. **Checked:**
every old column of `floors.csv` is unchanged by the rewrite, compared cell by cell; each case in the new test; the
page's own script against the new data. **Not checked:** the too-few-floors rule on a real house, since none fails;
how the published page looks on screen.

**4 December, 00:17 to 00:25.** Gus asked for the statements about New Year to be checked, and whether New Year
really was no great occasion in 1927. Searched the web: the bank-holiday history, reports of New Year's Eve in London
for 1921, 1922, 1926 and 1929, and Hansard on late licences (`docs/new_year_1927.md`). Found: an ordinary working
Saturday, after a big night. **Checked:** each line of that page against the search result or page it came from.
**Not checked:** the London papers themselves; the one report of the night of 31 December 1926 is known only from a
one-line summary, because Trove would not serve the article. Gus also steered the floors work: research what
buildings were like and apply a rule of thumb, in place of reading Goad house by house. Recorded; not started.

**4 December, 00:32 to 00:48.** Gus: run both jobs, storeys and floors first. Researched what the buildings were
like (Survey of London on Soho and on Shaftesbury Avenue and Charing Cross Road; the 80-foot limit of the 1894
Building Act) and wrote `tools/buildings.py`: storeys for 1,335 shops, eating places and pubs, and a floor for each of
the 79 upstairs places. The 37 King street readings went into `goad_1888.csv` (66 houses read). New sources
`survey-of-london-33-34` and `building-rule-of-thumb`; five figures under `building.` in `consts.yaml`; two tests
(54). **Checked:** the rule against the 66 houses read, each set aside in turn (55 within half a storey, 59 within
one); every figure in `docs/buildings.md` against the tool's output or the search result it came from. **Not
checked:** the Survey of London pages themselves (read through a summary); any main street; whether a house of 1889
stood in 1927. Lesson for the playbook (step 9): sample each kind of street before trusting a rule built from the sample.

**4 December, 00:48 to 01:30.** The second job of Gus's "run them": the night of 31 December. The run now begins at
six that evening (`sim.start`); occasions are graded lines in the pack (`occasion.nye1926.` hotel parties, street
crowds, St Paul's, watch-night services); 1,700 invented visitors; two squares and a way off the map by Fleet
Street; hotel staff kept on; a mind is told what is going on where it stands; the page shows the evening as a day
of its own and marks visitors. New source `new-year-reports`; nine modelling figures (`sim.start`, `start.evening_`,
`outing.`, `visitor.`); seven tests (61). **Checked:** tests and the thirty-day soak (no rule broken, nobody late,
same seed same history, also across separate runs of the program); who is where at twelve hours of the night; the
first evening's meals and bedtimes against an ordinary Friday; every figure in `docs/new_year_1927.md` section 3 and
in the status page against a run; each note in the pack against the research page (one failed: trap 27, then
sourced by a search); the page's script run against the new data in a stub, and the page itself looked at in a copy of the viewer inside
the workspace (ten to midnight on 31 December, a change of day and back, Play), which had not been possible before.
After that look, Play was made to run on past midnight into the next day (saved at 01:30). **Not checked:** any of the numbers of
people, chances or clock times against a source, because none was found; whether Piccadilly Circus and Trafalgar
Square filled on that night; whether the six churches held a service; the London papers themselves (the 1936 report
is an excerpt, the 1926 one a summary line, the 1925 one a page that names no source); the page in Gus's own
browser; the cards for a person and a place by eye (only in the stub). **Not built:** police beats, cabs, late transport, coffee-stall trade, restaurants and clubs. Lessons for
the playbook: step 12 and traps 26 to 28.

**4 December, 06:33 to 06:45.** Gus asked for options for a character engine: people who behave as if they had
agency, with hungover lateness on New Year's Day as his example. Nothing built. The options, what I would choose
and what he has to decide are in `docs/character_engine.md`. **Checked:** what a person is in the engine today,
by reading the code and counting from a run (drink changes only the purse; 1,063 drank on 31 December, none more
than three pints; nobody can be late because the engine wakes everyone on the minute; a person decides about
eleven times a day; the circle of acquaintance is never consulted); the cost of Stanford's 25-character town and
the existence of the New Survey's leisure volume, by search. **Not checked:** how often people were late in 1927
(no source); the two papers on large simulations beyond their search summaries; today's prices for language
models; my estimates of how long each option takes to build. Lesson for the playbook, if B is chosen: decide what
a person is before deciding how they choose.

**4 December, 20:22 to 20:45.** Gus decided the character engine (staged route; cast and author; real people get
invented characters; "nobody is late" retired; households forward) and then set the order: bodies, traits and
wants, households, plans and promises, saving after each. Stage one built: drink tells and wears off, a morning can
go wrong by seeded dice, every lateness carries its cause, a person remembers. New source `character-engine`,
thirteen figures under `body.` and `record.`, new file `lw/record.py`, five tests (66). The soak's condition "no
late arrivals" became "none without a cause, and lateness holds steady". **Checked:** thirty days by hand before
the tests were written (who sleeps through, why, and how many are late each day); tiredness on waking at three
rates of recovery, to choose one; tests and soak. **Not checked:** any figure against a source (none found); the
too-ill-to-get-up path on a real night, since nobody drinks enough yet (a forced case tests it). Lesson for the
playbook: when a bar is retired, write its replacement into the soak in the same save, or nothing guards the gap.

**4 December, 20:52 to 20:57.** Gus asked, from another chat, that the project check itself for one-sidedness:
realism means the good and the ordinary as well as things going wrong, unless he asks for one side. Added standing
rule 10 to `CLAUDE.md` and trap 29. Nothing in the engine changed. **Checked:** that stage one and the order of work
in `docs/character_engine.md` section 0 name no aim for people doing well; tests and soak. **Not checked:** whether
stage two, being built in the other chat as this was saved, already covers the good side; that chat had not saved
it. Lesson for the playbook: name both sides of a behaviour before choosing its figures.

**4 December, 20:45 to 21:10.** Stage two of the character engine: traits and competing wants (`lw/character.py`),
and measures for the new bars (`lw/measures.py`). Gus added standing rule 10 while it was being built, so both
sides went in before the save. **What it lets go wrong:** lateness by character, heavy nights, pay docked, a loan
unpaid. **What it lets go right:** a rise after good weeks, money put by and drawn on, a meal lent by a neighbour
and paid back, company because a friend asked. Twenty-two figures, all graded as guesses; seven tests (73).
**Checked:** thirty days counted before the tests were written (pub evenings by leaning and by day, pints in a
night, causes on 1 January, rises by steadiness, savings by carefulness, loans and repayments); each cell of the
rule 10 table against that run; tests of both sides; the soak with three new bars. **Not checked:** any figure
against a source. **Mistakes found before saving:** someone walked to a pub five minutes before it shut and could
then decide nothing (the engine's "could not decide" count caught it); a person with money in hand but no time to
eat drew on savings eight times running (the same count caught it); an apostrophe broke the page's script (the
stub caught it). Lesson for the playbook: after adding any choice that can be made again at once, look at the
"could not decide" count before anything else.

**4 December, 21:10 to 21:30.** Stage three of the character engine: households (`lw/household.py`). New source
`census-1921`: Tables 23, 39, 70 and 71 of the 1921 census, found by search and read through a page reader on A
Vision of Britain (the site the workspace itself cannot reach). Marriage by age and sex, and children by the
parent's age, are from it; ten figures about money are guesses. "Mrs" and "Miss" are kept where the directory
prints them. **What it lets go wrong:** housekeeping short of the family's need; pocket money kept while it is.
**What it lets go right:** families kept in full; pocket money given up to make the housekeeping up; someone at
home to get a person up; an evening at home. Four tests (77). **Checked:** the dice against the census rows (men
of 35 to 44: 84 in 100 married against the census's 83; 2.06 children against 2.05); two census figures that
appear in more than one table agree as read; each cell of the rule 10 table against a thirty-day run; tests and
soak. **Not checked:** the census tables by eye; whether England and Wales in 1921 is a fair stand-in for people
who work in WC2 in 1927; any figure about money. Lesson for the playbook: a table the workspace cannot fetch may
still be readable through search and a page reader; say so in the source's note, and grade it for that.

**4 December, 21:30 to 22:00.** Stage four of the character engine: plans and promises (`lw/promises.py`). A
weekly evening for one person in seven; arrangements made between friends, or asked for by a mind, as an intent
the referee decides; a promise weighed when it is time to set out; regard between people who know each other; a
loan repaid or put off by steadiness. Ten figures, all guesses; three tests (80); a promise bar in the soak.
**What it lets go wrong:** a word broken, a friend left waiting, a loan put off. **What it lets go right:** a
friend met as arranged, a loan repaid, regard that grows. **Checked:** thirty days counted before the tests
(made, kept, broken and why, by steadiness; regard); each cell of the rule 10 table against the final run; that
what is arranged is carried out, by a test; tests and soak. **Not checked:** any figure against a source.
**Mistakes found before saving:** the first draw gave half the district a weekly evening and pub visits rose by
a third (cut to one in seven, and to people in work); the soak then FAILED, rightly: 22 people were late for work
with no cause in the log, because a promise had kept them in the pub. Work now comes first. Two people sharing a
name broke a test's lookup (17 names are borne by two people). Lesson for the playbook: the bar "every lateness
has a cause" also catches new ways of being late that nobody meant to add; when it fails, decide whether the new
cause is real before logging it as one.

**4 December, 23:02 to 23:55, and 5 December, 06:51 to 07:20.** A reviewer to stand in for Gus between his visits
(his question of 23:02, three steers at 23:16, go-ahead at 23:24). `docs/gus_feedback.md`: his feedback in his own
words, who decides what, and a test of whether a fresh reviewer raises what he raised. New tool `tools/look.py`,
which makes the look pack a reviewer starts from. The save `a5e50c3` is kept as the branch
`checkpoint/2026-12-04-human-in-the-loop`. Nothing is scheduled. The engine did not change, so rule 10 has nothing
to weigh. **The test:** five snapshots, one from just before each of his catches; a fresh read-only helper on the
strongest model for each; the scoring rule written first. Clean pass: one raised, two partly, two missed. A second
pass on the three not raised, with a paragraph added to the brief: one raised, one partly, one missed; not a clean
test, because the paragraph was written knowing what was missed. **Checked:** what a helper of each kind is shown
when it starts, by asking one; each snapshot's own pages for the catch; every score against the reviewer's own
report; ten of the reviewers' counts in today's run, by a script of my own (the table in section 5 of the page);
tests and soak before saving. **Not checked:** Gus's words against the chat's original turns from before
4 December (they are quoted from its running record); that the reviewers opened nothing outside their folders
(their word); anything a reviewer said about London in 1927; whether a scheduled run can reach the repo and save;
whether a cheaper model reviews as well. **Mistakes found:** traps 30 to 33; and the first snapshot for catch A
was taken one save too late and retaken. **What the reviewers found in the simulation itself,** now on the status
page under 'What is simplified or missing': everyone at a workplace eats at the same minute, over a thousand of
them at one invented stall; shops and pubs stand open with nobody in them meanwhile; the Corner Houses have no
staff on Saturday evening; and most of New Year's morning's lateness is the eating places' 04:45 start. None of
these is mended: they wait on Gus's answer to the first question in section 8 of the page. Lesson for the
playbook: step 13.

**6 December, 15:14 to 15:25.** A handover from another chat with Gus, which had drawn a map of every agent a
living London needs and a design for the Claude agents to build it (project pages, not in the repo). Its pages
were read first: the map review, the team review, the build team and the agent map. Gus's seven rulings of that
day are recorded in his words in `docs/gus_feedback.md`, section 2, with two more open questions in section 8,
and noted on the status page. The words for an exception to standing rule 2 (steering a later notable to their
first recorded day) were drafted and put to him; **the rule itself is unchanged.** Nothing in the engine changed,
so rule 10 has nothing to weigh. **Checked:** each quote against his handover message; that the repo stood where
that chat read it (`65d822d`, with no `.claude` or `.github` folder); tests and soak. **Not checked:** the other
chat's conversation, where the rulings were first given; the period facts on the agent map, which that page
itself marks as leads. Lesson for the playbook: a ruling given in another chat is not in force for a builder
until it is written into the repo, in Gus's words, with where it came from (step 9).

**6 December, 15:25 to 16:05.** Bruce House, from the same handover (finding 10 of the map review). New source
`westminster-moh-1926`. The house is graded documented from it, with `lodgers: men` and `licensed_for: 715`;
`keep_to_licences` in `lw/popsynth.py` has anyone drawn for such a house who is not of the sex it took, or who
has family at home, change places with someone on their own housed elsewhere in the district; the queue gained a
section for what is still owed on a place a source confirms; one test (81); and the three scripts that measure
the status page's figures came into the repo. Rule 10: no behaviour, trait, want or event was added (only who
sleeps where), so there is no wrong and right to set down. **Checked:** the report's line, by fetching the page
again through a page reader (the wording the other chat found); who changed places (44 pairs, nobody sent beyond
the district, no real named person among them); that as many live in the district as before (1,210) and that
every count of marriage and children is unchanged; every figure on the status page, by running the measuring
scripts before and after and reading the differences; tests and soak. **Not checked:** the report's page by eye;
that Bruce House stood in Kemble street (general knowledge; that street is not read); who really lodged there
(the same table gives the house 42 deaths in 1926, which suggests older and poorer men than the district's
workers); whether the other 655 beds belong in the district's population. **Mistakes found before saving:** my
first fix changed how a household is drawn, so that everyone in the house was "alone", and left 39 of the 60
lodgers as married men living apart, an invention with nothing behind it; changing places invents nothing about
anyone. My first rule for who moves in would have put one real named keeper into the lodging house; a real
person is now taken last. Two stale figures on the status page (trap 35). Lesson for the playbook: step 7, and
traps 34 and 35.

**6 December, 16:05 to 16:25.** The questions the handover said to ask were put to Gus with options, eight in all,
and he answered each; they are recorded in `docs/gus_feedback.md`, section 2, with a limit of this chat's own on
what is invented for anyone alive today. The small version of the build team (a job ledger, a save script with a
check GitHub runs, one page of what waits for Gus, a judge on its own schedule, and an empty job as the first
test) was proposed to him in chat with what each costs and needs. **Nothing of it is built and nothing is
scheduled.** Nothing in the engine changed. **Checked:** each recorded answer against what the question card
returned; for the proposal, Claude's documentation on scheduled tasks and cloud environments as fetched that
afternoon, and GitHub's own page on what its checks cost a public repo. **Not checked:** anything in practice:
whether a scheduled run gets the repo, can save, can start a browser, or what it costs (the empty job is for
that); the seller's terms for keeping the directory's pages in a private repo (a search did not find their
wording). Lesson for the playbook: put the questions that block work to Gus as choices he can tap, and write
his choices into the repo the same hour, with a note of who wrote the options.

**6 December, 18:35 to 18:45.** The small version of the build team begun, at Gus's word of 18:34 (his words are
in `docs/gus_feedback.md`, section 2): `docs/LEDGER.md`, `docs/FOR_GUS.md`, standing rule 11 (read the ledger
first), `tools/save.py` and `requirements.txt`. From this save on a job is saved only by the save script. No
branch rule on main, by his word. The words for standing rule 2, with his three changes made, were shown to him
at 18:36 and are **not saved**. Nothing in the engine changed. **Checked:** that a red bar stops a save, in a
throwaway copy with a test broken on purpose (the script ended with 1 and committed nothing); that this save
was itself made by the script. **Not checked:** the script's stop when main has moved on GitHub, and its guard
against large files, neither of which anything has yet tripped; whether a fresh session keeps to rule 11, which
the empty job is for. Lesson for the playbook: step 7's last paragraph is now one command.

**6 December, 18:45 to 18:55.** GitHub's check, and the save script's other two stops. `.github/workflows/bars.yml`
has GitHub run `python tools/save.py --check` on every save to main: the tests, the thirty-day soak, and whether
the queue and the counts are up to date with the pack. Nothing is blocked by a red result; there is no branch
rule (Gus, 18:34). `requirements.txt` now names the versions the bars are run with here (PyYAML 6.0.3, pytest
9.1.1, on Python 3.13). Two mistakes found and made traps: 36 (a clock figure in a compared page) and 37 (times
written ahead of the clock; the ledger's were corrected). **Checked,** each in a throwaway copy: the script stops
with 3 before running anything when main has a save this copy lacks (a local stand-in for GitHub); it names a
3 MB file as not to be committed; and its `--check` finds the generated pages up to date when only the soak's
seconds differ. **Not checked when this was written:** whether GitHub accepts a workflow file pushed from this
workspace, and whether the check passes on GitHub's machine, which is also the first test of "same seed, same
history" on a second machine. The versions of GitHub's two standard steps (`checkout` and `setup-python`, both
v7) were read from their tags; their release notes were not read. The result is written into the ledger and the
status page once it is known.

**6 December, 18:55 to 19:40.** Job 1 of the ledger, at Gus's word of 18:34: the two faults the reviewers found,
a bar that sees an open shop or pub with nobody serving, both ways as rule 10 asks (`docs/serving.md`). **First,
what was left unsaid in the last entry:** GitHub accepted the check, and its first run, on `9b62f89`, ended green
in seven minutes with the same counts as here (read from GitHub's public record of the run). **Built:** the
engine counts who is serving at every place with staff of its own and writes each spell an open place has nobody
serving to the log, with why; the referee keeps the last one serving at their post; nobody is served where nobody
is serving, or seated where every seat is taken; people in shops have dinner and tea at times of their own inside
the Shops Act's hours (new source `shops-act-meal-times`, graded approximate), and everyone else stops by hunger
that differs from person to person; a dinner carried from home, a usual place to eat out, a meal in company;
going home to eat when the evening is free. Eleven lines under `meal.` in the pack, nine of them guesses. Six
tests (87). A fourth measuring script, `measure_serving.py`. **Rule 10.** *Wrong:* a dinner that waits on a
workmate (14,652 times in thirty days), a place found full (5,124), a counter kept alone and dinner eaten at it
(181), a dinner bought out because nobody put one up. *Right:* an open shop or pub never left (none in thirty
days); a dinner carried from home (34,223), oftener by the careful; a meal where a friend is eating (5,568); the
directory's own eating places with customers (192 to 207 of 247 on a weekday, where 5 to 27 had). Each cell
was counted from a run, and a test holds both lists. **Checked:** a week before and after with all four
measuring scripts, on an untouched copy of the last save and on this one; the thirty-day soak with the new bar;
that the bar fails when two people are made to stand idle in an open shop; one real shop's Monday read by eye
(A. J. Van Raalte, tobacconist, 59 St Martin's lane); that making the choice of eating place quicker left the
history unchanged (the same fingerprint before and after); the page's own script against the new data, in a
stub. **Not checked:** any figure but the Act's hours against a source; the Act of 1912 itself (three search
excerpts agree; the statute was not opened); whether small shops kept its hours; the page by eye. **Mistakes
found before saving:** traps 38 and 39; reading that one shop's Monday showed its keeper turned away from a full
stall and walking back with no dinner, so someone turned away now goes on to the next place; my first test
looked for a dining room with nobody serving at noon and there is none then. **Found and not mended:** rotas that
do not cover opening hours (trap 40), now a job on the ledger for Gus to place. **Two figures to know about:**
the status page said 3,207 people asleep at half past midnight on 1 January; the script now in the repo gives
3,206 for that version, one out, and I cannot say why. And rises fell from 55 to 36 with the chance unchanged:
people make more decisions in a day now, so the dice fall differently. The soak takes about 75 seconds here,
where it took about 60. Lesson for the playbook: step 14.

**6 December, 19:48 to 19:50.** Gus's three instructions of 19:37 (his words are in `docs/gus_feedback.md`,
section 2). (1) **Standing rule 2 now carries the exception for people who became notable later,** in his final
words, with his addition that the limit on sexual matter covers anyone while they are a child in the world.
Nothing of it is built. (2) **Rule 11 and the ledger made to agree** (trap 41): rule 11 stands; the ledger's
rules changed; `tools/ledger.py` takes a job, sets a state and adds a hand-over line, reading the clock itself.
(3) **The empty job:** its steps are in `.claude/agents/empty-job.md`; one run on Haiku 5.5 is to be set once
this save is on main. Nothing in the engine changed, so rule 10 has nothing to weigh. **Checked:** rule 2's
paragraph against his message, change by change; `tools/ledger.py` by using it for this save's own ledger
changes, and that it refuses to take a job while one is in hand (tried on a copy); tests and soak. **Not
checked:** anything about the scheduled run, which is what it is for. Job 1's save, `8ccb414`, reached main at
19:47.

**6 December, 20:47 to 21:12.** Gus's decisions of about 20:45 recorded in his words (go-live is his option A; his
order: rotas, his mind, arriving, talk, the daily run, his diary, the edges, a rehearsal by 23 December). The
ledger tool can add a job; the save script refuses any file that holds what looks like an API key. Then **job 7,
rotas** (`docs/serving.md`, section 7): `lw/rota.py` gives each place of a kind in `rota.cover` whose people's
shifts leave an open hour uncovered a rota of its own, with no dice; 259 places; no turn left empty; seven figures
under `rota.`, all guesses; the serving bar now holds for those kinds too; two tests (89). **Rule 10:** wrong, a
turn with one person, who eats at their post (8,618 times in thirty days) and opens late if late (8 times); right,
every eating place, hotel and station staffed whenever open, Sundays included, and a day off a week for everyone
on a rota. Both counted from a run. **Checked:** every open quarter-hour of every such place against the rotas,
by a test; rest between turns, by the test (it caught a tube station's late Saturday turn followed by an early
Sunday one, mended before saving); that two builds give the same rotas; the first Sunday by hand (all 232 dining
rooms open and staffed from seven until three); all four measuring scripts before and after; the soak. **Not
checked:** any rota figure against a source; whether 1927 dining rooms opened on a Sunday at all (`hours.cafe` is
general knowledge). **Mistakes found:** trap 42; and two New Year's Eve tests that took shift names for granted, now
written for rotas (one of them had asked that nobody be late on the evening itself; with rotas a hotel's night turn
begins that evening, and a kitchen porter who slept through it is late with his cause in the log).

**8 December, 12:28 to 12:30.** Half an hour before Gus's weekly allowance reset. Ledger job 10, first part: `lw/checkpoint.py` writes the
whole world at midnight (the database by SQLite's own backup, everything in memory by pickle) with a note of the
day, the seed, the history's fingerprint and a fingerprint of the code and pack it was made with; picks it up; runs
the next day; and refuses to save over a day already saved. It works because each person's dice are drawn from the
seed and their own count of decisions, not from a running stream. One test (90). Gus also answered arriving and the
edges (`docs/gus_feedback.md`). Rule 10: nothing in anyone's behaviour changed. **Checked:** two days straight
through against the same two days saved and picked up at midnight, the same history to the last event; the
command, by hand. **Not checked:** a pick-up after a change to the code (it would carry the old engine's objects);
thirty days of saves. **Found:** each save is about 80 MB, so where saved days live is a question for Gus.

**8 December, 21:12 to 22:31.** Ledger job 2, the plumbing of 1927 Gus's mind (`lw/mind.py`), at Gus's word. The mind
gets `mind.md` whole from the private repo (any other file name is refused) and the request the slot builds; the
answer is logged as `mind_choice` with tokens and cost; the referee decides. Prices from Anthropic's pricing page
(new source `anthropic-pricing`). `tools/mind_check.py` runs Gus's test 1 where the key is. Three tests (93). Rule
10: nothing in anyone's behaviour changed. **Checked:** a stand-in mind running one person through a day, every
decision asked, logged and refereed, and the mind shown nothing but the request; that the notes file is refused;
the prices against the page. **Not checked:** a real call (this chat cannot see the key); his test 2 (nothing to bet
on). **Found:** a save left running in the background when a reply ends is stopped, twice tonight; a save is now
run in the foreground (trap 43).

**8 December, 22:49 to 22:54.** Ledger job 8, 1927 Gus arriving (`lw/arrival.py`), from Gus's answers of 12:30: Charing
Cross at six on New Year's Eve, five shillings, a bed "any place he finds that has space or he can afford". A new
intent, `take_bed`, refereed on room and money; prices of meals and beds shown to a mind; refusals and beds join what
a person remembers (only minds and the page's diaries read memory, so nobody else's behaviour changed); four lines
under `arrival.` (graded synthetic, new source `gus-decisions`) and a guessed hotel price. `tools/gus_day.py` for job
14. Three tests (96). **Rule 10:** wrong, refused for no room or too little money, a night without sleep; right, a
shilling bed where there is room, and money left for meals; both counted by a test. **Checked:** a dry run of his
evening and day with the stand-in mind (135 decisions, no rule broken, money conserved); what he is shown on arrival,
by eye. **Not checked:** a real mind; whether Bruce House took a stranger off the street for a shilling in 1927 (the
price is the research doc's "about 1s", marked unsure). **Found:** he was first shown the station as his home.

**8 December, 23:09 to 23:20.** Ledger job 15, from Gus's test 1 of the mind, run in his `Living Worlds` environment by
another session (read-only, about 9 cents): replies cut off or empty at 300 tokens; an unreadable reply passed over.
Now `mind.reply_tokens` (4,000, a guess) sets the room, `stop_reason` is logged with each choice, an unreadable reply
stops the run, and `tools/mind_check.py` shows why each reply stopped. One test (97). Traps 44 and 45. Rule 10:
nothing in anyone's behaviour changed. **Checked:** by a test with a reply that runs out. **Not checked:** a real call
at the new limit; what it costs (more thinking means more output tokens). Two of Opus's readable answers leaked
hindsight: put to Gus, since `mind.md` is his.


**10 December, 21:08 to 21:18 (handed to the save).** Ledger job 17, the rules check, at Gus's yes of 21:08 after a star-sign question went
to him that standing rule 10 had already answered (trap 46), and his yes to this work was lost on its way from a voice
call (trap 47). Standing rule 12: work is checked against the standing rules and his recorded decisions before it
starts and before anything goes to him; every save names them under "Checked against:", and `tools/save.py` refuses a
message without that list, before the bars; every question on `docs/FOR_GUS.md` says what it was checked against;
every catch of his becomes a trap. The judge (`.claude/agents/judge.md`) reads each save against the rules and files
its own report in `reports/judge/`; it waits on Gus for its model and hour (job 4). The empty job's two messages carry
the list. Five tests (102). Rule 10: nothing in anyone's behaviour changed. Applied at once: one star-sign question
was dropped from his page, because rule 10 answers it. **Checked:** the script refused a message without the list
before running the bars, by hand; the five tests. **Not checked:** GitHub's run does not read the commit message, so a
commit made without the script is not refused there; the judge has not yet run, so whether it catches what Gus
catches is untried; a list shows the rules were read, not that they were kept.

**10 December, 21:33 to 21:48.** Ledger job 9, talk (`lw/talk.py`), at Gus's word of 21:32 to work overnight, in his
order of 6 December. A `talk` intent, refereed on being in the same place and awake; the clock stops for the
author, who sees only who the listener is, what passed between them before and what was just said; the reply is
logged as `replied`, marked invented, and kept in `eng.talks`, which is saved with the day and never rewritten;
talking makes two people acquainted; `arrange` from an outside mind now logs `turned_down` when the dice say no;
rule 2's guard gives no words to a public figure or anyone alive today. What a mind heard in the last hour is in
its request. Three tests (105). **Rule 10:** wrong, refused when the person has gone, turned down when he asks to
meet, no reply when the author's answer cannot be read; right, an acquaintance made, a meeting agreed and kept;
both counted by a test. **Checked:** a stand-in evening and day (159 decisions and replies, no rule broken); a
real named keeper's words marked invented. **Not checked:** a real author's words; their cost. **A choice:** the
author is the same model as his mind (on Gus's page).

**10 December, 22:04 to 22:24 (handed to the save).** Ledger job 10, one day at a time, the parts that need
nothing from Gus, at his word of 21:32 to work overnight. `tools/night.py MODEL FOLDER` runs the next day after the
last one saved, with his mind and the author, and saves it; the first night builds the world and he arrives. A day
that stops (mind or author unreachable or unreadable) is not saved; the next night tries again from the same end.
`lw/checkpoint.py` `load` now reads the world again from today's pack, so a corrected figure holds from the next day
and never touches a saved one; people keep what they were made with, rotas included; anything today's code keeps
that the save lacked starts empty and is named; a pack whose places differ is refused with nothing run (`MapChanged`).
The engine's figures from the pack moved into `Engine.read_pack`, run when it is made and when a day is picked up.
`lw/account.py` writes `day-NN.txt`, his day from the log; `tools/gus_day.py` uses it. His test 1 answer of 21:27
written back; the crash question in `tools/mind_check.py` is now one he turns over alone. Two tests (107). **Rule
10:** no behaviour, trait, want or event added; nothing to weigh. **Checked:** three nights dry-run in a row with
the stand-ins; a save altered to look older, picked up with a pint corrected from 6d to 5d (new pints at 5d, the
saved files unchanged byte for byte, the old price still in the day as saved); a place taken out of the pack,
refused. **Not checked:** a real night with his mind; a change to people-making figures between nights (people are
not made again, so it would wait for a fresh start); disk space for many nights. Trap 48.

**10 December, 22:07 to 22:47 (handed to the save).** Ledger job 4, the judge on its own schedule, at Gus's "A" of 22:07: Sonnet 5.5,
every night at 02:17 London time. The steps are job 17's (`.claude/agents/judge.md`); nothing in them changed. A
scheduled task, "Living Worlds: the judge", starts a fresh session each night in his Living Worlds environment, set
up as the empty job's run was on 6 December: it attaches the repo with write access, carries out the steps file
itself and nothing else. Its model is set to Sonnet 5.5; its first run is at 02:17 on 11 December. It stores no
connectors: choosing them when a task is made is refused for this account, and the default was none. The empty
job's run had the Claude Code Remote connector, probably the source of its tool for attaching the repo; whether a
run can reach the repo without it is untested, so adding it is on Gus's page. The take waited from 22:09 until the build chat's job 10 was saved: that chat's take reached main first
(trap 50), and at 22:23 Gus said "whatever you decide is best". A mistake found before he chose: the options said
Opus 5.5 would cost about five times Sonnet 5.5; by the pack's prices it is twice (trap 49). Rule 10: nothing in
anyone's behaviour changed. **Checked:** the scheduled task as stored (its hour and time zone, a fresh session each
run, its model, no connectors stored); the prices against `mind.price.*`. **Not checked:** a run itself, which comes
at 02:17; whether a run without the Claude Code Remote connector can attach the repo; whether a run on Sonnet 5.5 finishes in the time a scheduled session is given; what a night costs; whether a
run finds nothing in hand (a chat working overnight will make some nights stop at step 2).

**10 December, 22:36 to 23:10 (handed to the save).** Ledger job 11, his diary, in Gus's order after job 10. My first take collided with the mind-check chat's take of job 4 (trap 50) and was dropped before it reached main; the work went on in a copy outside the repo until job 4 was saved, and the job was taken again at 22:58. `lw/diary.py`:
at the end of each day his own mind (the same model as decides for him, `mind.md` whole as its standing part) is given
his day as he lived it, from the log and nothing else, and writes the entry; told to add no happening, person, place,
price or words, and not to say what anyone else was thinking. The file Gus reads has the entry, then every log line it
rests on marked real or invented (places and people by their grade and source; others' words invented; his thoughts
and words his mind's), then a check naming anything in the entry his days do not hold. Written once, never again;
names no model (job 14 is read blind). `tools/night.py` writes it after the day is saved; `tools/diary.py` writes a
missing one later; `tools/gus_day.py` writes `diary.md` for the blind test. A pack figure, `diary.reply_tokens`
(6,000, a guess). Two tests (109). **Rule 10:** no behaviour, trait, want or event added; nothing to weigh.
**Checked:** two nights dry-run with a stand-in diarist; the diary's call, caught before it left, carried `mind.md`
as its standing part and his day without a mark or a grade; a name of a theatre he never went to was caught by the
check. **Not checked:** a real entry, its length or cost; whether a real entry keeps to the log (the check catches
names only, not invented happenings without a name).

**10 December, 23:24 to 23:38 (handed to the save).** Ledger job 12, the edges, by Gus's four answers of 8 December.
Off the map: his request lists the ways out of the district; `go_beyond` at one takes him away until the minute he
gives (an `away` act: his needs stand still, nothing is spent, nothing is simulated), and he comes back by it
(`went_beyond`, `came_back`); nobody is seen or spoken to at a way out. Arrest: `Engine._try` refuses any intent whose
name holds a word a constable would stop (`edges.constable_stops`) and another drink at `edges.drunk_pints` pints
still telling, logged as `thought_better`. Ill: the body rules already applied to him; a test throws the dice for
him. Death: a `died` event for an outside-minded person sets `Engine.asks_gus`, the run stops at once, and the night
saves nothing. Unknown, incomplete or out-of-date intents are refused with the reason and his mind is asked again
(trap 51). The account and the diary name the ways out as he would. Five tests (114). **Rule 10:** wrong, he can be
refused, laid up, or miss what happens while he is away; right, he stays out of trouble, sleeps it off, and can
leave and come back; both tested. **Checked:** the five tests; the thirty-day soak with the change has the same
fingerprint as before, so nobody else's history moved. **Not checked:** a real mind going beyond, or asking for
something a constable would stop; whether six pints is the right line.

**11 December, 21:46 to 21:50.** Gus's answers of 21:45 written back (his page, his feedback page). Reading the private
repo to show him the line on hunches, I found it had been in `mind.md` since 21:51 on 10 December, so my question of
22:22 that night had already been answered: trap 52. `tools/mind_check.py` now asks the Derby and Wimbledon as things
he should not know and the BBC as one of his, as the private notes asked. Job 13 taken. **Checked:** the private
repo's latest commit and its record of his answers; not checked: whether he means the BBC to stay (asked).

**11 December, 21:50 to 22:02 (handed to the save).** Ledger job 13, the dress rehearsal, first part. Looking at the
judge's first night (twelve seconds, nothing filed), and at what a scheduled task is (each firing a fresh session),
the nightly run could not have kept its saved days on its own disk as job 10 assumed: they need a store. `tools/
nightly.py` keeps them in a private git repository: every day's history on `main`, added to and never rewritten;
the last few whole saves (three by default) on `saves`, rewritten each night as one commit with no history, so the
store grows by about 0.35 MB a night, not 19 MB (trap 53); `--seed` puts the blind test's pick in as day 1. The prompt for the
scheduled task is in `docs/nightly_task.md`; three questions for Gus on his page. Two tests (116). **Rule 10:** no
behaviour added; nothing to weigh. **Checked:** three nights from fresh clones of a store, with the stand-ins, keeping
two saves (the saves branch had one commit and the last two days; every day's history was there; the third day
carried on from the second); a seed from `tools/gus_day.py` and the night after it. **Not checked:** a push to
GitHub (only to a store on this disk); a scheduled run in his environment; a real night's cost or time.

**12 December, 10:07 to 10:13.** The judge's task (job 4) never showed on Gus's Scheduled page and had no connectors: it ran
twelve and twenty-seven seconds on its first two nights and filed nothing. On his yes, made again from this chat: it
shows on his page, runs on Sonnet 5.5 at 02:17 (set after making, as he chose on 10 December), approved automatically,
with all seven of his connectors, which he is to cut to Claude Code Remote. The hidden one is paused. Trap 54.
**Not checked:** a run of the new task.

**12 December, 10:40 to 10:41.** Gus's answers written back: the hunch line kept; the BBC as `mind.md` already has it; the rehearsal's days in `living-worlds-gus` (read as that repo, with history on its main
branch and whole saves on `saves`); the nightly task on Sonnet 5.5, made by his Living Worlds chat. `docs/nightly_task.md`
filled in to match. The judge's test run (10:14 to 10:35) filed nothing in the repo; its page holds what it said.
**Not checked:** a push to `living-worlds-gus` (the seed, run in his Living Worlds chat, will be the first).

**12 December, 10:58 to 11:11 (handed to the save).** Ledger job 18, the judge's slips. Its first real run (10:14) read
16 saves and found 7 slips, and its report was lost when another save reached `main` first; Gus forwarded its last
message. Mended: his private BBC sentence taken out of the public pages (history left, his answer; trap 55); talk's
two figures moved to the pack (`talk.minutes`, `talk.heard_minutes`; trap 56); a rule quoted as his dropped (trap 57);
"three, as you said" made "few, three my figure", the star-sign page's counts and the status page's counts corrected
(trap 58). The judge's step 6 now saves once more if another save beats it. **Rule 10:** no behaviour added. **Checked:**
the tests and the soak (the soak's fingerprint should not move: talk is his alone); a search of the public repo for the
quote. **Not checked:** whether older commit messages quote him elsewhere (history left as it is).

**12 December, 15:47 to 16:01 (handed to the save).** Ledger job 19. Gus forwarded the last message of the judge's run of
14:39 (fired by hand): 20 saves read, 14 slips, most already mended in job 18; its save stopped at the ten-minute limit
on a command (exit 143), so its report never reached `main`. The judge's file now saves in the background and stays with
it; so does the nightly task's prompt, which asked for "a timeout of at least an hour" (trap 59; trap 43's rule
reworded). The star-sign question on the district's shares put back to Gus: dropped on 10 December as answered by rule
10, which it is not, since `leaning.shares` is a guess with no source. Gus's catches of 10 and 12 December added to his
feedback page; "Checked against" added to the older questions on his page. **Rule 10:** no behaviour added. **Checked:**
`origin/main` was still `d49e2fd` when this began, so nothing of the judge's run was saved; GitHub's run times; the bars
here (594 seconds); the judge's task in the account's list (all seven connectors, approved automatically); the star-sign
reading against the pack. **Not acted on, my reading:** talk's reach (Gus's "talks only to the people he deals with"
is read as against a phone to him) and the author's request outside `lw/brainslot.py` (unsure). **Not checked:** two
smaller slips the judge named without detail (a builder's promise called his, two test changes), since its report was
lost; a judge run with the new step 6 (tonight's at 02:17 will be the first).

**12 December, 15:57 to 23:14 (handed to the save).** Ledger job 14, the blind test, in Gus's Living Worlds chat (his
environment, which holds the key). Taken at 15:57; the take's push was refused, because job 19, taken at 15:51 by
another chat, reached `main` at 16:01 while the bars ran here: the take was dropped unpushed (trap 50's rule) and the
job taken again at 16:26, once job 19 was saved. `tools/gus_day.py` ran 1 January on Sonnet 5.5 (`runs/x`) and on Opus
5.5 (`runs/y`) between 16:40 and 16:44, one at a time, in the background with the session waiting on each
(trap 59); neither was stopped. Which was A was drawn with Python's `secrets.choice` and written to `runs/key.txt`
(outside the repo); both diaries were checked to name no model, and shown to Gus whole. He picked A, Sonnet 5.5, at
about 23:00. By the pack's prices, A cost $0.6181 (59 calls) and B $0.4977 (26 calls): Sonnet made more calls, since
seven of its steps were refused for writing a clock time where a minute was asked, and five tries to work were refused
(trap 60); each refusal asks his mind again (trap 51). The pack's prices for both models agree with the API's price
list as the claude-api skill has it (3 November). Day 1 put in the store with `tools/nightly.py --seed runs/x
../living-worlds-gus --push`; the nightly task made, 03:17, Sonnet 5.5, a fresh session each night. The tool could not
give it a connector for this account, so Gus is to add Claude Code Remote. The task's prompt waits with a loop, not a
bare `sleep 240`, which these sessions refuse in the foreground (`docs/nightly_task.md`). Gus's catches are traps 60 to
64; what his words settle is job 20, and his three questions and `mind.md` are job 21. **Rule 10:** no behaviour added;
the options put to him each carry both sides. **Trap 55, my reading:** the public pages describe what the referee did
in his day (refusals, the ways out, what he was shown), never his thoughts about his own life, his family or
`mind.md`; Gus may read the trap more strictly. **Checked:** the diary on GitHub is run A's, byte for byte; the
`saves` branch holds day 1 whole; the task's settings in the account's list (its time, model and fresh session).
**Not checked:** the real bill in the Console (the costs are the pack's prices times the tokens the API reported);
whether the task shows on Gus's Scheduled page (it was made from a chat with no project, as the hidden judge's task
was: trap 54), so his page gives him its own link; a night's run.

**12 December, 23:17 to 23:44 (handed to the save).** Ledger job 22, the feedback loop, built in a chat in the
Living Worlds project (no key there). Gus, 23:17: "we should have a feedback loop, where i give my feedback on what Gus
did on each day, so that over time 1927 Gus gets closer aligned with what i would do given XYZ scenario - build that
in", after floating a personality test in the same chat at 23:10; "Instead then" read as the loop in place of the test.
Built while job 14 was in hand in his Living Worlds chat: rule 11, so nothing was changed in either repo until that job
was saved (23:10), and the work was held outside the repo while job 22 was taken and saved. `lw/feedback.py`: a saved
day is replayed from the whole save before it, with its own logged choices and words handed back in order, which gives
back exactly what his mind was shown at each choice; the replay is compared with the day's history event by event and
not used if it differs. `tools/feedback.py`: `moments`, `add` (his words as said), `draft` (a line waiting for his yes, kept in the
private repo so any chat can pick it up), `apply` (only with his yes in `--approved`; refuses a line that names a
person or place of the world, a year of the century or a price; `--replaces` rewords a line where it stands), `strike`, `check` (each marked moment asked again of the mind as it is now, a judge on
the same model saying his way, partly or not; stops at $2), `score`, `save` (refused 03:00 to 05:30, while the nightly
run pushes). `docs/feedback_loop.md`. The loop writes only to the private repo, so its mornings are not ledger jobs.
**Rule 10:** no behaviour added to the world; the loop keeps and checks his "me" marks as well as his "not me", so it
holds what is already him as well as mending what is not. **Checked:** the real day 1 replayed exactly from the start
(72,539 events and 16,253 payments the same; its 39 choices recovered), though the code had changed since it was run
(made with `9504112ae56bfec3`, replayed with `eed434d6e31d45f3`); the whole loop on a scratch copy of his store, nothing
pushed; the three lines drafted from his words of 23:00 pass the tool's guards; 7 new tests, stand-ins only. **Trap 55,
caught before the save:** the first version of his page quoted the three draft lines and a line of `mind.md`; they are
kept in the private repo and his page names the file only. **Not
checked:** a real check with the key (his Living Worlds environment); a replay of a later day from the store's `saves`
branch on real data (tested with the stand-ins; tonight's day 2 will be the first); whether one asking per moment is
steady enough to show a trend.

**13 December, 06:20 to 07:13 (handed to the save).** Ledger job 23, in the chat that mended the nightly task. Before
it, in the same chat and with Gus's word at each step: the nightly task was made again (Sonnet 5.5, a fresh session
each night, `trig_01QfoVTrVbwXnrBemKEy2bVn`; the old one is paused, not deleted, because the new one has no
connectors); its first night found no add_repo and did nothing (trap 65); Gus attached both repos on the task's page
and ran it by hand at 06:27; it ran day 2 and pushed it (`days/day-02/` on the store's main branch, 06:28); its step 1
now says the repos are already there (`docs/nightly_task.md`). Then Gus, about 06:51: "Instead, mention when
something is genuine". Standing rule 2 now says that what he reads marks what is genuine (✦), with what says so, and
leaves the rest unmarked; the store's grades are unchanged. `lw/diary.py`: a list of what was genuine under the entry,
and ✦ beside the genuine lines of what it rests on; nothing says "invented" or "his mind's". `lw/account.py`: what
Gus reads drops "(their words invented)" and " (placeholder)" from names; what his mind is shown is as before. The map
page: a genuine place or person has a ✦ pill with what says so; the "Invented person", "Invented visitor" and
"Invented: …" notes are gone, and its data drops " (placeholder)" from place names (`lw/export.py`). **Rule 10:** no behaviour, trait, want or event added; nothing in the world changes. **Checked:**
the tests of the diary and the account, with the stand-ins (a genuine place and a genuine person each appear on the
stand-in day); the bars, in the save; the map page's script parses (`node --check`); the page itself not opened in a browser. **Not checked:** a real diary
with the key (day 3, tonight, will be the first); prices are not marked genuine, because a meal's line in the log does
not say which price in the pack it used, and adding that would change the log. **Found, not fixed (ledger job 25):**
ten places in the pack carry "(placeholder)" in their names, and his mind is shown names as they are
(`lw/brainslot.py`), which a man in 1927 could not have seen (rule 4).

**13 December, 07:13 to 07:49 (handed to the save).** Ledger job 24, Gus's dashboard, in the same chat; built in a scratch
folder while job 23 was in hand, to go in only after job 24's take was saved (rule 11). Its notes page did not wait:
the scratch folder's `docs` was a link into the repo's, so drafts of `docs/dashboard.md` went in with job 23's save
and job 24's take-save (trap 67; found by this chat, not by Gus; nothing private in them). `tools/dashboard.py`
reads the ledger, `docs/FOR_GUS.md`, the judge's latest report and, from the store, each day's date, purse, calls,
cost and what was genuine, and the feedback loop's counts; it never copies a diary's, an account's, a thought's or
`mind.md`'s words, and refuses to write inside this repo. `viewer/dashboard.html` is the page. Its first look (an Art
Deco poster: Jost, Limelight, a sunburst clock) was made from memory; Gus asked what it rested on and it rested on
nothing checked (trap 66). On his word ("go with A", the Underground's posters and the newspapers of the time, and
"Mi5 or Mi6 case files") it became a registry's personal file on 1927 Gus, with his days as press cuttings and
tonight's runs on posters; `docs/dashboard.md` gives the source of each part, and what is chosen by eye. Johnston's
lettering (Metropolitan Line, an open revival) is fetched into a cache outside the repo and inlined, never committed;
no real office's name or crest is used. Its "Tonight" posters ask Gus's Claude Code Remote
connector live (`list_triggers`; `fire_trigger` behind a second press; `update_trigger` to pause or switch on), the
three tools declared on the artifact. Published as his private artifact `5924532a-a852-4dca-9c09-eaae1ce811c0`. **Rule 10:** no behaviour added to
the world. **Checked:** two tests with a stand-in store (figures in, words out; refused inside the repo); the tool on
the real store; the page at 1280 pixels light and 400 dark (no script errors, no sideways scroll). **Not checked:** the
live cards and their buttons inside claude.ai (only the page can ask for his connector, when he opens it); whether
every Living Worlds chat has the artifact tools to refresh it.

**13 December, 08:15 to 08:50 (handed to the save).** Ledger job 26, at Gus's word of 08:14 (trap 68), in the same
chat. His words are in `docs/gus_feedback.md`; the opening of `CLAUDE.md` now says what he sees and how a chat writes
to him, rule 10 no longer asks the report to Gus to say how both sides were checked, and rule 11 asks for a plain line
in the "In short" list of `docs/FOR_GUS.md` for anything that waits for him. His diary (`lw/diary.py`): from day 3 the
file he reads is the date, the entry and what was genuine, with the source by its first words; what it rests on and
its check go to `day-NN-diary-basis.md` beside it, which the nightly copies into the store as `diary-basis.md`; either
file already there stops a second writing. His dashboard (`tools/dashboard.py`, `viewer/dashboard.html`): rebuilt as
his file (the day, his pocket, where he was last seen, the latest diary in full, earlier pages, the next day's
poster, live) with a slip only when the "In short" list has something; the jobs, chats, costs, judge, minutes and the
look's sources are gone from it (the sources stay in `docs/dashboard.md`). It now carries the diary's entries, which
it did not before: the page is his private artifact only, and the tool still refuses a path inside the repo. The draft
was made in a copy of the repo with no links into it (trap 67). **Rule 10:** no behaviour added to the world.
**Checked:** the two diary tests and the two dashboard tests on the working copy (a day in each diary form; nothing
of the build on the page; nothing of the store but the entry and the figures); the page from the real store at 1280
pixels light and 400 light and dark (no script errors, no sideways scroll; the diary's lines sit on the ruled lines).
The first save went red (124 of 125): the nightly test lists the files a saved day holds, and the basis was not in it; only the diary and dashboard tests had been run on the copy. Mended, and that test run alone before the second save. **Not checked:** a real diary in the new form (the first is day 3, tonight); the poster inside claude.ai. **Found:**
the nightly run's task has no connectors, so it cannot refresh the dashboard itself; the page is brought up to date
by a chat that has the artifact tools.

**13 December, 09:07 to 09:24 (handed to the save).** Ledger job 27, at Gus's word of 08:57, in the same chat; job 28
(the paper follows what he has) added and left waiting. The diary on his dashboard is now what 1927 Gus has to write
on, in his hand: a torn scrap in pencil while he is skint (`paper` on each day, "scrap" for all until job 28), set in
`hand/hand.woff2` from the store when there is one (Gus's own handwriting, to be made from a sample he sends; private,
never in this repo), else Reenie Beanie, else Caveat. The genuine marks moved off the scrap onto typed slips beside
it, since they are not his writing. On a phone the slip of what wants his word folds to one line, so the diary is on
the first screen. No change to the world or to the diary file. **Rule 10:** no behaviour added. **Checked:** three
dashboard tests (his hand used when the store has it, not otherwise; every day a scrap); the page from the real store
at 1280 light and 400 light and dark (no script errors, no sideways scroll). **Not checked:** his own hand (no sample
yet); how a font made from separate letters reads at length.

**13 December, 09:43 to 10:01 (handed to the save).** Ledger job 29, at Gus's word of 09:25, in the same chat. Three
logos were drawn (as SVG, rendered to PNG in the browser with the page's own fonts) and shown to him at full and
home-screen size; he chose the third, the scrap. `viewer/logo.png` (1024 square) is the picture he sets as his
phone's button; `viewer/thumb.png` (1200 by 630) is the page's picture: `tools/dashboard.py` writes it beside the page
and the page names it in its first 8 KB. A shortcut made straight from the browser most likely shows claude.ai's own
icon, since the page sits in a frame inside claude.ai's; that is inferred, not tried. **Rule 10:** no behaviour
added. **Checked:** the dashboard tests (the picture written beside the page, and named in its first 8 KB); the page
published with its picture. **Not checked:** the button on a real phone; how the picture shows in Claude's list.

**13 December, 13:27 to 13:46 (handed to the save).** Ledger job 30, at Gus's word of 13:25, in the same chat: money in
today's terms on his dashboard. One pack line, `money.today_per_1927_pound` (68, graded approximate, new source
`uk-prices-1927-2026`: £68.06 by the consumer price index for September 2026, read at second hand through a web
search; about £82 on the older retail price index), read by `tools/dashboard.py` into the page as `today`. The page
puts "about £7.90 today" under his pocket, "≈£x" after every sum in a diary entry, and a ready reckoner (1d, 6d, 1s,
2s 6d, £1) under the poster. The diaries were scanned for every way they write money: "ninepence" was missed on the
first try and the penny words up to elevenpence were added. Left alone: sums in words ("four and fourpence"), and
"a few bob". **Rule 10:** no behaviour added; the world never reads the rate. **Checked:** the dashboard tests (the
rate reaches the page from the pack); the conversions on sample sentences and on both diaries (every sum in the two
entries annotated, none wrongly); `lw.cli info` loads the pack (approximate now 7); the verification queue is
unchanged (the line is graded approximate, not unverified); the page at 1280 and 400, light and dark, with no
script errors and no sideways scroll. **Not checked:** a measure by wages; the page on a real phone.

**13 December, 14:05 to 14:22 (handed to the save).** Ledger job 31, at Gus's word: his questions on his dashboard. The
slip ("Your word is wanted") is now live from the dashboard's own store: each question is a card of answers to tap,
the suggested one marked, a box for his own words with a Speak button where the app offers dictation (and, where it
does not, a line telling him to use his keyboard's microphone), and "Send my answers to Claude", which sends them through
his Claude Code Remote connector to his Living Worlds chat (the chat `tools/dashboard.py` finds). Answers stay in the
store; a chat marks each question done with a line of what was done, shown under "Settled". The twelve open
questions were put there: the three lines for his mind (their words are on his private page only, never in this
repo, trap 55), the three from the blind test, betting, the two on star signs, his age, a stuck job
and the repo being public. Standing rule 13 says every chat asks there and acts on the answers. The separate form
made earlier the same day is no longer used. Traps 69 and 70. **Rule 10:** no behaviour added to the world.
**Checked:** the page built from the real store, in a browser at 400 and 1280 pixels, with no script errors and no
sideways scroll, without the store (the old list shows) and with a stand-in store (thirteen cards, choices and words
saved, the count and the send button follow, a line shown under a chosen answer). A question on the nightly run was
put there and taken off within minutes: another chat had mended it that morning (his page, section 5), which I had not
read (trap 69); the dashboard tests.
**Not checked:** the store, the Speak button and the send inside claude.ai and on his phone (the dictation
documentation says it is offered in a Chromium browser and the desktop app, so on a phone the keyboard's microphone is
the way); whether a message sent from the page reaches the chat.

**13 December, 14:59 to 15:13 (handed to the save).** Ledger job 32, at Gus's word: the dashboard's Send button. A page
is given no `send_message` (the connector's documentation, which I had not read: trap 71), so his first send failed;
his twelve answers were saved. The button now starts a scheduled task, "Living Worlds: Gus's answers", made from this
chat with no schedule: it fires into this chat with a standing prompt to act on his answers under rule 13, with the
page's summary appended. Republished, and `send_message` taken off the page's declaration. A failed send now shows the
error's words. **Rule 10:** nothing added to the world. **Checked:** the dashboard tests; the page in a browser with a
stand-in connector (Send lists his tasks, starts the right one with his answers, marks them sent, no script errors).
**Not checked:** a press of the button in his app, and the chat waking.

**13 December, 16:02 to 16:17 (handed to the save).** Ledger job 33: his first answers from his dashboard, sent at
15:48 (the page marked them sent, which it does only once the task has started; the wake had not reached this chat by
the time I began, so I read them from the store). Two lines for his mind put in on his yes (A1, A2), one drafted again
with his change (D4) and asked on the dashboard; the check (2 of 3 moments his way, 67%, against 50% for the days,
$0.05) and test 1 (his hindsight holds: he did not know the unlisted things and called his guesses guesses; on his list,
no more precise than the list; $0.04; he opened nearly every answer with "Ha", for his feedback). Leaving and work
settled as A (jobs 34 and 35); his age kept in the private store (`person.md`, job 36), never here; betting after
go-live; star signs A and B (job 16 asks whether to build now); the repo stays public. Four follow-ups on his
dashboard: D4, my reading of his words on what he is shown, the stuck job asked again in plain words (trap 72), and
star signs now or later. The page now counts and sends an answer given in words alone (two of his were left behind).
**Rule 10:** nothing added to the world yet; jobs 34 and 35 must each build both sides (a bed found or not; taken on
or turned away). **Checked:** the dashboard tests; the page with a stand-in connector; the store's answers and
questions after writing. **Not checked:** the chat waking from his Send.

**13 December, 16:33 to 16:47 (handed to the save).** Ledger job 37, from Gus's question of 16:32 ("will i need to
tell you that ive completed the list again or will it get to you at some point?"). His send at 15:48 was marked sent
by the page, but nothing reached this chat (its events from 15:25 to 16:02 hold nothing; the chat was idle) and the task
shows no run. Started from this chat at 16:32, the same task's message arrived in 8 seconds. So the task wakes the chat;
what fails is the page's start, and the page took a reply it did not read as success. Now it counts a send only when
the reply names the session or the task, keeps the reply on each answer, and otherwise asks him to type "sent". **Rule
10:** nothing added to the world. **Checked:** the dashboard tests; the page with a stand-in connector, a reply naming
the session (sent) and an empty one (not confirmed, his answers kept). **Not checked:** why the page's start of 15:48
did not arrive; the next send will show what the page got back.

**13 December, 17:39 to 17:53 (handed to the save).** Ledger job 38, from Gus's question: where his feedback on each
day goes. Under the latest day's diary on his dashboard, a box (typed, or Speak where offered) kept in the page's store
(`feedback/day-N`, owner-only, declared) and sent with its own button through the same task as his answers, with
the words and an ask to run the feedback loop; the copied start and the link to the chat are gone. Rule 13 and the
feedback loop's step 1 now name it. **Rule 10:** nothing added to the world. **Checked:** the dashboard tests; the page
with a stand-in store and connector (his words saved, sent with the day named, the button then reads "Sent to Claude";
the questions unharmed); a read of his saved words that fails no longer stops the rest. **Not checked:** the box in his
app; a send arriving here on its own (job 37).

**14 December, 12:29 to 12:45 (handed to the save).** Ledger job 39, from Gus's question: the nightly run had
saved day 3 at 03:19 (13 calls, $0.1486, pushed), but his dashboard showed nothing new, because the days are built
into the page and only a chat with the artifact tools can bring it up to date. Brought up to date at 12:29 (version
1797251343-f257). Trap 73. A morning task to do it by itself ("Living Worlds: refresh the dashboard each morning",
04:17 London, waking the blind-test chat, which has the artifact tools) was refused again by the session's permission
check and put to Gus to allow; whether it exists is shown by `list_triggers`. **Later the same day:** he allowed it at
13:31 (the ledger's hand-over of that minute), and it has run each morning since 15 December. **Rule 10:** nothing added to the world.
**Checked:** the nightly task's last run and its own report; the store has day 3; the page built (3 days, last Monday
3 January 1927) and published; his dashboard's store has no new answers or feedback. **Not checked:** the page in his
app after the refresh.

**15 December, 04:19 to 04:32 (handed to the save).** Ledger job 40, found by the morning task's first run (04:17):
Gus's day-3 feedback (21:05) and answers (21:18) of 14 December, sent from his dashboard, had not reached the chat.
The page kept a reply naming the task both times, yet the task's last run was still the chat's own test of 13
December, 16:32: a reply naming the task is not proof that it ran. Someone outside this chat wrote three lines from
his feedback onto the dashboard at 21:05:52 (d5 to d7); no chat's save holds them, and who wrote them is not known.
Done: the moments of days 2 to 4 kept in his store (day 2 not exact: day 1's whole save is gone); his day-3 words
kept as F12; the three lines drafted word for word (D5, D6; the one naming the years refused by the tool under rule
4 and drafted again without them as D7, put to him on the dashboard as d6b). Putting D4 to D6 into `mind.md` on his
dashboard yes was refused by this session's permission check while he was away; it waits for him to allow it in this
chat. His other answers: what he is shown settled as now (job 21, part (c), nothing to build); star signs to be
built before go-live (job 16 waiting); stuck work may be carried on after a day with nothing saved (job 41, waiting;
rule 11 unchanged until then). **Rule 10:** nothing added to the world. **Checked:** the dashboard's store against
the task's last run; the drafts in `feedback/feedback.md`; the questions marked done. **Not checked:** why the page's
sends do not run the task; the lines in his mind (not yet in).

**15 December, 08:10 to 08:24 (handed to the save).** Ledger job 42. Gus allowed, in this chat, the `apply` that
the permission check had held at 04:30 and 05:31: D4, D5 and D6 are A3 to A5 in `mind.md` (D2, never applied, stays
listed: `strike` takes out only applied lines; D4 replaced it). The check: 2 of 3 moments his way (67%; the days, 50%),
$0.0546; test 1, his hindsight, holds (every answer not on his list declines; those on it no more precise than the
list), $0.0399. His store saved and pushed (0e5c8f1), clean for tonight's run. The three questions marked done on his
dashboard; FOR_GUS's "In short" list down to one line, and the dashboard rebuilt from it. **Rule 10:** nothing added
to the world. **Not checked:** how the lines change a day: that is tonight's run and his feedback on it.

**16 December, 04:18 to 04:31 (handed to the save).** Ledger job 43, found by the morning refresh (day 5 put on his
dashboard at 04:17): Gus's yes to D7, the line reworded without the years, given on his dashboard at 06:43 on 15
December. The page again kept a reply naming the task, and the task's last run is still 13 December, 16:32. D7 is A6
in `mind.md`. This time the `apply` was not held by the permission check. The check: 2 of 3 moments his way, 1 partly
(83%; the days, 50%), $0.0577; test 1 holds, $0.0383. The question marked done; none is open. Trap 74: at 08:10 on
15 December the answers were not read again before acting, so this yes waited a day. His store is saved after 05:30
(the save is refused from 03:00), before tonight's run. **Rule 10:** nothing added to the world.

**17 December, 17:40 to 18:23 (handed to the save; the stop corrected on 20 December to the commit's time, as 18:40 was written ahead of the clock, trap 37).** Ledger jobs 35 and 34, at Gus's word of 17:33 in his Living
Worlds chat, after he asked how 1927 Gus got 6s on day 6. Job 35 (`lw/hiring.py`): a new step, `ask_for_work`, which
the referee decides. Only the jobs the pack names under `hire.<kind of place>` take a man on (a keeper, a publican, a
cook where the pack has no head chef); anyone else there says who does and whether they are in; someone who does not
work there cannot. The keeper's seeded dice lean on the hour (busy, quiet, shut), the day, the place being short of one
of its own, how often he has asked that person today, his tiredness and drink, the keeper's neighbourliness and regard;
the answer is set to work now, told to come back at the start of the next busy spell, or no, and the author is told it
(`what_happens`) and that plain talk offers no work (trap 60 closed). A turn given is his: `work` there from half an
hour before its hour; paid at the end with a meal where the pack says; judged (on time, not done in, sober); asked back
next day at the same hours or not; after days done properly, perhaps kept on regular at the ladder's first wage, paid
Friday; weeks on regular may bring the next step; a missed turn noticed at midnight; a regular let go at the second
missed day in a week or when trade is slack. Gus's words of 17:33 on carrying on and working up are what this follows.
Also: `seek_work` only at a market (trap 76); `casual` taken off a mind's intents (trap 76). Job 34 (`lw/beyond.py`):
going beyond is on foot unless his mind says `"travel": "fare"` (2d each way, walked if he cannot pay); a trip past 2am
is a night: the beds the pack knows of beyond that way out, cheapest first, each taken if he can pay and the dice give
a bed at the hour he arrives, else he sleeps rough on the Embankment with a third of a night's rest; a bite at a stall
if asked; hunger and tiredness told on him on his return. Prices from Orwell (1933), graded unverified (new source
`orwell-1933`); the rest guesses (new source `work-and-beyond`). A trip begun under the old rule (day 6's night) ends
under it: the night he is in at the pick-up costs nothing, and the new rule holds from his next trip. Trap 75.
**Rule 10:** wrong: turned down, sent to someone else, turned away for asking again and again, late and judged for it,
not asked back, a turn missed and the work gone, docked, let go, slack trade, a full house, a fare he cannot pay, a
night on a bench; right: taken on, fed, asked back, kept on regular, paid weekly, stepped up, a clean cubicle and a
night's sleep. Both from the same dice; ten tests hold them (`tests/test_work_and_beyond.py`). **Checked:** the tests;
three twelve-day runs with a scripted job-seeking mind on seeds 1927, 11 and 23 (8 to 11 turns taken on now, 11 to 13
told to come back, 10 to 15 asked back, one kept on regular in two of them and paid on the Friday, no rule broken);
day 7 run from day 6's whole save with the stand-in (it picks up, `taken_on` filled in, the old night ends as it
began). **Not checked:** a real mind on it (tonight's run); illness from a night rough (no illness rule yet); the part of
job 21 (a) that a place inside the district he names is reached by walking, not by leaving (not built); who really took
a man on at a back door in 1927 and for what (every figure a guess or Orwell's of a few years later).

**17 December, 22:13 to 22:35 (the stop corrected on 20 December to the commit's time, as 22:40 was written ahead of the clock, trap 37).** Ledger jobs 44, 45 and 46, at Gus's word of 22:13 in the Twin Lab chat ("you can act
on 1, 2, 3, 4 but not 5"), taken ahead of job 16 as he asked. Job 44: the mind's standing part is `mind.md` and, if it
is there, `examples.md` beside it, his own answers in Twin Lab 1927 framed as what he would do (`lw/mind.py`; test
added). Job 45: the audit `docs/why_he_waits.md`; the first fix lets someone who cannot take a man on fetch the one
who can, when he is about the place (`hire.fetched`, a guess, both sides in its note and in the test). Jobs 47 and 48
queued from the audit. Job 46: the morning loop leaves a moment he marks not me or partly in Twin Lab 1927's inbox
(`docs/feedback_loop.md`, step 4b); F2 left there as the first. Trap 77 (a line of his mind read as a warning). Before
this, at 22:12, his yes put A7 and A8 into `mind.md` through `tools/feedback.py`. Checked: the new tests and
`tests/test_work_and_beyond.py`; the full bars run in the save. Not checked: a night run with the real mind since
the change (the key is only in his Living Worlds environment).

**17 December, 22:42 to 22:57 (handed to the save).** Ledger job 49, from Gus's words: "you dont need to display the
settled answers, they're cluttering the app"; "the clock is also unecessary". The slip on his dashboard now shows only
open questions, and is hidden when none is open (and the store has questions); the "Settled" list and the clock on the
poster are gone. Trap 78. **Rule 10:** nothing added to the world. **Checked:** the dashboard tests (a new check that
neither is on the page); the page built and put over his dashboard. **Not checked:** the page in his app.

**17 December, 22:57 to 23:12 (handed to the save).** Ledger job 50, from Gus's words: "have a map that shows where
Gus went that day, like a tracer that i can watch play out so i can see where he was, where he hung out etc". His
dashboard has "Where he went": `tools/dashboard.py` reads each day's `history.jsonl.gz` for 1927 Gus's departures,
arrivals, goings beyond and comings back only (`trail_of`), turns them into stays and walks, and draws each walk by
the engine's own route between the two doors (`world.street.route`), on the pack's streets (`streets_of`). The page
plays the day compressed (a stay by the square root of its minutes, a walk by its minutes, each within bounds), with
a slider and a tappable list of stops. Gateways are shown as "Out of the district by ..." and dashed. **Trap 55:**
nothing of his thoughts, words or money is read; the page stays his private artifact. **Rule 2:** ✦ only for places
graded genuine. **Rule 10:** nothing added to the world. **Checked:** a new test (a stand-in day with a thought
marked secret, which must not reach the page; the stays and walks and their times; a day with no history has no
map); the page built from his store and played in a browser at desktop and phone widths, every saved day, with no
errors, after mending the phone layout (the stop rows overlapped and the place names piled up). **Not checked:** the
page in his app; whether the compressed timing feels right to him.

**17 December, 22:40 to 23:25.** Ledger jobs 47 and 48, at Gus's word of 22:40 ("yes do them now, then do star
signs"), ahead of job 16 as he said. `lw/edge.py`: asking the way, landmarks, a newspaper, a letter, the pawnbroker,
a bet, and hire figures for offices, the BBC, a press and the big shops (`docs/edge.md` says what each rests on and
both of its sides). Six new fields on a person, filled in empty for a saved day. Chosen without him: he has an
overcoat (his one pledge); betting is not stopped until there are police. Checked: `tests/test_edge.py` (each thing
both ways, and that his mind is never shown how a letter went or a bet came out before he is told); the full bars
in the save. Not checked: any of it with the real mind; the stamp and the pawnbroker's interest against a source
(both unverified, from memory); the status page's two counts were stale before this and are brought up to the
queue's.

**17 December, 23:25 to 23:47 (the stop corrected on 20 December to the commit's time, as 00:30 was written ahead of the clock, trap 37).** Ledger job 16, star signs, at Gus's word of 22:40. A birthday by
dice of its own for everyone made, its sign by the fixed dates, and the sign shifting the shares the leaning dice are
read against (the dice themselves unchanged, so only people whose draw fell in the shifted band differ);
`docs/star_signs_built.md` has the table and what it did to the district's shares. People turn a year older on their
birthday. The old test that held the dice to the pack's shares now holds them to the shares as each sign shifts
them. Checked: `tests/test_signs.py` (the dates, the same seed giving the same signs, a shy Leo and an outgoing
Capricorn, every leaning pushed both ways, a real birthday moving nobody else's, the year added) and the full
bars. Not checked: the traits against any source; whether births were evenly spread. A running world keeps its
people as made: the signs begin with the next fresh start.

**18 December, 04:22 to 06:29.** The morning refresh: no new day, because the nightly run was refused at its
first call (403, "Access restricted by network policy"). The dashboard was rebuilt (six days) and a question put to
Gus; his answers and feedback were read first (nothing new since 15 December). The question first named the key's
account as the cause, which was wrong (trap 79): the guide for the cloud machines says a cloud session refuses a key
from another organisation, a Claude Console key included. Corrected on his dashboard and in `docs/FOR_GUS.md`, and
job 51 added, with him: move the run to GitHub inside his private store (my pick), or keep it on Claude's machines
with the setting the guide names. **Checked:** a free call with the key from this cloud machine (403, at 06:28); a
call with no key reaches the service (401), so no host is denied. **Not checked:** the key from anywhere outside a
cloud session.

**18 December, 07:15 to 07:18.** Gus said he had been signed out of Claude and had signed back in. The key
was accepted at 07:15 (a free call), so the missed day was written here with the nightly run's own command, at his
word ("Fix key then rerun"): day 7, 11 calls, $0.1947, pushed; its moments kept and his store saved. **Not known:**
whether his sign-in lifted the refusal or something else did, so trap 79's lesson stands (read the guide first) but
the guide's cause may not have been this one. Job 51 stays with him: move to GitHub anyway, or (my pick) only if a
night fails again. **Not looked into:** the run's warning that the carried-on save starts with no birthday or star
sign for anyone (new fields from jobs 16, 47 and 48 start empty).

**18 December, 07:50 to 07:50.** Gus: "Leave it for now". The nightly run stays on Claude's machines; job 51 is
parked, to be taken only if a night is refused again (the morning refresh would find it). His dashboard's question
marked done; nothing else changed.

**20 December, 19:55 to 20:14 (handed to the save).** Ledger job 52, taken ahead of job 20 (the reason on `docs/FOR_GUS.md`,
section 2), when Gus asked "any work need doing?". The judge's report of 20 December listed seventeen carried faults and
no job to mend them (trap 80). **Mended:** his age and a hint of his birthday out of job 36's title, with a new
`tools/ledger.py title` that does not repeat the old words (trap 55; the old saved versions keep them: his "Leave
history" of 12 December answers that, so it is not put to him); what lines of his mind say, out of `docs/FOR_GUS.md`,
`docs/gus_feedback.md`, `docs/why_he_waits.md` and trap 77 (each now names the line and the private store only); the
overcoat credited to the builder, not to his decisions; the three stop times of 17 December set to their commits' times;
trap 62's lesson set to his answer of 14 December; his two allows (14 December 13:31, 15 December 08:10) in his feedback
page and the job 39 entry; his catches of 12 to 17 December in the table (twenty-three in all); `docs/STATUS.md`'s test
and work-list counts; `lw/export.py`, where a comment had swallowed each place's address and position since 13 December,
so the replay page drew no place (a test added, `tests/test_export.py`); `docs/FOR_GUS.md` section 1 now holds only what
needs him, everything answered moved to a new section 6, "Who decides what" to section 2 as my reading, and his words of
17 December, 22:13 and 22:40, in section 5; job 13 set to saved (nothing waits for him there). **Queued:** job 54 (the
figures still in `lw/beyond.py`, `lw/hiring.py` and `lw/edge.py`, rule 5) and job 55 (a place inside the district reached
by walking, job 34's last clause). **Put to Gus** on his dashboard: betting was built on 17 December though he said after
go-live; keep it, or switch it off until 1 January. **Not mended, being past:** work begun before a take had landed (17
December). **Rule 10:** nothing added to the world; the overcoat's grade and figure are unchanged. **Checked:** the new
test passes and fails without the mend (the keys were missing); the dashboard still reads its "In short" list (one line);
no figure of his age or birthday is left in the repo's files (searched). **Not checked:** the replay page in a browser.

**20 December, 20:31 to 20:49 (handed to the save).** Ledger job 20, the next in Gus's order. **(a) What each person he
speaks to does** (his words of 12 December; trap 63): his diary now lists under the entry, after what was genuine, each
person he spoke to or who answered him, once, with what they do as the world has it (`lw/account.py` `what_they_do`:
their work and where, a visitor's occasion, or not in work), ✦ where they are genuine; his dashboard shows it under the
slips (`spoke_of`). The builder's lines and the plain account say it beside each name. What his own mind writes the entry
from does not (rule 4: he knows what someone does only as he would). Days 1 to 9 are not changed (a day he has read is
never written again), so the list starts with day 10. Tried on day 9's whole save, unpacked into a scratch folder and
deleted after (trap 61): nine people, one genuine, each line short. **(b) A shorter list under his diary:** settled by
job 26 (13 December): what he reads under the entry is what was genuine (nine lines on day 9), and the long list is the
builder's file. Nothing built. **(c) A clock time where a minute is asked:** across days 1 to 9, 21 of his steps were refused
as "until is not a number" and 6 as "that hour has passed" (counted from the store's histories). His mind wrote the time
as the request's clock gives it (16 times), a bare time of day (5) or "t+N" (2). The referee now reads those
(`lw/clock.py` `minute_from`: from the text and the minute alone, rule 6); anything else is still refused, and a time
gone by is still "that hour has passed". The request says a time may be written so. **Rule 10:** no behaviour, trait,
want or event is added: steps he meant now go ahead instead of being refused, and a meaningless time is still refused.
**Checked:** two new tests (the list in his diary and the builder's lines but not in what his mind is given; each form of
time, and one taken by the referee) and the dashboard test with a list; the full bars run in the save. **Not checked:**
a night's run with the real mind since the change (the key is only in his Living Worlds environment), and the page on his
phone.

**20 December, 21:05 to 21:21 (handed to the save).** Ledger job 25, the next in Gus's order. Ten places in the pack carry
"(placeholder)", and `lw/brainslot.py` handed his mind names as they were. Everything his mind is shown at a choice, and
everything the author is shown for a reply, now has the label taken off every name (`as_seen`, over the whole request,
so a name in his memory, his known places or a promise is caught as well as one nearby); what his own mind writes his
diary from loses it too. The pack keeps the label, so the builder's lists and the verification queue still say what is
invented. **Rule 10:** no behaviour added. **Checked:** a test with him standing in a placeholder place (his request,
the author's request, and his diary's line), tried first on a copy of the repo; the full bars run in the save. **Not
checked:** a night's run with the real mind since the change.

### 20 December 2026, 20:10 to 21:45: a man from the future, January day by day, and the night (jobs 56, 57, 58)

Gus, 20:09, in a project chat: "build 1, 2 & 3" (the month's real weather, news and sport; London after dark; the
small jobs), no racing ("he knows nothing about that"), and 1927 Gus to know he is from the future, with a purpose.
Another chat had a job in hand when this one began, so by rule 11 nothing was saved until it had saved; it was then
taking the small jobs in order, so this chat left those to it (job 20 was saved by it at about 21:05).

**Job 56.** Trap 81. The diary's ask now has him write to Gus: what it is like set against home, where his plan
stands, what is next; what happened is still only the log's. A note of his plan (`lw/aims.py`): his own mind writes
it at the day's end, it is an `aim` event, the saved day carries it, a replay hands it back, and every choice is
shown it first. The asks hand him no year, name or event (a test holds it). Three lines for his mind, from his
words, wait for his yes in the private store. **Rule 10:** nothing added to the world.
**Job 57.** `packs/wc2_1927/spine.yaml` and `lw/spine.py`; `docs/spine.md` says what each line rests on. New
method for the playbook: a day-by-day record goes in as graded lines like any figure, keyed by the day the papers
carried it, not the day it happened, because that is when anyone in the world could know it. Three details I had
added beyond the sources were found on re-reading and taken out before saving.
**Job 58.** `lw/afterdark.py`; `docs/after_dark.md`. New for the playbook: **look first for behaviour that needs no
new person or place**, because a running world can take that at once (the visitors already in it; the constables
already on the pay-roll). A fault found by the new test before saving: at a change of turn every constable left
the station in the same minute, each seeing the others still there; one man now minds it (`reserve`). **Rule 10:**
right side, people about and a constable who knows the way; wrong side, nothing yet (no crime): queued.

Three older tests failed in the first try at saving, and were right to: one compared a visitor's record with what they came for (the record keeps what they first came for); one fixed the keys a mind is shown (the weather is now one); one looked a friend up by name, and two residents share that name (it now takes the one the person knows).

**Checked:** six new tests (the note, the asks, the paper and weather, the night); the thirty-day soak; two dry
nights on a copy of the saved day 9 with the stand-in mind (his note carried, the crowd came on the second evening,
the station never left). **Not checked:** a night with the real mind (the key is only in his Living Worlds
environment), so what he makes of his note, the news and the new ask is unseen; every news line was read once,
through a page reader; no figure of the night against a source.

**20 December, 21:44 to 22:05 (handed to the save).** Ledger jobs 53 and 36, ahead of job 28 at Gus's own request
("Star sign stuff should be running now"; section 2 of `docs/FOR_GUS.md` says why). **Job 53:** the save the nightly run
carries on from was made before star signs (job 16), and loading it gave everyone the empty default
(`lw/checkpoint.py` `_fill_in`): nobody had a birthday or a sign. Now, when a save is picked up in which nobody who lives
or works here has a birthday, each of them is given the birthday and sign a world made today gives them (the same dice
as `draw_birthdays`), and each of their leanings is read again from its own die with the sign's shift, where it still
holds the value the unshifted die gives (`lw/character.py` `carry_signs_over`). Wants are left as they are. It happens
once: the next save carries the signs. What was filled in says so. Tried on day 9's whole save, unpacked into a scratch
folder and deleted after (trap 61): the unshifted dice give back every one of the 30,275 saved leanings, so nothing
since has moved them; all 4,325 people now have a birthday and a sign, all twelve signs among them; 4,021 leanings
change, in about two people in three. That is put to Gus as a choice to overrule (section 2): people could instead have
kept their characters and gained only birthdays. **Job 36:** his own birthday and age are read at run time from
`person.md` in his private store (`lw/person.py`, called by `tools/night.py`), once, and never written into this repo;
the run prints only that they were read. His mind is not given them (`person.md` says so), and on his birthday the
log's note carries no age for an outside mind. What he gave tonight agrees with `person.md` (checked as yes or no,
printing nothing). **Rule 10:** no behaviour, trait or want is added: the shifts are job 16's, whose two sides were set
down then. **Rule 6:** the carry-over uses the seeded dice alone; the same save gives the same signs. **Checked:** two
new tests (an old save takes the signs once, its wants kept and the same values a fresh world has; his birthday and
age come from a stand-in file and are nowhere in his mind's request), tried first on a copy of the repo with the save,
load and night tests; the full bars run in the save. Trap 82, from Gus's catch. **Not checked:** a night's run with
the real mind since the change.

### 20 December 2026, 21:59 to 22:27 (handed to the save): live calls (job 60)

Gus, 21:45 to 21:55, in a project chat (his words: `docs/gus_feedback.md`): his decisions drive 1927 Gus, with 1927
Gus's own choice held back until he has made his; "the calls should land throughout the day as they happen. This
should go live as of now"; "make it so that everything runs on one platform". His own request, so it went ahead of
the waiting jobs.

**What was built.** `lw/live.py` (what a turning point is, when a call is due, the desk, the two asks, the tape, the
score), a `desk` in `lw/mind.py`'s run loop and `ways` and `told` on the mind and its stand-in, `tools/live.py` (the
step, his answer, the switch, the board), the day's end shared with the nightly run (`tools/night.py` `close_day`),
the calls at the top of his dashboard, ten graded lines in the pack under `live.`, `docs/live.md`. What Gus settles
differently from his first thought is given to his mind from then on (`live/learnt.md` in the private store). The nightly task
now runs the step every hour; a second task carries calls to his dashboard and his answers back.

**The decision that shaped it: no half-saved day.** A whole save is 19 MB and the world is saved only at midnight.
Rather than save mid-day every hour, each step starts from the last whole save and plays the day again from its tape
(his choices and the words said to him). By rule 6 that is the same day, costs no calls, and takes about half a
minute; a stand-in day played in a dozen steps then replays in one, the same to the last event and payment (a test).
A day half-played is tied to the code it began with: if `lw/` or the pack changes and the tape no longer plays back,
the step runs from a copy of the commit the day began with.

**The limit that shaped it: no session has both the key and the artifact tools.** A scheduled task made by a Claude
Code chat runs in his Living Worlds environment (the key) with no connectors; one made from a project chat has the
artifact tools and no key; and no tool here lists environments. So there are two tasks and the private store is the
post between them (`live/board.json` one way, `live/answers/` the other). The page starts the carrier when he
answers, and the carrier starts the step.

**Rule 10.** Nothing is added to the world: no behaviour, trait or event. The three ways put to Gus are his own, a
more careful one and a bolder one, so both sides are offered every time.

**Checked:** `tests/test_live.py` (seven tests, on the stand-ins); the bars; the page with a stand-in store at phone
width (a call, a tap, his answer written, the carrier started, no script errors). **Not checked:** anything with the
real mind (the key is only in his Living Worlds environment): what the three ways read like, what his own words turn
into, what a call costs; the two tasks working together; the page starting the carrier inside claude.ai. A choice
about his secret, his family or authority is not caught as a turning point: nothing reads his words for it.

Lessons for the playbook: where a run must stop and wait for a person, keep the tape and replay it, not a half-saved
world. Before designing a scheduled part, list which session holds which key and which tools: the split decided the
design here more than anything in the engine did.

### 20 December 2026, 22:47 to 22:53 (handed to the save): his dashboard's look (job 61)

Gus, 22:33: "also make the UI/UX more sophisticated and impressive - i want it to feel cool to use and impressive to
show off". `viewer/dashboard.html`: the front and his calls redrawn as one night scene; the front leads with where he
is and what he is doing; the call has a ring that runs down, ways that fill when chosen and a stamp when sent; a
closed call marks whose way was whose; a gauge of how alike the two are. `tools/live.py` now leaves `live/now.json`
(the day being played, where he is, what he is doing, his purse; never a thought or a word) and puts it in the
board's `tally`. A clock was drawn first and taken out before saving: the page's own test still holds his word of
17 December (trap 78), and it caught it. **Rule 10:** nothing is added to the world. **Checked:** the page tests; the
page with a stand-in store at phone and desktop width, once each, and once more after two fixes (a class named `.now`
already meant today's money and stopped text wrapping; the dark band did not reach the page's edges). **Not
checked:** inside claude.ai or on his phone; the front with a real step's `him`. Lesson for the playbook: before
adding a class to a long page, search it for the name.

**21 December, 05:47 to 05:53 (handed to the save).** Ledger job 63, at Gus's word of 20 December, about 22:35 (trap
83). His birthday and age are now plain facts: `arrival.birthday` and `arrival.age` in the pack, from his answer of 13
December, graded as his other arrival lines are. `lw/person.py` reads them from the pack, not from `person.md` in his
private store, and gives them on his arrival (`lw/arrival.py`) and to a day saved before he had them (`tools/live.py`,
`tools/night.py`): his age is his age on arrival and a year for each birthday since. His mind is told his birthday and
his age (`you`), never the year he was born (standing rule 4); his birthday's note in the log carries his age again.
`person.md` in his private store says so at its top; trap 55 says it does not reach them; the judge's doubt A of 21
December (a stand-in date of birth in a test) and slip 7 (whether "Leave history" covered them) fall away, and the
sentence on old versions is gone from `docs/FOR_GUS.md`. **Also in this save:** the betting question asked again with
his words of 20:09 and his yes of 22:20 to the line that he does not bet on horses, with the pick changed to taking it
out (the judge's slip 4 of 21 December), on his dashboard and `docs/FOR_GUS.md`; the counts on `docs/STATUS.md` brought
to the queue and the collected tests (slip 8); job 64 queued for the judge's other slips of 21 December, which no job
held (trap 80); job 28 taken, so its work waits for the claim to land (slip 3). **Not kept, and said:** this job's own
work began before its claim reached GitHub, which is slip 3 again: the claim and the work land together. **Rule 10:**
no behaviour added. **Checked:** the test of his birthday and age (from the pack, on arrival, once, a day saved before
he had them, a year older from his birthday, his mind told them but no year), and the live, signs, plan and basics tests;
the full bars run in the save. **Not checked:** a live step with the real mind since the change; if the day so far no
longer plays back the same, the step runs today on the code the day began with (`docs/live.md`).

**20 December, 22:05 to 22:26 (built; given back, as job 60 was taken first), and 21 December, 06:15 to 06:21 (put
onto job 63's save and handed to the save).** Ledger job 28, after 53 and 36 at Gus's "Carry on tonight". His
diary's paper follows what he has (his words of 13 December: a rough scrap, "then as he makes his way we can make it
more appropriate"). The district's seven stationers, all from the 1927 directory, now sell a notebook and a pencil
(`buy`, `lw/edge.py`; `edge.stationer`, `price.notebook` 2d and `price.pencil` 1d in the pack, guesses graded
unverified), while open and with someone serving; what he buys is his from then on, and one of each is enough. His
mind is told each night's diary is written on a scrap of paper until he has a notebook (`your_diary`, his alone), and
what a stationer has where he stands. His dashboard reads his own "bought" events in each day's history and, from the
day he buys a notebook, shows the page as a ruled notebook page with a margin, square and untorn, labelled "his
notebook, in pencil"; days before stay scraps (`tools/dashboard.py` `bought_of`). What his diarist writes is not
changed. **Rule 10:** right side, a book of his own; wrong side, pennies he may want for a bed or a meal, a shop shut or
nobody serving; both from the same rules. **Rule 4:** his mind is told only what he writes on and what the shop in front
of him sells. Also `docs/edge.md`'s "no news in the paper" corrected (job 57 put news in). **Checked:** a test of the stationer's (the
seven, what is shown, not sold, could not pay, bought, one is enough, not pledged, only his mind told) in a world of its
own, and a dashboard test (his purchase, not another's, and not a pencil, turns the page from that day on); the page
looked at on a made-up store, wide and phone-sized (the rules moved up to sit under the writing). Tried first on a copy
of the repo with jobs 53 and 56 to 58 in it; put onto jobs 60, 61 and 63 on 21 December (the betting question
the branch also asked again was left to job 63's wording, and the branch's lines for questions since answered were
dropped), its tests run again there; the full bars run in the save. **Not checked:** whether his mind, with the
real key, chooses to buy one.

**23 December, 19:58 to 20:28 (handed to the save).** Ledger job 65, taken ahead of the waiting jobs because Gus asked
about it and it stops his day (trap 84). **What was wrong:** (a) `write_to` refused a second letter to a place until he
had asked for work there and been told how the first went; he called and talked, which did not count, so the bar never
lifted; (b) a refused step drops the rest of his plan and he stands a quarter of an hour, and nothing in what his mind
was shown said it had been refused, so he chose it again. **Mended:** one letter a day to a place
(`edge.letter`, `days_between` 1, a guess in the pack); when he asks for work he learns of every letter read by then,
and the last that anyone read is the one that counts; what he tried that day and could not do is shown to his mind
with how often and why (`did_not_come_off`, `lw/brainslot.py`, kept by `Engine._try`), and is gone when it comes off or
the day ends. **Rule 4:** he knows only his own failures. **Rule 10:** right side, a second letter can be liked, and he
can turn to something else; wrong side, more pennies spent, a second letter can count against him, and a refusal still
costs him the quarter of an hour. **Checked:** a new test; the live and edge tests; 12 January played again from its real
save and tape on a copy of his store: the letter refused at 06:10 is taken there, the day then differs, and so a day
begun on the old code is finished on the old code (`docs/live.md`): the mend reaches him from 13 January. The full bars
run in the save. **Not checked:** what his mind, with the real key, does on reading that a step did not come off.
**Left as it is:** nobody at a place reads an idea sent in a letter (`docs/edge.md`, "Not done").

**24 December, 04:22 to 04:27 (handed to the save).** Ledger job 66, found by the morning refresh: the store had no day
12, and its last entry was "day 12 played to 20:09". The hourly step's own report: "NOTHING PLAYED: his mind is not to
be had" at `/tmp/living-worlds-gus/mind.md`, then "the code has changed since day 12 was begun; played with the code it
was begun with". Job 65's save (about 20:28) changed the code during day 12, so the step ran the day on from a copy of
the commit day 12 began with (`d6cb376`), as designed, but made that copy in the temporary folder, and that code's
`lw/mind.py` looks for his mind next to the repo it sits in. The copy now goes beside his store (`_pin_tree`,
`tools/live.py`), where the repo itself is; nothing else changes (trap 85). **Rule 10:** no behaviour added. **Checked:**
a new test (the copy's place, with the store given as the hourly task gives it); the live tests; and, on this machine, a
copy of `d6cb376` made where the fix puts it, asked where it finds his mind (beside the store; the file is there), then
removed, with nothing played. **Not checked:** an hourly step with the real mind since the fix; the next one is at
05:07, and should play day 12 to its end, close it, and play day 13 to the hour. If a call falls in the hours missed,
it opens when the step reaches it (my reading of the code, not tried).

**27 December, 07:08 to 07:42 (handed to the save).** Ledger job 67, at Gus's word of 07:06 ("I don't need to see the
earlier moments on the dashboard"), in the nightly-task chat. The folded "Earlier moments" beside his calls (each
answered call with its three ways, stamped YOU, HIM or BOTH) is taken off `viewer/dashboard.html`, with its styles
and `wirePast`; an answered call now simply leaves the page, as settled questions do (trap 78). The line under a sent
answer said whose way it was "shows here and in his diary"; it now says what came of it shows in his diary. "How
alike you are" is unchanged. Read first: the ledger (nothing in hand) and the dashboard's questions, answers and
feedback (nothing open; rule 13). The live page was the repo's own build (compared with a fresh build, data aside),
so nothing another chat made is lost. **Rule 10:** no behaviour added. **Checked:** the dashboard tests, one
asserting the list is gone; the page built from his store, with his twelve answered calls and the tally fed in as the
page's store would give them, at 1280 light and 400 dark, with no call open and with one open: no script errors, the
list gone, the call and "How alike you are" as before. **Not checked:** the page inside claude.ai. **Seen and left:**
at 400 pixels the page is one pixel wider than the screen, before this change as after.

**27 December, 08:19 to 08:54 (handed to the save).** Ledger job 68, at Gus's "Yes" of 08:19 in the same chat, to
whether his earlier diary pages should go too. The folded "Earlier pages" under his map is taken off
`viewer/dashboard.html`, with its styles, its section and the line of the page's description that named it; his
dashboard now shows only the latest day's diary. The tool still carries each day (the map's day buttons use them), so
nothing else changes; the earlier entries ride in the page's data unshown, as before, on his private page only. Read
first: the ledger (nothing in hand) and the dashboard's answers again (nothing new; rule 13). **Rule 10:** no behaviour
added. **Checked:** the dashboard tests, one asserting the section is gone; the page built from his store with his
calls fed in, at 1280 light and 400 dark: no script errors, the page ends at his map, the map's fifteen day buttons
still there. **Not checked:** the page inside claude.ai.

**27 December, 08:40 to 09:37 (handed to the save).** Ledger jobs 62, 69 and 70, at Gus's word of 08:38 ("Yes, do that
all now"), in a project chat. Built on a branch while the nightly-task chat had job 68 in hand, and put onto its save.
**(62) The fresh start** (`tools/live.py` `begin_afresh`; `docs/live.md`): the rehearsal set aside whole at the end of 30
December, and he arrives again at six on the 31st, Gus's time. What Gus taught him goes with him as moments he was asked
to picture, the names of the world taken out by code from the pack and the log of whom he spoke to (rule 4); his calls,
his answers and what he said of a day are named apart for the new run, because the dashboard and the carrier know each
by its day. Trap 86. **(69) The exam** (`tools/exam.py`): sat by the hourly step, which has the key. **(70) The people around
him** (`lw/circle.py`; `docs/circle.md`). With it, the replay of a day on which he decides something on the stroke of midnight
is no longer called inexact (`lw/feedback.py`): that choice is the next day's, and his note of his plan is numbered after it.
**Rule 10,** job 70: right side, a word put in for him that tells when he asks for work, a turn offered, a loan, news, a glad
face; wrong side, a word against him, someone cooling, a walk to find him for nothing, a good word ignored; at work (a
keeper's opinion, a turn), among friends (a loan, a word), and at home nothing, which `docs/circle.md` says. Jobs 62 and 69
add no behaviour. **Checked:** new tests for each; on a copy of his real store, with the stand-ins: day 16 played on by the
code it began with, closed, day 17 begun with ten people thinking of him (those he meets most: the dining rooms, the BBC,
the bookseller's, the lodging house); and, with the date brought forward, the rehearsal set aside, the empty dashboard, the
arrival at six and the first two calls of the evening. **Not checked:** what the real mind writes as any of the ten, and what
it costs (day 17, 28 December, is the first); the exam with the key; the fresh start on the day itself.

**27 December, 09:57 to 10:15 (handed to the save).** Ledger job 69 again: asked for by hand, `tools/exam.py` ran
`tools/queue.py` in place of the standard library's `queue` (trap 30: the thread pool was imported before `tools/` was taken
off the path). The hourly step was not touched by it. Mended, with a test that runs the tool by hand. The first exam sat by
the 10:07 step; its marks are in `docs/live.md`. **Rule 10:** no behaviour added. **Checked:** the test; the exam's result in
the store. **Not checked:** nothing further.

**30 December 2026, 11:36 to 11:50 (handed to the save).** Ledger job 71, the first of six from Gus's message of 11:35
after the independent review of the eighteen-day trial. **Each finding was checked against the logs and the code before
anything was built, and each holds.** (1) Memory: `lw/brainslot.py` gave his mind `heard` (the last `talk.heard_minutes`,
60), `lately` (five things) and his note (`aim.words`, 160); day 9's account has ten walks between the Savoy and the BBC
from 11:04 to 11:22; the `aim` events of days 10 to 18 each say the BBC "becomes a corporation within a year or two",
against Robert Bishop's words at 09:05 on day 1. (2) People: the author's brief forbade events, places, people, work and
names beyond a workmate; on day 5 at 08:33 Norman Pearce, the cook who takes people on there, said it was "for the
governor", because plain talk told the author nothing of who hires; of twenty `circle_thought` events (days 17 and 18)
eighteen were "nothing". (3) Words: `edge.write_to` settles a letter by one roll (`edge.letter`), and the four letters to
the BBC came out unread, unread, not liked, liked; `hiring.chance` reads nothing he says. (5) Calls: the bet put to Gus on
day 14 (d14-1) and the room on day 15 (d15-1) were each refused when chosen. (6) Television Ltd is in
`docs/directory_reading.md` and is not a premises. Also seen: every refusal by `lw/edge.py` was logged twice (trap 88).
**Built:** `lw/own.py` and `Agent.own`: what he has done today, a line for each earlier day (made by rule at midnight), and
for each person what he said and what they answered, word for word from `Engine.talks`, across days; how often he has
been in each place today; nine figures under `memory.`, all guesses. His mind's standing ask now says he remembers and
is not to ask again what he has been told. A refusal is logged once, with a plain reason. Standing rules 2, 3 and 4 carry
Gus's decisions A, B and C. **Rule 10:** memory serves both sides: he remembers a kindness, a name and an hour to come
back at as well as a no. **Checked:** three new tests (`tests/test_own.py`); two days on the stand-in mind; the bars.
**Not checked:** his real mind with the new request (the key is only in his Living Worlds environment): whether he stops
repeating himself is for the two test days of job 77. A day of the rehearsal picked up on this code begins with no
record of the days before it.

**30 December 2026, 11:50 to 11:58 (handed to the save).** Ledger job 72, Gus's finding 2: "Each knows their own workplace
and patch, and can give a name, a fact or a small favour. What they say is written into the world and stays true. What
they say must agree with the world." **Built:** `lw/people.py`. Whoever writes a person's words is now shown their
workplace as the world has it (name, address, who takes people on there and whether that is them, workmates, the casual
work given and its pay, open or shut), their patch (the pack's places within `people.patch_minutes` of where they work),
whom they know, how they stand with him, and `already_true`: everything said and kept about them or their workplace. A
reply may carry `true_now` (up to three new facts, kept in `Engine.said_true`, logged as invented, never rewritten) and
`gives`: a name (he knows of them from then on, and who told him), a place on their patch (he knows of it), or a small
favour (a word put in, or a cup of tea and a bite), which the referee grants by seeded dice on how neighbourly they are and
what they think of him. The author's brief is rewritten to match (standing rule 2 as changed by Gus's decision A): they
answer what a person in their place would know; they never contradict the world; a figure of history may be named and
nothing invented is said or done by one. The ten around him: a new brief with the reasons people act for, and each is shown
facts of their own situation that might bring him to mind (`circle.reasons`: they take people on and are short; he works
for them; they know someone who takes people on; they think well or ill of him) and how long since they last did anything
about him. Seven figures under `people.`, all guesses. **Rule 10:** right: a name, a fact, a bite, a word put in; wrong:
a favour the dice refuse, a word not listened to, someone who has had enough of him. **Checked:** four new tests
(`tests/test_people.py`): the cook is told he is the one who takes people on; a fact told is kept and shown to whoever
speaks for that place next; a name and a place given are his; an id that is not theirs to give is not given; a replay
hands the same back; the bars. **Not checked:** what a real author makes of the new brief (the key is only in his Living
Worlds environment): whether people now say useful, true-to-period things, and how often the ten act, are for the test
days of job 77. Nothing yet checks a new fact against an older one in words: the author is told not to contradict, and
is shown what stands.

**30 December 2026, 11:53 to 11:58 (handed to the save).** Ledger job 73, Gus's finding 3: "Before the dice on a job ask or
a letter, judge what he actually said against who he is asking, and let that move the odds." **Built:** `lw/words.py`.
When he asks someone who takes people on for work, or writes to a place that does, the clock stops before any dice and a
judge (the author's model, its own brief) is asked how those words would land with that person as the world has them, or
with whoever opens the post there: well, fairly, poorly or badly, and why in that person's words. It is logged
(`words_weighed`, invented, with its cost) and goes into the scales: `words.ask` multiplies his chance of work;
`words.letter` sets how often a letter is liked or held against him (the rest are never read, as before). Whoever
writes the answer is told how his words struck them; when he calls about a letter that was read he is told why it was
taken as it was. The run decides whether words are weighed (`Engine.weighs_words`, from the author it is given), so a
world driven by hand in a test asks and writes as before; a day played before this has no weighing on its tape and
plays back without it. Two figures under `words.`, guesses. **Rule 10:** good words raise his chance, bad ones lower
it, fair ones change nothing, and the dice still decide either way. **Checked:** three tests (`tests/test_words.py`):
asking someone who cannot take him on is not judged; nothing is decided, sent or paid for until the judging is in; the
answer's writer is told; the four grades move the odds in order and leave some letters unread; the stand-in weighs
fairly, logs it, and the log plays back; the bars. **Not checked:** the real judge (the key is only in his Living Worlds
environment): whether it is exact or merely kind is for the test days of job 77, where each judging and its reason are
in the log to be read. Each asking of a keeper and each letter now costs one more call.

**30 December 2026, 11:58 to 12:05 (handed to the save; the mind file itself waits for Gus).** Ledger job 74, Gus's
finding 4. **Built, in this repo:** the nightly note's ask (`lw/aims.py`) no longer has him write "the line of work, the
kind of people, the kind of place": it asks where things stand from what he has been told and seen (over what he
supposed), who matters by name and what each has given him, and what is next, each naming a person or a place. None of
the rehearsal's settled moments goes with him at the fresh start (`live.pictured_kept`, nought): reworded without names
they still spoke of the BBC, Odhams, Drury Lane and the kitchen; they stay with the rehearsal. Gus's decision C in the
feedback tool: a line drawn from what he said of one day is refused for `mind.md`; `moment` puts it beside his mind as
one moment, in his words (`examples.md`); a line still goes in on his yes where whoever applies it says his words are
about who he is at all times (`--who-he-is`). **Not built here, by his rule that the page is his:** the four cuts and
the new "What you know of these times" are written out in his private store (`proposed/mind-2026-12-30.md`, not in
use) and wait for his one yes. **Rule 10:** no behaviour of the world added. **Checked:** the tests of the feedback
tool, the note and the fresh start, changed to hold the new behaviour; the bars. **Not checked:** what his real mind
writes for the new note, and whether the wider knowledge makes him reason rather than recite: job 77's test days, and
only once the page has his yes.

**30 December 2026, 12:06 to 12:22 (handed to the save).** Ledger job 75, Gus's finding 5: "Check each option is possible
before it reaches me: the bet on day 14 and the room on day 15 were both refused. Call me on stakes, not on the type of
step." **Built:** (1) `live.possible`: each way's steps are followed in order against the world as it stands (is he
there, is it open, is anyone taking bets and at that hour, is a bed free, has he the money, has he a turn, is the person
there), changing nothing and throwing no dice; what the dice would decide is not looked at. If what he himself means to
do cannot be done, no call is made: he tries, and learns why. If one of the other two ways cannot be done, his mind is
asked once more with the reason; if a way still cannot be done, no call is made (`Desk.dropped`). His mind's ask for the
ways now says what "possible" means. (2) `live.weigh` reads what is at stake from what his mind is shown (`live.stakes`):
a third or more of his purse spent, a bet that is a real share of it, something pawned, a turn he would miss, the first
asking of a person or first letter to a place, a night away, someone come up to him. A meal, a cheap bed, a threepenny
bet, the fifth asking at one door and an hour's wait are no longer calls. The area of a call no longer limits how many a
day (`live.same_area_a_day`, 3): three new doors are three turning points. The old weights by step remain for a pack
without `live.stakes`. **Rule 10:** no behaviour of the world added. **Checked:** two new tests and three changed
(`tests/test_live.py`): each kind of stake and its small counterpart; a bet with nobody taking bets, a room beyond his
purse and work with no turn are each found impossible with a plain reason; the check changes nothing; a way that cannot
be done is asked for again once and then dropped; the bars. **Not checked:** his real mind's ways against the checker
(the key is only in his Living Worlds environment), and how many calls a real day now brings: fewer is expected, and a
day could bring none.

**30 December 2026, 12:22 to 12:35 (handed to the save).** Ledger job 76, Gus's finding 6: "Make ten true places or events in
the district reachable, with what says they are real. Start with Television Ltd at Motograph House." **Sources:** the
1927 street directory already read (p.648, Motograph House: Phillips Film Co. Ltd; Television Ltd), and eight pages read
on 30 December as search extracts (the Seven Dials plaque page on Baird at Motograph House, with the Spectator of 31 July
1926 and Nature of 5 February 1927 behind it; Wikipedia on the Savoy bands, Sunny, Odhams Press and the Coliseum; Papers
Past for Rose Marie; St Martin-in-the-Fields on the first broadcast service; Historic England on Stanford's), each in
`sources.yaml`. **Built:** `finds.yaml`, ten graded lines (documented, or approximate where they repeat the pack's own
news lines): Television Ltd; the BBC's charter; the first running commentary (told in its season, 8 to 22 January); the
Savoy bands on the wireless; Rose Marie at Drury Lane; Sunny at the Hippodrome; the first church service on the wireless
at St Martin's; Odhams, John Bull and the bomb of 1918; Stanford's; the Coliseum's revolving stage. Television Ltd is a
new place (an office, six invented people, door placed by hand at the corner of West street and said so). `lw/finds.py`:
whoever writes the words of someone who works at the place, has it on their patch, or is of a trade that talks of it, is
shown the find as `genuine`; the reply says which it told him; the referee logs each once (`found`, with its source), he
knows the place and the fact from then on, and Gus's list of what was genuine carries it with what says so. A figure of
history named in a find is not a person in the world and is given no words or deeds: the brief says so and a test holds
that none is an agent. **Rule 10:** a find is something to know; what comes of it is his and the dice's. **Checked:** three
tests (`tests/test_finds.py`): ten finds, each at a place with people in it, each with a grade and a source that opens;
the clerk at Television Ltd is shown it, a reply that tells it logs it with its source, he is not told it twice, Gus's
list marks it; a publican on its patch and a BBC engineer know of it and a publican far off does not; the commentary is
told only in its season; the bars. **Not checked:** the real author telling one (the key is only in his Living Worlds
environment); the eight pages were read as search extracts, once, not in full; the door of Motograph House is a hand
estimate; the figures the status page quotes from the measure scripts were not run again after six people were added
(trap 35): queued. Adding them moved the dice for some people made after them (married men in the district: 1,883 to
1,887, of whom two are the new clerks), so those figures will have shifted a little. **Playbook:** a new step for a district, after the streets are read: list what a man from the future
would cross London for, make each a place, and write what is true of it with its source.

**30 December 2026, 12:30 to 12:35 (handed to the save).** Ledger job 77: the tool for Gus's two test days and five numbers
(`tools/trial.py`). Only his Living Worlds environment holds the key for his mind, so the days are asked for in his store
(`live/trial.json`) and run by the hourly step after the live day is played, as the exam is. A test day is played in a
world made new from his arrival, as the fresh start plays it, with no calls put to Gus, his mind given `mind.md` without
the rehearsal's moments, and nothing written to his days; the numbers and the diaries' words go into the store under
`trials/`. `numbers` counts the five from the log, and the result says in words how each is counted: the same question
to the same person (a second asking for work after a no, the way asked twice, or six in ten content words shared with
something already said to that person); places come into more than three times where a visit after the third brought
nothing; steps turned away, those without a reason and those repeated; true things told him that his mind file does not
name, with source and whether his diary takes them up; who came to him, and whether his note names someone and has a next
step. `count` gives the same for the live days his store holds, for "three days running". **Checked:** two tests
(`tests/test_trial.py`): a made-up good day passes all five and a made-up bad day fails all five, each for the reason
given; a question repeated the next day is caught; a day asked for in a scratch store is run with the stand-in, leaves
its numbers and words, removes the request and writes no day; two stand-in days by hand (the stand-in, which does repeat
itself, is counted as doing so). **Not checked:** a run with the real mind: that is the test itself, and is asked for
once this is on main. The word-overlap count will miss a question put again in different words and may catch two
different questions in like words: the lines it counts are listed so they can be read.

**30 December 2026, 15:16 to 15:18 (handed to the save).** Ledger job 80, a fault made by job 76 and found by the chat that
made it: the 15:07 step played nothing. `checkpoint.load` refuses a saved day when the pack's places have changed, and
Television Ltd had become a place at 14:39, so day 19 of the rehearsal stood at 14:09. **Mended:** where the map has
changed and the day has its pin, `play` hands the day to the step's existing way of running the code and pack the day was
begun with (job 66), instead of stopping. **Checked:** on a scratch copy of his store with the stand-in mind, the step
that had said NOTHING RUN played day 19 on to 15:07; a test holds both cases (pin, no pin); the bars. **Not checked:** the
real hourly step, which is the next one after this is on main. Until then day 19 is not played; it is played on from
where it stood, so nothing of the day is lost unless midnight comes first.

**30 December 2026, 15:46 to 15:48 (handed to the save).** Ledger job 74 finished. Gus was shown the changed lines of
`mind.md` in full at 12:40 and answered "Yes" at 15:46. The page was replaced in his private store at 15:47 (checked
first that it had not changed since the proposal was made), with a row for each change in `mind-notes.md`; his words are
in `docs/gus_feedback.md`, the question is marked answered on `docs/FOR_GUS.md` and done on his dashboard. The test days
asked for at 15:13 had not yet run, so they run on the new page. **Not checked:** what his real mind makes of the wider
knowledge: the test days.

**30 December 2026, 23:30 to 23:39 (handed to the save).** Ledger job 81: his budget. Gus, 23:27, told what a month on
Opus 5.6 might cost: "Well I need it to fit into the $100 budget each month". **Found first:** the days' logs, the test
days and the exam add up to about $20 for December (his eighteen days $9.78 in the logs, about $11 with their diaries;
test days $6.01; the exam $1.33), and the pack's prices match the published ones (read again today), yet the account
refused at 18:20 with its month's limit reached. What spent the rest, or whether the limit reached is lower than $100,
only his Console shows: put to him (`docs/FOR_GUS.md`). **Built:** `tools/budget.py` (his budget and the two models in
his store; a record of everything spent, `live/spend.jsonl`; each day's share of what is left of the month; the cheaper
model plays out a day that has used its share; nothing is played once the month is spent); the hourly step asks it
which model plays him and writes down what each step spent, from what the tapes gained and what closing a day cost;
test days and exams are paid from a tenth kept back and wait if it is used up; his dashboard says why when his mind is
refused. The pacing figures are in the pack (`live.budget`, guesses). **Both sides (rule 10):** not behaviour of the
world; nothing added to what people do. **Chosen, for Gus to overrule:** that a day which has used its share is played
out by the cheaper model, not stopped; that his words are a yes to Opus 5.6 if it fits. **Checked:** six tests, one of
them the evening that is coming: a mind refused at his arrival leaves the store clean, and the first step that is not
refused plays his New Year's Eve from Charing Cross; the bars. **Not checked:** a real step with the budget set; that a
day on Opus 5.6 keeps inside its share; the Sonnet 5.5 test days Gus chose at 17:08, which cannot run until the account
pays again. Job 77 is set saved: its two test days ran and were reported at 16:18.

**31 December 2026, 00:16 to 00:19 (handed to the save).** Job 81, after its save (`0efc9b1`, 00:15). His budget was set
in his store at 00:17: $100 a month, Opus 5.6 first, Sonnet 5.5 for the rest of a day that has used its share. Then the
evening that is coming was played on a scratch copy of his real store, with no key and then the stand-in: the 01:07
step (the rehearsal's day on its own older code, handed the model his budget chose), the fresh start at 18:07, and the
late arrival at 00:07 on 1 January, which played his New Year's Eve from Charing Cross to his first call at 21:07.
**Found:** played late, his dashboard's date read "Saturday 1 January 1927" while it was still nine in the evening of
the 31st in the world: the date was taken from Gus's clock, not the world's. **Mended:** the date is the world's; the
day it is played on is still Gus's. The test of the refused arrival now holds it. **Not checked:** the same evening with
his real mind, which is tonight; a scratch copy with no GitHub behind it reads its whole saves locally, as the real run
does only after its push.

**31 December 2026, 18:35 to 19:06 (handed to the save).** Ledger job 83: what the judge's report of 31 December found
in the saves of jobs 71 to 81, mended where it is in tests and pages. The claim on the job was saved first (trap 44).
**Mended:** the two tests of job 81 that were red on GitHub now set a git name (slip 1; trap 96); the answered question of
30 December on `docs/FOR_GUS.md` no longer quotes or describes his private page (slip 2, trap 55: it says where the page
is and what Gus said; the history stays, by his word of 12 December); the pages that said the rehearsal's moments go
with him now say none does, and that choice, the choice of model and why jobs 80, 81 and 83 went first are in section 2
for him to overrule (slips 3 and 8); the status page no longer says he arrives at six whatever happens, and says what
did happen; his answers of 30 December are written back in section 5 and the answered blocks are out of section 1
(slip 5); traps 81 and 87 to 92 have their fourth cell (slip 6); the status page's stand-ins are the queue's 204
(slip 9); rule 10 no longer points at words rule 2 lost, and rule 2 says what the code does with a thing someone tells
him (slip 10). **Queued, not mended (job 82):** the figures in code (slip 4), handing a told thing to whoever speaks of
the same thing, and the judge's eight of 28 December: they touch `lw/` and the pack, and day 1 began at 18:09 on the code
as it stood. **Left as it is:** slip 7 (job 79 holds it). **Checked:** `tests/test_budget.py` with no git name set in
the environment, as on GitHub; the bars; GitHub's own result for this save is read after it, and written to the ledger.
**Not checked:** nothing of the world is changed, so nothing was played.

**1 January 2027, 00:35 to 00:37 (handed to the save).** He arrived. The account paid again with the first step of
January: at 00:07 to 00:09 that step played his New Year's Eve from his arrival at Charing Cross to his bed (four
choices, no call to Gus), with Opus 5.6 as his budget chose, and wrote one line of what it spent ($0.26). That is the
real step with a budget set that job 81 had not checked. The date his dashboard names was the world's own. **Done
here, pages only:** the question of raising December's limit, never answered, is written back as settled and marked
done on his dashboard; the "In short" lines and the status page say he has arrived; his dashboard page was built from
the new world (no days yet; the rehearsal's diaries are off it, by his word of 27 December) and published over his
artifact. GitHub's own bars were green on job 83's save (`c814fed`, read at 20:00 on 31 December): the line owed to the
ledger is in this save. **Not checked:** a day closed under the budget (the diary's cost at the close), which is
tonight's; whether a whole day on Opus 5.6 keeps inside its share.

**2 January 2027, 04:22 to 04:30 (handed to the save): day 2 stopped at its first step (job 84).** The morning refresh found day 1 saved and its diary written at 00:09, and nothing played since: each hourly step said day 2 "did not play back from its tape as it was (1 choices and 0 replies of the tape were not asked for)". The step of 00:09 had closed day 1 and begun day 2 in one go. His last choice of day 1 was made at exactly midnight, and day 2's tape, taken by the clock from midnight on, took it as well; every later step starts from the save of day 1, where that choice is already made, so it was never asked for (trap 97). **Mended** in `tools/live.py` only: a day loaded from a save takes onto its tape only what was logged after the save, and leaves off any such choice already on it; day 1 of a fresh start, which has no save before it, is as it was. Nothing in `lw/` or the pack changed, so what the day was made with is the same and day 2 plays on with this code (no copy of the older code is needed). **Checked:** a new test puts a choice of day 1, timed at midnight, on day 2's tape and steps on: red on the code before, green after; day 2 of his own store played back to 04:09 with the stand-in mind, with nothing written to the store and no choice owed in those hours, so nothing is paid for to catch up; the bars. **Not checked:** the real step, which is the next hour's; whether the tape of day 2 written at 00:09 lost anything else (it held that one choice and nothing more).
