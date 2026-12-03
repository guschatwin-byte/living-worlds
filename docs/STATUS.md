# Living Worlds: where the build stands

Updated 3 December 2026 (small hours), after 101 streets were read from the printed directory (fifty-eight of them on 2 December and the night that followed, High Holborn the longest), the pack was checked against them, the pubs inside the map but outside WC2 were added, and the shops and eating places read from the directory were put on the map with the people who kept them. This file is the
current state in plain English. The numbers below come from
`reports/soak_30_days.json` and `python -m lw.cli info`. Every count is also listed in
`docs/counts.md`, which `python tools/counts.py` regenerates at each save.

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
  Strand, Seven Dials and the edge of Soho. 1,401 premises, 4,204 people. The district is the
  rectangle of the map, not the postal district: by Gus's decision of 1 December, a pub inside the map
  is in, whatever its postal district.
- **A page to watch it:** [WC2, January 1927](https://claude.ai/artifact/VNNZ3uTqRZVeaJS21YpUCV).
  Two days are loaded: Saturday 1 January and Friday 7 January (payday), on the
  surveyed street map.

## The bars it cleared

Thirty simulated days, 4,204 people, 1,136,956 events, 284,806 payments, 44 seconds to run.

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
| Automated tests | 48 of 48 pass |
| Pub list audit: two independent readings of the transcription agree on every WC2 pub taken from it | Yes, all 113 (re-run 3 December). The 75 pubs of other districts are outside this audit: 73 read once from the transcription, 2 from the printed page; all 75 have since been found on the printed street pages. |
| Pubs on the streets read so far: sign and number agree with the printed page | 186 of 189: every pub in the pack has now been found on the printed page (one is printed under its owner's name, not its sign; two have no number in the pack or on the page) |
| Door positions: a sample of 30, each within 25 metres of its true door, or inside its outline for a building over 50 metres across | **Not met: 25 of 30** in a second blind check on 3 December, with a fresh sample of 30 drawn from all 1,384 places, most of them now shops (`docs/position_check.md`). The first, on 1 December, had 23 of 30. Of the 23 doors in the new sample that were placed from the printed page, 18 were within 25 metres. One of the five misses (the Bath House, 96 Dean street, 412 metres) I believe to be the reference's mistake, not the pack's: Google Places puts it at the wrong end of Dean street, against both the printed page and today's map. The other four are at rebuilt places: Centre Point, the north end of Charing Cross road, and modern blocks on Long acre and High Holborn. |

Lateness earned its place as a bar: the first runs had hundreds of people late
every day, which exposed four separate mistakes in how routines handled time.

## What is real, and what is not

| | Count | Standing |
|---|---|---|
| Pubs | 189 | **114 in WC2:** 113 entries from a transcription of the 1927 Post Office Directory, audited (`docs/pub_audit_1927.md`), less one house listed twice (below), plus 2 added from the printed page. **75 in W1, WC1 and SW1 that stand inside the map**, added on Gus's decision of 1 December: 73 from the transcription, and the White Horse, Rupert street, and the Three Greyhounds, Greek street, from the printed page (`packs/wc2_1927/pubs_other_districts.csv` lists every candidate and what became of it). **Against the printed street pages: all 189 are now found**, sign and number agreeing for 186; 156 of the 189 read at high zoom (the other 33 are on the twelve streets first read at low zoom and wait for their second reading). The last nine were found in the small hours of 3 December: Black Horse and Wheatsheaf, Rathbone place; Marquis of Granby, Percy street; Bricklayers' Arms, Gresse street; Blue Posts, Newman street (the first house south of Eastcastle street); Coronet, Soho street; Lion Tap, Ingestre place; Union Arms, Panton street; and Rayners', Haymarket. The east end of Oxford street and the south end of Tottenham Court road, read after midnight, confirmed six: the Tottenham (printed 'The Tottenham', 6 Oxford street), the Shamrock (53), the Old Queen's Head (61), the Canadian (127, the first house west of Wardour street and so on the very edge of the map), and the Blue Posts (6) and Black Horse (19), Tottenham Court road. New Oxford street, Museum street and Great Russell street, read late on 2 December, confirmed the Old Crown, the Oxford & Cambridge (printed as 'Oxford & Cambridge Stores'), the Plough and the Museum Tavern, and let the Hand & Crown, 93 New Oxford street, be placed and added. **High Holborn, read on the night of 2 December, added eight:** four the page could now place (Holborn Tavern at no. 4, Bull & Anchor 92, Three Compasses 146, Robin Hood 281), and four that the transcription lists and the page confirms: Henekeys at 22 & 23 and the Irish House at 19 and at 57 (each listed by the transcription as one of several houses of its firm, of which only the Strand house had been loaded), and the White Hart at 39, which had been held back because it was taken for today's White Hart on Drury lane, 750 metres away. The page prints the Irish House at no. 19 as '19 & 57' and at no. 57 as '57 & 19'; the two numbers are thirty-eight apart on the same side, so I have taken them as two houses: that is my inference. One of the 75 stands on the very edge: the Britannia, 8 D'Arblay street, which the page prints as the first house west of Berwick street and today's map puts two metres inside the map's west edge. |
| Pubs waiting at the edge | 33 | In other postal districts, on streets the map covers, but nothing yet shows whether they stand inside the map. Gray's inn road and Fleet street run far beyond it, so many will prove to be outside. Sixteen that had been waiting on Oxford street and Tottenham Court road are now known to be outside (next row). Some are certainly inside (the three at Charing Cross, top of Whitehall) but today's map could not place them. Each waits for its street to be read. Six came in on 2 December once their streets were read: Bath House and Rose & Crown, Dean street; Red Lion, Great Windmill street; Round House and Intrepid Fox, Wardour street; and the Blue Posts, 22 Berwick street, which the scan of the transcription had missed because its address there runs on without a comma. |
| Pubs the printed page shows to be past the map's edge | 19 | Left out, and listed in `packs/wc2_1927/pubs_beyond_the_map.csv`. **Sixteen of the 19 are there by their number, not because I read their own entry:** the page prints Oxford street's south side reaching Wardour street at no. 125 and its north side reaching Newman street at no. 88, with the map's west edge a few metres further on, so the eight Oxford street pubs numbered 229 to 540 stand well to the west; and it prints Tottenham Court road reaching Percy street at no. 38 and Bayley street at no. 237, both at the map's north edge, so the eight pubs numbered 46 to 199 stand to the north. The other three were read on the page: Green Man, 57 Berwick street (at the Oxford street end) and Red Lion, 22 D'Arblay street (five houses west of Berwick street) had been waiting. **The Crown, 14 Brewer street, had been in the pack since 1 December and has been taken out:** it was placed from today's no. 14 Brewer Street, but the 1927 page prints it just west of Lower James street, past the edge. In 1927 Brewer street began at Lexington street; today's low numbers are in what was then Little Pulteney street. Where the edge falls between two houses is judged from the order of the houses on the page, which is inference. |
| One house, two listings | 1 | White Bear: the transcription lists it at 30 Lisle street and at 28 Little Newport street, both under H & F Frost. The printed pages put it last on the north side of Lisle street and first on the west side of Little Newport street, where the two meet. Taken to be one corner house: my inference. |
| Corrections from the printed page | 19 | Each read at high zoom. (1) Horse & Groom, 25 Whetstone park: the page prints Hugh Algernon Dowding; the transcription had Mrs Mary Eklizh Garrod. (2) The page puts a Mrs E. Mary Garrod at a second Horse & Groom, 22 Whitcomb street, which the transcription lacks: added. (3) Prince Albert, 5 Upper St Martin's lane (Henry & Reginald Levy): in the transcription under the wrong postal district, EC2, so the WC2 list never had it: added. (4) Globe Tavern, Bow street: Benjamin Foley, not Roley. (5) Griffin Tavern, Villiers street: Knowland Brothers, not Kuowland. (6) Rose & Crown, Charing Cross road: John Battista Pecorini, not Peccorini. (7) White Horse, 37 Rupert street (John H. Woolf): on the page, not found in the transcription: added. (8) Trafalgar square: the page prints Union of South Africa on the east side and no hotel, so Morley's Hotel (in the pack from memory) is replaced. (9) 7 Greek street: the page prints Hercules Pillars, Mrs. Sara Rothstein; the transcription had Hercules Pillar and Mrs Sarah Rothstein (re-read at the highest zoom). (10) Three Greyhounds, 25 Greek street (Pioneer Catering Co. Ltd): on the page, not found in the transcription, though 36 other houses of that company are: added. (11) The Macclesfield, 11 Macclesfield street: the page prints Mrs. Emilie Rebecca Ramm; the transcription had Emily (re-read at the highest zoom). (12) Mercer's Arms, 17 Mercer street: the page prints Alfd. Ewart Hale; the transcription had Alfred Edward Hale. (13) Newton Arms, 31 Newton street: the page prints Walt. Lewis Carter; the transcription had Charter (re-read at the highest zoom). (14) St. Martin's, 12 & 13 Duke street, Adelphi: Mrs. Sara Elizabeth Pheasant, not Sarah (re-read at the highest zoom). (15) Duncannon, 3 Duncannon street: H. & F. Frost, the firm that holds the White Bear, not H & P Frost. (16) Three Tuns, 83 Chancery lane: Mrs. Madeline Yeomans, not Madeleine (re-read at the highest zoom). (17) **Kingsway Tavern: the transcription puts it at '51 market street', and I had it there from a guess of where that was. No Market street is printed in WC2; the page prints '51 Kingsway tavern, Pioneer Catering Co. Ltd' as the last house on the north side of Parker street, at Kingsway.** (18) George IV, Portugal street: the page gives its number, 28, which the transcription lacks. (19) Lion Tap, 16 Ingestre place: the page prints John & Miss Elizabeth Worster; the transcription had Worsterr. Also from the page: Kettner's was in the pack from memory at Romilly Street; the 1927 page prints it at 37 to 39 Greek street, and it now carries that address. |
| Open disagreements with the printed page | 3 | Freemasons Arms, Long acre: page prints Levy & Franks Ltd, transcription Modern Inns & Taverns Ltd (both firms). Ye Olde Cheshire Cheese, Little Essex street: page prints Alfred Edwin Murrell & Mrs Martha Mary Nicholson, transcription Murrell & William Henry Queen (Murrell keeps the house here either way). King's Head, 264 Strand: the street page prints it as Carrs' Restaurant under the same owner (low zoom). |
| On the printed page but not in the pack | 1 | The Bodega, 2 Bedford street (The Bodega Co. Lim.), read at low zoom; not in the transcribed pub list, perhaps because it was a wine house. The four on Shaftesbury avenue that were listed here are now in: each was re-read at high zoom and agrees with the transcription. |
| Shops, trades and eating places from the printed directory | 1,100 | 870 shops and street trades and 230 eating places (dining, coffee, refreshment and tea rooms, cafés, small restaurants, an eel pie house, fried fish shops), each read from the printed page at high zoom and placed by the page: trade, number and street are as printed. 637 are kept in the simulation by the person the page names (below). Built by `python tools/directory_premises.py`, so it grows as streets are read: 204 on 1 December, 896 more on 2 December and the night that followed (113 of them on High Holborn, 112 on New Oxford, Museum and Great Russell streets, 81 on Oxford street and Tottenham Court road, where most are branches of chains and name nobody): Soho, then the fruit and potato salesmen of Floral street and Neal street, the dining rooms of Endell street, the small shops of New street. Wardour street alone gives 99: 36 costumiers, 13 restaurants, and furriers, hairdressers and tailors between the film offices. Berwick street gives the drapers, silk merchants, butchers and chandler's shops of its market. Read once: a second reading is owed. That each had a keeper and one assistant (or a cook and a waitress), and their hours and wages, are guesses and are in the queue; so is treating every listed costumier or tailor as a shop with a door on the street, when many will have been workrooms upstairs. |
| Directory entries not yet on the map | 535 | 96 read only at low zoom; 353 of other kinds (offices, agents, clubs, banks, dentists, makers without a shop front); 59 that the page cannot place: on the parts of D'Arblay, Berwick and Brewer streets past the map's edge, on the arm of High street, St Giles, that is gone from today's map, at the east end of Great Russell street, or on Oxford street and Tottenham Court road past the last corner the map knows; 27 without a usable number, on a court not laid out, already in the pack, or the same house printed again under its other street. Recorded, waiting. **Five of them are hotels printed the way the page prints licensed houses (the sign in italics, then the keeper) but absent from the transcribed pub list, so none is yet counted as a pub:** the Swiss hotel, 53 Old Compton street (August Wyss); the Crown hotel, 51 New Oxford street (Collingwood Wilson); the Horse Shoe hotel, 264 to 267 Tottenham Court road (Pioneer Catering Co. Ltd); the Bedford Head hotel, 235 & 236 Tottenham Court road (R. E. Jones Ltd); and Stone's hotel, 32 to 34 Panton street (Clarke, Baker & Co). My guess is that the transcription was made from the directory's list of publicans and these were listed under hotels; that is not checked. On Greek, Gerrard, Wardour and D'Arblay streets the film companies, agents, workshops and makers were read but mostly not written down. |
| Lyons Corner Houses | 2 | Documented in your 1926 research doc |
| Other premises (theatres, hotels, stations, churches, offices) | 93 | 43 now documented: their names read on the printed page at high zoom (among them the Royal Opera House, Theatre Royal Drury Lane, the Lyceum, Coliseum, New Theatre, Duke of York's, Wyndham's, Winter Garden, Daly's, the Hippodrome, Kingsway Theatre, the Playhouse, Bow Street court and police station, St Martin-in-the-Fields, the National Gallery and Portrait Gallery, Leicester Square and Strand stations, Odhams Press, Stanfords, Foyles, Moss Bros, Rules, Kettner's, Gatti's Adelaide Gallery, the Grand Hotel, the Royal Courts of Justice, Union of South Africa). St Giles-in-the-Fields, Holborn, Tottenham Court Road and Piccadilly Circus stations and the Comedy Theatre were raised on the night of 2 December. Six of the 43 were not in the pack before: the Hotel Victoria and the Hotel Metropole, read on Northumberland avenue, the First Avenue Hotel and the Holborn Empire music hall, read on High Holborn, and the Haymarket Theatre and the Capitol cinema, read on Haymarket (adding them was my judgement: each is printed on the page, inside the map, and too large to leave out). His Majesty's Theatre and the Carlton Hotel are printed at the foot of Haymarket too, but I saw them at low zoom only, so they are recorded and not yet added. 31 more were seen on the page at low zoom only and wait for a second reading. The other 19 are on streets not yet read. All 50 unraised ones are still from general knowledge. |
| Placeholder premises (dining rooms, rooms to let, coffee stalls) | 10 | Invented so people can eat and sleep. Three invented dining rooms (Drury Lane, Seven Dials, Covent Garden) were retired on 1 December because real eating places now stand on those streets. A fourth (St Giles) was retired on the night of 2 December for the same reason, once High street, St Giles, was read. Four dining rooms, two coffee stalls and four rooms-to-let remain. |
| Ways out of the district | 7 | A modelling device for people who live elsewhere |
| People | 4,204 | **744 are real**, by Gus's decision of 1 December to use the people the sources name: 135 publicans (the licensees the pub list names, 14 of them corrected or added from the printed page), 458 shopkeepers and 151 keepers of eating places (the occupiers the printed street pages name). Only the name, trade and address are from the source; age, wage, home and behaviour are invented and marked so. A place held by a firm, or by someone already keeping another place, has an invented keeper. Everyone else is invented. |
| Street network | 2,031 points, 60 km, 385 named streets | Surveyed centre-lines from OpenStreetMap. A modern survey: not yet reconciled with a 1927 map. |
| Doors placed from the map | 230 | By house number (114) or because the same place or its site is on the map today (116). **A change of rule on 2 December, my judgement:** where the page can only place a door roughly (a side with no cross street printed, or a long stretch with very few numbers) and today's map has that house number on a street that has kept its numbers, the map's number is now used. That moved 40 shops, most by under 20 metres; two at 76 Chancery lane moved 112 metres, because the page prints five numbers along the 280 metres that Lincoln's Inn fronts. 56 of these are pubs of the other districts. All their streets have now been read: for 53 of the 56 the page gives a position too, and 50 of the 53 are within 25 metres of the map's (middle value 8). The three further off are the Bricklayers' Arms, Gresse street (52 metres; the page prints that street without sides), the Lion Tap, Ingestre place (27) and the Royal Connaught, High Holborn (26). Three cannot be compared because they stand past the last corner the map knows: the Britannia, the Canadian and the Museum Tavern. In the check, house numbers were within 11 metres and ordinary surviving buildings within 13. **A mistake found and mended on 2 December:** today's map gives some addresses as a range, such as 76-78, and the placer took that to include no. 77. On a street numbered odd on one side and even on the other, no. 77 is across the road and can be a hundred metres away. A range between two even or two odd numbers now gives only numbers of that kind. In the pack this moved one door, the Fox & Grapes, 49 Brewer street, by 32 metres (it is now placed from the printed page instead). On Floral street the page then moved the Red Lion (no. 29) 78 metres, to the Garrick street end: it had been placed beside a stray no. 28 on today's map, while today's other numbers on the street agree with the 1927 page. **Two more rules, added on the night of 2 December, both my judgement.** (1) Today's map sometimes gives one point for a whole block, such as '100-110 High Holborn'. That point does not say where one house in the block stood, so where the block is five numbers wide or more and the printed page can place the door, the page is used. This moved the White Horse, 100 High Holborn, 41 metres east and the Windsor Castle, no. 152, 19 metres; six shops elsewhere moved 2 to 30 metres because a point for the single house is now preferred to a point for its block. (2) A pub of the same sign on today's map is not taken to be the same house when the house number or the page puts ours more than 150 metres away. This was written for the White Hart, 39 High Holborn, which had been placed on today's White Hart on Drury lane, 750 metres off; no other pub moved. |
| Doors placed from the printed 1927 directory | 1,145 | Between the cross streets it marks, on its side of the road. Against 792 doors that today's map can also place it had 678 within 25 metres (middle value 10); the worst are very large buildings and corners of wide junctions. On Wardour street, 685 metres long, the page's numbers and today's house numbers agree closely from end to end, which says the street has not been renumbered and the method holds over a long street. Weak for very large unnumbered buildings, and rough where a side has no cross street (one door, which says so). It also showed that Villiers street, Rupert street and Brewer street do not carry their 1927 numbers today (on Rupert street today's no. 37 is 78 metres from where the 1927 no. 37 stood; on Brewer street the 1927 no. 14 was some 250 metres west of today's), so house numbers on today's map are no longer used on any of the three. The other-district pubs placed by today's house number carried the same risk until their streets were read (the Crown, Brewer street, was exactly this case); every one of those streets has now been read, and the row above says how closely the page agrees. **High street, St Giles** is a fourth such street, and my own mistake as well: I had labelled its two sides east and west, the street as it survives runs east and west, and the code therefore put each side across the road (nos. 62 to 64 fell 19 to 22 metres from today's doors, which is twice the offset from the centre line). The sides are now labelled north and south as the page itself prints them for that part, a test now fails if any side is labelled along its street, and no other street had the fault. With the sides right, nos. 62 to 64 fall 3 to 5 metres from today's doors. The north side has been rebuilt: today's map has one point for a block numbered 1 to 13 (79 metres from where the page puts no. 11), and today's no. 15 is Centre Point House (42 metres from where the page puts no. 15). So today's numbers are no longer used on this street, and the White Lion, no. 15, is placed from the page, at the Arthur street corner. **High Holborn**, 958 metres from Gray's inn road to Museum street: against 65 doors today's map can also place, the page had 38 within 25 metres in a straight line (middle value 19). Most of that gap is depth, not position along the street: today's map marks a modern office block at its centre, 30 to 58 metres back from the kerb. Measured along the street the page had 57 of 65 within 25 metres (middle value 10, worst 48). The worst is no. 71, which the page prints as the last house before Red Lion street and today's map marks in the middle of a block now numbered 71 as a whole: there I believe the page. **Courts the street network leaves out** (Hand court, Warwick court, Fulwood place, Great Turnstile, Bloomsbury court, St Anne's court, Hunt's court, Neal's yard, Bream's buildings) are now used as corners, from their position on today's map (`packs/wc2_1927/court_mouths.csv`, written by `tools/court_mouths.py`): ten more of the corners the page prints can be found this way. Nobody walks them yet. **A street that runs on past the map's edge** can now be laid out to its true end: Percy street has 115 metres inside the map and about 50 more to Tottenham Court road, so its houses are spread over the whole length and those that fall past the edge are left out (five on the north side are placed this way; the 50 metres is my measurement on today's map). **A break in a street's line is now joined.** Today's map leaves a few metres of some streets out of the network (Museum Street has a 24-metre break near Great Russell street), and the code used to take the line round the block to get past it, which made Museum street 479 metres long instead of 252. A break of under 60 metres between two pieces of one street is now joined by a straight line. That was needed for Museum street and it also moved 66 doors already placed, because four other streets had the same fault unnoticed: Neal street (26 doors, by up to 33 metres; against today's map it went from 11 of 19 within 25 metres to 16 of 19), Little Earl street (16, up to 16 metres), Little St Andrew street (10, up to 11 metres), Great Windmill street (7, up to 4 metres), and on the Strand Somerset House (71 metres, to the right side of the road near its true place), King's College (30) and the Somerset public house (25). |
| Doors still placed from memory | 19, plus the 7 ways out | 50 to 160 metres out in the check. Each needs its street read in the directory. One is the White Horse, 2 Twining street: the street is gone from today's map, though the page shows where it opened off Portugal street. |
| Streets read from the printed directory | 101; about 90 in WC2 (the Soho, Bloomsbury and Holborn streets the map also covers are not yet counted) | The first nine at low zoom (Strand, Charing Cross road to no. 77 on its west side, Chandos, Whitcomb, St Martin's and Savoy streets, Savoy court and hill, Whetstone park). Read on the night of 1 December with names and numbers zoomed where each entry says so: Long acre, Drury lane, Bedford street, Bedfordbury, Bow street, St Martin's lane, place and court, Trafalgar square, Tower street, Cranbourn street, Craven passage, Villiers street, Great Queen street, Great and Little St Andrew streets, Little Earl street, Little Newport street, Little Essex street, Broad street, Upper St Martin's lane, the rest of Charing Cross road, James street, Bear street, Maiden lane, Catherine street, Wellington street, Lisle street, Leicester street, Russell street, Rupert street, Old Compton street; and at low zoom: Coventry street, Covent garden, Shaftesbury avenue. Read on 2 December, zoomed: in Soho, Dean street, Frith street, Greek street, Great Windmill street, Gerrard street, Wardour street, Macclesfield street, Bateman street, Denman street and Denman place, D'Arblay street, Berwick street and Brewer street (the last three only as far as the map's west edge reaches); in WC2, Denmark street and Denmark place, Floral street, Garrick street, Gate street and Endell street; and that night Essex street, Houghton street, King street, King William street, New street, Mercer street, Milford lane, Rose street, Neal street, Newton street, Northumberland street and Northumberland avenue, Portugal street, Buckingham street, Duke street (Adelphi), Bull inn court, Duncannon street, Burleigh street, George court, Southampton buildings, Carey street, Chancery lane (the stretches round its two public houses only), Twining street, Parker street, High street (St Giles), High Holborn, New Oxford street, Museum street, Great Russell street, the parts of Oxford street and Tottenham Court road that lie inside the map, Rathbone place, Percy street, Gresse street, the stretch of Newman street round its public house, Soho street, Ingestre place, Panton street and Haymarket. 1,830 entries recorded, 1,272 with a named occupier: the fruit and potato salesmen of James street, the florists of Wellington street, the butchers, bakers and dining-room keepers of Seven Dials, the Italian and French café and restaurant keepers of Soho, the costumiers of Wardour street, the drapers and silk merchants of Berwick street. 637 of these occupiers now keep their shops and eating places in the simulation. |
| Assumptions behind the positions | 74 | 10 street renamings, 3 renumberings, 24 matches to a place's present name, and 37 corner streets the 1927 page names that are matched to a street on today's map (Church street as Romilly Street, Little Pulteney street as Brewer Street, Edward street and Broad street, Golden square, as Broadwick Street, Upper Rupert street as Winnett Street). Mostly from general knowledge, some from inference, and all in the verification queue. **One was wrong and is corrected:** Wilson street was matched to Shelton Street on 1 December; reading Endell street showed it must be today's Dryden Street (today's Marlborough Head stands at that corner, and the houses the page prints either side fit), and Castle street is Shelton Street. No door in the pack moved because of it (nothing placed from the page stands at 21 to 35 Drury lane yet), but the corner is now in the right place for whatever is read there next. The commit message of that change says doors on Drury lane moved; that was wrong, and this line is the correction. The corner names were in use before but were missing from the queue until 2 December. More inferences are written into the street records themselves: the sides of six streets where the page prints none (Macclesfield, Floral, Gate, Essex, Houghton and King William streets), and one restaurant printed at both 30 Wardour street and 26 Gerrard street, taken to be one corner house. |
| Prices and wages checked against a source | 8 | Pint of mild and bitter, the 4-lb loaf, four wage rates, the Corner House's hours |
| Prices, wages, hours and templates not yet checked | 150 | In the verification queue |
| Stand-ins | 13 | For things not yet modelled, such as households |

The full work list is `docs/verification_queue.md` (490 lines).

## What the run shows, and what it does not

Averages over the 30 days: people sleep 8.2 hours a night, those in work put in
54 hours a week, eat 2.23 meals a day, and make about 650 pub visits a day
between them. About 60 times a day someone goes without a meal they wanted,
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
- **No local happenings.** Nothing that the papers reported in the district that month (a fire, an
  accident, a death, a wedding, a shop closing) happens in the simulation yet. Added to the plan on
  2 December (Next loops, below).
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

Nothing is blocked. Three questions are open, and each has a default that stands if you say nothing:

1. **The map's west edge.** It cuts D'Arblay, Berwick and Brewer streets and runs a few metres west of Wardour street. Moving it to Regent Street would bring in the rest of Soho and Golden square. Default: leave it where it is.
2. **Costumiers and tailors.** Every one the page lists is a shop with a door on the street; many were workrooms upstairs. Default: leave them as shops until the second reading.
3. **Five hotels printed like licensed houses** but absent from the transcribed pub list: the Swiss hotel (Old Compton street), the Crown hotel (New Oxford street), the Horse Shoe and Bedford Head hotels (Tottenham Court road) and Stone's hotel (Panton street). Default: recorded as hotels, not counted as pubs, until a source settles whether each held a licence.

The 1927 directory file was still in this chat's workspace on 3 December. A new chat will need it uploaded again.

Decisions of 1 December, all in force: carry on reading the directory overnight; very large buildings
have their own rule (correct if the reference point is inside the building's outline); use the real
people the sources name, and stage nothing; **a pub located within the current map goes in, whatever
its postal district** (60 added that night; by 3 December 75 are in, one that was put in has been taken out, 19 are shown by the printed page to stand past the edge, and 33 more wait until their street shows whether they are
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

**Why the map looked empty, and what has changed** (Gus asked on 1 December). Only pubs and landmarks
were on it: 277 places. On 1 December 204 shops and eating places read from the directory went on, and
896 more by the small hours of 3 December, so there are now 1,394 places. Still missing: the 535 directory entries not yet
used, every street not yet read (the rest of Soho, the smaller streets of Bloomsbury and Holborn, Kingsway, and many of WC2's small streets), ordinary homes,
and all visitors.

**A figure I gave on 1 December that I cannot stand behind.** I wrote that 266 of the 385 named streets
had something on them. On 2 December I could not reproduce that number by any method. `python
tools/coverage.py` now counts it two ways that can be re-run: a street is the nearest street to at least
one door (149 before the shops went on, 160 that night, 218 now), or it has a door within 25 metres of
its centre line, which counts a corner house for both its streets (235, 245, 291). Either way the shops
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
| The printed street directory | Every street in the district read twice (once at high zoom), with the two readings agreeing; every numbered door placed from it; real occupiers wired into the population. 101 streets read so far; all 189 pubs checked against the page; 1,100 shops and eating places on the map, 637 of them kept by the person the page names. |
| Directory audit | **Done 1 December.** Two independent readings agree on every WC2 pub; D and P complete |
| Verification queue | Under 20 items left, none a visitor would notice |
| Population from the 1921 census | District job mix within 5 points of the census |
| Households and welfare | A family of five's weekly budget balances against a real 1926 budget |
| The daily spine for January | Weather, wireless and headlines for every day, each sourced |
| Local life from the papers | **Added 2 December.** For every day of January 1927, what the papers reported happening inside the map (fires, accidents, deaths, inquests and weddings; shops, pubs and theatres opening or closing; cases at Bow Street court), each with its paper, date and page, placed at its street or door. Every person a report names is matched to the pack where they are already in it, and otherwise added to it as a new real person, in the district from 1 January. Each carries only what the report states as sourced (name, and age, job, address and relations where given); the rest is invented and marked so, as for the directory's people. **Decided by Gus on 2 December: an event that really happened happens in the simulation, on its date.** Not yet settled: what happens when Gus's own character gets in the way of one, which belongs with the minds. First step: find which papers covered the district that month, confirm their terms allow this use (the open question above), and have the site allowed in Settings > Capabilities. Candidates found on 2 December from Findmypast's newspaper title pages: the **Westminster & Pimlico News**, listed as covering 1887 to 1973 (unchecked: whether January 1927 issues are actually there, and how far its reporting reached into Covent Garden and the Strand); and the **Westminster Gazette**, a London paper listed to January 1928. The Holborn and Finsbury Guardian ran to 1951, but the archive's digitised issues stop at 1916. |
| Minds | Gus first, then whoever is within two links of him |
| A phone line to 1927 Gus | **Added 2 December (evening), Gus's idea.** Gus of 1927 can ring Gus of today on his mobile during the day, in Gus's own cloned voice, to ask questions, give updates or tell stories, and Gus can ring him. He knows he is from the future and that Gus is watching, and Gus has given him the phone: he is in on the game, stuck in 1927 and making the most of it. **The world does not stop for a call.** He talks from wherever the simulation has him at that minute, with whoever is around him, and anything that happens around him on the call (someone bumps into him, his bus is due in five minutes) is what the engine really has happening there, never something the voice makes up. **Bar:** a two-minute call in which everything he says about where he is, who is with him and what he has to do next matches the simulation at that minute, and anything he agrees to on the call (to meet someone at six) becomes a plan the engine then carries out. **Needs:** the Minds loop first; the world running live, one simulated second per real second (the kernel is cheap enough to do this; the fallback is to run each day ahead in bursts, play it back in real time, and re-run the rest of the day from the moment a call changes his plans); and his mind planning in chunks, with routine left to the code, so it is called on perhaps 20 to 100 times a day rather than thousands (an estimate). **Pieces** (from general knowledge, unchecked): an ElevenLabs voice agent connected to a phone number through a service such as Twilio, which looks up his situation in the simulation during the call. **Cost.** From search results on 2 December, not yet confirmed on ElevenLabs' own pricing page: instant voice cloning from the Starter plan at $6 a month; professional voice cloning, trained on 30 minutes to 3 hours of Gus's speech, from the Creator plan at $22 a month; no charge per voice, with speech paid for out of the plan's credits. Rough estimates, unchecked: his mind well under $1 a day on an open-source model at that number of decisions; calls about 10 cents a minute; mind and calls together under $20 a month at a couple of minutes a day and the odd hour-long call. Not yet checked: whether the plan's credits cover the calls, or whether they are billed on top. **Not yet settled:** whether the phone is an object other people in 1927 can see him use, and what they make of it. |
