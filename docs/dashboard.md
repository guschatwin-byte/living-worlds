# Gus's dashboard (ledger jobs 24, 26, 27, 29 and 30)

Gus, 13 December 2026: "Create a dashboard where i can see all the stuff i need to see regarding the simulation and
link it to the various chats"; then "go with A, you should take inspiration from te london underground posters of the
time as well as from newpapers of the time. This dashboard should make me feel like im picking something up from 1927
but still have the functionality i need"; "You could also look at Mi5 or Mi6 case files"; and, at 08:14: "all i see is
actionable or helps tell the story of whats going on in the simulation or how i can help ... i want to follow along
as its unfolding as if the story is presenting itself to me"; and, at 13:25: "Include a currency conversion so I understand how much
money he has at any one time and how much things are for him" (all his words: `docs/gus_feedback.md`).

## What it is

One page, published as Gus's own private artifact: **"Living Worlds dashboard"**, slug `5924532a-a852-4dca-9c09-eaae1ce811c0`, at https://claude.ai/artifact/C1SdyDbV8GsLcSQVUd3Jwq (it is private to him
until he shares it; nobody else can open it). It is built by `tools/dashboard.py` from the template
`viewer/dashboard.html`: 1927 Gus's personal file, as if Gus had picked it up in 1927 and were working out the world
around this other self. Nothing of the build is on it: no jobs, chats, costs, checks, rules or sources.

