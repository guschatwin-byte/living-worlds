# Reading the 1927 street directory: method and progress

For any Claude session carrying this on. Gus asked on 1 December 2026 for the whole district to
be read overnight, in batches, saving each batch to `main`.

## Method

1. The PDF is `/mnt/user-data/uploads/Dir_LND_1927_V1.pdf` (it lives only in that chat's
   workspace). Its publisher has locked text-copying: never unlock it or pull out its text layer.
   Pages are rendered as images with `pdftoppm` and read by eye. Page images stay in
   `/home/claude/cache/dir1927/`, never in the repo.
2. PDF page = printed page minus 83. The street directory is PDF pages 13 to 617. Contact sheets
   of the page headers are in `/home/claude/cache/dir1927/mont/` (made by
   `/home/claude/tools_scratch/headers.py`); the table below gives the page for each street still wanted.
3. Read a page at 130 dpi for the layout and the cross streets (printed in bold italics: "here is
   ... street"). **Numbers and names read at 130 dpi are not reliable**: a check found a 45 read as
   40 and Anstiss read as Austins. Re-read at 250 to 300 dpi every number or name that is recorded
   (`pdftoppm -r 300 -x X -y Y -W W -H H` crops a region).
4. Record each street in `packs/wc2_1927/street_directory_1927.yaml`, in the form already there:
   `from`/`to` from the heading; each side with `side`, `starts_at` (`from`, `to`, or `unknown`),
   `parity` (`even`/`odd`) where a side is all one or the other, and `runs` in printed order
   (`"a-b"` a run of numbers, `">Name"` a cross street, `"@Name"` an unnumbered building); then
   `premises` of interest with `number`, `kind`, `name`, and `occupier` as printed. Use the key
   `number`, never `no` (YAML reads `no` as false).
5. Gus's rule: record the real people named. Do not stage scenes. Public figures only as recorded.
6. A cross street that has changed its name goes in `cross_street_names.csv`; a renamed street
   that premises stand on goes in `street_renames.csv`. Both are general knowledge and say so.
7. After each batch: `python tools/place_premises.py /home/claude/cache/osm`, then
   `python -m pytest -q`, `python -m lw.cli soak --days 30 --out reports/soak_30_days.json`,
   `python tools/queue.py > docs/verification_queue.md`, update the counts in `docs/STATUS.md`,
   commit to `main` with the attribution lines, and push.
8. Very large buildings have their own rule (Gus, 1 December): correct if the reference point is
   inside the building's outline. See `docs/position_check.md`.

## Where each street is (PDF page)

Agar street 19 · Aldwych 25-26 · Bear street 48-49 · Bedford street 50-51 · Bedfordbury 50-51 ·
Bow street 73 · Broad street 80-81 · Buckingham street 87-88 · Bull inn court 89 · Burleigh street 90-91 ·
Cambridge circus 97-99 · Carey street 107 · Catherine street 110 · Chancery lane 114-115 ·
Chandos place 115 · Charing Cross road (rest of west side) 118 · Covent garden 153 ·
Coventry street 153 · Cranbourn street 155 · Craven passage 155-156 · Drury lane 174-175 ·
Duke street 175-176 · Duncannon street 176-177 · Endell street 193 · Essex street 195-196 ·
Floral street 214 · Garrick street 222-223 · Gate street 223 · George court 224 ·
Great Queen street 247-248 · Great St Andrew street 249 · High street (Bloomsbury) 278-279 ·
Houghton street 296 · James street 302-303 · John street 305-306 · Kemble street 307 ·
King street 315-316 · King William street 317 · Kingsway 322-323 · Leicester square and street 336 ·
Lisle street 343 · Little Earl, Little Essex, Little Newport, Little St Andrew streets 344-346 ·
Long acre 352-353 · Maiden lane 362 · Market street 368 · Mercer street 377 · Milford lane 379 ·
Neal street 393 · New street 403-404 · Newton street 404-405 · Northumberland avenue and street 411-412 ·
Old Compton street 418-419 · Oxford street 426-429 · Panton street 433 · Piccadilly circus 444-446 ·
Portugal street 453 · Romilly street 482 · Rose street 484 · Russell street 487-488 ·
St Martin's court, lane and place 498-499 · Seven Dials 507 · Shaftesbury avenue 509-510 ·
Southampton buildings 521 · Trafalgar square 556 · Twining street 558-559 ·
Upper St Martin's lane 565 · Victoria embankment 571-572 · Villiers street 577 ·
Wellington street 591 · West street 593-595 · Wild street 606-607

These pages are estimates from the header sheets; a street may start a page earlier or later.

## Progress

Recorded so far (38 streets): Strand, Charing Cross road (west side to no. 77), Chandos street,
Whitcomb street, St Martin's street, Savoy court, Savoy hill, Savoy street, Whetstone park (these at
low zoom, awaiting a second reading); then, on the night of 1 December, with numbers and names
zoomed where the entry says `checked: zoomed`: Long acre, Drury lane, Bedford street, Bedfordbury,
Bow street, St Martin's lane, place and court, Trafalgar square, Tower street, Cranbourn street,
Craven passage, Villiers street, Great Queen street, Great St Andrew street (east side to no. 21
only), Little St Andrew street, Little Earl street, Little Newport street, Little Essex street,
Broad street, Upper St Martin's lane, Charing Cross road nos. 79 to 153, James street, Bear street,
Maiden lane, Catherine street, Wellington street; and at low zoom only: Coventry street,
Covent garden, Shaftesbury avenue.

