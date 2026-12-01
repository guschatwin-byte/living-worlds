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
