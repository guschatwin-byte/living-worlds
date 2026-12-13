# Gus's dashboard (ledger job 24)

Gus, 13 December 2026: "Create a dashboard where i can see all the stuff i need to see regarding the simulation and
link it to the various chats so i can action and view things in a more user friendly way. Stylise the dashboard so it
fits with the 1927 theme".

## What it is

One page, published as Gus's own private artifact: **"Living Worlds dashboard"**, slug `SLUG` (it is private to him
until he shares it; nobody else can open it). It is built by `tools/dashboard.py` from the template
`viewer/dashboard.html`, in the style of a 1920s Art Deco transport poster: red, ink and paper, Jost (a face after
Futura, 1927) and a station clock that shows London time with a red hand at the next nightly run.

| Section | What it shows | Live or as built |
|---|---|---|
| Tonight | The nightly run and the judge: on or paused, next run, last run with a link to its chat, model; buttons to run it now (pressed twice), pause or switch on, and a link to its settings page | Live: the page asks Gus's Claude Code Remote connector (`list_triggers`, `fire_trigger`, `update_trigger`) |
| Waiting for you | Section 1 of `docs/FOR_GUS.md`: each item's head and its first sentences, with buttons to read it in full, copy the start of a reply, and open the Living Worlds chat | As built |
| His days | Each saved day: date, his purse at the end, the mind's calls and cost, Gus's own marks from the feedback loop, and what was genuine (✦) with what says so; links to the diary and the account on GitHub | As built |
| The work | The ledger's jobs by state | As built |
| The judge | Its latest report's holds and slips, its guess at Gus's remark, a link to the report | As built |
| The chats | Every chat the ledger's hand-overs name with a link, newest first, with the last thing it wrote | As built |

**What it never shows:** the words of his diary or his account, his thoughts, `mind.md`, or the words of his feedback.
The store is private ("his thoughts and diary can name his family", `tools/nightly.py`); the page takes figures and
the genuine places and people (which are the public pack's) from it, and links to the rest. The page itself is never
written into this repo: the tool refuses a path inside it, because it holds figures from the private store (trap 55).

## Bringing it up to date ("Refresh the dashboard")

Any chat with both repos side by side and the artifact tools:

1. `python tools/dashboard.py ../living-worlds-gus SCRATCH/dashboard/index.html` (any folder outside this repo).
2. Publish that file over the artifact: `publish_files` with slug `SLUG`, the live version as `base_version` (from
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