After each batch also run `python tools/confirm.py`: it looks every pub and premises in the pack up
on the pages read, writes `seen_in_print.csv`, and raises a premises to `documented` only when its
name was read at high zoom. Read its LOOK lines: each is a disagreement between the pack and the page.

Corrections to the page table above, found the hard way: Trafalgar square is on PDF 555 (not 556);
Long acre is all on PDF 352; St Martin's lane, court and place are all on PDF 498, and St Martin's
street is at the top of 499; Tower street (St Giles) is on 555; High street (Bloomsbury) is not on
278 and has still to be found (try 279 to 284); Whetstone park and Whitcomb street are on 600.

On zooming: `/home/claude/tools_scratch/zoom.py PAGE col,y0,y1` crops at 250 dpi (set `ZDPI=420`
for a doubtful letter). Positions judged by eye from the 130 dpi page are often 3 to 6 per cent of
the page height too high, so take a window at least a tenth of the page tall.

More page corrections: Cranbourn street is on PDF 154 and Craven passage on 155; Great Queen street
is on 246 and Great St Andrew street on 247; Broad street (Bloomsbury) is on 79; James street
(Covent garden) is on 303; Bear street on 48; Villiers street runs from 577 on to 578.

Quickest way found: render the page at 95 dpi (`pdftoppm -r 95 -gray -f N -l N -png FILE lo`) only
to find the street, then zoom its columns. A street can also be only part of a modern one: give the
record `begins_at` / `ends_at` (see Great St Andrew street, Broad street).

Read since: Lisle street (PDF 343), Leicester street (336), Rupert street (487), Russell street,
Covent garden (488). Rose street is NOT on 484 (that page begins with Rosebery avenue); try 483.

Gus's decision of 1 December: a pub inside the map goes in, whatever its postal district. So the
W.1, W.C.1 and S.W.1 streets inside the map now want reading too, both to check the 55 added pubs
not yet seen in print and to settle the 62 waiting ones (`packs/wc2_1927/pubs_other_districts.csv`):
Old Compton street (418-419), Dean street, Greek street, Frith street, Wardour street, Brewer
street, Great Windmill street, Denman street, Gerrard street, Macclesfield street, Bateman street,
Berwick street, D'Arblay street, High Holborn, New Oxford street, Museum street, Oxford street
(east end), Tottenham Court road (south end), Rathbone place, Charing Cross (S.W.1), Haymarket,
Panton street. Their pages have not been located.

Old Compton street is on PDF 418 (read, high zoom). After each batch now also run
`python tools/directory_premises.py` BEFORE `place_premises.py`: it turns every eating place, shop
and street trade read at high zoom into a premises with its keeper (see its docstring), so the map
fills as streets are read. Entries left at low zoom stay out, which is one more reason to zoom.

Still to read. Streets with pubs not yet seen on the page: Lisle street (2), High street (2),
Chancery lane (2), Southampton buildings, Endell street, Neal street, Duncannon street, Milford lane,
Essex street, King street, Burleigh street, King William street, George court, Portugal street,
Leicester street, Market street, Rose street, Russell street, Mercer street, Bull Inn court,
Newton street, Northumberland street, Garrick street, Buckingham street, Floral street, Carey street,
Gate street, Duke street (Adelphi), Houghton street, Twining street, New street. Streets with a door
still placed from memory and no pub: John street (Adelphi), Agar street, Aldwych, Wild street,
Kemble street, Kingsway, Old Compton street, Seven Dials. Then the second, zoomed reading of the
first nine streets and of Shaftesbury avenue, Coventry street and Covent garden.

