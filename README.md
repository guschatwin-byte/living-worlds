# Living Worlds: a simulator of London, one hundred years ago

This is the kernel of a simulator. It holds a district of London as it stood on
1 January 1927, runs the people in it minute by minute, and records everything
that happens. There is no AI in it yet. That is deliberate: the world has to
stand up by itself before a mind is put into it.

## The four parts

| Part | What it is | Where |
|---|---|---|
| World database | Every street, premises, price and person is a record with a source and an evidence grade | `lw/store.py`, `packs/` |
| Rules | The clock, old money, walking, opening hours, wages, rent, hunger and sleep | `lw/engine.py`, `lw/hours.py`, `lw/geo.py`, `lw/money.py`, `lw/clock.py` |
| Minds | For now, a routine every resident follows. The slot an AI mind plugs into is built and tested | `lw/brain.py`, `lw/brainslot.py`, `lw/lod.py` |
| Window | An export of any day, drawn as a map you can play through | `lw/export.py`, `viewer/` |

The engine never invents anything. A mind says what its person intends; the
referee in the engine checks that against the rules and records what actually
happened. Every event goes in a log and every payment in a ledger.

## Run it

```
python -m lw.cli info                 # what is in the world
python -m lw.cli run --days 7         # run a week and print daily figures
python -m lw.cli diary --person 300 --day 5    # one person's day, from the record
python -m lw.cli soak --days 30       # the bar: see below
python -m lw.cli export --days 0 6 --out viewer/data.json
python -m pytest -q                   # the tests
python tools/queue.py > docs/verification_queue.md
```

Needs Python 3.11 or later with PyYAML and pytest. Nothing else.

## The bars

The world is only as good as the bars it clears. These run in `soak` and in the tests.

- **Money is conserved.** Every farthing that leaves one purse arrives in another.
- **Nobody spends what they do not have.**
- **Everyone is in exactly one place, doing exactly one thing.**
- **Nobody is a customer in a place that is shut.** Pubs empty at closing time.
- **Nobody is late for work** because the engine mislaid them.
- **The same seed gives the same history,** to the last event. A different seed gives a different one.
- **Nothing enters the world database without a source and a grade.**

## Evidence grades

| Grade | Meaning |
|---|---|
| documented | Stated in a period record or a checked reference |
| testimony | Reported by someone who was there; not independently confirmed |
| lore | Widely repeated, origin unclear |
| approximate | A real thing whose position or size here is an estimate |
| unverified | Believed true from general knowledge; not yet checked |
| synthetic | Generated to fill the world; not a real person or fact |

The first three are the grades already used on the Network of Influence map.

## House rules

- Real places, invented residents. No real private individual is represented.
- Prices, wages and hours live in the pack with a grade, not in the code.
- The district is a pack. The engine knows nothing about London; swap the pack
  and it is a different place or a different year.

See `docs/STATUS.md` for what is real, what is placeholder, and what comes next.

Street data (c) OpenStreetMap contributors, used under the Open Database Licence.
