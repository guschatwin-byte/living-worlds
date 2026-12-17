"""Invent the people.

Real places, invented residents. Every premises that employs people gets
its staff; each person gets a name, an age, a wage, somewhere to sleep,
a local, and a few people they know. None of them is a real individual.

This is a first cut: head counts come from per-premises templates, not
yet from the census. The world database marks every person 'synthetic'.
"""
from __future__ import annotations

import re
import random
from collections import defaultdict

from .character import draw_birthdays, draw_leanings
from .household import draw_households
from .promises import draw_standing
from .agents import Agent
from .store import Store
from .world import World

HOME_TYPES = ("dwelling", "rooms", "lodging_house")


def keep_to_licences(agents: list[Agent], world: World, rent_for, gateways: list[str]) -> list[tuple[str, str | None]]:
    """A common lodging house was licensed for men, or for women. Where the pack says which, from a source
    (`lodgers: men`), the house takes nobody else as a lodger, and nobody with a wife, husband or children under
    the same roof. Homes are drawn without regard to either, so anyone drawn for such a house who cannot lodge
    there changes places with someone who can and who is housed elsewhere in the district: first someone without
    regular work, then whoever works nearest the house, and a real person a source names only when nobody
    invented is left (their home is invented either way; this keeps the invention as small as it can be). No
    dice are thrown, and the two exchange home, rent and (where both have one) local, so nobody else's draw is
    moved by it. Staff who live in at the house are not lodgers and stay. Returns the pairs, for whoever wants
    to count them."""
    homes = set(world.of_type(*HOME_TYPES))
    takes = {pid: {"men": "m", "women": "f"}[world.premises[pid].attrs["lodgers"]]
             for pid in homes if world.premises[pid].attrs.get("lodgers")}

    def on_their_own(p: Agent) -> bool:
        return not p.household or p.household["kind"] == "lodger"

    moved: list[tuple[str, str | None]] = []
    done: set[str] = set()
    for a in agents:
        house = a.home
        if house not in takes or house == a.employer or (a.sex == takes[house] and on_their_own(a)):
            continue
        others = [b for b in agents
                  if b.sex == takes[house] and on_their_own(b) and b.id not in done
                  and b.home in homes and b.home != house and b.home != b.employer
                  and takes.get(b.home, a.sex) == a.sex]
        if not others:                                   # no bed to change into: home is beyond the district
            a.home = min(gateways, key=lambda g: (world.walk_minutes(a.employer or house, g), g))
            a.rent = rent_for(a.home)
            moved.append((a.id, None))
            continue
        b = min(others, key=lambda b: (bool(b.named_in), b.employer is not None,
                                       world.walk_minutes(b.employer, house) if b.employer else 0, b.idx))
        a.home, b.home = b.home, house
        a.rent = 0 if a.home == a.employer else rent_for(a.home)
        b.rent = 0 if b.home == b.employer else rent_for(b.home)
        if a.local_pub and b.local_pub:
            a.local_pub, b.local_pub = b.local_pub, a.local_pub
        done.update((a.id, b.id))
        moved.append((a.id, b.id))
    return moved


