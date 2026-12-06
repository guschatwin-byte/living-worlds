"""Measures of character and of society, for the bars of the character engine (docs/character_engine.md, section 6).

All are counted from the event log and the people, after a run. None of them changes anything.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from .clock import DAY


def pub_nights(store, first_day: int, last_day: int) -> Counter:
    """How many evenings each person spent in a pub, from first_day to last_day inclusive. An evening runs to
    six the next morning, so that a drink after midnight belongs to the night before."""
    nights = set()
    for t, actor in store.db.execute("SELECT t, actor FROM event WHERE kind='pub_visit'"):
        day = (t - 6 * 60) // DAY
        if first_day <= day <= last_day:
            nights.add((actor, day))
    return Counter(actor for actor, _ in nights)


def character_bars(store, eng) -> dict:
    """Two bars. SAMENESS: a person's second week is more like their own first week than like a stranger's
    (someone else of the same job and sex). DIFFERENCE: people differ for reasons that are theirs: men who are
    sociable and fond of drink spend at least twice as many evenings in a pub as men who are neither."""
    w1, w2 = pub_nights(store, 2, 8), pub_nights(store, 9, 15)
    groups = defaultdict(list)
    for a in sorted(eng.residents, key=lambda a: a.idx):
        groups[(a.job, a.sex)].append(a)
    own = other = n = 0
    for people in groups.values():
        if len(people) < 2:
            continue
        for i, a in enumerate(people):
            b = people[(i + 1) % len(people)]
            own += abs(w1[a.id] - w2[a.id])
            other += abs(w1[a.id] - w2[b.id])
            n += 1
    men = [a for a in eng.residents if a.sex == "m" and a.leanings]
    def rate(lv):
        grp = [a for a in men if a.leanings["sociable"] == lv and a.leanings["drink"] == lv]
        return (sum(w1[a.id] + w2[a.id] for a in grp) / len(grp) / 2) if grp else 0.0
    low, high = rate(0.0), rate(1.0)
    return {"own_week_to_week_gap": round(own / max(n, 1), 3), "stranger_week_to_week_gap": round(other / max(n, 1), 3),
            "sameness": bool(n and own < 0.9 * other),
            "pub_evenings_a_week_men_sociable_and_fond_of_drink": round(high, 2),
            "pub_evenings_a_week_men_neither": round(low, 2),
            "difference": bool(high >= 2 * low and high > 0)}


def society_holds(eng) -> dict:
    """Thirty days without drifting somewhere silly: the last week against the first whole week, clear of New
    Year's Day. Evenings in pubs, meals gone without, people too ill to get up, and people without the price
    of a meal must each stay within a band."""
    d = eng.daily
    if len(d) < 16:
        return {"holds": True, "note": "too short a run to judge"}
    first, last = d[2:9], d[-7:]
    def total(days, key, events=True):
        return sum((x["events"].get(key, 0) if events else x.get(key, 0)) for x in days)
    pubs = (total(first, "pub_visit"), total(last, "pub_visit"))
    without = (total(first, "went_without"), total(last, "went_without"))
    laid = (total(first, "laid_up"), total(last, "laid_up"))
    broke = (total(first, "broke", False), total(last, "broke", False))
    holds = (0.6 * pubs[0] <= pubs[1] <= 1.6 * pubs[0] and without[1] <= 2 * without[0] + 50
             and laid[1] <= 2 * laid[0] + 20 and broke[1] <= 2 * broke[0] + 100)
    return {"holds": bool(holds), "pub_visits_first_and_last_week": pubs, "meals_gone_without": without,
            "too_ill_to_get_up": laid, "without_the_price_of_a_meal_person_days": broke}


def promise_bars(store, eng) -> dict:
    """Stage four. ACCOUNTED: every promise ends kept or broken, or is still to come: none is lost. KEPT BY
    CHARACTER: the steadiest keep more of their promises than the least steady. A kept promise is one the
    person turned up for, whether or not the friend did."""
    kept = defaultdict(int)
    broke = defaultdict(int)
    for kind, actor in store.db.execute("SELECT kind, actor FROM event WHERE kind IN ('kept_word', 'let_down', 'broke_word')"):
        (broke if kind == "broke_word" else kept)[actor] += 1
    def share(level):
        grp = [a for a in eng.residents if a.leanings and a.leanings["steady"] == level]
        k, b = sum(kept[a.id] for a in grp), sum(broke[a.id] for a in grp)
        return k / (k + b) if k + b else 0.0
    wait = int(eng.world.number("promise.wait_minutes", 25))
    lost = sum(1 for a in eng.residents for p in a.promises
               if p["state"] not in ("made", "going", "kept", "broken") or (p["state"] == "made" and eng.t > p["when"] + wait + 24 * 60))
    count = lambda k: store.db.execute("SELECT COUNT(*) FROM event WHERE kind=?", (k,)).fetchone()[0]
    return {"arrangements_made": count("arranged") // 2, "turned_up": count("kept_word") + count("let_down"),
            "met_as_arranged": count("kept_word"), "left_waiting": count("let_down"), "word_broken": count("broke_word"),
            "loans_put_off": count("put_off"), "loans_repaid": count("repaid"),
            "kept_in_100_least_steady": round(100 * share(0.0)), "kept_in_100_steadiest": round(100 * share(1.0)),
            "accounted": lost == 0, "kept_by_character": share(1.0) > share(0.0)}


COUNTERS = ("shop", "small_shop", "pub")     # the kinds of place the bar of 6 December 2026 holds to


def serving_bar(store, also=()) -> dict:
    """Gus, 6 December 2026: a bar that sees an open shop or pub with nobody serving. The engine writes every
    spell in which a place with staff of its own stood open with none of them serving ('unattended'), with the
    reason. Since 6 December (rotas, ledger job 7) the bar holds as well for the kinds of place the pack lists under
    `rota.cover` (eating places, hotels, stations, the police station, the hospital), passed in as `also`.
    HOLDS: no shop or pub (or place of those kinds) was left by people who had come in to work, and none was open at an hour when
    none of its people was due. A shop or pub that opened late because its people were late or absent is
    counted, not failed: each of them has a cause in the log, which the lateness bar holds them to. Other
    kinds of place are counted and not yet held to it (docs/serving.md)."""
    import json
    left = opened_late = late_minutes = 0
    examples = []
    others: dict[str, list[int]] = {}
    for place, data in store.db.execute("SELECT place, data FROM event WHERE kind='unattended' ORDER BY seq"):
        d = json.loads(data)
        if d["kind"] in COUNTERS or d["kind"] in also:
            if d["why"] == "late or absent":
                opened_late += 1
                late_minutes += d["minutes"]
            else:
                left += 1
                if len(examples) < 5:
                    examples.append({"place": place, **d})
        else:
            n = others.setdefault(d["kind"], [0, 0])
            n[0] += 1
            n[1] += d["minutes"]
    count = lambda k: store.db.execute("SELECT COUNT(*) FROM event WHERE kind=?", (k,)).fetchone()[0]
    return {"holds": left == 0,
            "shops_and_pubs_left_with_nobody_serving": left, "held_for": sorted(set(COUNTERS) | set(also)), "first_of_them": examples,
            "shops_and_pubs_opened_late_because_their_people_were_late_or_absent": opened_late,
            "minutes_they_stood_shut_for_that": late_minutes,
            "other_kinds_of_place_open_with_nobody_serving_times_and_hours":
                {k: [v[0], round(v[1] / 60)] for k, v in sorted(others.items())},
            "times_the_last_one_serving_was_refused_leave": count("kept_at_post"),
            "meals_eaten_at_the_post": count("ate_at_post"), "dinners_that_waited_on_a_workmate": count("waited_for_cover"),
            "dinners_carried_from_home": count("carried_dinner"), "teas_taken_at_work": count("tea_at_work"),
            "found_a_place_full": count("found_full"), "found_nobody_serving": count("nobody_serving"),
            "meals_in_company": count("ate_with")}

