# Gus's dashboard (ledger job 24)

Gus, 13 December 2026: "Create a dashboard where i can see all the stuff i need to see regarding the simulation and
link it to the various chats so i can action and view things in a more user friendly way. Stylise the dashboard so it
fits with the 1927 theme".

## What it is

One page, published as Gus's own private artifact: **"Living Worlds dashboard"**, slug `5924532a-a852-4dca-9c09-eaae1ce811c0`, at https://claude.ai/artifact/C1SdyDbV8GsLcSQVUd3Jwq (it is private to him
until he shares it; nobody else can open it). It is built by `tools/dashboard.py`
from the template `viewer/dashboard.html`. Gus, 13 December: "go with A, you should take inspiration from te london
underground posters of the time as well as from newpapers of the time. This dashboard should make me feel like im
picking something up from 1927 but still have the functionality i need"; and "You could also look at Mi5 or Mi6 case
files as they have a unique and appropriate feel to them".

So the page is a buff personal file on 1927 Gus: typed sheets, a minute sheet, a docket slip for each thing that
waits for him, his days pasted in as press cuttings, and tonight's two runs on posters in the Underground's manner.
What each part rests on (looked up on 13 December; marked ✦ where a source says so):

- ✦ The posters' lettering is Edward Johnston's Underground lettering of 1916, in **Metropolitan Line** (SIL Open Font
  Licence), a 2026 revision of Railway Sans, which Justin Howes digitised in 1994 from Johnston's own proofs and Greg
  Fleming published in 2012 (`github.com/googlefonts/railway-sans`). The tool fetches it into a cache outside the repo
  and inlines it; it is never committed.
- ✦ Flat colour and a few lines of lettering, after the Underground's posters of 1927 in the London Transport Museum's
  catalogue: Alfred Leete's *The lure of the Underground* (catalogued as yellow), Charles Shepard's *Trains every three
  minutes*, Mary Adshead's *London's Underground presents London's season* (pink and brown). The images were not
  looked at, so the shades are chosen by eye.
- ✦ The cuttings are set in **Old Standard TT**, which reproduces "the most common lettertype of the early 20th
  century" (its own description). ✦ A popular daily cost one penny (Interwar London). The paper's name is invented.
- ✦ The file follows what is recorded of the registry's personal files: one file per subject, holding the reports on
  him "including press clippings in which the suspect's name appeared", on a cover with room for notes and minutes
  (a Cambridge dissertation on MI5's interwar files), and minutes signed with initials and a date such as "10.8.45"
  (The National Archives' blog, KV 2/97). No real office's name or crest is used: the page must not pass for a real
  organisation's document.
- The typewriter face (**Special Elite**) copies two typewriters (the Smith Corona Special Elite and the Remington
  Noiseless), whose dates I have not checked; the paper colours and the clock are chosen by eye. A blackletter title was tried and left out: the free
  one is a German Fraktur of 1910, not the English letter British papers used.

| Section | What it shows | Live or as built |
|---|---|---|
| Tonight | Today's cutting (the last day saved), and the nightly run and the judge: on or paused, next run, last run with a link to its chat, model; buttons to run it now (pressed twice), pause or switch on, and a link to its settings page | Live: the page asks Gus's Claude Code Remote connector (`list_triggers`, `fire_trigger`, `update_trigger`) |
| For decision | Section 1 of `docs/FOR_GUS.md`: each item's head and its first sentences, with buttons to read it in full, copy the start of a reply, and open the Living Worlds chat | As built |
| His days | Each saved day: date, his purse at the end, the mind's calls and cost, Gus's own marks from the feedback loop, and what was genuine (✦) with what says so; links to the diary and the account on GitHub | As built |
| The work | The ledger's jobs by state | As built |
| The examiner | The judge's latest report's holds and slips, its guess at Gus's remark, a link to the report | As built |
| Minutes | Every chat the ledger's hand-overs name with a link, newest first, with the last thing it wrote | As built |

**What it never shows:** the words of his diary or his account, his thoughts, `mind.md`, or the words of his feedback.
The store is private ("his thoughts and diary can name his family", `tools/nightly.py`); the page takes figures and
the genuine places and people (which are the public pack's) from it, and links to the rest. The page itself is never
written into this repo: the tool refuses a path inside it, because it holds figures from the private store (trap 55).

## Bringing it up to date ("Refresh the dashboard")

Any chat with both repos side by side and the artifact tools:

1. `python tools/dashboard.py ../living-worlds-gus SCRATCH/dashboard/index.html` (any folder outside this repo).
2. Publish that file over the artifact: `publish_files` with slug `5924532a-a852-4dca-9c09-eaae1ce811c0`, the live version as `base_version` (from
   `get_artifact`), and the file served as `index.html`. Its connector permission (Claude Code Remote:
   `list_triggers`, `fire_trigger`, `update_trigger`) is kept from one version to the next.
3. Tell Gus in one line that it is up to date, and give him the link.

If the chat has no artifact tools, say so to Gus; do not publish the page anywhere else.

## Checked and not checked

Checked on 13 December: the tool on the real store (two days) and on a stand-in store in the tests (it takes the
figures, none of the words, and refuses a path inside the repo); the page at 1280 pixels in light and 400 in dark, with
no script errors and no sideways scroll. Not checked: the live cards and their buttons from inside claude.ai (they
need Gus's connector, which only the page can ask for when he opens it); whether every Living Worlds chat has the
artifact tools.