## 2 December: Soho, and what the map's west edge does

Read at high zoom on the morning of 2 December (PDF page = printed page less 83): Dean street
(PDF 165), Frith street (219-220), Greek street and Great Windmill street (251), Gerrard street
(224-225), Wardour street (582-583), Macclesfield street (360), Bateman street (46), Denman street,
Denman place and Denmark place (166), Denmark street (167), D'Arblay street (163), Berwick street
(58), Brewer street (76). Fifteen streets in about forty minutes of working time, so the earlier
guess of seven or eight hours for the rest of the map was far too long.

Running heads found, for finding the next streets (PDF page: head): 46 BAS-BAT; 55 BEM-BER; 57 BER;
58 BER-BET; 75 BRA-BRE; 76 BRE; 77 BRE-BRI; 160 CRO-CUL; 162 CUR-DAL; 163 DAM-DAR; 164 DAR-DEA;
165 DEA-DEB; 166 DEB-DEN; 167 DEN-DEV; 217 FOR-FRA; 219 FRE-FRI; 220 FRO-FUL; 224 GEO-GER;
225 GER-GLA; 249-254 GRE; 279-284 HIG; 285 HIG-HIL; 360 LYN-MAD; 582 WAN-WAR; 583 WAR; 584 WAR;
586 WAR-WAT.

Things learnt that change how a street is recorded:

