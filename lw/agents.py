"""People in the world.

An agent is a record plus a small amount of moving state: where they
are, what they are doing until when, how hungry and tired they are.
Their money is not stored here; it lives in the ledger.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Agent:
    id: str
    idx: int
    name: str
    sex: str                      # 'm' or 'f'
    age: int
    home: str                     # premises id (a dwelling, a lodging house, or a way out of the district)
    job: str | None = None
    employer: str | None = None   # premises id
    shift: str | None = None      # name of a shift pattern
    wage: int = 0                 # farthings a week
    rent: int = 0                 # farthings a week
    local_pub: str | None = None
    churchgoer: bool = False
    wake_default: int = 7 * 60    # usual getting-up time on a free day, minutes after midnight
    mind: str = "routine"         # 'routine' (rules) or 'external' (an AI mind supplies decisions)

    # ---- moving state ----
    loc: str = ""                 # the premises they are in, or were last in
    act: dict = field(default_factory=dict)     # what they are doing now: kind, t0, t1, ...
    plan: list = field(default_factory=list)    # what they mean to do next
    hunger: float = 25.0          # 0 = just eaten, 100 = starving
    fatigue: float = 10.0         # 0 = fresh, 100 = dropping
    needs_t: int = 0              # when hunger and fatigue were last brought up to date
    arrears: int = 0              # unpaid rent, farthings
    decisions: int = 0            # how many decisions made so far (feeds the dice)
    flags: dict = field(default_factory=dict)   # per-day notes such as 'pub', 'church', 'sought_work'
    named_in: str | None = None   # the source that names this real person; None for an invented one
    drink: float = 0.0            # pints still telling on them; it wears off by the hour (the pack says how fast)
    woke: dict | None = None      # how the last getting-up went wrong, if it did: why, by how long, and for which shift
    memory: list = field(default_factory=list)    # notable things that have happened to them, newest last (from the event log)
    visit: dict | None = None     # a visitor for an occasion: where, what and when; None for everyone who lives or works here
    outing: dict | None = None    # what this person decided to do for an occasion; {} once they have decided to stay in

    @property
    def employed(self) -> bool:
        return self.employer is not None

    def card(self) -> dict:
        """The fixed facts about this person, for the viewer."""
        return {"id": self.id, "name": self.name, "sex": self.sex, "age": self.age,
                "job": self.job, "employer": self.employer, "home": self.home,
                "wage": self.wage, "rent": self.rent, "local_pub": self.local_pub,
                "mind": self.mind,
                **({"visitor_for": self.visit["what"], "invented": "this person and everything they do"} if self.visit else {}),
                **({"named_in": self.named_in,
                    "invented": "age, wage, home and everything this person does"} if self.named_in else {})}
