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
