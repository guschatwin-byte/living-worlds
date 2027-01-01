# Living Worlds: where the build stands

Updated 27 December 2026, after three jobs at Gus's word of that morning. **The fresh start is built:** on 31 December the
rehearsal is set aside and 1927 Gus arrives again at six that evening, in a world made new (`docs/live.md`). **Up to ten of
the people he deals with most have minds of their own**: each thinks of him once a day and may do one thing about it,
for him or against him (`docs/circle.md`); every figure but the ten is a guess. **An exam** puts the moments Gus has settled
to other models (`tools/exam.py`). Before that it was updated on 20 December 2026 (evening), after three jobs at Gus's word of that evening ("build 1, 2 & 3"; and that 1927
Gus should know he is from the future, with a purpose). **1927 Gus keeps a note of his plan**, written by his own
mind each night and shown to him at every choice, and his diary is written to Gus (`lw/aims.py`; trap 81). **January
1927 day by day**: each day's highest and lowest temperature (central England's), 23 pieces of news and seven days'
football results, each from a source, reach the world as a few words of weather and as what a paper bought that
morning carries; no racing (`docs/spine.md`). **London after dark**: Monday to Saturday about a thousand visitors
come in to the theatres and some go on to supper, a stall, a square or a station before going home, and the
constables of Bow Street walk their beats with one man minding the station; every figure of both is a guess, and
cabs and stall keepers are not built (`docs/after_dark.md`). The paragraphs below were written before this and are
corrected where they said otherwise. Before that it was updated
on 6 December 2026 (evening), after the small version of the build team was begun (a job ledger, one page of what waits for Gus, a save script, and GitHub running the bars on every save) and the first job in the ledger was done: an open shop or pub now always has someone serving, people at work eat at times of their own, and a bar holds it (`docs/serving.md`). Before that it was updated that afternoon, after Gus's rulings of that day were recorded (`docs/gus_feedback.md`, section 2) and Bruce House was made a house for men only, from a source (Decisions of 6 December, below). Before that it was updated on 5 December (morning), after a test of whether a fresh reviewer raises what Gus raises (`docs/gus_feedback.md`): on the clean pass it raised one of his five catches, and it found faults in today's run that nobody had listed (now under 'What is simplified or missing'). Before that it was updated on 4 December (evening), after Gus chose how people are to be given agency and the four stages he ordered were built: mornings can go wrong, people have characters, households and promises, and every lateness has a cause (below, and `docs/character_engine.md`). Before that it was updated in the small hours of 4 December, after every shop and pub was given its storeys and the run was made to begin on the evening of 31 December 1926 with New Year's Eve in it (Gus, 00:32: "run them"; both below). Before that it was updated on 3 December (morning), after the map's west edge was moved to take in Regent Street (Gus's decision that morning) and 101 streets had been read from the printed directory (fifty-eight of them on 2 December and the night that followed, High Holborn the longest), the pack was checked against them, the pubs inside the map but outside WC2 were added, and the shops and eating places read from the directory were put on the map with the people who kept them; and, later that morning, after every shop and eating place was given a floor by a rule of thumb and the rule was checked against Goad's plan of 1888-89 at 29 addresses (`docs/floors.md`); and, that night, after a failed check against Goad was made to act and Gus asked for people to behave more like people (both below). This file is the
current state in plain English. The numbers below come from
`reports/soak_30_days.json` and `python -m lw.cli info`. Every count is also listed in
`docs/counts.md`, which `python tools/counts.py` regenerates at each save.

## What exists now

**30 December 2026: after the independent review of the trial.** Gus's six findings are being built in his order
(ledger jobs 71 to 76), each saved before the next. Built so far: **what he remembers** (job 71, `lw/own.py`): at every
choice his mind is shown what he has done today, a line for each earlier day, and what he has asked each person and been
told, across days; a refusal is logged once, with a plain reason. None of it has yet been played with his real mind: the
two test days of job 77 are the check. **What the people he speaks to know and can give** (job 72, `lw/people.py`):
whoever writes their words is shown their workplace as the world has it, their patch and what has already been said;
they can give him a name, a place, a fact (kept, and true from then on) or a small favour, through the referee; the ten
around him are shown reasons of their own to act. **His words count** (job 73, `lw/words.py`): what he says in asking
for work, or writes in a letter, is judged against who receives it before the dice, and moves the odds.
**His nightly note and his page** (job 74): the note asks where things stand, who matters and what is next, in place of "the
line of work"; none of the trial's moments goes with him; what you say of one day goes beside his page as one moment, not
into it. The four cuts and the wider, hazier knowledge went into his page on your yes of 30 December, 15:46.
**Calls** (job 75): each way is checked against the world before it reaches you, and you are called on what is at
stake (a third of his purse, a turn he would miss, a new door, a night away, someone come to him), not on the kind of step.
**Things to find** (job 76, `finds.yaml`): ten true things at places he can walk to, each with its source, which the people
there can tell him: Television Ltd at Motograph House (now a place), the BBC's charter and its first running commentary, the
Savoy bands on the wireless, Rose Marie, Sunny, the first church service broadcast, Odhams, Stanford's, the Coliseum.
**The test days** (job 77, `tools/trial.py`): two days with his real mind in a world made new, run by the hourly step when
your store asks, and the five numbers you set, counted from the log. He was to arrive at six on the 31st whatever they said (see "Your
budget" below for what happened); it is not called the launch until all five pass three days running.

**The first test days** (30 December; his store, `trials/`): the model in use, Sonnet 5.5, passed all five numbers on
neither of two days; Opus 5.6 passed all five on its first and was cut off in its second when the API account reached
its month's limit. One day each, so thin. It is not the launch.

**Your budget** (job 81, `tools/budget.py`; your words of 30 December, 23:27): $100 a month. Every step writes down what
it spent, and the month is paced: Opus 5.6 plays him while a day has not used its share, Sonnet 5.5 plays out a day that
has, and a tenth is kept for test days. The account refused his mind from 18:20 on 30 December until the month turns,
and still refused at six on the 31st: the fresh start was made at 18:09 and his mind was refused. **He arrived with the
first step of January:** at 00:07 on 1 January his New Year's Eve was played from Charing Cross to his bed, six hours
late and whole, by Opus 5.6, for $0.26, written down as spent.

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
- **Asking for work, and nights beyond (17 December, jobs 35 and 34):** 1927 Gus can ask someone for work, and
  only whoever takes people on there can say yes, by seeded dice (now, come back at a set hour, or no). Work given
  carries on: asked back the next day, perhaps kept on regular and paid on Friday, perhaps moved up. A night over the
  river costs a bed (Orwell's prices, a few years later) or he sleeps rough; a tram or bus costs the fare each way.
  `lw/hiring.py`, `lw/beyond.py`.
- **The first district:** London WC2 on 1 January 1927. Covent Garden, the
  Strand, Seven Dials and the edge of Soho. 1,448 places, 4,325 people who live or work here, and 1,700
  invented visitors who come in for New Year's Eve. The district is the
  rectangle of the map, not the postal district: by Gus's decision of 1 December, a pub inside the map
  is in, whatever its postal district.
- **Floors, by a rule of thumb:** begun 3 December at Gus's request. 79 shops are upstairs, over a shop, eating
  place or pub in the same house; every other place is at street level. All graded as a guess. Checked against Goad's
  plan of 1888-89 at 30 of the 71 addresses with someone upstairs: every building had room. Where the plan fails the
  rule it now acts: too few floors sends a business back to street level (none so far); no shop front in 1888-89
  leaves it upstairs but marked doubtful (six businesses at five addresses). `docs/floors.md`.
- **Storeys and floor levels, by research and a rule of thumb:** 4 December, at Gus's steer. Every shop, eating
  place and pub with a house number (1,335) has its storeys: Goad's figure where the house has been read (78),
  otherwise a rule. The rule says four storeys nearly everywhere (1,293), because that is the middle of the 66
  houses read. Upstairs places now have a floor: 65 on the first, 7 on the second, 7 on the third. Tested
  against the houses read, each set aside in turn: 55 of 66 within half a storey. `docs/buildings.md`.
- **The night of 31 December:** built in the small hours of 4 December on Gus's go-ahead ("run them"). The run
  now begins at six in the evening of Friday 31 December 1926, not at midnight with everyone in bed. Four hotels
  hold parties until two, crowds gather in Trafalgar Square and Piccadilly Circus, people go on to St Paul's by
  Fleet Street, and the churches hold watch-night services. At midnight 2,578 people are at one of these: all 1,700
  visitors and 878 of the district's own people. **What happened is from reports of other years and one line about
  this night; every number of people is my guess**, because no report gives one. `docs/new_year_1927.md`, section 3.
- **The character engine: all four stages Gus ordered on 4 December are built.** People are given agency in
  stages (his decision of 20:16), and by his standing rule 10 of the same evening every stage works both ways.
  *One, bodies that fail:* drink tells on a person and wears off; someone short of sleep or with drink still on
  them may sleep through, by seeded dice; every late arrival carries its cause; a person remembers what happened to
  them. *Two, traits and competing wants:* seven lasting leanings (steady, sociable, fond of drink, careful with
  money, devout, home-loving, neighbourly), drawn by dice and marked invented, and three wants that build and
  ease; an evening out is weighed against staying in; friends ask friends along. *Three, households:* everyone is
  single, married or widowed, with children at home or none, by the proportions of the 1921 census; the others in
  a household are counted, not simulated. *Four, plans and promises:* one person in seven has a weekly evening
  with a friend; friends fix other evenings over a glass; a person tries to keep their word, and what one person
  thinks of another rises and falls with it.
  **Going wrong in thirty days:** 213 late arrivals, each with its cause and each docked; on 1 January 66 people
  sleep through, 4 are too ill to get up and 25 are late; 229 households go short every payday; a word is broken
  350 times and a friend left waiting 306 times; a loan is put off 26 times.
  **Going right:** 40 people earn a rise after four weeks without lateness (55 before 6 December: the chance is
  the same, and the dice fell differently once meals and rotas changed people's days); the careful put money by
  every payday; someone short of a meal is lent the price of one 121 times, and it is paid back 114 times; 2,109 households are
  kept in full every payday and 174 people a week give up pocket money to make the housekeeping up; someone with
  a wife or mother to get them up sleeps through 15.4 times in a hundred over the month, against 25.9 for someone
  alone; a person turns up as promised 3,579 times.
  **Every figure about behaviour and money is a guess** (103 stand-ins); only who is married and how many children
  they have rests on a source, and that at one remove. Not built: minds, the author, wives and children as
  people, the sack, longer aims. `docs/character_engine.md`, section 0.
- **Someone is always serving, and people at work eat at times of their own** (6 December, the first job in the
  ledger; `docs/serving.md`). Two faults the reviewers found are mended. Before, everyone at a workplace stopped
  to eat at the same minute, a quarter of all meals were eaten at two invented coffee stalls, and meanwhile 844
  of the 884 shops and 219 of the 220 pubs stood open with nobody in them. Now the engine knows who is serving
  where; the last one serving at an open place may only work on or eat at their post; people in shops have
  dinner and tea at times of their own inside the hours the Shops Act gave (11.30 to 2.30, and 4 to 7); everyone
  else stops by hunger, which differs from person to person; and a person eats what they brought from home, or
  the house's meal, or out at a place they choose by the walk, the price, their own liking and who is there.
  **In thirty days no shop, pub, eating place, hotel or station is left with nobody serving** (with the rotas,
  below); 8 times one opens late because its people were late (741 minutes in all). **Going wrong:** a dinner
  waits on a workmate 15,100 times; a place is found full 4,452 times, and the person goes on to the next if
  there is time; someone alone on their turn eats at their post 8,618 times. **Going right:** a dinner is
  carried from home 33,317 times, oftener by the careful; a meal is eaten where a friend is eating 5,884 times;
  and on a weekday 198 to 218 of the 247 eating places have a customer who does not work there, where 5 to 27 had.
  **Only the Act's hours rest on a source, and that at second hand; every other figure is a guess.** Dining
  rooms, hotels and others still stand open with nobody due to serve (below): their rotas are the next fault.
- **A build log and playbook:** `docs/BUILD_LOG.md`, begun on 3 December at Gus's request so that the next
  district is quicker: what to do in order, each mistake made on WC2 and the rule it left, and a dated log.
  Keeping it up is now standing rule 9.
- **A page to watch it:** [WC2, January 1927](https://claude.ai/artifact/VNNZ3uTqRZVeaJS21YpUCV).
  Three days are loaded: the evening of Friday 31 December 1926 (from six o'clock), Saturday 1 January and
  Friday 7 January (payday), on the surveyed street map. It opens at ten to midnight on New Year's Eve, and
  Play runs on past midnight into 1 January.

- **The feedback loop (ledger job 22, 12 December; Gus, 23:17).** Each morning Gus says which of 1927
  Gus's choices were him; a line for his mind goes into `mind.md` only on his yes to its exact words; and every
  moment he has marked is asked again of the mind as it is now, with a judge saying whether it goes his way. A saved
  day is replayed from the save before it to recover exactly what his mind was shown (the real day 1: the same to
  the last of its 72,539 events). His words and the checks are kept in his private repo only. `docs/feedback_loop.md`.
## The bars it cleared

Thirty simulated days and the evening before them, 4,325 people and 1,700 visitors, 1,197,824 events,
259,983 payments, about a minute and a quarter to run. (Fewer payments than before 6 December, though more meals are eaten: a meal carried to work by someone whose board is already paid moves no money.)

| Bar | Result |
|---|---|
| Money conserved to the farthing | Held |
| Nobody spends money they do not have | Held |
| Everyone in exactly one place, doing one thing | Held |
| Nobody a customer in a place that is shut | Held |
| **An open shop or pub is never left with nobody serving** | **New on 6 December, at Gus's word. Held:** in 30 days no shop or pub is left by people who had come in to work, and none is open at an hour when nobody is due. A shop or pub that opens late because all its people were late would be counted and allowed; none did in this run. A test makes two people stand idle in an open shop and checks that the bar then fails. The engine sees every other kind of place too, and those are reported, not yet held: dining rooms stood open with nobody due for 44,544 hours in the 30 days (`docs/serving.md`, section 4). |
| Every late arrival and missed shift has a cause in the log | Held: 213 late arrivals in 30 days and no shift missed altogether, none without a cause. **This replaces "nobody is late", retired on 4 December by Gus's decision.** |
| Lateness holds steady over the month | Held: 47 in days 2 to 8, 42 in the last seven days |
| A person's weeks are more like their own than a stranger's | Held: evenings in a pub differ by 0.413 from one week to the next for the same person, 0.726 against someone else of the same job and sex |
| People differ for reasons that are theirs | Held: men who are sociable and fond of drink spend 1.94 evenings a week in a pub, men who are neither 0.48 |
| Every promise is accounted for, and the steadiest keep more of theirs | Held: none lost; the steadiest keep 94 in 100, the least steady 84 |
| Society holds over the month | Held: pub visits, meals gone without, people too ill to get up and people without the price of a meal are each much the same in the last week as in the first |
| Same seed gives the same history | Yes |
| A different seed gives a different history | Yes |
| Rule violations in 30 days | 0 |
| Automated tests | 192 of 192 pass (counted by the save of 27 December, about 10:35: the run of the tests in that save) |
| Pub list audit: two independent readings of the transcription agree on every WC2 pub taken from it | Yes, all 113 (re-run 3 December). The 106 pubs of other districts are outside this audit: 104 read once from the transcription, 2 from the printed page. 78 of the 106 have been found on the printed street pages; the other 28 came in on 3 December with the wider map, on streets not yet read. |
| Pubs on the streets read so far: sign and number agree with the printed page | 189 of the 192 found so far (one is printed under its owner's name, not its sign; two have no number in the pack or on the page). The other 28 pubs in the pack came in on 3 December with the wider map and are on streets not yet read. |
| Door positions: a sample of 30, each within 25 metres of its true door, or inside its outline for a building over 50 metres across | **Not met: 25 of 30** in a second blind check on 3 December, with a fresh sample of 30 drawn from all 1,384 places, most of them now shops (`docs/position_check.md`). The first, on 1 December, had 23 of 30. Of the 23 doors in the new sample that were placed from the printed page, 18 were within 25 metres. One of the five misses (the Bath House, 96 Dean street, 412 metres) I believe to be the reference's mistake, not the pack's: Google Places puts it at the wrong end of Dean street, against both the printed page and today's map. The other four are at rebuilt places: Centre Point, the north end of Charing Cross road, and modern blocks on Long acre and High Holborn. |

Lateness earned its place as a bar: the first runs had hundreds of people late
every day, which exposed four separate mistakes in how routines handled time. Until 4 December the bar was
"nobody is late". People are late now, on purpose, so the bar is that each lateness can say why.

## What is real, and what is not

| | Count | Standing |
|---|---|---|
| Pubs | 220 | **114 in WC2:** 113 entries from a transcription of the 1927 Post Office Directory, audited (`docs/pub_audit_1927.md`), less one house listed twice (below), plus 2 added from the printed page. **106 in W1, WC1 and SW1 that stand inside the map**, added on Gus's decision of 1 December: 104 from the transcription, and the White Horse, Rupert street, and the Three Greyhounds, Greek street, from the printed page (`packs/wc2_1927/pubs_other_districts.csv` lists every candidate and what became of it). **Against the printed street pages: 192 are found**, sign and number agreeing for 189; 159 of the 192 read at high zoom (the other 33 are on the twelve streets first read at low zoom and wait for their second reading). **The other 28 came in on the morning of 3 December, when the map's west edge moved to take in Regent Street.** They are on streets not yet read (Great Marlborough street, Kingly street, Beak street, Carnaby street, Poland street, Wells street, Great Portland street, Piccadilly and others), placed from today's map by house number (15) or because a house of that sign stands there today (13), and no printed page has confirmed any of them. Three more came in that the page had already shown: the Green Man, 57 Berwick street, the Red Lion, 22 D'Arblay street, and the Crown, 14 Brewer street, which today's map places 26, 6 and 14 metres from where the page puts them. Before the edge moved, every pub then in the pack had been found: the last nine were found in the small hours of 3 December: Black Horse and Wheatsheaf, Rathbone place; Marquis of Granby, Percy street; Bricklayers' Arms, Gresse street; Blue Posts, Newman street (the first house south of Eastcastle street); Coronet, Soho street; Lion Tap, Ingestre place; Union Arms, Panton street; and Rayners', Haymarket. The east end of Oxford street and the south end of Tottenham Court road, read after midnight, confirmed six: the Tottenham (printed 'The Tottenham', 6 Oxford street), the Shamrock (53), the Old Queen's Head (61), the Canadian (127, the first house west of Wardour street), and the Blue Posts (6) and Black Horse (19), Tottenham Court road. New Oxford street, Museum street and Great Russell street, read late on 2 December, confirmed the Old Crown, the Oxford & Cambridge (printed as 'Oxford & Cambridge Stores'), the Plough and the Museum Tavern, and let the Hand & Crown, 93 New Oxford street, be placed and added. **High Holborn, read on the night of 2 December, added eight:** four the page could now place (Holborn Tavern at no. 4, Bull & Anchor 92, Three Compasses 146, Robin Hood 281), and four that the transcription lists and the page confirms: Henekeys at 22 & 23 and the Irish House at 19 and at 57 (each listed by the transcription as one of several houses of its firm, of which only the Strand house had been loaded), and the White Hart at 39, which had been held back because it was taken for today's White Hart on Drury lane, 750 metres away. The page prints the Irish House at no. 19 as '19 & 57' and at no. 57 as '57 & 19'; the two numbers are thirty-eight apart on the same side, so I have taken them as two houses: that is my inference. The Britannia, 8 D'Arblay street, and the Canadian stood on the very edge of the old map; both are now well inside. |
| Pubs waiting at the edge | 53 | In other postal districts, on streets the map covers, but nothing yet shows whether they stand inside the map. The wider map of 3 December covers more streets, so more wait: Oxford street, Piccadilly, Jermyn street, Regent street and Great Portland street all run on beyond it, as Gray's inn road and Fleet street do, so many will prove to be outside. Eight on Tottenham Court road are known to be outside (next row). Three of the 53 are set aside as standing in another street of the same name (two in Princes street SW1, and the Three Crowns, Wells street, Jermyn street SW1, which today's map could only place in the Wells Street north of Oxford street); four more in Warwick street, Pimlico, are set aside by the word Pimlico. Some are certainly inside (the three at Charing Cross, top of Whitehall) but today's map could not place them. Each waits for its street to be read. Six came in on 2 December once their streets were read: Bath House and Rose & Crown, Dean street; Red Lion, Great Windmill street; Round House and Intrepid Fox, Wardour street; and the Blue Posts, 22 Berwick street, which the scan of the transcription had missed because its address there runs on without a comma. |
| Pubs the printed page shows to be past the map's edge | 8 | Left out, and listed in `packs/wc2_1927/pubs_beyond_the_map.csv`. All eight are on Tottenham Court road, and are there by their number, not because I read their own entry: the page prints the road reaching Percy street at no. 38 and Bayley street at no. 237, both at the map's north edge, so the eight pubs numbered 46 to 199 stand to the north. **Eleven came off this list on 3 December when the west edge moved:** the Green Man, the Red Lion (D'Arblay street) and the Crown (Brewer street) are now inside and in the pack; of the eight on Oxford street, the Scotch Stores (no. 250) is placed inside by today's house number and the other seven (nos. 229 to 540) wait again. The Crown's story still matters: on 1 December it was placed from today's no. 14 Brewer Street, some 250 metres from where the 1927 page prints it (just west of Lower James street), because in 1927 Brewer street began at Lexington street. It is now placed on today's Crown, which stands at the Lower James street corner, 14 metres from where the page puts it. |
| One house, two listings | 1 | White Bear: the transcription lists it at 30 Lisle street and at 28 Little Newport street, both under H & F Frost. The printed pages put it last on the north side of Lisle street and first on the west side of Little Newport street, where the two meet. Taken to be one corner house: my inference. |
| Corrections from the printed page | 19 | Each read at high zoom. (1) Horse & Groom, 25 Whetstone park: the page prints Hugh Algernon Dowding; the transcription had Mrs Mary Eklizh Garrod. (2) The page puts a Mrs E. Mary Garrod at a second Horse & Groom, 22 Whitcomb street, which the transcription lacks: added. (3) Prince Albert, 5 Upper St Martin's lane (Henry & Reginald Levy): in the transcription under the wrong postal district, EC2, so the WC2 list never had it: added. (4) Globe Tavern, Bow street: Benjamin Foley, not Roley. (5) Griffin Tavern, Villiers street: Knowland Brothers, not Kuowland. (6) Rose & Crown, Charing Cross road: John Battista Pecorini, not Peccorini. (7) White Horse, 37 Rupert street (John H. Woolf): on the page, not found in the transcription: added. (8) Trafalgar square: the page prints Union of South Africa on the east side and no hotel, so Morley's Hotel (in the pack from memory) is replaced. (9) 7 Greek street: the page prints Hercules Pillars, Mrs. Sara Rothstein; the transcription had Hercules Pillar and Mrs Sarah Rothstein (re-read at the highest zoom). (10) Three Greyhounds, 25 Greek street (Pioneer Catering Co. Ltd): on the page, not found in the transcription, though 36 other houses of that company are: added. (11) The Macclesfield, 11 Macclesfield street: the page prints Mrs. Emilie Rebecca Ramm; the transcription had Emily (re-read at the highest zoom). (12) Mercer's Arms, 17 Mercer street: the page prints Alfd. Ewart Hale; the transcription had Alfred Edward Hale. (13) Newton Arms, 31 Newton street: the page prints Walt. Lewis Carter; the transcription had Charter (re-read at the highest zoom). (14) St. Martin's, 12 & 13 Duke street, Adelphi: Mrs. Sara Elizabeth Pheasant, not Sarah (re-read at the highest zoom). (15) Duncannon, 3 Duncannon street: H. & F. Frost, the firm that holds the White Bear, not H & P Frost. (16) Three Tuns, 83 Chancery lane: Mrs. Madeline Yeomans, not Madeleine (re-read at the highest zoom). (17) **Kingsway Tavern: the transcription puts it at '51 market street', and I had it there from a guess of where that was. No Market street is printed in WC2; the page prints '51 Kingsway tavern, Pioneer Catering Co. Ltd' as the last house on the north side of Parker street, at Kingsway.** (18) George IV, Portugal street: the page gives its number, 28, which the transcription lacks. (19) Lion Tap, 16 Ingestre place: the page prints John & Miss Elizabeth Worster; the transcription had Worsterr. Also from the page: Kettner's was in the pack from memory at Romilly Street; the 1927 page prints it at 37 to 39 Greek street, and it now carries that address. |
| Open disagreements with the printed page | 3 | Freemasons Arms, Long acre: page prints Levy & Franks Ltd, transcription Modern Inns & Taverns Ltd (both firms). Ye Olde Cheshire Cheese, Little Essex street: page prints Alfred Edwin Murrell & Mrs Martha Mary Nicholson, transcription Murrell & William Henry Queen (Murrell keeps the house here either way). King's Head, 264 Strand: the street page prints it as Carrs' Restaurant under the same owner (low zoom). |
| On the printed page but not in the pack | 1 | The Bodega, 2 Bedford street (The Bodega Co. Lim.), read at low zoom; not in the transcribed pub list, perhaps because it was a wine house. The four on Shaftesbury avenue that were listed here are now in: each was re-read at high zoom and agrees with the transcription. |
| Shops, trades and eating places from the printed directory | 1,113 | 881 shops and street trades and 232 eating places (dining, coffee, refreshment and tea rooms, cafés, small restaurants, an eel pie house, fried fish shops), each read from the printed page at high zoom and placed by the page: trade, number and street are as printed. 647 are kept in the simulation by the person the page names (below). Built by `python tools/directory_premises.py`, so it grows as streets are read: 204 on 1 December, 896 more on 2 December and the night that followed (113 of them on High Holborn, 112 on New Oxford, Museum and Great Russell streets, 81 on Oxford street and Tottenham Court road, where most are branches of chains and name nobody), and 13 more on 3 December when the wider map took in houses on D'Arblay and Brewer streets that had been read but lay past the old edge: Soho, then the fruit and potato salesmen of Floral street and Neal street, the dining rooms of Endell street, the small shops of New street. Wardour street alone gives 99: 36 costumiers, 13 restaurants, and furriers, hairdressers and tailors between the film offices. Berwick street gives the drapers, silk merchants, butchers and chandler's shops of its market. Read once: a second reading is owed. That each had a keeper and one assistant (or a cook and a waitress), and their hours and wages, are guesses and are in the queue; so is the floor each is on (row below). |
| Floors | 1,113 shops and eating places | **A rule of thumb, graded `unverified`** (`tools/floors.py`, 3 December). 79 are upstairs, at 71 addresses: a tailor, costumier, furrier, photographer, milliner, hairdresser, watchmaker, jeweller or embroiderer sharing its house with a shop, eating place or pub, or with a likelier shop front of those trades. The other 1,034, and every pub and landmark, are at street level. "Upstairs" does not say which floor. **Checked against Goad's plan of 1888-89 at 30 of the 71** (29 in Soho and one on King street, `packs/wc2_1927/goad_1888.csv`): all 30 buildings had room above the ground floor for everyone the rule puts there; five had no shop, eating house or pub at street level in 1888-89 (19 and 23 Gerrard street, 13 Macclesfield street, 153 and 189 Wardour street), so either they were given shop fronts later or the rule is wrong there. **Since the night of 3 December a failed check acts** (Gus's go-ahead at 23:24): where the building had too few floors, the business likeliest to have had the shop front comes back to street level (this has happened nowhere yet); where it had no shop front in 1888-89, the business stays upstairs but is marked doubtful (six businesses at those five addresses; the mark shows on the viewer and is never told to a mind). Goad is 38 years early: a pass says the rule is possible, not that it is right. 41 addresses are not read, most on High Holborn, New Oxford street and Oxford street. |
| Directory entries not yet on the map | 522 | 96 read only at low zoom; 353 of other kinds (offices, agents, clubs, banks, dentists, makers without a shop front); 46 that the page cannot place: on the arm of High street, St Giles, that is gone from today's map, at the east end of Great Russell street, on a side not yet read to its end, or past the last corner the map knows; 27 without a usable number, on a court not laid out, already in the pack, or the same house printed again under its other street. Recorded, waiting. **Five of them are hotels printed the way the page prints licensed houses (the sign in italics, then the keeper) but absent from the transcribed pub list, so none is yet counted as a pub:** the Swiss hotel, 53 Old Compton street (August Wyss); the Crown hotel, 51 New Oxford street (Collingwood Wilson); the Horse Shoe hotel, 264 to 267 Tottenham Court road (Pioneer Catering Co. Ltd); the Bedford Head hotel, 235 & 236 Tottenham Court road (R. E. Jones Ltd); and Stone's hotel, 32 to 34 Panton street (Clarke, Baker & Co). My guess is that the transcription was made from the directory's list of publicans and these were listed under hotels; that is not checked. On Greek, Gerrard, Wardour and D'Arblay streets the film companies, agents, workshops and makers were read but mostly not written down. |
| Lyons Corner Houses | 2 | Documented in your 1926 research doc |
| Other premises (theatres, hotels, stations, churches, offices) | 93 | 43 now documented: their names read on the printed page at high zoom (among them the Royal Opera House, Theatre Royal Drury Lane, the Lyceum, Coliseum, New Theatre, Duke of York's, Wyndham's, Winter Garden, Daly's, the Hippodrome, Kingsway Theatre, the Playhouse, Bow Street court and police station, St Martin-in-the-Fields, the National Gallery and Portrait Gallery, Leicester Square and Strand stations, Odhams Press, Stanfords, Foyles, Moss Bros, Rules, Kettner's, Gatti's Adelaide Gallery, the Grand Hotel, the Royal Courts of Justice, Union of South Africa). St Giles-in-the-Fields, Holborn, Tottenham Court Road and Piccadilly Circus stations and the Comedy Theatre were raised on the night of 2 December. Six of the 43 were not in the pack before: the Hotel Victoria and the Hotel Metropole, read on Northumberland avenue, the First Avenue Hotel and the Holborn Empire music hall, read on High Holborn, and the Haymarket Theatre and the Capitol cinema, read on Haymarket (adding them was my judgement: each is printed on the page, inside the map, and too large to leave out). His Majesty's Theatre and the Carlton Hotel are printed at the foot of Haymarket too, but I saw them at low zoom only, so they are recorded and not yet added. 31 more were seen on the page at low zoom only and wait for a second reading. The other 19 are on streets not yet read. All 50 unraised ones are still from general knowledge. |
| Placeholder premises (dining rooms, rooms to let, coffee stalls) | 10 | Invented so people can eat and sleep. Three invented dining rooms (Drury Lane, Seven Dials, Covent Garden) were retired on 1 December because real eating places now stand on those streets. A fourth (St Giles) was retired on the night of 2 December for the same reason, once High street, St Giles, was read. Four dining rooms, two coffee stalls and four rooms-to-let remain. |
| Ways out of the district | 7 | A modelling device for people who live elsewhere |
| Open places, and a way off the map for the night | 3 | Added 4 December for New Year's Eve. Trafalgar Square and Piccadilly Circus as places where people gather: from general knowledge, not yet checked, and placed from memory on their streets. "Fleet Street, the way to St Paul's" is a modelling device at the map's east edge: St Paul's is outside the map, so people bound for it leave by it and come back by it. |
| Households | 4,325, one for each person | **Counted, not simulated.** 1,883 married men, 386 married and 126 widowed women, 114 widowers; 1,697 people with children at home and 684 couples without; 632 single people live with their parents, 967 people are on their own in lodgings (854 single, the rest widowed) and 345 live in at work. (Until 6 December this row said "of the single" for all three, which was wrong for the last two.) Who is married and how many children they have follow the 1921 census of England and Wales (graded approximate: six years early, the whole country, and read through a page reader); for working women the shares rest partly on my guess of how many married women worked. "Mrs" and "Miss" are kept where the directory prints them (114 people). Everything about money in a household is a guess. Wives, children and parents are not people in the simulation. |
| People | 4,325 | **778 are real**, by Gus's decision of 1 December to use the people the sources name: 159 publicans (the licensees the pub list names, 14 of them corrected or added from the printed page), 466 shopkeepers and 153 keepers of eating places (the occupiers the printed street pages name). Only the name, trade and address are from the source; age, wage, home and behaviour are invented and marked so. A place held by a firm, or by someone already keeping another place, has an invented keeper. Everyone else is invented. |
| Visitors | 1,700 | **Invented, and their number is a guess.** People who neither live nor work here and come in for New Year's Eve only: 150 guests at each of four hotels (600), 400 in each of the two squares (800), and 300 passing through to St Paul's. No report found gives a number of people for any place inside the map. They carry no money, buy nothing, know nobody, and are left out of every daily figure. Marked as invented visitors on the page. |
| Street network | 2,825 points, 84 km, 502 named streets | Surveyed centre-lines from OpenStreetMap. A modern survey: not yet reconciled with a 1927 map. Until 3 December it was 2,031 points, 60 km and 385 named streets; the strip out to Regent Street added the rest, and nothing inside the old map moved. |
| Doors placed from the map | 261 | By house number (130) or because the same place or its site is on the map today (131). **A change of rule on 2 December, my judgement:** where the page can only place a door roughly (a side with no cross street printed, or a long stretch with very few numbers) and today's map has that house number on a street that has kept its numbers, the map's number is now used. That moved 40 shops, most by under 20 metres; two at 76 Chancery lane moved 112 metres, because the page prints five numbers along the 280 metres that Lincoln's Inn fronts. 87 of these are pubs of the other districts. The 31 that came in with the wider map on 3 December are placed from the map alone, and 28 of them are on streets not yet read. For the 56 that were in before, all their streets have been read: for 53 of the 56 the page gives a position too, and 50 of the 53 are within 25 metres of the map's (middle value 8). The three further off are the Bricklayers' Arms, Gresse street (52 metres; the page prints that street without sides), the Lion Tap, Ingestre place (27) and the Royal Connaught, High Holborn (26). Three cannot be compared because they stand past the last corner the map knows: the Britannia, the Canadian and the Museum Tavern. In the check, house numbers were within 11 metres and ordinary surviving buildings within 13. **A mistake found and mended on 2 December:** today's map gives some addresses as a range, such as 76-78, and the placer took that to include no. 77. On a street numbered odd on one side and even on the other, no. 77 is across the road and can be a hundred metres away. A range between two even or two odd numbers now gives only numbers of that kind. In the pack this moved one door, the Fox & Grapes, 49 Brewer street, by 32 metres (it is now placed from the printed page instead). On Floral street the page then moved the Red Lion (no. 29) 78 metres, to the Garrick street end: it had been placed beside a stray no. 28 on today's map, while today's other numbers on the street agree with the 1927 page. **Two more rules, added on the night of 2 December, both my judgement.** (1) Today's map sometimes gives one point for a whole block, such as '100-110 High Holborn'. That point does not say where one house in the block stood, so where the block is five numbers wide or more and the printed page can place the door, the page is used. This moved the White Horse, 100 High Holborn, 41 metres east and the Windsor Castle, no. 152, 19 metres; six shops elsewhere moved 2 to 30 metres because a point for the single house is now preferred to a point for its block. (2) A pub of the same sign on today's map is not taken to be the same house when the house number or the page puts ours more than 150 metres away. This was written for the White Hart, 39 High Holborn, which had been placed on today's White Hart on Drury lane, 750 metres off; no other pub moved. |
| Doors placed from the printed 1927 directory | 1,158 | Between the cross streets it marks, on its side of the road. Against 802 doors that today's map can also place it had 687 within 25 metres (middle value 10); the worst are very large buildings and corners of wide junctions. On Wardour street, 685 metres long, the page's numbers and today's house numbers agree closely from end to end, which says the street has not been renumbered and the method holds over a long street. Weak for very large unnumbered buildings, and rough where a side has no cross street (one door, which says so). It also showed that Villiers street, Rupert street and Brewer street do not carry their 1927 numbers today (on Rupert street today's no. 37 is 78 metres from where the 1927 no. 37 stood; on Brewer street the 1927 no. 14 was some 250 metres west of today's), so house numbers on today's map are no longer used on any of the three. The other-district pubs placed by today's house number carried the same risk until their streets were read (the Crown, Brewer street, was exactly this case); every one of those streets has now been read, and the row above says how closely the page agrees. **High street, St Giles** is a fourth such street, and my own mistake as well: I had labelled its two sides east and west, the street as it survives runs east and west, and the code therefore put each side across the road (nos. 62 to 64 fell 19 to 22 metres from today's doors, which is twice the offset from the centre line). The sides are now labelled north and south as the page itself prints them for that part, a test now fails if any side is labelled along its street, and no other street had the fault. With the sides right, nos. 62 to 64 fall 3 to 5 metres from today's doors. The north side has been rebuilt: today's map has one point for a block numbered 1 to 13 (79 metres from where the page puts no. 11), and today's no. 15 is Centre Point House (42 metres from where the page puts no. 15). So today's numbers are no longer used on this street, and the White Lion, no. 15, is placed from the page, at the Arthur street corner. **High Holborn**, 958 metres from Gray's inn road to Museum street: against 65 doors today's map can also place, the page had 38 within 25 metres in a straight line (middle value 19). Most of that gap is depth, not position along the street: today's map marks a modern office block at its centre, 30 to 58 metres back from the kerb. Measured along the street the page had 57 of 65 within 25 metres (middle value 10, worst 48). The worst is no. 71, which the page prints as the last house before Red Lion street and today's map marks in the middle of a block now numbered 71 as a whole: there I believe the page. **Courts the street network leaves out** (Hand court, Warwick court, Fulwood place, Great Turnstile, Bloomsbury court, St Anne's court, Hunt's court, Neal's yard, Bream's buildings) are now used as corners, from their position on today's map (`packs/wc2_1927/court_mouths.csv`, written by `tools/court_mouths.py`): ten more of the corners the page prints can be found this way. Nobody walks them yet. **A street that runs on past the map's edge** can now be laid out to its true end: Percy street has 115 metres inside the map and about 50 more to Tottenham Court road, so its houses are spread over the whole length and those that fall past the edge are left out (five on the north side are placed this way; the 50 metres is my measurement on today's map). **A break in a street's line is now joined.** Today's map leaves a few metres of some streets out of the network (Museum Street has a 24-metre break near Great Russell street), and the code used to take the line round the block to get past it, which made Museum street 479 metres long instead of 252. A break of under 60 metres between two pieces of one street is now joined by a straight line. That was needed for Museum street and it also moved 66 doors already placed, because four other streets had the same fault unnoticed: Neal street (26 doors, by up to 33 metres; against today's map it went from 11 of 19 within 25 metres to 16 of 19), Little Earl street (16, up to 16 metres), Little St Andrew street (10, up to 11 metres), Great Windmill street (7, up to 4 metres), and on the Strand Somerset House (71 metres, to the right side of the road near its true place), King's College (30) and the Somerset public house (25). |
| Doors still placed from memory | 19, plus the 7 ways out, the two squares and the way to St Paul's | 50 to 160 metres out in the check. Each needs its street read in the directory. One is the White Horse, 2 Twining street: the street is gone from today's map, though the page shows where it opened off Portugal street. |
| Streets read from the printed directory | 101; about 90 in WC2 (the Soho, Bloomsbury and Holborn streets the map also covers are not yet counted) | The first nine at low zoom (Strand, Charing Cross road to no. 77 on its west side, Chandos, Whitcomb, St Martin's and Savoy streets, Savoy court and hill, Whetstone park). Read on the night of 1 December with names and numbers zoomed where each entry says so: Long acre, Drury lane, Bedford street, Bedfordbury, Bow street, St Martin's lane, place and court, Trafalgar square, Tower street, Cranbourn street, Craven passage, Villiers street, Great Queen street, Great and Little St Andrew streets, Little Earl street, Little Newport street, Little Essex street, Broad street, Upper St Martin's lane, the rest of Charing Cross road, James street, Bear street, Maiden lane, Catherine street, Wellington street, Lisle street, Leicester street, Russell street, Rupert street, Old Compton street; and at low zoom: Coventry street, Covent garden, Shaftesbury avenue. Read on 2 December, zoomed: in Soho, Dean street, Frith street, Greek street, Great Windmill street, Gerrard street, Wardour street, Macclesfield street, Bateman street, Denman street and Denman place, D'Arblay street, Berwick street and Brewer street (the last three only as far as the old west edge reached; the rest of each is now inside the map and is owed); in WC2, Denmark street and Denmark place, Floral street, Garrick street, Gate street and Endell street; and that night Essex street, Houghton street, King street, King William street, New street, Mercer street, Milford lane, Rose street, Neal street, Newton street, Northumberland street and Northumberland avenue, Portugal street, Buckingham street, Duke street (Adelphi), Bull inn court, Duncannon street, Burleigh street, George court, Southampton buildings, Carey street, Chancery lane (the stretches round its two public houses only), Twining street, Parker street, High street (St Giles), High Holborn, New Oxford street, Museum street, Great Russell street, the parts of Oxford street and Tottenham Court road that lie inside the map, Rathbone place, Percy street, Gresse street, the stretch of Newman street round its public house, Soho street, Ingestre place, Panton street and Haymarket. 1,830 entries recorded, 1,272 with a named occupier: the fruit and potato salesmen of James street, the florists of Wellington street, the butchers, bakers and dining-room keepers of Seven Dials, the Italian and French café and restaurant keepers of Soho, the costumiers of Wardour street, the drapers and silk merchants of Berwick street. 637 of these occupiers now keep their shops and eating places in the simulation. |
| Assumptions behind the positions | 74 | 10 street renamings, 3 renumberings, 24 matches to a place's present name, and 37 corner streets the 1927 page names that are matched to a street on today's map (Church street as Romilly Street, Little Pulteney street as Brewer Street, Edward street and Broad street, Golden square, as Broadwick Street, Upper Rupert street as Winnett Street). Mostly from general knowledge, some from inference, and all in the verification queue. **One was wrong and is corrected:** Wilson street was matched to Shelton Street on 1 December; reading Endell street showed it must be today's Dryden Street (today's Marlborough Head stands at that corner, and the houses the page prints either side fit), and Castle street is Shelton Street. No door in the pack moved because of it (nothing placed from the page stands at 21 to 35 Drury lane yet), but the corner is now in the right place for whatever is read there next. The commit message of that change says doors on Drury lane moved; that was wrong, and this line is the correction. The corner names were in use before but were missing from the queue until 2 December. More inferences are written into the street records themselves: the sides of six streets where the page prints none (Macclesfield, Floral, Gate, Essex, Houghton and King William streets), and one restaurant printed at both 30 Wardour street and 26 Gerrard street, taken to be one corner house. |
| Prices and wages checked against a source | 8 | Pint of mild and bitter, the 4-lb loaf, four wage rates, the Corner House's hours |
| Prices, wages, hours and templates not yet checked | 176 | In the verification queue. (This count and the next had fallen behind the queue since 12 December and were brought up to it on 17 December; the newest are the price of a notebook and a pencil, job 28, and before them the price of notepaper and a stamp and the pawnbroker's terms, jobs 47 and 48, `docs/edge.md`.) The 161st is the price of a hotel room for 1927 Gus (8 December, job 8), from general knowledge. Three of them are figures of the buildings rule added on 4 December. Two more of its figures are graded approximate, from the Survey of London. Five came in with New Year's Eve the same night: its four parts (hotel parties, street crowds, St Paul's, watch-night services), each holding its numbers of people, chances and clock times, and the template for an open place. |
| Stand-ins | 204 | (The queue's own count, `docs/verification_queue.md`, 31 December; this line had said 169 since 21 December while the queue grew. The newest 22 are the figures of the rebuild of 30 December: memory, people, his words, live stakes, finds and his budget's pacing.) Before them: The newest is what a stationer sells (job 28), and before it his birthday and age (job 63: his answers, graded with his other arrival lines), the figures of live calls (job 60), the evening's crowd and the beats (job 58), and before them the figures of asking for work (job 35), nights beyond (job 34), and of the paper, a letter, a bet, asking the way and landmarks (jobs 47 and 48, `docs/edge.md`): all guesses. Ten came from 8 to 12 December with 1927 Gus: four for his arrival (where, when, his purse, his name), the mind's and the diary's reply room, the edges' two (what a constable stops, the pints at which another drink is refused) and talk's two (how long it takes, how far back what was heard goes): all guesses. Seven are the figures of rotas, added on 6 December (`docs/serving.md`, section 7): which kinds of place need someone due whenever open, the longest turn, six days a week, the lead, the handover, the rest between turns, and when a never-shut place's day begins: all guesses. Nine are the figures of meals in working hours, added on 6 December (`docs/serving.md`): how hungry a person gets before stopping, how long a workmate is waited for, who carries a dinner, how a place to eat is chosen, how many each kind of place seats: all guesses. (Two more lines came in with them, the Shops Act's dinner and tea hours, graded approximate: read at second hand.) Ten are the figures of promises, added on the night of 4 December with stage four (how many have a weekly evening, how readily friends agree, what holds a person to their word, what a kept and a broken word do to regard, who pays a loan back): all guesses. Ten are the figures of households, added on the night of 4 December with stage three (what a household needs, what is handed over and by whom, what the single pay for board): all guesses. Twenty-two are the figures of character, added late on 4 December with stage two (how common each leaning is, how fast each want builds, what pulls a person to the pub and what holds them back, what lateness costs, what earns a rise, how much the careful put by, when a neighbour lends): all chosen, none from a source. Thirteen more are the figures of the body, added on the evening of 4 December with stage one of the character engine (how fast drink wears off, the chances of sleeping through, how long for, when someone is too ill to get up, how much a person remembers): all chosen, none from a source. For things not yet modelled, such as households. Nine were added on 4 December and are modelling choices: when the run begins, how hungry and how tired people are at that hour, the template for a way off the map, two figures for how a person decides on an outing, and three for who the visitors are. |

The full work list is `docs/verification_queue.md` (719 lines, 31 December).

## What the run shows, and what it does not

Averages over the 30 days: people sleep 8.1 hours a night, those in work put in
52 hours a week, and eat 2.64 meals a day (2.23 before 6 December: people in shops now have dinner and tea, where they had one meal at half past four). About 594 people are in a pub on an average evening
(it was about 630 before people had characters). About 49 times a day someone goes without a meal they wanted,
mostly the 60 men with no regular work who depend on casual mornings at the market.

**None of this has been checked against a period statistic.** The figures show
the machine is coherent. They do not yet show it is 1927.

## What is simplified or missing

- **Households are counted, not simulated** (since 4 December). Everyone has one, and it changes what they hand
  over, how they get up and what they go home to. But wives at home, children and parents are not people: they do
  not shop, walk or speak, so the shops still have no customers. Nothing happens to a family, and its budget is
  four guessed figures.
- **No welfare or credit.** No dole, poor relief, pawnshop, casual ward or tick
  at the shop. Your research doc has checked facts on several of these, ready to build.
- **People still do very little.** On an ordinary day a person can only sleep, work, eat, drink, go to church or a
  show, and look for work. New Year's Eve is the one occasion built so far (4 December). Before it, at half past
  midnight on 1 January, 4,272 of the 4,325 were asleep and nobody was in the street; now 3,155 are. Since 20 December the theatres' visitors are about until half past
  midnight on six nights a week and constables walk their beats all night (`docs/after_dark.md`); there are still
  no cabs, no late buses, no stall keepers and nobody coming out of a club. Even on New Year's Eve the crowd
  only stands in the square and goes home. (Next loops: How people behave.)
- **The district's visitors are few, and come only for the theatres.** Since 20 December about a thousand of the
  1,700 invented visitors come in on each evening the theatres are open; they carry no money and buy nothing, so
  shops, pubs and restaurants still have only the district's own people, and no visitor comes by day. Their
  number is a guess at a figure nobody has yet looked up, and is far below what the West End really drew.
- **Rotas are guesses, and turns do not change from week to week** (`docs/serving.md`, section 7). Since
  6 December every eating place, hotel and station has someone due whenever it is open. Until then every dining
  room had all three of its people on the early shift (the first person of each job always got the first shift;
  this page said at first that it was chance, which was wrong), so nobody was due after two or on a Sunday. Six
  days a week, nine-hour turns and the rest between them are guesses; a chambermaid can be put on a hotel's night
  turn. Churches, the market, the press, the BBC and the lodging house still stand open at times with none of
  their people at work, which is reported, not failed.
- **Meals in working hours rest on guesses.** Only the dinner and tea hours in shops have a source, read at
  second hand. Who carries a dinner, how a place to eat is chosen, how many a place seats, and that tea is a
  meal are all guesses. Nobody shuts the shop for the dinner hour, nobody can be sacked for walking out, and
  a shop where only the keeper's family served was outside the Act.
- **The theatres have no matinee audience** (nobody at a show at 15:00 on 1 January) and 149 people between 36
  of the 38 at 20:30. At 10:00 six people are walking in the street; at noon 40, on their way to dinner or back.
- **Most of New Year's morning's lateness is one trade's early start.** Of the 25 late for work on 1 January,
  15 work in the directory's dining rooms, where the early turn begins at 04:45; 7 work in shops; one each in a
  hotel, a restaurant and a tube station.
- **Bruce House holds 60 of the 715 men it was licensed for.** Since 6 December its lodgers are men only, each
  on his own (the Decisions of 6 December, below). The 60 is a stand-in, as every home's number of beds is: who
  the other 655 were, and whether they belong among the district's people, is not settled.
- **People who live outside vanish at the edge** for a fixed 35 minutes each way.
- **Staff numbers are placeholders.** The Savoy has 48 staff here.
- **Pub hours are from memory** of the 1921 Licensing Act. The market pubs'
  early-morning licences are not modelled.
- **Upper floors are labels.** A house has its storeys and an upstairs place its floor, but there are no stairs,
  nobody lives or works on the other upper floors yet, and the upstairs offices, agents and workshops the
  directory prints are mostly not in the simulation. The storeys rule is untested on the main streets.
- **No illness, crime or police work, and the weather changes nothing.** (The day's weather is shown in words since 20 December, from central England's temperatures; nobody acts on it.) No conversation, and nobody's
  circle of acquaintance changes.
- **No local happenings.** Nothing that the papers reported in the district that month (a fire, an
  accident, a death, a wedding, a shop closing) happens in the simulation yet. Added to the plan on
  2 December (Next loops, below).
- **About fifteen behaviour numbers still sit in the code** (how fast hunger
  builds, how often people go to the pub). They are unvalidated and move into the
  graded pack next.

## Reaching the outside world

The code is on GitHub at `guschatwin-byte/living-worlds`. **GitHub lists it as public** (seen on 4 and
5 December); this page said "private" until then, which was never checked. Whether it should be public is
Gus's to decide and his to change in the repo's settings. Gus's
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
| `commons.wikimedia.org`, `upload.wikimedia.org`, `thumb.wikimedia.org` | Goad's insurance plans of 1888-89 | Allowed by Gus on 3 December. Pictures at 1,920 points wide work, one every four seconds. The full-size files and the search API refuse the workspace ('Too many requests'). The ordinary search page (Special:MediaSearch) does answer, and gives every sheet's title (found later on 3 December, in a new workspace). |

Map data (c) OpenStreetMap contributors, under the Open Database Licence. The
downloaded tiles and the saved directory pages are kept outside the repo.

Seeing the viewer page rendered: **possible since 4 December**, in a copy of the page viewer that runs inside the
workspace. Looked at that night: the page at ten to midnight on 31 December, after changing day and back, and after
Play. The lettering there is not what Gus sees (fonts from the web do not load in the workspace), and it is my check,
not proof of what his browser shows.

## What I need from you

**Go-live, decided 6 December about 20:45:** Gus's option A. 1927 Gus arrives and decides for himself; the world runs
one day at a time and Gus reads the day as a diary the next morning; he talks only to the people he deals with. His
order of work and his words are in `docs/LEDGER.md` and `docs/gus_feedback.md`; the plan is the project page
`claude/living-worlds-go-live.md`. **The empty job ran** at 20:08 on Haiku 5.5, took job 3, ran the bars and saved
twice to main in eighteen minutes; GitHub's check was green on both saves.

**The dress rehearsal (11 December, ledger job 13, first part).** A scheduled run starts each night in a fresh session
with nothing on its disk, so the saved days need a home of their own: a private store, a git repository.
`python tools/nightly.py MODEL STORE --push` reads the latest whole save from the store, runs the next day (his mind,
the author, his diary), adds the day's history to the store (`days/day-NN/`: his diary, the account, every event
and payment of the day, about 0.35 MB), keeps only the last few whole saves, as Gus asked on 11 December (three, my figure; about 19 MB each, packed), in one
commit with no history, and pushes. `--seed` makes the blind test's pick day 1 of the
store. Tried with the stand-ins across three nights, each from a fresh clone. **12 December:** the store is Gus's
private `living-worlds-gus`; the blind test (job 14) picked Sonnet 5.5 for his mind, and its run is day 1 there; the
task is made ("Living Worlds: the nightly run", 03:17 London time, Sonnet 5.5, prompt in `docs/nightly_task.md`), and
waits on Gus to add the Claude Code Remote connector to it (his page, section 1).

**Live calls (20 December, ledger job 60).** Gus, 21:45 to 21:55: he decides what 1927 Gus does at the turning
points, with 1927 Gus's own choice held back until he has; "the calls should land throughout the day as they happen";
everything in one place. His day is now played through Gus's own day, an hour or so at a time
(`python tools/live.py step MODEL STORE --push`), and closed at midnight as the nightly run closed one. At a turning
point (three a day at most) the world stops: his own answer is sealed, the moment and three ways go to Gus's
dashboard, and what Gus taps or says is what he sets out to do; unanswered for three hours, his own answer goes
through. Both answers are kept in the log, and how often they agree is counted by area. Tried on the stand-ins only:
no step has run with the real mind. `docs/live.md`.

**The edges (10 December, ledger job 12), by Gus's four answers of 8 December.** *Off the map:* he is shown the ways
out of the district and may go beyond by one for as long as he means to, as those who live outside do; nothing is
simulated while he is gone (he spends nothing, and his hunger and tiredness stand still), he comes back by the same
way at the minute he gave, and the account and diary say what happened there is not simulated. *Arrest:* until there
are police, anything a constable would stop is refused and logged as his thinking better of it, and so is another
drink once six pints are still telling on him (a guess). *Ill:* the same body rules as everyone, so drink and short
sleep can keep him in bed. *Death:* nothing in the simulation kills anyone yet; if anything ever logs his death, the
run stops at once, saves nothing and asks Gus. **Two faults mended on the way:** an intent the referee did not know
would have stopped the whole run with an error, and a step refused partway through his plan was handed to the
routine rules, which then decided for him. Now an unknown, incomplete or out-of-date intent is refused with the
reason, and his own mind is asked again. **Both ways (rule 10):** he can be refused, laid up, or miss what happens
while he is away; he can stay out of trouble, sleep it off, and leave and come back. The routine people's history is
unchanged (the thirty-day soak's fingerprint is the same).

**His diary (10 December, ledger job 11):** at the end of each day his own mind writes his diary: the same model
as decides for him, given `mind.md` whole and his day as he lived it, from the log and nothing else, and told to add
no happening, person, place, price or words that are not there (`lw/diary.py`). The night's run writes it beside the
saved day as `day-NN-diary.md`, once, never again. From day 3 what Gus reads is the story only (Gus, 13 December,
08:14: "all i see is actionable or helps tell the story"): the date, the entry in his voice, and under it the genuine
places he was at and the genuine people he dealt with, each with what says so (✦). What the entry rests on (the day
from the log, ✦ beside what is genuine) and the check of its names are the builder's, in `day-NN-diary-basis.md`
beside it. Days 1 and 2 keep the parts they were written with. It names
no model, so the blind test's two diaries can be read blind. If the diary's call fails, the day is still saved and
`tools/diary.py` writes it later. Dry-run with a stand-in; the real entry needs the `Living Worlds` environment.

**His dashboard (13 December, ledger jobs 24, 26, 27, 29 and 30):** one page, his private artifact "Living Worlds dashboard"
(https://claude.ai/artifact/C1SdyDbV8GsLcSQVUd3Jwq): 1927 Gus's personal file. The cover gives the day, what is in
his pocket and where he was last seen; then his diary for the latest day as it would be, a torn scrap in pencil
(from the day he buys a notebook at one of the district's stationers, its ruled page)
in his hand (a ready-made hand until his sample makes his own), with what was genuine, and
a way to tell his Living Worlds chat what was him (only the latest day's: Gus, 27 December); and an Underground-style poster of
when the next day is written, live, with buttons to write it now, pause or switch on. A slip appears only when Gus's
word is wanted (the "In short" list of `docs/FOR_GUS.md`). Nothing of the build is on it (Gus, 13 December, 08:14).
Every sum on it, his pocket and what things cost him in his diary, has about what it is in today's money beside it,
and a ready reckoner gives the coins (job 30; the rate is graded approximate).
Its logo, which Gus chose ("Gus" in pencil on a torn scrap), is its picture and his phone's button. It carries his diary, so it stays his private page. Brought up to date when he says "Refresh the dashboard"
(`docs/dashboard.md`).
**His questions (13 December, job 31; standing rule 13):** everything that waits for Gus is a question on his dashboard: answers to tap, his own words typed or spoken, and "Send my answers to Claude", which sends them to his Living Worlds chat to act on. None is open now (`docs/dashboard.md`, "Questions"); his answers of 13 and 14 December were acted on the same day
and the next morning (jobs 33 and 40).

**One day at a time (10 December, ledger job 10, the tool):** `python tools/night.py MODEL FOLDER` runs one day and
saves it. The first night 1927 Gus arrives at six on New Year's Eve and the run goes to the end of 1 January; every
night after, it picks up the last saved day and runs the next. A saved day is never run again. A fix reaches only the
days after it: the code and the pack's figures are always today's (a corrected price holds from the next day; the
saved day keeps the old one), anything new the code keeps starts empty, and people keep what they were made with.
A change to the map is refused, with nothing run, because people live and work in its places. If his mind or the
author cannot be reached or read, that day is not saved and the next night tries again from the same end. Each night
leaves `day-NN.txt`, a plain account of his day from the log, beside the saved day (about 80 MB a day). Dry-run with
the stand-ins for three nights running. **Not yet:** when it runs each night, and where the saved days are kept, are
yours (`docs/FOR_GUS.md`).

**Talk (10 December, ledger job 9):** 1927 Gus can say something to anyone in the same place who is awake
(`lw/talk.py`). The clock stops and the author writes their reply, shown only who they are (what the dice and the
pack made of them), what has passed between the two before, and what he said. The reply goes into the log marked
invented and is never written again; next time they talk, the author goes on from it. Talking makes them
acquainted, so he can then ask them to meet; whether they agree is the referee's seeded dice on their character,
never the author's words. A real public figure or anyone alive today is given no words (rule 2). **Both ways:** he
can be turned down, or find the person gone; he can make an acquaintance and a meeting that is kept. Tested with a
stand-in author; real words need the `Living Worlds` environment.

**1927 Gus arrives (8 December, ledger job 8):** by Gus's choices, at Charing Cross Station at six on New Year's
Eve with five shillings, and no bed (`lw/arrival.py`). He is added only to a run with a mind, never to the soak. He
sees what a meal or a bed costs at the places around him, and can pay for a bed by the night wherever there is room:
Bruce House at a shilling (licensed for 715 men, 62 housed), a hotel at 7s 6d (a guess), the rooms and block
dwellings are full. Being turned away goes into what he remembers. **Both ways:** he can be refused (no room, not
enough money) and go without sleep; he can find a shilling bed and spend on meals what the hotels would have taken.
Not yet: sleeping rough. `tools/gus_day.py` runs his evening and day with a real mind, or dry
with the stand-in.

**1927 Gus's mind, the plumbing (8 December, ledger job 2):** `lw/mind.py` sends a person with an outside mind two
things and nothing else: `mind.md` from Gus's private repo, whole, as the fixed part of every call, and what he can
see at that moment. His answer (a thought and a few intents) goes in the log as a `mind_choice`, with what the call
cost, and the referee decides what happens. With no key, or no credit left, the run stops and says so. Tested with a
stand-in mind, which costs nothing. **Not yet:** a real call, which needs Gus's `Living Worlds` environment; 1927 Gus
himself in the world (job 8); the blind test of the two models (after job 8). **Done since:** job 8 (8 December); the
blind test (job 14, 12 December): Gus read both diaries unlabelled and picked Sonnet 5.5's.

**One day at a time, first part (8 December, ledger job 10):** the whole world can be saved at the end of a day and picked
up again; a test holds that two days run that way have exactly the same history as two run straight through, and a
day already saved is never saved over (`lw/checkpoint.py`; `python -m lw.cli day FOLDER [--start]`). Not yet: the
nightly run, and where the saved days are kept (each is about 80 MB).

**From 6 December, what waits for Gus is on one page, `docs/FOR_GUS.md`, worst first, and the jobs are in
`docs/LEDGER.md`.** The items below are the record of the questions put before then, with their answers.

Nothing is blocked. The three questions put on the morning of 3 December are answered. Questions 4 and 5 each have a first answer built, and each leaves something for Gus to judge. Question 6, put by Gus on the morning of 4 December, is the large one: how people come to behave as if they had agency.

1. **The map's west edge: answered.** Gus, 3 December: include Regent Street. Done that morning (Decisions of 3 December, below).
2. **Floors: answered, and done.** Gus asked on 3 December whether every building is only its ground floor at the moment, which would not be realistic. It is: every place in the simulation is a single door at street level, and the engine has no idea of upstairs. Where the page prints two or three businesses at one number, all of them stand side by side at the kerb: 91 addresses, holding 198 of the 1,113 shops and eating places (43 Brewer street has a tailor and a tobacconist; 76 Chancery lane a tailor and the Kardomah Café). The real figure is higher, because I mostly did not write down the offices, agents and makers the page lists above the shops. **What the directory can tell us:** almost never the floor itself. In 101 streets I noted one, the Royal Humane Society on the ground floor of no. 4 Trafalgar square, and that entry wants re-reading. It does give three clues: several names at one number; named buildings with a list of tenants (Oxford House, Albion House); and the trade. A tobacconist, a dairy or dining rooms needed a shop front; a tailor, costumier, furrier or photographer sharing a number with one of those was very likely upstairs. That is a rule of thumb and my inference, not a source. 276 of the 1,113 are in trades that were often upstairs (95 tailors, 65 hairdressers, 60 costumiers, and furriers, photographers, milliners, watchmakers, jewellers and embroiderers). **What could settle it:** Goad's fire insurance plans, which the British Library holds. Its catalogue says they record each building's use, its number of floors and often the names of the businesses. **Looked for on 3 December, at Gus's request.** (i) *Seen myself, in Gus's browser:* the British Library's scans of the 1888 and 1889 sheets are on Wikimedia Commons, marked public domain there, each about 3,150 by 3,750 points and 34 MB. Volume VIII (November 1888) is a key plan and 25 sheets, nos. 180 to 205 (no. 201 is on the key plan but did not come up in my search); Volume IX (March 1889) is a key plan and 27 sheets. By the two key plans, read at low zoom, Volume VIII runs from Trafalgar Square to Lincoln's Inn Fields and north to the British Museum, and Volume IX takes St James's, Regent Street, Soho and both sides of Oxford Street: between them nearly the whole of the map's box (my inference; not checked street by street). (ii) *What a sheet shows.* I read parts of sheet 189 (Long Acre, Garrick street, King street, Henrietta street, Bedford street, Chandos street) at about 60% of full size. Every building has its street number, its number of storeys (4, 4½, 5), a sign for its use (S shop, D dwelling, Offs, Whse, P.H.) and, for the larger concerns, a name ('Chapman & Hall, Publishers', 'Westminster Fire Office', 'Capital & Counties Bank', 'The Mona Hotel'). A fair share of buildings also say what is upstairs: 'D. over', 'Offs. over', 'vac. over', 'D 3rd & 4th'. An ordinary house's upstairs tenants are not named. Names were read at reduced size and a letter may be wrong. So a sheet answers 'how tall, and shop or dwelling above?', not 'which tailor was on the second floor?'. (iii) They are 38 to 39 years too early for 1927, and parts of the district were rebuilt in between (Kingsway and Aldwych, Regent Street: general knowledge, not checked), so an 1888 height stands only where the building did. (iv) *The sheets of our period* were not found online. The London Archives holds the set the London County Council's valuers used, 1923 to 1957, reference LCC/VA/GOAD, 'available for general access'; its catalogue entry (read in full on atom.aim25.com) says the plans give house numbers, the nature of any business, the names of occupiers of large buildings and 'information about floors other than the ground floor'. Not known: what year the sheets for these streets show within 1923 to 1957 (sheets were corrected by pasting revisions over them; a dealer describes a Volume IX key plan as 'overlaid with revisions up to 1948', so a volume may show a later year than 1927), nor whether the archive supplies scans. (v) *Fetched, later the same morning.* Gus allowed the three Wikimedia sites at 07:30 and both volumes are now in the workspace, outside the repo: 54 pictures, 55 MB, at 1,920 points wide (about 60% of full size; the full-size files and Commons' search both refuse the workspace with 'Too many requests'). (vi) *A trial on King street* (`docs/goad_trial.md`): sheet 189 of 1888 read beside page 398 of 1927. The numbering agrees in both years, which makes a sheet an independent check on a street's sides and direction; every building has a storey count (2½ to 5½, most 4 or 4½); nine of the 34 say something about upstairs ('D. over' at four, offices or chambers at four, 'D. 3rd & 4th' at one); a public house stood at no. 6 and auction rooms at two addresses in both years; occupiers otherwise changed. Nothing from the sheets has gone into the pack. Not known: whether each building of 1888 still stood in 1927. **Options:** (a) give every place a floor now by the rule of thumb, graded as a guess, so that an upstairs workroom stops behaving like a shop with a window; (b) first look for Goad sheets for one street and see what they give (done for King street on 3 December, above: storeys for every building and a note on upstairs for about a quarter, as of 1888); (c) both, with (b) checking (a). I suggest (c). Homes over the shops are the other half of this and belong with the households work. **Gus, 3 December: (c).** Done the same morning: every shop and eating place now has a floor by the rule of thumb, graded as a guess, and the rule was checked against Goad's plan at 29 addresses. What it gave and what the check found are in the Floors row above and in `docs/floors.md`. **Gus, 3 December, 23:24: a failed check should change something** (my suggestion, his go-ahead). Done that night: too few floors sends the likeliest shop front back to street level; no shop front in 1888-89 leaves the business upstairs, marked doubtful.
3. **Five hotels printed like licensed houses: answered.** Gus, 3 December: not pubs until a source settles it. They stay recorded as hotels: the Swiss hotel (Old Compton street), the Crown hotel (New Oxford street), the Horse Shoe and Bedford Head hotels (Tottenham Court road) and Stone's hotel (Panton street).
4. **How people behave: a first piece built, the rest open.** Gus, 3 December, 23:28: nobody is out of doors at midnight or in the hours after it on New Year's Day, which is not realistic, and people need to do more than wake, work, eat and sleep. He asked for a way to be worked out, not for it to be built yet. What the simulation does now, and a proposal, are under 'How people behave' in Next loops, below. Wanted from Gus: whether to start with the people who were really out at night (night workers and the market) or with what people did for pleasure. **Gus, 4 December, 00:17:** check what New Year was really like, and was it accurate that New Year was not a big deal then? Checked the same night: it was a big night; only the day after was ordinary (`docs/new_year_1927.md`). **Gus, 4 December, 00:32: "run them".** A first version of the night was built in the small hours: the run begins on the evening of 31 December, with hotel parties, street crowds, the way to St Paul's and watch-night services (the bullet "The night of 31 December" near the top of this page). **Two things for Gus to judge.** (a) *The numbers.* Nobody recorded any, so they are mine: 150 guests at each of four hotels, 400 visitors in each square, 300 for St Paul's, 15 in 100 of the district's own people in the squares, 5 in 100 to St Paul's, half of resident churchgoers at a watch-night service. Each is one line in the pack, so say if any looks wrong. (b) *What next, and the bar.* The proposal in Next loops stands: either the people who were out on an ordinary night (police, cabs, coffee stalls, the market) or what people did for pleasure. The bar for this loop is still to be agreed.
5. **Storeys and floors by research and a rule of thumb: done, with limits.** Gus, 4 December, 00:18: for the multi-storey question it may be best to research what the buildings would have been like and apply a rule of thumb. As I understand it: stop reading Goad's plan house by house, find out from sources what a typical building on each kind of street was (how many storeys, and what was on each floor), and give every building its storeys and floors by that rule, with Goad kept as a spot check. **Gus, 4 December, 00:32: run it.** Done that night (`docs/buildings.md`). Research: the Survey of London on Soho and on Shaftesbury Avenue and Charing Cross Road, the 80-foot limit of the 1894 Building Act, and the 66 houses already read on Goad's plan (the 37 on King street were entered into the pack that night). The rule gives every shop, eating place and pub its storeys and every upstairs place a floor. **Its limits:** it says four storeys for 1,293 of 1,335 places; it has only been tested on Soho side streets and King street (55 of 66 within half a storey); the Strand, Oxford street and High Holborn are not in the sample and probably ran taller (my inference). Reading about twenty houses on those streets would test it where it is weakest.
6. **The character engine: answered, and under way.** **Gus, 4 December, 20:16:** the staged route; a language model for a cast and as author; yes, the real people the directory names get invented characters like anyone else; agreed, the bar "nobody is late" goes; yes, households come forward. **And at 20:29:** carry straight on after stage one: traits and competing wants, then households, then plans and promises, testing and saving after each. Stage one is saved (the bullet "The character engine" near the top). One reading of mine to confirm: "author" taken as the middle course, where dice draw each person's skeleton and the model writes the words. What was put to him that morning follows. Gus, 4 December, 06:33: it is time to work out how people behave as if they had agency; that nobody is late for work on New Year's Day is not realistic, since some would be hungover; think it through properly, do not take the first idea, and give options to decide between. The options are in `docs/character_engine.md`; **nothing is decided or built.** In short. *What a person is today:* a job, a shift, a home, a purse, hunger and tiredness. Nobody can be late, because the engine wakes everyone on the minute; drink costs money and nothing else; everyone has a circle of acquaintance that is never consulted. *Decision 1, how deep the coded character goes:* (A) bodies that fail: drink and short sleep make mornings go wrong by dice; (B) a character sheet and competing wants, so that who drank and who got in follows from who they are; (C) habits, promises and aims on top of B. *Decision 2, where a language model comes in:* nowhere; (D) a cast with minds and a crowd without, on one shared person record; (E) everybody, which I would not do (46,868 decisions a day); (F) the model writes each person once and code plays them. *What I would choose:* B, reached through A, with promise-keeping early; D for the cast; not E. *Also for Gus:* whether the real people the directory names get invented characters like anyone else; retiring the bar "nobody is late" for bars about cause, difference and society holding together; and whether households should come forward.
7. **A reviewer to stand in for Gus between visits: tested, not switched on.** Gus, 4 December, 23:02, asked whether an agent could review the work and, where more is needed to bring the simulation closer to real life, "prompts back whatever the next prompt should be so that we get closer to the goal without my constant involvement". His feedback so far is set down in his own words in `docs/gus_feedback.md`, with a test: five fresh reviewers were each given the repo as it stood just before one of his five catches. On the clean pass one catch was raised, two partly and two missed; with a paragraph added telling the reviewer to read the builder's own claims, two raised, two partly and one missed, though that second pass is not a clean test. The reviewers agreed with each other, and found the faults now listed under 'What is simplified or missing'. My reading: worth having for what it finds, not yet a stand-in for Gus, so it should begin by proposing while he marks. **Nothing is scheduled.** The questions only Gus could answer were put to him on 6 December and he answered all eight (Decisions of 6 December, below): next come the two faults, then the first mind and the author.

The 1927 directory file was still in this chat's workspace on the morning of 3 December. A new chat will need it uploaded again.

Decisions of 1 December, all in force: carry on reading the directory overnight; very large buildings
have their own rule (correct if the reference point is inside the building's outline); use the real
people the sources name, and stage nothing; **a pub located within the current map goes in, whatever
its postal district** (60 added that night; by the morning of 3 December, with the wider map, 106 are in, 8 are shown by the printed page to stand past the edge, and 53 more wait until their street shows whether they are
inside).

**Decisions of 2 December.** (Recorded in the project's copy of this page by another chat with Gus on
2 December, and carried into this file word for word on 3 December so that the two copies agree. The
session that read the directory overnight did not check any of it.)

- **Local news from the papers is added to the plan** (Next loops, below), so that what the papers
  reported happening in the district can happen in the simulation, to the real people it names. Gus
  added the same morning: the people the reports name are made into characters of their own, not only
  linked to people already in the pack; and if an event really happened then, it happens in the
  simulation on its date.
- **A phone line to 1927 Gus is added to the plan** (Next loops, below), at Gus's request that evening.
  Gus of 1927 can ring Gus of today during the day, in Gus's own cloned voice, to ask questions, give
  updates or tell stories. He knows he is from the future and that Gus is watching; he is in on the game,
  stuck in 1927 and making the most of it. The world keeps running while they talk.
- **Findmypast (the 1921 census forms) and Ancestry (the London electoral registers) are on hold.**
  Their terms were read that morning, and neither allows building the pack from their records. Gus chose
  to hold off, including on asking Findmypast for permission. Findmypast's terms (section 2, "Obtaining
  access to and use of Records") bar building a database by systematic downloading, screen scraping or
  programmatic access, harvesting personal details, derivative works, and any business, commercial or
  public use without a corporate subscription; they invite requests for other uses. Ancestry's terms
  (effective 12 May 2026, sections 1.3 and 2.2) bar copying beyond normal human use by any method,
  letting anyone else use the login, using its data to develop an AI system, and downloading for anything
  but family history research. Both allow Gus's own family history research.
- **What the British Newspaper Archive's terms say** (page last updated January 2015). It is run by
  Findmypast's newspaper company with the British Library, and is the likely home of the local papers
  (my inference). Personal, academic and non-commercial use is allowed with a reference and copyright
  statement; commercial use needs a licence; an account is for one person at a time and its sign-in must
  not be shared; use is capped at 6,000 pages a month; and high use that looks like automatic
  downloading is treated as abuse. Gus confirmed on 2 December that Living Worlds is a personal
  project, which fits the personal, non-commercial use the terms allow (my reading). One question is
  still open before it is used: whether my reading pages through Gus's sign-in counts as sharing it.

All of the above is a reading of the terms, not legal advice.

**Decisions of 3 December.**

- **The map now takes in Regent Street.** Gus's answer that morning to the question of the west edge. The edge moved
  from longitude -0.1360 to -0.1440, which has both sides of Regent Street from Waterloo Place up to Langham Place.
  Because the district is a rectangle and Regent Street slants, the same strip brings in more than the rest of Soho,
  Golden Square and Carnaby Street. It also brings in the east of Mayfair (Savile Row, Old Bond Street, Albemarle and
  Dover streets, Hanover Square), more of St James's (St James's Street, Duke Street, the west of Jermyn Street), and
  the streets north of Oxford Street as far as Great Portland Street. That is 117 more named streets, none of them
  read yet. If that is more than was meant, the edge is one number in `tools/osm.py` and can be pulled back to about
  -0.1425, just west of Oxford Circus; I chose the wider figure so that Regent Street is whole. Nothing inside the old
  map moved, except that D'Arblay, Berwick and Brewer streets are now whole, and ten doors on Brewer street shifted by
  7 to 35 metres because its line now runs its full length.
- **Thirty-one pubs came in with it**, under the decision of 1 December that a pub inside the map goes in. Three had
  been read on the page (Green Man, Red Lion, Crown). The other 28 are placed from today's map only and no printed
  page has confirmed them. The Crown, Brewer street, showed on 2 December how that can go wrong, so each stays marked
  until its street is read.
- **Two faults the wider map exposed, both mended before anything was saved.** (1) Today's map now holds two streets
  of one name several times over (King Street, Covent Garden, and King Street, St James's), and the code traced the
  Covent Garden street as 1,440 metres long, running on to its namesake. A street's points more than 250 metres from
  the rest are now taken as another street, and a house number more than 120 metres from the line of the street it
  should be on is not used. (2) The pub tool matched Princes street SW1 (in Westminster) and Warwick street, Pimlico,
  to the streets of those names by Regent Street. It now checks, roughly, that a placed pub lies in the postal
  district its entry gives: SW1 south of Piccadilly and Coventry street, W1 north of them and west of Charing Cross
  road. Those lines are from my general knowledge, not from a boundary map, and are in the queue.
- **The five hotels printed like licensed houses stay hotels** until a source settles whether each held a licence.
- **A failed check against Goad acts** (23:24, Gus's go-ahead to my suggestion). Where Goad's plan shows too few
  floors above the ground for everyone the rule puts upstairs, the business likeliest to have had the shop front
  comes back to street level. Where it shows no shop at street level, nobody moves but the business is marked
  doubtful. Until then the check only reported.
- **People must behave like people** (23:28). Gus: the simulation starts on 1 January 1927, yet nobody is outside
  at midnight or for hours after, on New Year's Day; NPCs need a way to behave as they would, beyond waking,
  working and eating. Added to the plan as a loop of its own (Next loops, below). Nothing built yet.
- **Floors.** Gus asked whether every building is only its ground floor at present. It was. Later that morning he chose
  option (c): a floor for every place by a rule of thumb now, checked against Goad's plans. Done (`docs/floors.md`).
  Two things the check found: **Old Compton street was renumbered between 1889 and 1927** (the Swiss hotel is no. 21 on
  the sheet, no. 53 in 1927; no door moves, since the pack places that street from the 1927 page); and a mistake in my
  own rule, found before saving, that read '2 to 18' on Wardour street as taking in the odd numbers across the road.

**Decisions of 4 December.**

- **New Year checked** (00:17). Gus asked for the two unchecked statements about New Year to be checked, and whether
  it was accurate that New Year was not a big deal in 1927. It was a big night and an ordinary day after: the sources
  are in `docs/new_year_1927.md`. His point stands: the empty streets at midnight are wrong.
- **Storeys and floors** (00:18). Gus's steer: research what the buildings were like and apply a rule of thumb. Set
  down under 'What I need from you', item 5. Built the same night (next line).
- **"Run them"** (00:32). Gus's answer to my question: shall I run both as the next long job, storeys and floors
  first, then the night of 31 December (hotel parties, street crowds, night workers)? Storeys and floor levels were
  saved at 00:48 (`docs/buildings.md`). The night of 31 December was saved at 01:25 (`docs/new_year_1927.md`,
  section 3): the run begins at six on New Year's Eve, and hotel parties, street crowds, the way to St Paul's and
  watch-night services are in, with 1,700 invented visitors. **Of the night workers only the hotels' own staff are
  in** (they stay until the guests have gone). Police beats, cabs and coffee stalls are not built.
- **A mistake found while building it.** With the run starting before midnight on 1 January, the minutes before it
  are counted below nought, and the code assumed in places that the clock never read below nought. Two of those
  did harm: nobody ate on the first evening (6 meals among 4,325 people between six and midnight, where Friday 7 January
  has about 1,600), and anyone late for a shift that began that evening would not have been counted as late. Both were found
  by looking at the first evening's figures before saving, and are mended; three more that had not yet done harm
  were mended with them, one of them in the page's own code. A test now watches the first evening's meals
  (`docs/BUILD_LOG.md`, trap 26).
- **A claim of mine that I had to go back and source.** A note in the pack said watch-night services were reported
  "in many churches" for 1936, but the research page held no such report. A search found it (Evening Post, New
  Zealand, 2 January 1937, seen only as a search-result excerpt) and it is now on the research page, marked as an
  excerpt. No source says the district's six churches held one in 1926.
- **Choices of mine inside it, for Gus to overrule.** The Hotel Victoria is given a party because it stands beside
  the Metropole; no report names it. People who work here but live beyond the district can come back in for the
  squares. Because dice decide who goes, 139 of the 778 real people the directory names are among those who go out;
  that is invented, as everything they do here is, and the page says so. The page shows people who have gone on to
  St Paul's as gone from the map, not as dots.

- **The character engine** (06:33). Gus asked for a properly thought-out set of options for giving people agency,
  with hungover lateness on New Year's Day as the example. Set out in `docs/character_engine.md` and under 'What I
  need from you', item 6. Measured for it the same morning: 1,063 people had a drink on the evening of 31 December,
  none more than three pints, and it changed nothing but their purses; a person decides about eleven times a day.
  Nothing decided, nothing built.

- **The character engine decided** (20:16 and 20:29). Gus's five answers and his order of work are under 'What I
  need from you', item 6, and in `docs/character_engine.md`, section 0. Stage one, bodies that fail, was saved at
  20:45. A choice of mine in it, for Gus to overrule: I left the rate at which sleep clears tiredness as it was,
  because at that rate ordinary mornings are rested and New Year's morning is not (182 people short of sleep,
  against about three on an ordinary day); a slower rate made every morning tired.

- **Realism covers both sides** (20:50 and 21:02). Gus: character should shape how people do at work and at home
  in good ways too, not only when things go wrong; and he added standing rule 10 to `CLAUDE.md` saying so. Applied
  to stage two before it was saved (rises, savings, a neighbour's help, each repaid): the table of what can go
  wrong and what can go right is in `docs/character_engine.md`. Stage two was saved at 21:10. Choices of mine in
  it, for Gus to overrule: a seventh leaning, neighbourly, was added so that helping has something to come from;
  savings are a tin at home, not a bank; and getting on at work is so far only the absence of lateness.

- **Households built** (saved 21:30), Gus's third stage, brought forward by his answer of 20:16. Choices of mine,
  for Gus to overrule: the others in a household are counted, not made into people, because several thousand wives
  and children with days of their own is a build of its own; marriage and children follow the 1921 census of
  England and Wales, read through a page reader, for want of anything nearer; and the single now keep much more
  of their wage than under the old stand-in, which shows up as purses that grow because there is little to buy.

- **Plans and promises built** (saved 22:00), the last of the four stages in Gus's order of 20:29. A mistake
  caught by the bar that replaced "nobody is late": 22 people were late for work because they were keeping a
  promise, and had no cause in the log. The fix was a rule, not a new excuse: work comes first, and the promise
  is cut short or broken. Choices of mine, for Gus to overrule: arrangements are only ever for a drink at a pub;
  one person in seven has a weekly evening; nobody is asked to promise a pint they cannot buy, so the men
  without regular work have no standing evening.

- **A review loop asked for** (23:02), and three steers on it (23:16). The reviewer should say which model the
  builder uses for each piece of work, so that credits are not spent on a stronger model where a cheaper one would do,
  nor saved where the stronger one would do markedly better. Keep this point, where work went from Gus in the loop
  to automated, as a checkpoint. And find a way to be sure the reviewer gives the feedback Gus would. What was done:
  the save `a5e50c3` is kept as the branch `checkpoint/2026-12-04-human-in-the-loop` on GitHub (a tag was refused
  from this workspace, and a fork would be a second repository to keep track of); nothing is scheduled; and at
  23:24 Gus said to write his feedback down and test a reviewer against his past catches (`docs/gus_feedback.md`).
  On the model: a scheduled task's own model can be changed only at Gus's word, so a reviewer would name the model
  beside each prompt and the builder would hand the work to a helper on it. That route is not yet tried.

**Decisions of 6 December.** Given by Gus in another chat, which drew a map of every agent a living London
needs and a design for the Claude agents that would build it (both in the project, not the repo), and handed to
this chat at 15:14. His words are in `docs/gus_feedback.md`, section 2.

- **No search for records that name the poor.** The one exception is people who went on to be notable: those
  too young to be listed in 1927, those born later, and those alive in 1927 with no record until the first thing
  they are known for. Each lives like anyone else, with a character matched to what is known, until that first
  point, and follows the record from it. People alive today are included. This holds for every district built.
- **What keeps such a life on course:** the simulation steers it, and in the world that looks like chance.
  **Not built.** Steering is an exception to "Do not stage scenes", so it needed words of Gus's own in
  standing rule 2: he approved them at 19:37 on 6 December, with a limit for anyone alive today and for anyone
  while they are a child in the world, and rule 2 has carried them since the save that followed.
- **The build team:** the small version first (a job ledger, a save script, one page of what waits for Gus, a
  judge on its own schedule); the sixteen agents after go-live. Proposed to Gus on 6 December; nothing built or
  scheduled.
- **Green on the agent map** now means: runs, meets its bars, and this page lists no known fault.
- **The small version begun** (18:34, Gus's word). Built that evening: the job ledger (`docs/LEDGER.md`), the one
  page of what waits for Gus (`docs/FOR_GUS.md`), standing rule 11 (read the ledger first), a save script
  (`tools/save.py`) and GitHub's own run of the bars on every save. **No branch rule on main,** by his word. The
  judge, written on 10 December (job 17), runs every night at 02:17 on Sonnet 5.5, his choice (job 4); the private repo is
  held until he has checked the seller's terms (page pictures only, not the 316 MB file). Rule 2's new words
  were shown to him at 18:36 with his three changes made; at 19:37 he said yes with one addition and one change,
  and they are saved. He also said yes to Haiku 5.5 for the empty job, to run once with nothing in hand, and
  had rule 11 and the ledger made to agree (they had told a session that finds a job in hand two different
  things). **GitHub's first run of
  the bars** (on the save `9b62f89`) passed in seven minutes on its own machine, with the same counts as here: the
  first time the same seed has been seen to give the same history on a second machine.
- **The two faults mended, and the bar added** (the first job in the ledger; saved that evening; `docs/serving.md`).
  **Choices of mine, for Gus to overrule:** the bar is held for shops and pubs, as he said, and the engine sees
  and reports every other kind of place; the last one serving may not leave at all, as a rule of the referee and
  not something left to each mind; someone alone at the counter eats there and the shop stays open, where a
  real keeper might have shut for dinner; tea in a shop is counted as a whole meal and costs what a meal at home
  costs; a person whose evening is free goes home to eat, added because dinner at midday left shop people hungry
  at seven and they were buying a second meal out every night; nobody is served where nobody is serving, and
  someone who finds a place full gives it a miss for a week; and each person's dinner time is drawn afresh each
  day, where a real shop would have had a fixed turn.
- **Eight answers** (about 16:07 to 16:16, each chosen by Gus from options this chat wrote; `docs/gus_feedback.md`,
  section 2). *Next job:* mend the two faults the reviewers found, then the first mind and the author. *What
  may be invented about a real person:* anything life held, crime and scandal included, marked as invented.
  (This chat's own limit, told to him: for anyone alive today, no crime, cruelty, scandal or sexual matters, and
  no words or thoughts written for them.) *Steering holds against 1927 Gus:* yes. *Private source files for a
  scheduled run:* a second, private GitHub repo; not made yet, and whether the seller's terms allow a copy
  there is not checked. *Sources or new behaviour first:* sources. *A reviewer may put work ahead of his order*
  if it says why. *One unattended night:* whatever passes the bars. *Done,* for what a visitor would notice:
  when the bars pass, with a list of what he has not yet looked at.
- **Bruce House mended** (from the handover). The pack had 13 women lodging there. Westminster's health report
  for 1926 lists it as "Bruce House (L.C.C.) (licensed for 715 men)" (Table XXI, page 19; read through a page
  reader, by two chats, not by eye). The house is now graded documented from that report and takes men only.
  No new dice are thrown for it: anyone drawn for the house who is a woman, or who has a wife or children at
  home, changes places with a man on his own housed elsewhere in the district. 44 pairs changed places: the 13
  women and 31 men with families went to the homes of 44 men on their own, 14 of them men without regular work.
  Its 60 lodgers are now 54 single men and 6 widowers, 17 of them without regular work. As many people live in
  the district as before (1,210), and nobody's name, job, marriage or children changed. A test holds it (81
  tests now). **Choices of mine, for Gus to overrule:** a man with family at home does not lodge there (the
  licence says men, and in this simulation a wife "at home" is under the same roof); men without regular work
  move in first; a real person the directory names is moved in only if nobody invented is left (none was); and
  the simulation still fills 60 beds, not 715. Still from general knowledge: its street, and its door is a hand
  estimate (both in the queue).
- **Two figures on this page were already out of date** before that change, and are corrected: at midnight on
  New Year's Eve 2,598 people are at an occasion (898 of the district's own), not 2,602 and 902; and at half
  past midnight 3,207 are asleep, not 3,202. Both moved when people were given characters on 4 December and
  were not measured again then. The scripts that measure the page's figures are now in the repo
  (`tools/helpers/measure_*.py`), where a fresh session can run them.

**Why the map looked empty, and what has changed** (Gus asked on 1 December). Only pubs and landmarks
were on it: 277 places. On 1 December 204 shops and eating places read from the directory went on, and
909 more by the morning of 3 December, so there are now 1,438 places. Still missing: the 522 directory entries not yet
used, every street not yet read (the rest of Soho, the whole new strip out to Regent Street, the smaller streets of Bloomsbury and Holborn, Kingsway, and many of WC2's small streets), ordinary homes,
and all visitors.

**A figure I gave on 1 December that I cannot stand behind.** I wrote that 266 of the 385 named streets
had something on them. On 2 December I could not reproduce that number by any method. `python
tools/coverage.py` now counts it two ways that can be re-run: a street is the nearest street to at least
one door (149 before the shops went on, 160 that night, 218 by the small hours of 3 December; 243 of 502 on the wider map), or it has a door within 25 metres of
its centre line, which counts a corner house for both its streets (235, 245, 291; 333 of 502 on the wider map). Either way the shops
have so far filled streets that already had a pub more than they have reached new streets, and well
over a hundred named streets still have nothing on them. Many of those are courts, passages and alleys.

**Homes are now full.** The district's lodgings are stand-ins: three housing blocks, one lodging house and
four invented "rooms" places, 470 beds in all. With the shop and dining-room staff added they are all taken, so
every further worker goes home beyond the district however near they would really have lived. The 60
men without regular work are housed first so that they are not crowded out. This is the next thing the
census and household work has to replace.

Gus bought the 1927 directory (Volume 1) on 1 December and uploaded it to the
chat. Its publisher has locked text-copying, so it is read as page images and
never unlocked; the file stays outside the repo. A later session will need it
uploaded again, because the copy lives only in that session's workspace.

## Next loops, each with a bar

| Loop | Bar |
|---|---|
| Street geometry from surveyed data | Network **done 1 December**. Door bar (a sample of 30 premises each within 25 metres of its true door, or inside the outline of a building over 50 metres across) **not met: 25 of 30** in the second blind check (3 December); 23 of 30 in the first. |
| The printed street directory | Every street in the district read twice (once at high zoom), with the two readings agreeing; every numbered door placed from it; real occupiers wired into the population. 101 streets read so far; 192 of 220 pubs checked against the page; 1,113 shops and eating places on the map, 647 of them kept by the person the page names. The wider map of 3 December adds 117 named streets to read. |
| Directory audit | **Done 1 December.** Two independent readings agree on every WC2 pub; D and P complete |
| Verification queue | Under 20 items left, none a visitor would notice |
| Population from the 1921 census | District job mix within 5 points of the census |
| Households and welfare | A family of five's weekly budget balances against a real 1926 budget |
| The daily spine for January | Weather, wireless and headlines for every day, each sourced |
| Local life from the papers | **Added 2 December.** For every day of January 1927, what the papers reported happening inside the map (fires, accidents, deaths, inquests and weddings; shops, pubs and theatres opening or closing; cases at Bow Street court), each with its paper, date and page, placed at its street or door. Every person a report names is matched to the pack where they are already in it, and otherwise added to it as a new real person, in the district from 1 January. Each carries only what the report states as sourced (name, and age, job, address and relations where given); the rest is invented and marked so, as for the directory's people. **Decided by Gus on 2 December: an event that really happened happens in the simulation, on its date.** Not yet settled: what happens when Gus's own character gets in the way of one, which belongs with the minds. First step: find which papers covered the district that month, confirm their terms allow this use (the open question above), and have the site allowed in Settings > Capabilities. Candidates found on 2 December from Findmypast's newspaper title pages: the **Westminster & Pimlico News**, listed as covering 1887 to 1973 (unchecked: whether January 1927 issues are actually there, and how far its reporting reached into Covent Garden and the Strand); and the **Westminster Gazette**, a London paper listed to January 1928. The Holborn and Finsbury Guardian ran to 1951, but the archive's digitised issues stop at 1916. |
| How people behave | **4 December, night: decided, and the four stages Gus ordered are built (`docs/character_engine.md`, section 0).** Bars held: every lateness has a cause; lateness holds steady; a person's weeks are more like their own than a stranger's; people differ for reasons that are theirs; society holds over the month; every promise is accounted for. **Bar not started:** the numbers at named hours agree with a source. **6 December: the two faults the reviewers found are mended, with a bar (`docs/serving.md`).** Next, by Gus's answer of that day: the first mind for a cast, and the author. Waiting for his order: the rotas (row below). **Added 3 December (night), at Gus's request.** People should do what people of 1927 did, not only sleep, work, eat, drink and go to church or a show: nobody is out on New Year's morning as it stands. **Built on 4 December, for one night only: part (1), and a first piece of (5) and (6)**, New Year's Eve with its 1,700 visitors (`docs/new_year_1927.md`, section 3). Every number in it is a guess. **The rest is still my proposal.** (1) *The night before.* Start the world on the evening of 31 December, so that midnight arrives with people where they would have been, not all in bed. **Done.** (2) *Who was really out at night:* the market's porters and carters, police on their beats, printers, hotel night staff, coffee-stall keepers, cab drivers, and the people coming out of theatres, restaurants and night clubs. Each kind needs a source for its hours and numbers. (3) *What people did with free time:* a list of pastimes in the pack (theatre, music hall, cinema, dance hall, church, club, a walk, a visit, standing at the door), each with who did it, when, where, what it cost and how often, every figure sourced and graded as prices are now. (4) *Who a person is:* each person gets leanings (sociable, churchgoing, a drinker, courting, a family man) and a circle of people they know, so that two clerks do not spend the same evening. (5) *Occasions:* a calendar in the pack of what made a day different (New Year's Eve, Saturday half-day, Sunday, market days, a first night), taken from the papers, which the Local life loop already has to read. (6) *Visitors:* most of the West End's night crowd neither lived nor worked here; without them the theatres and streets stay empty whatever residents do. **The engine still never invents:** a person's choice is the pack's figures, their own leanings and seeded dice, so the same seed gives the same night. **Bar, to be agreed with Gus:** for a handful of named hours (a weekday evening, Saturday night, Sunday morning, the market at four, New Year's morning) the numbers out of doors, in pubs, in theatres and in church each agree with a sourced figure or a sourced description. **Checked on 4 December (`docs/new_year_1927.md`):** New Year's Day was not a holiday in England until 1974, so 1 January 1927 was an ordinary working Saturday; but New Year's Eve was a big night in London. A report of that very night has an enormous crowd outside St Paul's at midnight, with six taken to hospital; reports of 1922 and 1929 have parties until 2 a.m. at the Savoy, the Metropole and the Piccadilly Hotel, and crowds in Piccadilly Circus and Trafalgar Square. **Still not known for 31 December 1926 itself:** numbers, the weather, whether Piccadilly Circus and Trafalgar Square filled that year, and whether ordinary public houses had any late leave. Those come from the London papers of 1 and 3 January 1927. |
| Rotas | **Done 6 December (ledger job 7), first in Gus's order for go-live.** Every eating place, hotel, station, the police station and the hospital has someone due whenever it is open, Sundays included, with a day off a week taken in turn. The soak's serving bar now holds for them too: none left with nobody serving in thirty days. |
| A reviewer between Gus's visits | **Added 4 December.** A fresh reviewer, given the look pack (`python tools/look.py`) and Gus's words (`docs/gus_feedback.md`), raises what Gus would raise and writes the next prompt. First test: 1 of 5 raised on the clean pass. Proposed next, not yet agreed: a week in which each review ends with its guess at what Gus will say and he marks it, the bar being five in a row he agrees with |
| Minds | Gus first, then whoever is within two links of him |
| A phone line to 1927 Gus | **Added 2 December (evening), Gus's idea.** Gus of 1927 can ring Gus of today on his mobile during the day, in Gus's own cloned voice, to ask questions, give updates or tell stories, and Gus can ring him. He knows he is from the future and that Gus is watching, and Gus has given him the phone: he is in on the game, stuck in 1927 and making the most of it. **The world does not stop for a call.** He talks from wherever the simulation has him at that minute, with whoever is around him, and anything that happens around him on the call (someone bumps into him, his bus is due in five minutes) is what the engine really has happening there, never something the voice makes up. **Bar:** a two-minute call in which everything he says about where he is, who is with him and what he has to do next matches the simulation at that minute, and anything he agrees to on the call (to meet someone at six) becomes a plan the engine then carries out. **Needs:** the Minds loop first; the world running live, one simulated second per real second (the kernel is cheap enough to do this; the fallback is to run each day ahead in bursts, play it back in real time, and re-run the rest of the day from the moment a call changes his plans); and his mind planning in chunks, with routine left to the code, so it is called on perhaps 20 to 100 times a day rather than thousands (an estimate). **Pieces** (from general knowledge, unchecked): an ElevenLabs voice agent connected to a phone number through a service such as Twilio, which looks up his situation in the simulation during the call. **Cost.** From search results on 2 December, not yet confirmed on ElevenLabs' own pricing page: instant voice cloning from the Starter plan at $6 a month; professional voice cloning, trained on 30 minutes to 3 hours of Gus's speech, from the Creator plan at $22 a month; no charge per voice, with speech paid for out of the plan's credits. Rough estimates, unchecked: his mind well under $1 a day on an open-source model at that number of decisions; calls about 10 cents a minute; mind and calls together under $20 a month at a couple of minutes a day and the odd hour-long call. Not yet checked: whether the plan's credits cover the calls, or whether they are billed on top. **Not yet settled:** whether the phone is an object other people in 1927 can see him use, and what they make of it. |
