# Floors: a rule of thumb, checked against Goad's plan of 1888-89

3 December 2026. Gus asked whether every building was only its ground floor. It was: where the 1927 directory
prints a tailor and a tobacconist at one number, both stood side by side at the kerb. He agreed that morning to
give every place a floor by a rule of thumb now, marked as a guess, and to check it against Goad's fire insurance
plans. This page says what the rule is, what it did, and what the check found.

## The rule (`tools/floors.py`; my inference, not a record)

The directory almost never prints a floor, so the rule works house by house from what it does print, using every
entry written down at that number (offices and banks too, not only the places that are in the simulation).

1. A pub, an eating place, or a trade that needed a shop window (tobacconist, dairy, butcher, chemist, draper,
   confectioner, bootmaker and the like; also banks, post offices and cinemas) holds the ground floor.
2. A trade that often worked upstairs goes upstairs when it shares its house with one of those. The trades are the
   ten Gus was given that morning: tailor, costumier (and theatrical costumier), furrier, photographer, milliner,
   hairdresser, watchmaker, jeweller, embroiderer.
3. Where only those trades share a house, the one likeliest to keep a shop front stays at street level and the rest
   go upstairs. The order, likeliest first: hairdresser, jeweller, watchmaker, milliner, furrier, tailor, costumier,
   embroiderer, photographer (last because a studio wanted the light at the top of a house). Equal trades go by
   their order on the page.
4. One of those trades printed across three numbers or more is taken to have its own shop front.
5. Everything else keeps its own door at street level.

"Upstairs" says only that a place is not at street level: which floor is not known. Every floor is graded
`unverified` with the source `floor-rule-of-thumb`.

**A mistake in my own rule, found while checking it.** A range such as "2 to 18" was first read as every number from
2 to 18. On Wardour street, which has its even numbers on one side and its odd on the other, that put Stagg &
Russell's drapery (2 to 18, the east side) into nos. 3, 5 and 11 across the road, and sent the hairdressers at nos. 5
and 11 upstairs above a shop that was not in their house. A range between two even or two odd numbers on such a
street now means only that side's numbers. Across the district the change brought six places back to street level.
This is trap 6 of the build log again, in a new tool.

## What it did

| | |
|---|---|
| Shops and eating places read from the directory | 1,113 |
| Alone at their number: street level | 889 |
| Sharing a house, at street level (shop fronts, eating places, and the likeliest shop front among upstairs trades) | 145 |
| **Upstairs** | **79**, at 71 addresses |

Pubs, theatres, hotels, landmarks and placeholders are all at street level. Nothing in the engine's rules changes:
nobody goes shopping yet, so a shop's floor does not alter what anyone does. What changes is what can be seen. A mind
plugged into the slot is told when the place it is in, or a place nearby, is upstairs (`lw/brainslot.py`), and the
viewer says "Upstairs (a rule of thumb, not a record)" on such a place.

## The check against Goad

**What was read.** The 1888-89 sheets were fetched again into this workspace (54 pictures; outside the repo). At each
address read, the sheet gives the building's height in storeys and the sign for its ground floor; sometimes more. The
readings are in `packs/wc2_1927/goad_1888.csv`, sourced `goad-1888-89`. Two questions were asked of each:

- **Room:** did the building have enough floors above the ground for everyone the rule puts there? A half storey is
  counted as a floor (an attic: my inference).
- **A shop front:** did it have a shop, eating house, public house or bank at street level?

**29 of the 71 addresses were read, all in Soho:** Wardour street (16), Dean street (4), Gerrard street (3), Greek
street (2), Old Compton street (2), Frith street and Macclesfield street (1 each). Sheets 215, 219, 223-2, 224 and 226
of Volume IX (March 1889), each piece enlarged to about twice full size.

**Result.**

- **Room: all 29.** Every building was 3 to 4½ storeys. Only one is full to the top under the rule: 17 Frith street,
  four storeys, with three tailors upstairs over a wine merchant. No address failed.
- **A shop front: 24 of 29.** Five had none in 1888-89:

