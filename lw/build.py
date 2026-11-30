"""Put a world together from a pack: database, standing world, people, engine."""
from __future__ import annotations

from pathlib import Path

from .engine import Engine
from .pack import load_pack
from .popsynth import populate
from .store import Store
from .world import World

DEFAULT_PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"


def build(pack: str | Path = DEFAULT_PACK, db: str = ":memory:", seed: int = 1927,
          record_timeline: bool = False):
    """Returns (store, world, engine). The engine has not started running."""
    store = Store(db)
    load_pack(pack, store)
    world = World(store)
    agents, knows = populate(store, world, seed)
    engine = Engine(world, agents, seed=seed, record_timeline=record_timeline)
    engine.knows = knows
    store.set_meta("seed", seed)
    store.commit()
    return store, world, engine