| Part | What it shows | Live or as built |
|---|---|---|
| The front | Night over the Strand (a photograph), the day, and in large words where he is and what he is doing as of the last step of his day ("Asleep at Bruce House."), with a Live mark; on a day not being lived, where he was last seen. Under it: what is in his pocket (with today's money), his last diary's day, and how alike the two are so far. No clock (Gus, 17 December) (job 61) | Live, from the page's own store (`calls/tally`), else as built |
| His calls | The moment he has stopped at and asks Gus about: a photograph for the kind of place, the moment in plain words, what is in his pocket, three ways to tap or his own words, and when he goes his own way if left; how often he would have done as Gus did (job 60). An answered call leaves the page (Gus, 27 December: "I don't need to see the earlier moments on the dashboard"; job 67) | Live, from the page's own store (`calls`, `replies`) |
| The slip: his questions | Each thing that waits for him, as a card of answers to tap (the suggested one marked "my pick"), a box for his own words with a Speak button, and "Send my answers to Claude". Only what is still open is shown: once a chat marks a question done it leaves the page, and with none open the slip is hidden (Gus, 17 December: "you dont need to display the settled answers, they're cluttering the app"). Without the store (outside claude.ai), the "In short" list of section 1 of `docs/FOR_GUS.md` and a link to his Living Worlds chat | Live, from the page's own store (below) |
| His diary | The latest day's entry in full, as it would be: on what he has to write on (a torn scrap in pencil, until he buys a notebook: then its ruled page), in his hand, every sum in it followed by about what it is in today's money in small red type ("≈£2.30"); under it what was genuine (✦) on typed slips, with what says so, then who he spoke to and what each does (✦ where
genuine; from the day written on 21 December, ledger job 20); "Was this you?", with a copied start for his Living Worlds chat and his marks for that day if he has given any | As built |
| Where he went | A street plan of the district with each saved day's comings and goings on it: a day button for each day, the places he was at as circles sized by the time he spent there (dashed where he went out of the district), the three he spent longest at named (✦ where genuine), and his way between them in red along the streets. "Play the day" runs the day through in about a minute or two with a dot that walks the streets and a line saying where he is and the time; the slider moves through the day, and under it each place he was at, from when to when, can be tapped to jump there. With it run through, the line says how many places and about how far on foot (Gus, 17 December: "have a map that shows where Gus went that day, like a tracer that i can watch play out so i can see where he was, where he hung out etc"; job 50) | As built |
| Earlier pages | Each earlier day's page (a scrap, or his notebook) and what was genuine, folded | As built |
| The ready reckoner | Under the poster: a penny, sixpence, a shilling, half a crown and a pound in today's money, and how many pence to the shilling and shillings to the pound | As built (the rate is the pack's) |
| The poster | The next day, and when it is written (the nightly run's next time, from his scheduled tasks); "Write it now" (two presses), "Pause" or "Switch on"; a line if last night's run failed; and, once a run has ended since the page was made up, "A new day is in", with a link to his Living Worlds chat to ask for "Refresh the dashboard" | Live, through his Claude Code Remote connector (`list_triggers`, `fire_trigger`, `update_trigger`, declared on the artifact) |

**What it carries from the store:** the entry of each diary (not what it rests on), his purse at the end of each day
and the last place he was at (from the plain account's "at" lines, never its thoughts or costs), what was genuine,
who he spoke to and what each does (the list under his diary's entry, never what was said),
the counts of Gus's marks, and where he went: from each day's history, his departures, arrivals, goings out of the
district and comings back, as places and times only (never what he thought, said or paid), drawn on the pack's
streets by the engine's own routes. **Never:** the diary's basis, his thoughts, the account, `mind.md`, or the words of Gus's
feedback. Because it carries his diary, which can name his family, it is published only as his own private artifact
and never written into this repo: the tool refuses a path inside it (trap 55).

**His hand:** the diary is set in Gus's own handwriting once the store has it as `hand/hand.woff2` (made from a
sample he sends, letters written apart; kept in the private store only, never in this repo, since it is his hand).
Until then it falls back to Reenie Beanie, a ready-made pencil hand, then Caveat. **The paper:** each day carries
what he wrote on (`paper`): a scrap until the day his history has him buying a notebook at one of the district's
stationers (ledger job 28, `bought_of`, his own "bought" events and nothing else); from that day on, his notebook: a
ruled page with a margin, square and untorn, labelled "his notebook, in pencil".

**The logo** (Gus chose it, 13 December: the third of three): "Gus" and "1927" in pencil on a torn scrap, on a dark
ground, `viewer/logo.png` (1024 pixels square, for his phone's home-screen button) and `viewer/thumb.png` (the same on
a wide ground, 1200 by 630, the page's picture in Claude's list of pages and its link previews; named in the first
8 KB of the page, as the artifact service asks). The hand is Reenie Beanie (SIL Open Font Licence) until his own
hand is made; the logo can then be drawn again in it.

**Today's money** (job 30): the rate is the pack line `money.today_per_1927_pound` (68, graded approximate, source
`uk-prices-1927-2026`): what a 1927 pound would buy now, by the consumer price index, about £68 in September 2026; on
the older retail price index it is about £82. It is by what money buys, not by wages (no measure by wages was looked
at). The world never reads it; it is only for Gus. Shown rounded: under a pound to the penny, under ten pounds to ten
pence, under a hundred to the pound, above that to ten pounds, always with "≈" or "about". The page finds sums in the
diary as written: "3s", "2s 4d", "8d", "9½d", "£1 10s", and the coin words (a farthing, ha'penny, a penny, tuppence or
twopence up to elevenpence, a shilling, a bob, two shillings, a florin, half a crown, ten bob, a quid, a guinea). It
leaves alone what is not a sum ("a few bob", "a pound of sugar", "the 1920s") and, for now, sums written out in words
("four and fourpence").

**Keeping the slip true:** when something is added to or taken off section 1 of `docs/FOR_GUS.md`, its "In short"
list is changed in the same save: one plain line each, in the words of the story, no job numbers, rules or checks.

## What the look rests on (for the builder; never shown to Gus)

Looked up on 13 December; ✦ where a source says so (trap 66).

- ✦ The poster's lettering is Edward Johnston's Underground lettering of 1916, in **Metropolitan Line** (SIL Open Font
  Licence), a 2026 revision of Railway Sans, which Justin Howes digitised in 1994 from Johnston's own proofs and Greg
  Fleming published in 2012 (`github.com/googlefonts/railway-sans`). The tool fetches it into a cache outside the repo
  and inlines it; it is never committed.
- ✦ Flat colour and a few lines of lettering, after the Underground's posters of 1927 in the London Transport Museum's
  catalogue: Alfred Leete's *The lure of the Underground* (catalogued as yellow), Charles Shepard's *Trains every three
  minutes*, Mary Adshead's *London's Underground presents London's season* (pink and brown). The images were not
  looked at, so the shades are chosen by eye.
- ✦ The diary and the cover's figures are set in **Old Standard TT**, which reproduces "the most common lettertype of
  the early 20th century" (its own description).
- ✦ The file follows what is recorded of the registry's personal files: one file per subject, holding the reports on
  him "including press clippings in which the suspect's name appeared", on a cover with room for notes and minutes
  (a Cambridge dissertation on MI5's interwar files). No real office's name or crest is used: the page must not pass for a real
  organisation's document.
- The diary's scrap (its colour, fold, torn edge and tilt) and the stand-in pencil hand are chosen by eye; what matters
  is that it is his hand and what he has. Nothing is claimed about 1927 paper or pencils.
- The typewriter face (**Special Elite**) copies two typewriters (the Smith Corona Special Elite and the Remington
  Noiseless), whose dates I have not checked; the paper colours, and the ruled page with its red margin are chosen by eye (a clock was taken off on 17 December: "the clock is also unecessary"). A blackletter title was tried and left out: the free
  one is a German Fraktur of 1910, not the English letter British papers used.

## His calls (job 60; `docs/live.md`)

Gus, 20 December 2026, 21:55: "make it so that everything runs on one platform. so i can answer whats needed. I can
answer my actions for scenes and read 1927 Gus' diary". So the moments where 1927 Gus stops and asks him are at the
top of this page, above his questions and his diary. Two more collections in the page's store, owner-only like the rest:

- `calls/<id>`: a call as `tools/live.py` `card` makes it: `{id, day, n, date, clock, area, title, situation, place,
  place_type, state: {purse, hunger, tiredness, bed?}, opts: [three ways], created, expires, status: "open" | "closed",
  result?: {by: "you" | "him", how, chose, his, same, words?}}`. While it is open nothing in it says which way is his
  own. `calls/tally`: `{kind: "tally", on, areas: {area: {same, of}}, left_to_him, day: {n, date, played_on}, him: {clock,
  place, doing, purse}}`: the board's `tally`, as `tools/live.py` makes it; `him` is where he is and what he is doing
  as of the last step, never what he thinks or says. Written by the task "Living
  Worlds: his calls" from `live/board.json` in the private store, never by the page.
- `replies/<id>`: `{id, pick: 0 | 1 | 2}` or `{id, words}`, with `at`: Gus's answer, written by the page, which then
  starts that task by name (`fire_trigger`, already declared) so his answer is carried at once.

The photograph is one for the kind of place (`pics/transport.webp`, `home`, `shop`, `cafe`, `street`, `work`), copied
once from Twin Lab 1927's pictures into this artifact; a publish of the page keeps them. A picture made for each
moment is not built. With live calls on (`calls/tally.on`), the poster says his day is being lived now and its first
button plays the day on to this minute.

## The look (job 61)

Gus, 20 December 2026, 22:33: "also make the UI/UX more sophisticated and impressive - i want it to feel cool to use and
impressive to show off". The front and his calls are one night scene (near-black, bone, an ember red for what is live
and a brass for what is measured), the file below stays paper. The front leads with where he is now, in large words,
over a photograph that drifts slowly; a call is a photograph with the moment over it, a ring that runs down to when he
goes his own way, three lettered ways that lift and fill when chosen, and a stamp when the word is sent; a closed call
is a cutting that marks which way was Gus's and which was his; "How alike you are" is a gauge with a bar for each
kind of choice. Motion stops where the viewer asks for less. Chosen by eye; nothing here is claimed of 1927.

## Questions (job 31; standing rule 13)

Gus, 13 December: "make this answers page within the app i've just added to my homescreen, inlcude a voice dictation
option and ensure this is a permanent feature where anything you need from me, you put in here for me to answer and you
action it off the back of it".

The page declares a store (`db`) with two collections, both readable and writable by Gus alone (owner-only rules):

- `questions/<id>`: `{id, n, q, opts: [{v, t, pick?, more?, copy?}], state: "open" | "done", asked, ref, done?, done_at?}`.
  `q` is the question in plain words, one decision; `opts` the answers (`t` what he reads, `v` what is stored, `pick`
  the suggested one, `more` a line shown when he chooses it, `copy` text he can copy from there); `n` the order; `ref`
  where it comes from (`docs/FOR_GUS.md` and the job), for the chat, never shown. A chat adds one with `db_write`
  (`set`), in the same work that puts it on `docs/FOR_GUS.md`. Questions are short: no job numbers, rules or file names.
- `answers/<id>`: `{id, choice, note, at, sent}`, written by the page as he answers (his own words in `note`, typed or
  spoken); `sent` once "Send my answers to Claude" has gone.

**His feedback on the day** (job 38): under the latest day's diary, a box for what was him and what was not (typed,
or spoken with Speak where offered), saved to `feedback/day-N` (`{day, long, text, at, sent, reply}`, owner-only) and
sent by its own "Send to Claude" the same way as his answers. The chat runs the feedback loop (`docs/feedback_loop.md`)
and puts each drafted line back on the dashboard as a question for his yes.