- **(Superseded 3 December: the west edge is now -0.1440, to take in Regent Street. D'Arblay, Berwick and Brewer streets are whole on the map and the rest of each is owed.)** The map stops at longitude -0.1360. That cuts D'Arblay street just west of Berwick street,
  Berwick street at D'Arblay street, and Brewer street at Bridle lane. A side that runs on past
  the edge is marked `complete: false`, so nothing is placed beyond its last corner that the map
  knows; and where the page lists a side back towards the map, the side is written from the end
  inside the map, with the note saying so. A pub the page shows to be past the edge goes in
  `pubs_beyond_the_map.csv`, not in the pack.
- **`away_from`** tells the placer which way a street runs when neither printed end is on the
  map (Brewer street began at Lexington street in 1927 and ran west, away from Wardour street).
- **A corner the page names can be matched to the wrong place on today's map.** Denmark place
  opened off Denmark street near its High street end in 1927; today's map only has it meeting
  Charing Cross Road. Writing the corner as `>Denmark place (passage)` keeps it out of the layout.
  `lay.py` (outside the repo) shows where each corner lands; a corner at the wrong end is the sign.
- **Two streets of one name.** Broad street, Bloomsbury (now High Holborn) and Broad street,
  Golden square (now Broadwick Street). The second is written `Broad street, Golden square`.
- **Today's house numbers are a check, not a source.** On Wardour street they agree with 1927
  from end to end. On Brewer street they do not: the Crown, 1927's no. 14, was put 250 metres
  from its place on 1 December by today's no. 14.

- **Label a side with a direction that points away from the street.** High street, St Giles, was
  written with an east and a west side, as the page prints them for most of its length. The part
  that survives runs east and west, so the code could not tell the sides apart and put each across
  the road. Use the label the page prints for the part being placed (it prints north and south
  there). A test now fails if a side is labelled along its street.
- **High Holborn is printed under Holborn** ("High Holborn. See under Holborn"): printed pp.370 to
  372, PDF 287 to 289. Its numbers run west along the north side from Gray's inn road (4 to 161)
  and come back east along the south side (171 to 338). The 1927 street ended at Museum street
  and Drury lane; today's runs on over Broad street, so the record is cut with `ends_at`.
- **Courts the street network leaves out** (they reach their street across a pavement, so they do
  not join it) are kept as points in `court_mouths.csv` by `tools/court_mouths.py`. The page's
  "here is Hand court" then finds its corner. Run the tool again if the street network is rebuilt.
- **A modern block is one point on today's map.** "100-110 High Holborn" is one point, set back
  at the block's centre. It does not say where no. 100 stood, and in a straight line it can be
  fifty metres from a door the page has placed correctly. Measure such a street along its length
  (`along.py`, outside the repo) before deciding the page is wrong.

- **250 dpi can still mislead on a single letter or digit.** The Plough's licensee read as
  "H. Dagnall" at 250 dpi and is "E. Dagnall" at 420; a tobacconist in Great Russell street read as
  no. 4 on the low sheet and is no. 5. Where a reading disagrees with the pub list, zoom to 420
  (`ZDPI=420`) before believing either. `zoom.py PAGE col,y0,y1,2` takes two columns when a
  column's left edge (the house numbers) is cut off.
- **A break in a street's line.** Where today's map leaves a few metres of a street out of the
  network, `lay.py` shows the street far too long and a corner listed twice. `tools/directory.py`
  now joins a break of under 60 metres; a longer one needs the street network looked at.
- **A namesake under another street.** The Gaiety cinematograph theatre, 22 Tottenham court road,
  was taken for the Gaiety Theatre in the Strand and raised its grade for an hour. `confirm.py`
  now needs the same kind (theatre, not cinema) before it accepts a name found under another
  street. Look at `git diff packs/wc2_1927/premises.yaml` after every `confirm.py` run.
- Tottenham court road is on PDF 553 col 4 (west side from Oxford street) to 554 col 3 (the east
  side ends there, at no. 268). Oxford street's north side starts PDF 426 col 5; its south side
  starts PDF 427 col 4, bottom.
- Pages found in the small hours of 3 December (PDF): Rathbone place 469 cols 1-3; Percy street
  442 cols 3-4 (Peter street, Soho, starts at the foot of col 5); Gresse street 254 col 4; Newman
  street 405 cols 1-3 (only nos. 70-94 read); Panton street 433 cols 1-2; Soho street 518 col 3
  (Soho square is in cols 1-2, unread); Ingestre place 300 cols 3-4; Haymarket 274 col 5 to 275
  col 3; Red Lion street (Holborn) 472 cols 1-2, unread. Running heads: 431 PAL, 432 PAL-PAN,
  433 PAN-PAR, 439 PEL-PEM, 440 PEM-PEN, 441 PEN, 442 PEN-PET, 466 QUE, 467 QUE-RAI, 468 RAI-RAN,
  469 RAN-RAY, 470 RAY-RED, 471 RED, 472 RED-REG, 474 REGENT STREET, 517 SLO-SNO, 518 SOH-SOU,
  519 SOU, 549 THR, 551 THU-TOO, 552 TOO-TOR, 553 TOT, 554 TOT-TOW, 272 HAR-HAT, 273 HAT-HAV,
  274 HAV-HAY, 275 HAY-HEM, 299 HUR-IDO, 300 IDO-INV, 301 INV-ISL. (On some pages `heads2.py`
  comes out blank; `tops.py` shows the head.)
- **`runs_on_to` / `runs_on_from`** (metres) on a street record say how far the street runs past
  the map's edge to its printed end, so an incomplete side can still be laid out (Percy street).
- **A hotel printed like a licensed house** (sign in italics, then the keeper) but absent from the
  transcribed pub list is recorded as `kind: hotel` with a note, and is not added as a pub: Swiss
  hotel, Crown hotel, Horse Shoe hotel, Bedford Head hotel, Stone's hotel.
- Pages found on the night of 2 December (PDF): New Oxford street 401 col 3 to 402 col 2; Museum
  street 392 cols 1-2; Great Russell street 246 col 5 to 247 col 3; Oxford street 426-429;
  running heads 389 MOR, 390 MOR-MOU, 391 MOU-MUR, 392 MUR-NAS, 393 NAV-NET, 394 NET-NEW,
  396-404 NEW, 424 ORC-ORS, 426 OVI-OXF, 428 OXFORD STREET, 430 PAD-PAL.

Still to read inside the map, Soho and the west: Little Pulteney street, Peter street (PDF 442
col 5), Edward street, Broad street (Golden square) and Great Pulteney street as far as the edge,
Archer street, Rupert court, Church street (Soho), Moor street, Manette street, Soho square (PDF
518), Carlisle street, Sutton street, Lexington street, Oxendon street, Whitcomb street again,
Jermyn street (east end), Norris street, Orange street, Suffolk street. North: Kingsway (PDF
322-323), Coptic street, Bury street, Bloomsbury street, Little Russell street, Dyott street,
Stephen street, Hanway street, Red Lion street (PDF 472), Southampton row (south end), the rest
of Newman street. Every pub in the pack has now been found on a page; these streets are owed for
their shops, and for the 33 pubs of other districts still waiting at the edge. The WC2 list above
still stands.
