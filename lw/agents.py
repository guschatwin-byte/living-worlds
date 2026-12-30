"""People in the world.

An agent is a record plus a small amount of moving state: where they
are, what they are doing until when, how hungry and tired they are.
Their money is not stored here; it lives in the ledger.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .character import MONTH_NAMES, in_words as character_words
from .household import in_words as household_words


@dataclass
class Agent:
    id: str
    idx: int
    name: str
    sex: str                      # 'm' or 'f'
    age: int | None               # None where no source gives it (1927 Gus)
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
    leanings: dict = field(default_factory=dict)  # lasting character, 0 low to 1 high: steady, sociable, drink, thrift, devout, home
    wants: dict = field(default_factory=dict)     # what they are wanting now, 0 to 100: company, amusement, drink
    asked: dict | None = None     # a friend has asked them along: by whom, where, and until when it stands
    standing: list = field(default_factory=list)   # weekly arrangements with a friend: with whom, where, which evening
    promises: list = field(default_factory=list)   # what they have said they will do: with whom, where, when, and how it stands
    household: dict = field(default_factory=dict)  # who they live with and who depends on them (lw/household.py)
    docked: int = 0               # pay lost this week for lateness, farthings; taken off on payday
    late_this_week: bool = False  # late or absent since the last payday
    good_weeks: int = 0           # weeks running without being late or absent: what a rise is earned by
    owes: list = field(default_factory=list)      # money lent them by people they know: to whom and how much
    careful_until: int | None = None   # on their guard about lateness until then, after being docked
    drink: float = 0.0            # pints still telling on them; it wears off by the hour (the pack says how fast)
    woke: dict | None = None      # how the last getting-up went wrong, if it did: why, by how long, and for which shift
    memory: list = field(default_factory=list)    # notable things that have happened to them, newest last (from the event log)
    visit: dict | None = None     # a visitor for an occasion: where, what and when; None for everyone who lives or works here
    outing: dict | None = None    # what this person decided to do for an occasion; {} once they have decided to stay in
    post: str | None = None       # the place of work they are serving at this minute, if any (kept by the engine)
    newcomer: dict | None = None  # 1927 Gus on arrival: where, when and with what (lw/arrival.py); None for everyone else
    bed_until: int | None = None  # for someone with no home, until when the bed they have paid for is theirs
    taken_on: dict = field(default_factory=dict)  # work he has been given by asking, by place (lw/hiring.py): terms and next turn
    birthday: list | None = None  # [month, day]: drawn by dice, or real where a source gives it (lw/character.py, job 16)
    sign: str | None = None       # the star sign that birthday falls under; it shifted the odds of their leanings
    born_from: str | None = None  # the source of a real birthday; None where the dice gave it
    known_places: list = field(default_factory=list)  # places he has been told of or read of (lw/edge.py), newest last
    paper: dict | None = None     # the newspaper he bought, and the day it is for (lw/edge.py)
    letters: list = field(default_factory=list)   # letters he has written to places: when, and how each went (lw/edge.py)
    things: list = field(default_factory=list)    # what he has on him that could be pledged (lw/edge.py)
    pawned: list = field(default_factory=list)    # what he has in pawn: what, where, when, and what was lent
    bets: list = field(default_factory=list)      # bets placed with a runner and not yet collected or lost
    view: dict | None = None      # what this person makes of 1927 Gus, in their own words, if they are of his circle (lw/circle.py)
    errand: dict | None = None    # the one thing they mean to do about him today
    told_of: list = field(default_factory=list)   # what others have told them of him: who, and whether well or ill
    aims: dict | None = None      # the note he keeps of his plan, in his own words, and when he last wrote it (lw/aims.py)
    own: dict = field(default_factory=dict)       # his own days as he would remember them: today's events and a line for each earlier day (lw/own.py)

    @property
    def employed(self) -> bool:
        return self.employer is not None

    def card(self) -> dict:
        """The fixed facts about this person, for the viewer."""
        return {"id": self.id, "name": self.name, "sex": self.sex, "age": self.age,
                "job": self.job, "employer": self.employer, "home": self.home,
                "wage": self.wage, "rent": self.rent, "local_pub": self.local_pub,
                "mind": self.mind,
                **({"birthday": f"{self.birthday[1]} {MONTH_NAMES[self.birthday[0] - 1]}", "sign": self.sign,
                    "birthday_is": ("from " + self.born_from) if self.born_from
                    else "invented: drawn by dice, not a fact about this person"} if self.birthday else {}),
                **({"leanings": character_words(self), "leanings_are": "invented: drawn by dice, not a fact about this person"}
                   if self.leanings else {}),
                **({"household": household_words(self),
                    "household_is": ("invented, except that the directory prints '" + self.household["printed"] + "'")
                    if self.household.get("printed") else "invented: drawn by dice from census proportions, not a fact about this person"}
                   if self.household else {}),
                **({"visitor_for": self.visit["what"], "invented": "this person and everything they do"} if self.visit else {}),
                **({"named_in": self.named_in,
                    "invented": "age, wage, home and everything this person does"} if self.named_in else {})}