**Sending:** a page may not message a chat: the connector gives pages no `send_message` or `create_session`, whatever
anyone's settings (its documentation; trap 71). So the button starts a scheduled task instead, "Living Worlds: Gus's
answers" (`trig_019LJJAVmnLeHAWxvA3FnspU`), which never runs on its own and fires into his Living Worlds chat
(`session_017gDuXwZKSM5t8wroC94qSj`) with a standing prompt to act on his answers (rule 13), the page's summary of
them appended. The page finds it by name with `list_triggers` and starts it with `fire_trigger`, both already declared for
the poster. The page counts a send as gone only when the reply names the session or the task, and keeps
the reply (`reply`) on each answer; otherwise, and when the task is missing or the call fails, it says so and asks him
to type "sent" in the chat. His answers are saved either way. On 13 December his first send (15:48) was marked sent but
never reached the chat, while a start from the chat itself arrived in 8 seconds (job 37): why is not yet known, and the
kept reply is how the next send will show it. Until a send from the page is seen to arrive, he types "sent".
On 14 December (21:05, his feedback on day 3; 21:18, his answers) the page kept a reply naming the task, so it
counted them as sent, yet nothing reached the chat and the task's last run stayed at 13 December, 16:32 (the chat's
own test). So a reply naming the task is not proof the task ran (job 40). The morning task (04:17) reads the store
every day (rule 13), so nothing he sends waits longer than the next morning. His yes of 15 December, 06:43, went
the same way: a reply naming the task kept, no run, found by the morning refresh of 16 December (job 43). To send them to another chat, make the task again from that chat (`create_trigger` with no schedule, from the
chat itself, the same name and prompt) and delete the old one.

