# Check of door positions, 1 December 2026

The bar was: a sample of 30 premises, each within 25 metres of its true door.
**The bar is not met: 20 of 30 are within 25 metres.**

## How the check was made

- The premises were shuffled with a fixed seed (1927), leaving out the ways out
  of the district and the placeholders, and taken in that order.
- Each was looked up in Google Places, a separate source from the map the
  positions came from. A premises with a street number was looked up by its
  address; others by the place itself where it still stands.
- Five could not be checked and were passed over, so the sample is the first
  30 that could be. The reference points are not kept in the repo, only the distances.
- The check was made once, before any change in response to it. One change was
  then tried (using a building's mapped entrance as its door), made the result
  slightly worse, and was taken out again. The figures below are the first, blind result.

## Result by method

| How the door was placed | Within 25 m | Distances |
|---|---|---|
| house number | 7 of 7 | 1, 2, 2, 7, 9, 10, 11 m |
| same place today | 12 of 15 | 1, 2, 2, 2, 3, 3, 3, 6, 8, 10, 11, 13, 32, 43, 43 m |
| same site today | 0 of 1 | 42 m |
| hand estimate, on its street | 1 of 7 | 16, 50, 61, 81, 119, 137, 162 m |

What this shows:

- **House numbers work.** All seven were within 11 metres.
- **A surviving place of the same name works for ordinary buildings.** Twelve of
  fifteen were within 13 metres. The three misses, and the one "same site", are
  all very large buildings (the National Gallery, Piccadilly Circus station, the
  Trocadero, Grand Buildings), where the two sources mark different parts of the
  same building 32 to 43 metres apart. That is a weakness of the test as much as
  of the position: "the door" of the National Gallery is not one point.
- **Doors placed from memory are wrong.** Six of seven were 50 to 162 metres out.
  Putting them on the right street did not rescue them. 64 premises are still
  placed this way; they are listed in `docs/verification_queue.md`.
- **Not tested:** no premises placed beside a numbered neighbour (23 of them) or
  between two numbered neighbours (2) fell in the sample.

## Every premises in the sample

| # in the shuffle | Premises | How it was placed | Distance | Looked up |
|---|---|---|---|---|
| 1 | Henekeys | house number | 2 m | the address |
| 2 | St Giles-in-the-Fields | same place today | 6 m | the church |
| 3 | Crown | same place today | 3 m | the pub, still trading |
| 4 | Marquis of Granby | hand estimate, on its street | 16 m | the pub, still trading |
| 8 | Horse & Groom | hand estimate, on its street | 162 m (over) | the address |
| 9 | Grand Hotel | same site today | 42 m (over) | Grand Buildings, on the hotel's site |
| 10 | Blackamoors Head | hand estimate, on its street | 50 m (over) | the address |
| 11 | White Horse | house number | 11 m | the address |
| 12 | Sun Tavern | same place today | 3 m | the pub, still trading |
| 13 | Nell Gwynne Tavern | same place today | 8 m | the pub, still trading |
| 14 | Covent Garden Underground Station | same place today | 13 m | the station |
| 16 | Trocadero Restaurant | same place today | 32 m (over) | the Trocadero building |
| 17 | Comedy Theatre | same place today | 2 m | the theatre, since renamed |
| 18 | British Broadcasting Corporation, Savoy Hill | hand estimate, on its street | 61 m (over) | the address |
| 19 | Sandringham Buildings | hand estimate, on its street | 81 m (over) | the flats, still standing |
| 20 | Coach & Horses | same place today | 1 m | the address |
| 21 | Piccadilly Circus Underground Station | same place today | 43 m (over) | the station |
| 22 | Griffin Tavern | house number | 1 m | the address |
| 23 | Savoy Hotel | same place today | 11 m | the hotel |
| 24 | Angel | same place today | 2 m | the address |
| 25 | Horse & Dolphin | hand estimate, on its street | 119 m (over) | the address |
| 26 | Ye Olde Whyte Harte | same place today | 10 m | the address |
| 27 | National Gallery | same place today | 43 m (over) | the gallery |
| 28 | Crown & Anchor | same place today | 2 m | the pub, still trading |
| 29 | Bedford Head Hotel | house number | 9 m | the address |
| 30 | White Bear | house number | 7 m | the address |
| 32 | Aldwych Underground Station | hand estimate, on its street | 137 m (over) | the disused station |
| 33 | The Ivy | same place today | 3 m | the address |
| 34 | Crown Hotel | house number | 10 m | the address |
| 35 | Cranbourne | house number | 2 m | the address |

Passed over as impossible to check:

- No. 5, Oporto Stores, 44 Broad street: the street was renamed and renumbered; no sure address today.
- No. 6, White Horse, 2 Twining street: the street no longer exists.
- No. 7, Lyons Corner House, Coventry Street: no single address or surviving business to look up.
- No. 15, Foyles, Charing Cross Road: the shop has moved along the road since 1927.
- No. 31, Strand Underground Station: the 1927 station has no clear equivalent today.

## Evening of 1 December: after the street directory arrived

**This is not a blind test.** It is the same 30 doors, measured again after doors on nine
streets were placed from the printed 1927 directory (its side of the street and the cross
streets it marks either side). Result: **23 of 30 within 25 metres**, up from 20.

| Premises | Morning | Evening | Now placed by |
|---|---|---|---|
| Marquis of Granby, Chandos street | 16 m | 8 m | 1927 directory |
| Blackamoors Head, Whitcomb street | 50 m | 22 m | 1927 directory |
| Horse & Dolphin, St Martin's street | 119 m | 23 m | 1927 directory |
| Sandringham Buildings | 81 m | 17 m | 1927 directory |
| Aldwych Underground Station | 137 m | 36 m | 1927 directory |
| British Broadcasting Corporation, Savoy Hill | 61 m | 53 m | 1927 directory (no number printed; middle of the street) |
| Horse & Groom, Whetstone Park | 162 m | 162 m | still from memory: the directory cannot place it yet |

A separate check of the method, on doors it was not needed for: nine numbered doors on these
streets already have a position from the modern map (a mapped house number or the pub still
standing). The directory put them 7 to 29 metres from that position; eight of nine within 25
metres, middle value 14. For large buildings with no number (the Savoy, the Strand churches,
Charing Cross Station) it was 13 to 160 metres out, so it is weak for those.

A caution about the reference points: four of the morning's address look-ups (25 Whetstone Park,
8 Whitcomb Street, 105 Long Acre, 25 St Martin's Street) returned an address worked out by
interpolation, not a mapped building. Those four reference points are estimates themselves.

## The rule for very large buildings (Gus, 1 December)

A building more than 50 metres across has no single door, so it counts as correctly placed when
the reference point falls inside its outline on the map. Ordinary premises still need to be within
25 metres. Under this rule Grand Buildings (107 m across), the Trocadero (130 m) and the National
Gallery (196 m) pass, which makes the blind result **23 of 30** and the evening result **26 of 30**.
Still missing: the Horse & Groom in Whetstone Park (162 m), the BBC at Savoy Hill (53 m),
Piccadilly Circus station (43 m; underground, with no outline to test against) and Aldwych
station (36 m).

## What would meet the bar

1. The rest of the district's streets read from the directory (nine are done), and a second
   reading of each at high zoom.
2. A period map (the Ordnance Survey 25-inch sheets), for buildings that have gone.
3. A fresh blind sample once the streets are read, since this one has now been looked at twice.

# Second blind check of door positions, 3 December 2026

**The bar is still not met: 25 of 30 are within 25 metres** (23 of 30 in the first blind check on 1 December).
One of the five misses is, I believe, the reference's mistake and not the pack's (below); if so it is 26 of 30.

## How the check was made

- The positions are the ones committed at `ed39806`, before anything was looked up. Nothing was changed in
  response to the check.
- Every premises except the ways out and the placeholders was shuffled with a new fixed seed (1928) and taken in
  that order: 1,384 places, most of them now shops read from the directory, so this sample is mostly shops where the
  first was mostly pubs and landmarks.
- Each was looked up by its address in Google Places, which is a separate source from the map the positions came
  from. The reference points are not kept in the repo, only the distances.
- Eight were passed over, for reasons fixed before the distances were worked out: a street whose numbers today are
  not 1927's (3), a second business at an address already in the sample (2), a lookup that returned the street's own
  point twice over instead of an address (2), and a hospital that has since moved (1). The sample is the first 30
  that could be checked.
- Three of the 30 reference points are marked "interpolated": Google had no building for that number and placed it
  by its position in the run of numbers. They are counted, and they are two of the five misses.

## Result by method

| How the door was placed | Within 25 m | Distances |
|---|---|---|
| 1927 directory | 18 of 23 | 1, 2, 3, 3, 3, 5, 6, 7, 7, 7, 8, 10, 11, 13, 18, 18, 22, 23, 27, 32, 32, 116, 412 m |
| house number | 5 of 5 | 1, 1, 2, 2, 21 m |
| same place today | 2 of 2 | 1, 24 m |

## The five misses

- **Bath House, 96 Dean street: 412 m. I believe the reference is wrong here.** Google Places puts "The Bath
  House, 96 Dean St" at the Shaftesbury avenue end of the street. The 1927 page prints no. 96 on the west side
  between Diadem court and the Oxford street end, and today's map has no. 90 Dean Street at that end too. Dean
  street is numbered up one side and back down the other, so the nineties are at the Oxford street end. Inference,
  from two sources that agree against the third.
- **Excelsior, 153 Charing Cross road: 116 m**, against an interpolated point. The page prints it on the west side
  after George yard, near the Oxford street end; Google's interpolated no. 153 is a hundred metres further south.
  Unsure which is right. The street has been rebuilt at that end.
- **Enterprise, 96 Long acre: 32 m**, against an interpolated point.
- **A. H. Burt, confectioner, 103 New Oxford street: 32 m.** Today no. 103 is Centre Point, and the reference is the
  middle of that building.
- **Isaacs Sam Ltd, 306 High Holborn: 27 m.** A modern block; today's map also has its no. 306 28 m from the page's.

## What this shows

- The printed page places an ordinary numbered shop well: 18 of the 23 doors placed from it were within 25 metres,
  and 14 within 13 metres.
- The misses are at rebuilt places (Centre Point, the north end of Charing Cross road, modern blocks on High
  Holborn), where a 1927 number and today's number are no longer the same door, and one is a bad reference point.
- A sample of 30 from 1,384 is small. The larger comparison the placer prints on every run, against every door
  today's map can also place, had 678 of 792 within 25 metres (86 in 100) at this commit, which is about the same rate.
- The first check's failures were all doors placed from memory. None was drawn this time (26 remain, 7 of them ways
  out), so this check says nothing new about them.

