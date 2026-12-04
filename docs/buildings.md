# Buildings: storeys and floors by research and a rule of thumb

4 December 2026. Gus's steer that night: for the multi-storey question, research what the buildings were
like and apply a rule of thumb, in place of reading Goad's plan house by house. This page has what the
research found, the rule, what it gave, how it fared against the houses that have been read, and where it
is weak. The tool is `tools/buildings.py`; its figures are in `packs/wc2_1927/consts.yaml` under `building.`.

**Nothing here is a record of 1927.** Every storey count and floor carries a grade: `approximate` where it
is Goad's drawing of 1888-89, `unverified` where it is the rule.

## What the research found

| Finding | Source | How it was read |
|---|---|---|
| Shaftesbury Avenue and Charing Cross Road were opened in 1886-7. Most buildings on them were four to six storeys; Trentishoe Mansions had six and one block seven. Shops had the ground floors, with mostly offices, flats or residential chambers above. | Survey of London, vols 33-34, [Shaftesbury Avenue and Charing Cross Road](https://www.british-history.ac.uk/survey-london/vols33-4/pp296-312) | A summary of the chapter made for me on 4 December, not the full text |
| Sandringham Buildings (1883-4), put up for people displaced by the new streets, had four storeys of flats above shops and were meant for about 900 people. | The same chapter | The same |
| Many of Soho's old houses were narrow, single-fronted houses of the 18th century. As the population fell and the houses aged, many were turned into tenements; by the late 19th century people worked there in shops, eating-houses, warehouses and small factories; tailors came from the 1890s. The chapter does not say which floor held what. | Survey of London, vols 33-34, [General Introduction](https://www.british-history.ac.uk/survey-london/vols33-4/pp1-19) | The same |
| The parish of St Anne had about 1,300 to 1,400 inhabited houses and 17,335 people in 1851, which is 12 or 13 to a house (the summary's arithmetic, not the chapter's). 12,317 people in 1891. | The same chapter | The same |
| No building in London might be put up higher than 80 feet, not counting two storeys in the roof, without the County Council's leave (London Building Act 1894). | [Hansard, 9 November 1920](https://api.parliament.uk/historic-hansard/commons/1920/nov/09/high-buildings-kingsway); a [paper of the Construction History Society](https://www.arct.cam.ac.uk/system/files/documents/chs-vol.12-pp.83-to-99.pdf) quotes the sentence of the Act | Search results |
| 66 houses drawn by Goad in 1888-89: 37 on King street, Covent Garden, and 29 in Soho. Every one has more than two storeys; they run from 2½ to 5½ and the middle value is 4. | `packs/wc2_1927/goad_1888.csv` | Read by eye on 3 December |

**Not found, and not filled from memory:** how tall the buildings of the Strand, Oxford street, High Holborn,
Kingsway or Regent Street were in 1927; how many houses still had the shopkeeper living above; anything that
names the floor a business was on.

## The rule

**How many storeys a house had**, first that applies:

1. Goad's plan has been read for the house: that figure, graded `approximate`.
2. The house is on Shaftesbury avenue or Charing Cross road: 5, the middle of "four to six", graded `approximate`.
3. Three or more houses have been read on the same street: the middle value of those, graded `unverified`.
4. Otherwise the middle value of all the houses read, graded `unverified`.

The rule is for shops, eating places and public houses with a house number. A theatre, station, church,
office or hotel gets nothing.

**Which floor.** `tools/floors.py` has already said street level or upstairs (`docs/floors.md`). The upstairs
places of a house now take the first floor upward, in the order of the likeliest shop front, so the trade
likeliest to want callers is lowest. A photographer goes to the top floor, for the light. That order is my
judgement.

**What else was above.** Goad's own note where there is one ("D. over", "Offs. over"). Otherwise, on the two
streets of 1886-7, "offices, flats or chambers"; in a public house, "the house's own rooms"; everywhere else,
"rooms let as lodgings, or workrooms". The last is my reading of what the Survey of London says of Soho,
stretched over every older street in the district. It is a label. Nobody lives or works on those floors yet:
that waits for the households work.

## What it gave

| | |
|---|---|
| Shops, eating places and pubs with a house number | 1,335 |
| Storeys read on Goad's plan | 78 |
| Storeys from the Survey of London's figure for the two new streets | 21 |
| Storeys from the middle of the houses read on the same street | 123 |
| Storeys from the middle of all the houses read | 1,113 |
| Places at 4 storeys | 1,293 |
| Upstairs places: first floor, second floor, third floor | 65, 7, 7 |

## How the rule fared

Each of the 66 houses read on Goad was set aside in turn and the rule asked what it would have said:

- **55 of 66 within half a storey; 59 of 66 within one storey.**
- Furthest out: 41 and 42 King street, the drapers at the Covent Garden corner, 5½ storeys against the rule's 4.

A test holds this at better than three in four within half a storey.

## Where it is weak

1. **It says "four storeys" almost everywhere.** 1,293 of 1,335 places. That is honest about what we know, and
   it is why the test looks good: the houses read are nearly all four storeys. It is a flat answer, not a
   portrait of each street.
2. **It has only been tested where it was built:** Soho side streets and one Covent Garden street, as they
   stood in 1888-89. The Strand, Oxford street, High Holborn and New Oxford street are not in the sample. I would
   expect them to run taller, and more of them to have been rebuilt by 1927 (my inference, not checked).
   Reading twenty houses on those streets is the cheapest way to find out.
3. **Goad is 38 years early.** A house rebuilt between 1889 and 1927 is wrong here and nothing flags it.
4. **The two Survey of London chapters were read through a summary.** The figures agree with what I know of the
   two streets, but the page itself was not in front of me.
5. **"Rooms let as lodgings, or workrooms" is a guess at use,** and the same words stand over a Seven Dials
   dining room and a High Holborn outfitter.
6. **Kingsway, Aldwych and Regent Street,** rebuilt after 1900, are not in the rule at all because no street
   of theirs has been read yet. They will need a figure of their own; the 80-foot limit caps it.