| Address | 1927 (directory) | 1888-89 (Goad) |
|---|---|---|
| 19 Gerrard street | tea rooms; two tailors | tenements, 4 storeys |
| 23 Gerrard street | hairdresser; costumier | tenements, 3½ storeys |
| 13 Macclesfield street | hairdresser; costumier | a dwelling, 4 storeys |
| 153 Wardour street | wireless supplies; photographer | a furniture warehouse across nos. 151 to 155, 4 storeys |
| 189 Wardour street | confectioner; tailor | offices, 4 storeys |

For each of the five, either the house had been given a shop front by 1927 (in my general knowledge common enough in
Soho, but not checked) or the rule is wrong there. The rule itself has been left as it is, and since the evening of 3 December the six businesses the rule has upstairs
at these five addresses are marked doubtful (next section). A furniture warehouse in the
period's usage could itself be a furniture shop (general knowledge, not checked).

**What a pass is worth.** Goad drew these buildings 38 years before January 1927. A pass says the rule is possible in
that building as it stood in 1889; it does not say the tailor was upstairs. The sheets name nobody above the ground
floor at any of the 29.

**Two more things the sheets showed.**

1. **Old Compton street was renumbered between 1889 and 1927.** The Swiss hotel is no. 21 on the sheet and no. 53 on
   the 1927 page; the sheet numbers its south side consecutively, the 1927 page in odd numbers. Its two readings were
   matched to 1927 numbers by counting houses from a corner (seven houses between Dean and Frith streets in both
   years). That is my inference, and each reading says so. The pack places Old Compton street's doors from the 1927
   page, so no door moves.
2. **Wardour, Gerrard, Dean and Macclesfield streets agree with the 1927 page** where they were read: Wardour street
   even on the east and odd on the west, both rising northward, with the same numbers at Lisle street, Gerrard
   street and Edward street; Gerrard street numbered westward along the north side and back along the south; a public
   house at 11 Macclesfield street in both years.

**Since then (4 December):** the 37 houses of King street read for the trial (`docs/goad_trial.md`) were entered in
`goad_1888.csv`, so 66 houses are read and 30 of the 71 addresses with someone upstairs are checked: 1 & 2 King
street, where the rule has a costumier above three fruit salesmen, had 5½ storeys and a shop. All 30 had room; the
same five lack a shop front. Storeys and floor numbers for every house are a separate rule: `docs/buildings.md`.

## What a failed check does (decided 3 December, 23:24)

Until that evening the check only reported. Gus then agreed to my suggestion that a failure should change something.

- **No room.** Where the building had fewer floors above the ground than the rule puts businesses there, the one
  likeliest to have had the shop front (the order in rule 3; equal trades by their order on the page) comes back to
  street level, one at a time, until the rest fit. Its record says why and quotes the Goad reading. **This has not
  yet happened anywhere:** all 29 buildings read had room.
- **No shop, eating house or pub at street level in 1888-89.** Nobody moves, because a shop front could be put into a
  house after 1889 (general knowledge, not checked). Everyone the rule has upstairs there is marked doubtful: six
  businesses at the five addresses in the table above. The mark is in the world database (`floor_doubt`) and on the
  viewer. A mind is not told, since a person in the street could not know it (standing rule 4); a test holds that.
- **A house Goad has not been read for** is left alone.

The mark does not say the business was at street level. It says the one piece of evidence we have does not support
the rule there. Two tests cover this (`tests/test_world.py`): one with made-up houses for each case, one on the pack.

## Not done

- **42 addresses with someone upstairs are not read**: High Holborn (9), New Oxford street (5), Oxford street (3), and
  one or two each on 21 smaller streets. High Holborn and New Oxford street are in Volume VIII.
- **The upstairs tenants who are not in the simulation.** Offices, agents, clubs and workshops were mostly not
  written down when the streets were read (trap 19), so the rule cannot use them and they have no place to be.
- **Homes over the shops.** "D. over" on a Goad sheet says a household lived above. That belongs with the households
  work.
- **Which floor.** The engine has no stairs and no first, second or third floor; "upstairs" is one word.
