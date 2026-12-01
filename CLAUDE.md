# Rules for any Claude session working in this repo

This is Gus's simulator of London one hundred years ago. He does not write
code. Explain things to him in plain English, British spelling, and say
plainly what is verified, what is your inference, and what you are unsure of.

## Standing rules

1. **Nothing enters the world database without a source and an evidence grade.**
   The store enforces this. Do not weaken it. If you only believe something,
   grade it `unverified` with the `general-knowledge` source so it lands in the
   verification queue.
2. **Real places, invented residents.** Never load a real private individual as
   a character, and never load licensee, tenant or staff names from directories
   or the census. Real public figures, when they are added, may only do what
   the historical record says they did. Never invent words or actions for them.
3. **The engine never invents.** Minds return intents. The referee decides what
   happens from rules and seeded dice. Reports and diaries are written from the
   event log, never the other way round.
4. **A mind sees only what its person could perceive.** External minds get the
   request built by `lw/brainslot.py` and nothing else. Do not hand a mind the
   database, the ledger, or anything about the future.
5. **Numbers belong in the pack, with grades.** Do not add prices, wages or
   hours to code. (About fifteen behaviour numbers still sit in `lw/brain.py`,
   `lw/engine.py` and `lw/world.py`; moving them into the pack is queued.)
6. **Same seed, same history.** No wall-clock time and no unseeded randomness
   anywhere in `lw/`.
7. **The bars stay green.** Before every commit run `python -m pytest -q` and
   `python -m lw.cli soak --days 30`. A commit that fails either is not done.
8. **Say what is real.** When data changes, regenerate
   `docs/verification_queue.md` with `python tools/queue.py` and update the
   counts in `docs/STATUS.md`.

## Layout

- `lw/` the engine. `packs/wc2_1927/` the first district. `tests/` the tests.
- `viewer/` the page that plays a day back. `viewer/data.json` is generated; do not commit it.
- `docs/STATUS.md` the current state, written for Gus. `docs/verification_queue.md` the work list.
- `tools/` the builders. `build_streets.py` and `place_premises.py` write the street network and
  `positions.csv` from saved OpenStreetMap tiles; `audit_pubs.py` re-reads the pub directory. Downloaded
  material (map tiles, directory pages) stays outside the repo. Never commit it.
- A door placed from memory must say so: do not grade a hand estimate as survey.
