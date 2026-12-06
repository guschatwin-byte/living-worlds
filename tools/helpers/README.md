# Helper scripts

Small scripts written while building WC2. They were kept outside the repo until 3 December 2026 and
would have been lost with that chat's workspace; they are saved here so the next district does not
start by writing them again. They are working tools, not part of the engine, and no test covers them.

**Before using them in a new chat:** most have three folders written into them. Change these if yours differ.

- `/mnt/user-data/uploads/Dir_LND_1927_V1.pdf` the 1927 directory (must be uploaded to the chat again)
- `/home/claude/cache/dir1927` page images of the directory (never in the repo)
- `/home/claude/cache/osm` saved OpenStreetMap tiles (never in the repo)

Run the ones that load the pack from the repo root (`python tools/helpers/lay.py "King street"`).

## Reading the printed directory (pages are viewed as pictures; no text is copied out)

| Script | What it does |
|---|---|
| `headers.py PDF OUT FIRST LAST` | Contact sheets of every page's running head, to find which page a street is on. Do this once for the whole volume. |
| `heads.py`, `heads2.py`, `tops.py` | Stack the running heads (or the top strip) of a few pages, to pin down where a street starts. `heads2.py` comes out blank on some pages; then use `tops.py`. |
| `lo.sh PAGE...` | Render pages at 95 dpi for the layout: columns, sides, cross streets. Not good enough for names or numbers. |
| `cols.py OUT.png PAGE:c1-c2[:y0-y1]` | Put columns of low-zoom pages side by side. |
| `zoom.py PAGE col,y0,y1[,ncols]` | The main reading tool: a column region at 250 dpi. `ZDPI=420` for a doubtful letter or digit. A position judged from the low-zoom page is 2 to 6% of the page height too high: aim lower. |
| `page.sh`, `crop.sh` | Earlier, simpler versions of the two above. |

## Checking the street records and the placing

| Script | What it does |
|---|---|
| `lay.py STREET... [--debug]` | Shows where the code finds each cross street along a recorded street. Run it on every street as soon as it is recorded. |
| `sidecheck.py` | Flags a side whose compass label runs along its street (the High street, St Giles, mistake). A test now does this too. |
| `along.py STREET XC.csv [--list]` | For doors that both the page and today's map can place: how far apart they are along the street. Shows renumbering. `XC.csv` is written by `place_premises.py --cross-check`. |
| `pathdiff.py` | Compares every street's line on two versions of the network. Run it after any change to how lines are traced. |
| `mouths_probe.py` | Counts printed corners that match a court today's map has but the network leaves out. |
| `covered.py` | An early count of streets with something on them. Replaced by `tools/coverage.py`. |

## Fetching

| Script | What it does |
|---|---|
| `fetch_osm.py CACHE` | Early version of `tools/osm.py --fetch`. Kept for reference. |
| `osmload.py` | Loads saved tiles for the explorers above. |
| `crawl1927.py CACHE`, `parse1927.py CACHE [district]` | Saves and reads pubwiki's transcription of the 1927 public-house list (all London, 40 pages). `tools/audit_pubs.py` is the kept version. |
| `fetch_goad.sh VOLUME OUTDIR` | Fetches Goad insurance plan sheets from Wikimedia Commons at 1,920 points wide, one every four seconds, from a list of titles in `OUTDIR/_titles.txt`. The 34 MB originals and the search API both refuse the workspace. Get the titles from the ordinary search page: `curl -A "$UA" "https://commons.wikimedia.org/w/index.php?search=%22Insurance+Plan+of+London+Vol.+IX%3B%22&title=Special:MediaSearch&type=image&limit=100" \| grep -o "File:Insurance Plan of London Vol\. IX;[^\"&]*" \| sed 's/^File://' \| sort -u`. |
| `goadcrop.py SHEET x0,y0,x1,y1 OUT.png [scale]` | Cuts and enlarges a piece of a Goad sheet for reading by eye. |

## Keeping the status page

| Script | What it does |
|---|---|
| `status_edit.py EDITS.py` | Replaces whole lines or exact phrases of `docs/STATUS.md`, and refuses if a phrase is not found exactly once. Safer than editing a 50 KB page by hand. |

## Measuring a run (the figures the status page quotes)

Brought into the repo on 6 December 2026: until then they lived in one chat's workspace, and two figures on the
status page had gone stale unnoticed. They need nothing but the repo. Each prints plain lines; run them before
and after any change to who people are, where they live or how they behave, and read the differences.

| Script | What it measures |
|---|---|
| `measure_character.py` | Thirty days: pub evenings by leaning and by day, lateness and its causes, rises, savings, loans, households kept or short, who sleeps through. |
| `measure_promises.py` | Thirty days: standing evenings, arrangements made, kept and broken and why, by steadiness; regard. |
| `measure_day_one.py` | Saturday 1 January: the most eating in one place at once, open shops and pubs with nobody at work, theatre audiences, who is late and where they work, households by kind, and who lodges in a house licensed for one sex. |