| # | Premises | Address | How it was placed | Distance | Looked up |
|---|---|---|---|---|---|
| 1 | H. Bresdoff, hairdresser | 62 New Oxford street | 1927 directory | 18 m | the address; an interpolated point |
| 3 | Isaacs Sam Ltd | 306 High Holborn | 1927 directory | 27 m ✗ | the address |
| 4 | Mrs N. Larsky, cafe | 3 Wardour street | 1927 directory | 7 m | the address |
| 6 | William Ernest Pryor, hairdresser | 234 High Holborn | 1927 directory | 7 m | the address |
| 8 | Miss Doris Browne, hairdresser | 1 New street | 1927 directory | 13 m | the address, on New Row |
| 10 | Welsh Harp | 47 Chandos Place WC2 | house number | 2 m | the pub, still trading |
| 11 | Northumberland | 10 & 11 Northumberland Street, Strand WC2 | house number | 1 m | the address |
| 12 | Hewett Saml. Ltd, fruit salesman | 43 Floral street | 1927 directory | 8 m | the address |
| 13 | Bath House | 96 Dean street, Soho W1 | 1927 directory | 412 m ✗ | the address |
| 14 | Read B. Ltd, fruit merchant | 46 & 47 Floral street | 1927 directory | 23 m | the address |
| 16 | Excelsior | 153 Charing Cross road WC2 | 1927 directory | 116 m ✗ | the address; an interpolated point |
| 17 | Cooper Hy. & Co. Ltd, chemist | 24 Greek street | 1927 directory | 11 m | the address (23-24) |
| 20 | Megrditch Nestelan, hairdresser | 12 New street | 1927 directory | 3 m | the address, on New Row |
| 21 | Sudbury Dairy Co | 74 Wardour street | 1927 directory | 3 m | the address |
| 22 | London Pavilion | Piccadilly Circus | same place today | 24 m | the building |
| 23 | Pritchard R. & J. Ltd | 79 & 81 Oxford street | 1927 directory | 2 m | the address |
| 24 | John Collard Milton, hairdresser | 11 Wardour street | 1927 directory | 18 m | the address |
| 25 | W. Hairsine, chemist | 52 Wardour street | 1927 directory | 1 m | the address |
| 26 | Coach & Horses | 42 Wellington street, Strand WC2 | same place today | 1 m | the address |
| 27 | Royal Connaught | 262 High Holborn WC1 | house number | 21 m | the address |
| 28 | Mash & Austin Ltd, fruiterer | 7 Garrick street | house number | 1 m | the address |
| 29 | Lawrence & Co., tailor | 11 Great Russell street | 1927 directory | 7 m | the address |
| 30 | Francesco Venosi, hairdresser | 33 Old Compton street | 1927 directory | 6 m | the address |
| 31 | Enterprise | 96 Long Acre WC2 | 1927 directory | 32 m ✗ | the address; an interpolated point |
| 32 | Alberto Morelli, refreshment rooms | 21 Wellington street | 1927 directory | 22 m | the address |
| 33 | Albert Henry Burt, confectioner | 103 New Oxford street | 1927 directory | 32 m ✗ | the address (Centre Point) |
| 35 | Armand Jack Pennarts, tailor | 29 Old Compton street | 1927 directory | 10 m | the address |
| 36 | Cranbourne | 1 Upper St Martin's lane WC2 | house number | 2 m | the address |
| 37 | Dovey, Ripley & Co., ironmonger | 14 Endell street | 1927 directory | 5 m | the address |
| 38 | Lafleur J. R. & Son Ltd, musical instrument dealer | 147 Wardour street | 1927 directory | 3 m | the address |

Passed over, in the order drawn:

- No. 2, G. R. M. Costantini, tailor: Rupert street: today's numbers are not 1927's.
- No. 5, Mrs Elise Kemp, hairdresser: same address as no. 3.
- No. 7, Andrews Charles & Bros. Ltd, outfitter: 303 High Holborn: Google returned the street's own point, not an address.
- No. 9, Max Müller, hairdresser: same address as no. 7.
- No. 15, Thomas Reading, grocer: Little Earl street: today's numbers are not 1927's.
- No. 18, Boots Cash Chemists (Southern) Ltd: 82 High Holborn: Google returned the street's own point, not an address.
- No. 19, Fabrizio Ruocco, confectioner: Broad street: renamed and renumbered.
- No. 34, Charing Cross Hospital: Charing Cross Hospital has moved; the lookup found the new one.
