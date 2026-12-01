# Audit of the 1927 pub list for WC2

Done 1 December 2026. The bar was: two independent readings agree on every WC2
pub, and the letter D and letter P pages are complete. **The bar is met.**

## What was compared

| Reading | How it was made | Result |
|---|---|---|
| First, 30 November | An AI page reader went through the transcription page by page | 105 pubs. Could not reach the continuation pages for D and P. |
| Second, 1 December | A plain parser (`tools/audit_pubs.py`) over all 40 saved pages, following every continuation link | 113 pubs |
| Cross-check, 1 December | The AI page reader was pointed at the six pages holding the eight new finds | Agrees with the parser on all eight |

The source is pubwiki.co.uk's transcription of the public-house section of the
Post Office London Directory for 1927. The parser saw 3,235 entries with a
postal district across the whole of London, of which 113 fall in WC2.

## What the audit found

- **99 pubs agree exactly** between the two readings.
- **2 more agree** but list several addresses in one entry, so the parser needed
  a second rule to see them: the Falcon (Lisle Street, and a second house in W1)
  and Henekeys (a firm with several houses; only 354 Strand is in WC2).
- **4 differ only in spelling.** The first reading had quietly tidied slips in
  the transcription. The pack keeps the corrected form and now also records
  what the transcription says:

  | Pack | Transcription |
  |---|---|
  | Cranbourne | Cranbourne (The) |
  | George IV, Portugal street | Porlugal street |
  | Lamb & Flag, 33 Rose street | Rose sttreet |
  | Market House, 9 Russell street | Russel street |

- **5 pubs were on the page tails the first reading could not reach:**
  Duncannon (3 Duncannon street), Porcupine (48 Charing Cross road), Prince of
  Wales (154 Drury Lane), Princes Head (2 Buckingham street), Princess of Wales
  (24 Villiers street).
- **3 pubs had lost their district number in the transcription** ("WC" with no
  figure), so a search for "WC2" could never find them: Enterprise (96 Long
  Acre), Lemon Tree (4 Bedfordbury), Irish House (395 Strand). All three streets
  lie in WC2. **The "2" is supplied by us, not by the source**, and each record
  says so.

Total: 105 + 5 + 3 = 113.

## What this does and does not show

- **Shown:** the pack matches the transcription, pub for pub.
- **Not shown:** that the transcription matches the printed directory. It has
  at least seven slips in WC2 alone (four spellings, three missing district
  numbers), so there may be others, including omissions, that no reading of the
  transcription can catch.
- **Not found under these names:** the Coal Hole (Strand), the Devereux
  (Devereux Court), the Ship & Shovell (Craven Passage), the Round House
  (Garrick Street). From general knowledge, unverified, these houses stood in
  1927. They may be listed under another name or another trade, or be missing
  from the transcription. Two other apparent absences are probably present
  under period names, going by today's addresses (again general knowledge):
  the White Hart in Drury Lane as "Ye Olde Whyte Harte", and 354 Strand, today
  the Lyceum Tavern, as Henekeys.
- **Positions are still estimates.** Each new pub is pinned to the nearest of
  the 53 hand-placed junctions, like the other 105.

## Run it again

    python tools/audit_pubs.py /path/to/saved/pages --fetch

The saved pages are kept outside the repo. Licensee names are dropped while
parsing and appear nowhere in the repo or its reports.

## What the printed street pages added (night of 1 December 2026)

The audit above compares two readings of the same transcription, so it cannot catch a slip the
transcription itself made. Reading the printed 1927 street directory does. `python tools/confirm.py`
looks each pub up on the street pages read so far and writes `packs/wc2_1927/seen_in_print.csv`.