**Acting on them (any chat, rule 13):** `db_list` `answers` and `questions` on slug `5924532a-a852-4dca-9c09-eaae1ce811c0`;
for each answer to an open question, write it back (his words into `docs/gus_feedback.md`, the answer onto
`docs/FOR_GUS.md`), do what it settles, then `db_write` `merge` on `questions/<id>` with `state: "done"`, `done` (one
plain line of what was done) and `done_at` (the time, from the clock). It then leaves his page (job 49).
Putting a line into his mind on a yes read from the dashboard can be held by the chat's own permission check (15
December, job 40): do the rest, leave the `apply` as the chat's last step so Gus is asked to allow it there, and
mark those questions done only once the lines are in (job 42). Read `answers` again at the moment you act, not only
when the chat wakes: an answer given in between is otherwise missed (trap 74).

**Speaking:** the page declares `dictation`. The documentation says it is offered in a Chromium browser and in the
desktop app's main window, not in the phone app; where it is not offered the Speak button is not shown and a line tells
him to use his keyboard's microphone.

**Private words:** a question may carry words from `living-worlds-gus` (the lines drafted for his mind) because the
store is his alone; they never go into this repo (trap 55), and the `ref` names the file only.

## Bringing it up to date ("Refresh the dashboard")

Any chat with both repos side by side and the artifact tools:

1. `python tools/dashboard.py ../living-worlds-gus SCRATCH/dashboard/index.html` (any folder outside this repo).
2. Publish it over the artifact, with `thumb.png`, which the tool writes beside it: `publish_files` with slug `5924532a-a852-4dca-9c09-eaae1ce811c0`, the live version as `base_version` (from
   `get_artifact`), the page served as `index.html` and the picture as `thumb.png`. Its declaration (Claude Code Remote:
   `list_triggers`, `fire_trigger`, `update_trigger`; the store; dictation) and the store's questions and answers are kept from one version to the next.
3. Tell Gus in one line that it is up to date, and give him the link.

If the chat has no artifact tools, say so to Gus; do not publish the page anywhere else. The nightly run cannot do
this itself: its scheduled task carries no connectors. A morning task to wake a chat with the artifact tools was
tried on 13 December and refused by the session's permission check. On 14 December Gus found his dashboard had not
changed after day 3 was saved (trap 73), and it was tried again (job 39): "Living Worlds: refresh the dashboard
each morning", 04:17 London, waking the blind-test chat (claude.ai/code/session_017gDuXwZKSM5t8wroC94qSj). It was
refused again and put to Gus, who allowed it at 13:31: it is `trig_01TxHiLPaHNT13YR3gvQjK8C`, first due at 04:17 on
15 December. Any chat that Gus talks to after a run still checks the page is up to date first, without being asked.

## Checked and not checked

Checked on 13 December (job 26): the tool on the real store (two days, both in the diary's old form) and on a stand-in
store with a day in each form (the entry and nothing else from the store reaches the page; nothing of the build is on
it; refused inside the repo); the page at 1280 pixels in light and 400 in light and dark, with no script errors and no
sideways scroll. Not checked: the poster's live times and buttons inside claude.ai; how the page looks pinned to a
phone's home screen.
