# January 1927, day by day (ledger job 57)

Gus, 20 December 2026: "build 1, 2 & 3", and of racing: "he wouldnt be betting on horses as he knows nothing about
that". So the daily record has the weather, the news and the football, and no racing.

## What is in the pack (`packs/wc2_1927/spine.yaml`, 62 lines, each with its source and grade)

| What | How many | From | How good |
|---|---|---|---|
| Highest and lowest temperature, 31 December to 31 January | 32 days | The Met Office's Central England series, daily | Official figures, but for central England, not London; temperature only. No rain, fog or wind. |
| What London's papers carried | 23 items on 18 days | Two Wikipedia pages (January 1927; 1927 in the United Kingdom), a Commons written answer of 2 March 1927, two New Zealand papers of the day printing cables | Secondary. Every item read once through a page reader. **No London daily has been read for itself**, so which morning London had each item is my guess (the day after it happened, unless its note says otherwise). Of January's 26 days with a paper, nine have no news item at all. |
| Football results | 7 days' papers: the First Division and London clubs on 1, 15 and 22 January; the Cup's third round (8th), its replays (12th, 17th) and fourth round (29th) | A results site, day by day; Wikipedia's page for that season's Cup | Read once. One third-round tie is missing (31 of 32). |

The words of each news item are mine, made from the facts the source gives; where I had added a detail the source
did not hold (a rank, a ground, "his wife"), I took it out again before saving. Real public figures in the news
do only what the record says (standing rule 2).

## What anyone in the world can know of it (`lw/spine.py`)

- **The weather:** a few plain words for today ("a hard frost overnight; raw and cold"), shown to a mind as
  `weather`. Never the figures, and never tomorrow's. The words and their thresholds are mine (`spine.feel`).
  Nobody's behaviour changes with the weather yet.
- **The paper:** a paper bought that day (a penny) now carries that morning's news and football as well as who is
  advertising for a hand. It is in the log (`bought_paper`), so his diary can speak of it, and under his diary one
  line marks it genuine. Yesterday's paper is gone; nobody is told the news who did not buy one.

## Not here

The wireless programmes; rain and fog; anything that happened inside the district (the "Local life from the
papers" loop); February onwards; the missing Cup tie; a second reading of every line. Racing is left out on purpose.