def populate(store: Store, world: World, seed: int = 1927) -> tuple[list[Agent], dict[str, set[str]]]:
    rng = random.Random(seed * 31 + 5)
    names = store.meta("names")
    agents: list[Agent] = []
    free = {pid: int(world.premises[pid].attrs.get("capacity", 0)) for pid in world.of_type(*HOME_TYPES)}
    gateways = sorted(world.of_type("gateway"))
    pubs = sorted(world.of_type("pub"))
    live_share = world.number("pop.live_in_district")
    church_share = world.number("pop.churchgoer")
    used_names: set[str] = set()

    def new_name(sex: str) -> str:
        for _ in range(50):
            n = f"{rng.choice(names['male' if sex == 'm' else 'female'])} {rng.choice(names['surname'])}"
            if n not in used_names:
                break
        used_names.add(n)
        return n

    def rent_for(home: str) -> int:
        p = world.premises[home]
        cfg = world.types.get(p.type, {})
        if not cfg.get("rent"):
            return 0
        return world.amount(cfg["rent"]) * (7 if cfg.get("rent_nightly") else 1)

    def find_home(near: str, in_district: bool) -> str:
        if in_district:
            options = [h for h in sorted(free) if free[h] > 0]
            if options:
                pick = min(rng.sample(options, min(3, len(options))),
                           key=lambda h: (world.walk_minutes(near, h), h))
                free[pick] -= 1
                return pick
        return rng.choice(gateways)

    def pick_local(base: str) -> str | None:
        if not pubs:
            return None
        return rng.choice(world.nearest(base, pubs)[:3])

    claimed: set[tuple[str, str]] = set()

    def real_people(text: str) -> list[tuple[str, str]]:
        """The people a licensee entry names, as (name, sex). A company or a firm names nobody."""
        if not text or re.search(r"\b(Ltd|Limited|Co|Company|Sons|Bros|Brothers)\b", text, re.I):
            return []
        parts = [p.strip() for p in text.split(" & ") if p.strip()]
        bare_last = re.sub(r"^(Mrs|Miss|Mr)\.?\s+", "", parts[-1]) if parts else ""
        if len(bare_last.split()) < 2:                # 'Levy & Franks': surnames only, so a firm
            return []
        surname = bare_last.split()[-1]
        people = []
        for part in parts:
            bare = re.sub(r"^(Mrs|Miss|Mr)\.?\s+", "", part)
            if len(bare.split()) < 2:                 # 'John & Miss Elizabeth Worster': a shared surname
                part = f"{part} {surname}"
            people.append((part, "f" if re.match(r"(Mrs|Miss)\b", part) else "m"))
        return people

    def same_person(name: str) -> tuple[str, str]:
        """'William H Hislop' and 'William Henry Hislop' are taken to be one man: first name and surname."""
        words = re.sub(r"^(Mrs|Miss|Mr)\.?\s+", "", name).lower().replace(".", "").split()
        return words[0], words[-1]

    def add(name, sex, age, home, job=None, employer=None, shift=None, wage=0, wake=420, local=True):
        idx = len(agents)
        in_district = world.premises[home].type != "gateway"
        base = home if in_district else (employer or home)
        a = Agent(id=f"p{idx:05d}", idx=idx, name=name, sex=sex, age=age, home=home, job=job,
                  employer=employer, shift=shift, wage=wage,
                  rent=0 if home == employer else rent_for(home),
                  local_pub=pick_local(base) if local else None,
                  churchgoer=rng.random() < church_share,
                  wake_default=wake + rng.randrange(0, 41))
        agents.append(a)
        return a

    # ---- men in the district without regular work. They are housed first: they live here by definition, and the
    # stand-in lodgings are few, so a worker who finds no bed in the district goes home beyond it instead.
    for _ in range(int(world.number("pop.unemployed_residents"))):
        options = [h for h in sorted(free) if free[h] > 0]
        if not options:
            break
        home = rng.choice(options)
        free[home] -= 1
        add(new_name("m"), "m", rng.randint(18, 60), home, wake=195)

    # ---- staff for every premises that employs people
    for pid in sorted(world.premises):
        p = world.premises[pid]
        cfg = world.types.get(p.type, {})
        scale = float(p.attrs.get("staff_scale", 1))
        for job, count in cfg.get("staff", []):
            jcfg = world.jobs[job]
            for k in range(int(round(count * scale))):
                sex = jcfg["sex"] if jcfg["sex"] in ("m", "f") else rng.choice("mf")
                home = pid if jcfg.get("live_in") else find_home(pid, rng.random() < live_share)
                name = new_name(sex)
                # The publican is the licensee the directory names, where it names a person who is
                # not already keeping another house. Only the name and the house are real.
                real = None
                if jcfg.get("keeper") and k == 0:
                    real = next(((n, s) for n, s in real_people(p.attrs.get("licensee", ""))
                                 if same_person(n) not in claimed), None)
                if real:
                    name, sex = real
                    claimed.add(same_person(name))
                a = add(name, sex, rng.randint(*jcfg["age"]), home, job=job, employer=pid,
                        shift=jcfg["shifts"][k % len(jcfg["shifts"])], wage=world.amount(jcfg["wage"]),
                        wake=int(jcfg.get("wake", 420)), local=p.type != "pub")
                if real:
                    # Where the printed street section corrected the transcribed pub list, the name is from the page.
                    a.named_in = "po-directory-1927-streets" if p.attrs.get("licensee_transcribed") else p.source

    # ---- rotas: a place that must have someone due whenever it is open gets one (lw/rota.py). No dice.
    from .rota import make_rotas
    world.rota_report = make_rotas(agents, world)

    # ---- a house licensed for men only, or for women only, takes nobody else, and nobody's family.
    # Households are drawn here for a first look at who has family at home; they are drawn again below, with the
    # same dice in the same order, and changing places inside the district alters none of them.
    if "household.married_men" in world.c:
        draw_households(agents, world, seed)
    keep_to_licences(agents, world, rent_for, gateways)

    # ---- who knows whom
    knows: dict[str, set[str]] = defaultdict(set)

    def link(group: list[Agent], each: int) -> None:
        if len(group) < 2:
            return
        for a in group:
            for b in rng.sample(group, min(each + 1, len(group))):
                if b.id != a.id:
                    knows[a.id].add(b.id)
                    knows[b.id].add(a.id)

    by_employer, by_home, by_pub = defaultdict(list), defaultdict(list), defaultdict(list)
    for a in agents:
        if a.employer:
            by_employer[a.employer].append(a)
        if world.premises[a.home].type != "gateway":
            by_home[a.home].append(a)
        if a.local_pub:
            by_pub[a.local_pub].append(a)
    for key in sorted(by_employer):
        link(by_employer[key], 5)
    for key in sorted(by_home):
        link(by_home[key], 3)
    for key in sorted(by_pub):
        link(by_pub[key], 2)

    # ---- visitors: people who neither live nor work here and come in for an occasion (the pack's `occasion.` figures)
    vr = random.Random(seed * 53 + 11)                 # their own dice, so that adding them changes nobody else
    for occasion in sorted(world.occasions):
        for part in world.occasions[occasion]:
            for place in part["places"]:
                for _ in range(part["visitors"]):
                    sex = "m" if vr.random() < world.number("visitor.share_men") else "f"
                    for _try in range(50):
                        name = f"{vr.choice(names['male' if sex == 'm' else 'female'])} {vr.choice(names['surname'])}"
                        if name not in used_names:
                            break
                    used_names.add(name)
                    n = len(agents)
                    agents.append(Agent(
                        id=f"v{n:05d}", idx=n, name=name, sex=sex,
                        age=vr.randrange(int(world.number("visitor.age_min")), int(world.number("visitor.age_max")) + 1),
                        home=vr.choice(part["come_by"] or gateways),
                        visit={"occasion": occasion, "at": place, "what": part["what"],
                               "arrive": part["from"] + vr.randrange(0, part["arrive_over"] + 1),
                               "until": part["until"] - vr.randrange(0, part["leave_over"] + 1)}))

    # ---- character: lasting leanings, drawn with dice of their own (lw/character.py)
    if "sign.dates" in world.c:                      # a birthday and its sign first: the sign shifts the leanings (job 16)
        draw_birthdays(agents, world, seed)
    if "leaning.shares" in world.c:
        draw_leanings(agents, world, seed)
    if "household.married_men" in world.c:           # households, again with dice of their own (lw/household.py)
        draw_households(agents, world, seed)
    draw_standing(agents, knows, world, seed)        # and, for some, a weekly evening with a friend (lw/promises.py)

    # ---- write them into the world database
    for a in agents:
        if a.named_in:      # a real person: the name is from the source, the rest of the card is invented
            store.add_node(a.id, "person", a.name, "documented", a.named_in, a.card())
        else:
            store.add_node(a.id, "person", a.name, "synthetic", "popsynth", a.card())
        store.add_edge(a.id, a.home, "lives_at", "synthetic", "popsynth")
        if a.employer:
            store.add_edge(a.id, a.employer, "works_at", "synthetic", "popsynth", {"job": a.job})
        if a.local_pub:
            store.add_edge(a.id, a.local_pub, "drinks_at", "synthetic", "popsynth")
    for a_id in sorted(knows):
        for b_id in sorted(knows[a_id]):
            if a_id < b_id:
                store.add_edge(a_id, b_id, "knows", "synthetic", "popsynth")
    store.commit()
    return agents, knows