After 21 streets: 45 of the pack's pubs found on the printed page, sign and number agreeing for 44
(the forty-fifth, 264 Strand, is printed as Carrs' Restaurant under the same owner). 15 of the 45
were read at high zoom; the other 30 wait for a second reading.

Three things the page changed, each read at high zoom (250 dpi or more):

| Printed page | Transcription | What was done |
|---|---|---|
| p.683, Whetstone park: "25 Horse & Groom, Hugh Algernon Dowding" | "Horse & Groom, Mrs Mary Eklizh Garrod, 25 Whetstone park WC2" | Licensee changed to Hugh Algernon Dowding. The transcription's version is kept beside it. |
| p.683, Whitcomb street, east side, between St Martin's street and Orange street: "22 Horse & Groom, Mrs. E. Mry. Garrod" | No such house | Pub added (114 in all), sourced to the street directory. My inference: the transcription ran two neighbouring Horse & Groom lines together, keeping one house's address and the other's licensee. |
| p.156, Bow street: "37 Globe tavern, Benjamin Foley" | "Globe Tavern, Benjamin Roley, 37 Bow street WC2" | Licensee changed to Benjamin Foley. Read twice, at 250 and 420 dpi; the first letter reads as F both times. |

Not settled: p.435 prints "81 & 82 Freemason's Arms, Levy & Franks Ltd"; the transcription has
Modern Inns & Taverns Ltd. Both are firms, so nobody in the simulation changes. The pack keeps the
transcription's version with a note.

One slip of my own was caught the same way: a low-zoom reading of p.582 had "Knewland Bros" at the
Horse & Dolphin; at 420 dpi it is "Knowland Bros", as the transcription says.

What this means for the other 69 pubs: any sign that occurs more than once in London could have been
run together in the same way. Only the printed page settles it.

### Later the same night, after 38 streets

81 of 115 pubs found on the printed page; sign and number agree for 79; 49 read at high zoom.
Four more things the page settled, each at high zoom:

| Printed page | Transcription | What was done |
|---|---|---|
| p.648, Upper St Martin's lane, west side: "5 Prince Albert, Henry & Reginald Levy" | The same house and licensees, but under postal district EC2 | Pub added (115 in all). The WC2 filter had never seen it. A scan of the whole transcription for this district's street names found no other such case on a street with a distinctive name. |
| p.661, Villiers street: "31 Griffin tavern, Knowland Bros" | "Kuowland Brothers" | Spelling corrected. |
| p.201, Charing Cross road: "119 Rose & Crown, John Battista Pecorini" | "Peccorini", at 119A | Surname corrected; the number is left as the transcription has it, with a note. |
| p.427, Little Essex street: "5 Ye Olde Cheshire Cheese, Alfred Edwin Murrell & Mrs. Martha Mary Nicholson" | "Alfred Edwin Murrell & William Henry Queen" | Not settled. Murrell, common to both, keeps the house in the simulation. |

On the page but not in the pack: the Bodega, 2 Bedford street, and four houses on the stretch of
Shaftesbury avenue that the page puts in postal district W.1 (Irish House at 8, George & Dragon at
64, Shaftesbury Tavern at 93, Cock tavern at 134). The transcription has those four, correctly,
under W1. Whether they belong in the district is Gus's decision.

### Pubs inside the map but outside WC2 (1 December, late)

Gus decided that a pub located within the current map goes in, whatever its postal district.
`python tools/map_pubs.py` reads every entry of the transcription filed under W1, WC1, SW1 or EC4
whose street is on the map (136 entries), sets aside those whose printed locality puts them
elsewhere in London (14, such as "King street, St James'"), and asks whether today's map or the
printed directory can place each one. 59 are placed, and inside the map: they are now in the pack,
173 pubs in all. 62 are on streets the map covers but cannot yet be placed, so nothing shows
whether they stand inside it. `packs/wc2_1927/pubs_other_districts.csv` records every candidate.

What stands behind the 59: one mechanical reading of the transcription (the same plain parser the
audit uses), not two. Four of them (Irish House, George & Dragon, Shaftesbury Tavern, Cock tavern,
all Shaftesbury avenue) were also read on the printed page at high zoom and agree. The other 55
have not been seen in print. Their positions come from a place of the same name on today's map
(23) or today's house number (32), each of which assumes nothing has moved or been renumbered.

One house was being counted twice: the White Bear, listed at 30 Lisle street and at 28 Little
Newport street under the same licensees. The printed pages put it at the corner where the two
streets meet, so it is now one house with two addresses. That is an inference.
