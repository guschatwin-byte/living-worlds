"""More for him to do than ask at a kitchen door, and a district wider than six minutes (ledger jobs 47 and 48).

Gus, 15 December 2026: the Gus in the world was "acting like too much of a wimp ... just a 1927 person without
money". The audit (`docs/why_he_waits.md`) found that a man whose strength is ideas and an edge had nothing to do with
one, and could see only six minutes around him. Gus, 17 December, 22:40: "yes do them now."

What is here (`docs/edge.md` says what each rests on; every figure is the pack's, under `edge.` and `see.`, graded):

1. **Asking the way** (`ask_way`). Gus, 12 December: "he wouldn't know specific streets and roads, so he would have to
   ask people for directions which he would use as a way to find out information and open opportunities." He asks
   someone here for a kind of place, a trade or a name; someone of the district may know, by dice; what they tell him
   is the nearest few in the pack, and he knows them from then on (`Agent.known_places`). Big places anyone could find
   (`see.landmarks`) he is shown without asking.
2. **A newspaper** (`buy_paper`), at a newsagent, tobacconist, stationer or a station. For the day, it shows him the
   places advertising for a hand: drawn by the day's dice from the places that take people on, the same for anyone
   who buys it. Asking at one of them that day goes better. It holds no news: none has been read from a source.
3. **A letter** (`write_to`) to a place that takes people on. Whether it is liked is decided when it is sent, by dice,
   and he does not know until he calls there after it has been read. Liked, he is expected and his chance is better;
   not liked, worse; unread, nothing.
4. **The pawnbroker** (`pawn`, `redeem`). What he stands up in can be pledged: money now, the thing gone until it is
   redeemed with interest, and a man without a coat in January looks it when he asks for work.
6. **A stationer's** (`buy`, ledger job 28). Gus, 13 December: his diary "would be written in a rough scrap of paper
   in his handwriting, then as he makes his way we can make it more appropriate." The district's stationers sell a
   notebook and a pencil at the pack's prices; what he buys is his from then on (`Agent.things`), and from the day he
   owns a notebook his diary is kept in it (his dashboard shows the page). His mind is told what he writes on.
5. **A bet** (`bet`, `collect`) with a bookmaker's runner in a public house, if one is about that day. Unnamed
   runners in the afternoon's racing, at the pack's prices and chances, which favour the bookmaker. Settled at six;
   he collects in the same house; a runner may not be there to pay. Cash betting off the course was against the law
   in 1927; until there are police (Gus, 8 December) nobody is taken up for it.

Both sides (standing rule 10): each of these can go right (a place found, work heard of, a letter liked, money raised,
a win) and wrong (nobody knows, a penny spent for nothing, a letter that counts against him, his coat gone, a loss,
a runner who has vanished). The mind says what he means to do; the referee decides (standing rule 3). What his mind
is shown of all this is only what he did, was told, or holds in his hand (standing rule 4).
"""
from __future__ import annotations

import random

from . import money, spine
from .clock import DAY, fmt, hhmm, minute_of_day, weekday

SUNDAY = 6


def _day(t: int) -> int:
    return t // DAY


def _day_rng(eng, t: int, salt: int, key: str = "") -> random.Random:
    """Dice that are the same for everybody on a given day (and, with `key`, at a given place)."""
    return random.Random(f"{eng.seed}:{_day(t)}:{salt}:{key}")


def _trade(p) -> str:
    return str(p.attrs.get("trade") or "")


def _kind_words(p) -> str:
    return _trade(p) or p.type.replace("_", " ")


# ---------------------------------------------------------------- places he knows of, and asking the way
def landmarks(eng, a) -> list[dict]:
    w = eng.world
    kinds = set(w.c.get("see.landmarks", ()))
    out = [{"id": pid, "name": p.name, "type": p.type, "walk_minutes": w.walk_minutes(a.loc, pid)}
           for pid, p in w.premises.items() if p.type in kinds and pid != a.loc]
    return sorted(out, key=lambda x: (x["walk_minutes"], x["id"]))[:int(w.number("see.landmarks_most", 30))]


def known_words(eng, a, t: int) -> list[dict]:
    w = eng.world
    out = []
    for pid in a.known_places[-int(w.number("see.known_most", 20)):]:
        p = w.premises.get(pid)
        if p is not None and pid != a.loc:
            out.append({"id": pid, "name": p.name, "kind": _kind_words(p), "walk_minutes": w.walk_minutes(a.loc, pid),
                        "open": w.is_open(pid, t), **_been(a, pid, t)})
    return out


def _been(a, pid: str, t: int) -> dict:
    """How often he has been in a place today, for his own mind (lw/own.py, job 71)."""
    if a.mind != "external":
        return {}
    from .own import visits_today
    v = visits_today(a, t).get(pid)
    return {"been_here_today": f"{v['times']} time{'s' if v['times'] > 1 else ''}, last at {v['last']}"} if v else {}


def _learn(a, pid: str) -> None:
    if pid in a.known_places:
        a.known_places.remove(pid)
    a.known_places.append(pid)


def find(eng, a, what: str) -> list[str]:
    """The nearest places in the pack that answer to `what`: a kind of place, a trade, or part of a name."""
    w, q = eng.world, " ".join(what.lower().replace("_", " ").split())
    if len(q) < 3:
        return []
    for word, means in (w.c.get("see.also") or {}).items():
        if word in q:
            q = str(means)
            break
    q1 = q[:-1] if q.endswith("s") else q
    hits = [pid for pid, p in w.premises.items()
            if p.type not in ("gateway", "beyond", "dwelling") and pid != a.loc
            and any(x in s for x in (q, q1) for s in (p.type.replace("_", " "), _trade(p).lower(), p.name.lower()))]
    hits.sort(key=lambda pid: (w.walk_minutes(a.loc, pid), pid))
    return hits[:int(w.number("see.told", 3))]


def ask_way(eng, a, b, what: str, t: int) -> tuple[dict, str]:
    """What the referee makes of his asking `b` where to find something. Returns what is logged and what the author
    is told the answer must be."""
    w = eng.world
    out = {"of": b.name, "of_id": b.id, "for": what[:60]}
    local = b.visit is None and (b.employer is not None or w.premises[b.home].type != "gateway")
    chance = w.number("see.knows")
    if "beat" in w.c and b.job in w.c["beat"]["jobs"]:       # a constable knows his ground (lw/afterdark.py)
        chance = max(chance, float(w.c["beat"]["knows"]))
    knows = local and eng._rng(a, salt=4801).random() < chance
    hits = find(eng, a, what) if knows else []
    if not knows:
        out["outcome"] = "does_not_know"
        return out, ("They do not know, and say so in their own way; they may say who might. They name no place and "
                     "make nothing up.")
    if not hits:
        out["outcome"] = "none_hereabouts"
        return out, ("They know of none hereabouts and say so. They name no place and make nothing up.")
    for pid in hits:
        _learn(a, pid)
    told = "; ".join(f"{w.premises[pid].name} ({_kind_words(w.premises[pid])}), {w.premises[pid].attrs.get('address', '')}, "
                     f"about {w.walk_minutes(a.loc, pid)} minutes' walk" for pid in hits)
    out.update(outcome="told", places=hits)
    return out, ("They tell him where to find it, in their own words, naming exactly these and no others: " + told
                 + ". They add nothing about what he will find there.")


# ---------------------------------------------------------------- a newspaper
def sells_papers(w, pid: str) -> bool:
    p = w.premises[pid]
    cfg = w.c["edge.paper"]
    return p.type in cfg["at_types"] or (p.type == "small_shop" and _trade(p) in cfg["at_trades"])


def advertising(eng, t: int) -> list[str]:
    """The places advertising for a hand in today's paper: the same for everyone, drawn by the day's dice."""
    w = eng.world
    day = _day(t)
    if getattr(eng, "_ads", (None,))[0] != day:
        pool = sorted(pid for pid, p in w.premises.items() if ("hire." + p.type) in w.c and eng._staff.get(pid))
        n = min(len(pool), int(w.c["edge.paper"]["wanted"]))
        eng._ads = (day, sorted(_day_rng(eng, t, 4701).sample(pool, n)) if weekday(t) != SUNDAY else [])
    return eng._ads[1]


def buy_paper(eng, a, place: str, t: int) -> bool:
    w = eng.world
    if a.loc != place or not sells_papers(w, place) or not w.is_open(place, t):
        eng.note(t, "no_paper_here", a, {})
        return False
    if weekday(t) == SUNDAY and not w.c["edge.paper"].get("sunday"):
        eng.note(t, "no_paper_here", a, {"why": "no daily paper on a Sunday"})
        return False
    price = w.amount("price.newspaper")
    if eng.balance(a.id) < price:
        eng.note(t, "could_not_pay", a, {"wanted": "a newspaper", "price": price})
        return False
    eng.transfer(t, a.id, f"biz:{place}", price, "a newspaper")
    ads = advertising(eng, t)
    for pid in ads:
        _learn(a, pid)
    a.paper = {"day": _day(t), "wanted": ads}
    printed = spine.paper_in_words(w, t)            # the day's real news and football, where the pack has them
    eng.note(t, "bought_paper", a, {"price": price, "wanted": ads,
                                    **({"printed": printed, "from": spine.keys(w, t)} if printed else {})})
    eng._begin(a, t, "idle", a.loc, t + int(w.c["edge.paper"]["minutes"]), why="reading the paper")
    return True


def paper_words(eng, a, t: int) -> dict | None:
    """Today's paper, if he bought one today: who is advertising for a hand."""
    w = eng.world
    if not a.paper or a.paper.get("day") != _day(t):
        return None
    return {"bought": "today", **spine.paper_in_words(w, t), "wanted": [
        {"id": pid, "place": w.premises[pid].name, "kind": _kind_words(w.premises[pid]),
         "for": w.c["hire." + w.premises[pid].type]["task"], "walk_minutes": w.walk_minutes(a.loc, pid)}
        for pid in a.paper["wanted"] if pid in w.premises]}


def advertised_today(eng, a, pid: str, t: int) -> bool:
    return bool(a.paper) and a.paper.get("day") == _day(t) and pid in a.paper["wanted"]


# ---------------------------------------------------------------- a letter
def write_to(eng, a, place: str, said: str, t: int, landed: tuple[str, str] | None = None) -> bool:
    w, cfg = eng.world, eng.world.c["edge.letter"]
    if ("hire." + w.premises[place].type) not in w.c:
        eng.note(t, "refused", a, {"intent": "write_to", "why": "nobody there takes people on"})
        return False
    gap = int(cfg["days_between"])                       # job 65: until then a letter not yet asked about barred every other
    if any(x["to"] == place and _day(t) - _day(x["t"]) < gap for x in a.letters):
        eng.note(t, "refused", a, {"intent": "write_to", "why": "he has already sent them a letter today"
                                   if gap == 1 else "it is too soon after his last letter there"})
        return False
    by_hand = a.loc == place
    cost = w.amount("price.notepaper") + (0 if by_hand else w.amount("price.stamp"))
    if eng.balance(a.id) < cost:
        eng.note(t, "could_not_pay", a, {"wanted": "paper and a stamp", "price": cost})
        return False
    from . import words as _words
    if landed is None and _words.weighed(eng, a):          # job 73: the letter is judged before the dice; `send` follows
        eng.pending["weigh:" + a.id] = _words.request(eng, a, None, said, t, "write_to", place)
        eng._begin(a, t, "idle", a.loc, t + int(cfg["minutes"]), why="writing a letter")
        return True
    eng.transfer(t, a.id, "pool:beyond", cost, "paper and an envelope" + ("" if by_hand else " and a stamp"))
    r = eng._rng(a, salt=4702)
    x = r.random()
    liked, not_liked = float(cfg["liked"]), float(cfg["not_liked"])
    if landed:                                             # read at all is the dice's; how it is taken leans on his words
        liked, not_liked = _words.letter_odds(eng.world, liked, not_liked, landed[0])
    outcome = "liked" if x < liked else "not_liked" if x < liked + not_liked else "unread"
    days = r.randint(int(cfg["days"][0]), int(cfg["days"][1])) + (0 if by_hand else 1)
    ready = (_day(t) + days) * DAY + int(cfg["read_by_hour"]) * 60
    while weekday(ready) == SUNDAY:
        ready += DAY
    a.letters.append({"to": place, "t": t, "ready": ready, "outcome": outcome, "told": False, "by_hand": by_hand,
                      **({"why": landed[1]} if landed and landed[1] else {})})
    _learn(a, place)
    eng.note(t, "wrote_letter", a, {"to": place, "words": said[:600], "by_hand": by_hand, "cost": cost,
                                    "outcome": outcome, "ready": ready,
                                    **({"landed": landed[0], "why": landed[1]} if landed else {})})
    if landed is None:                                     # judged first, he is already at his writing
        eng._begin(a, t, "idle", a.loc, t + int(cfg["minutes"]), why="writing a letter")
    return True


def letter_words(eng, a, t: int) -> list[dict]:
    """His letters as he knows them: where and when, and the answer only once he has called and been told."""
    w = eng.world
    return [{"to": x["to"], "place": w.premises[x["to"]].name, "sent": fmt(x["t"]),
             "answer": x["told"] if x.get("told") else "none yet: he must call there to learn if it was read"}
            for x in a.letters[-6:]]


def letter_at_the_door(eng, a, pid: str, t: int) -> tuple[float, str | None]:
    """He is asking for work where he has written. If the letter has been read by now he learns how it went, and it
    leans the keeper. Returns the factor and the reason."""
    cfg = eng.world.c["edge.letter"]
    read = [x for x in a.letters if x["to"] == pid and not x.get("told") and x["ready"] <= t]
    if not read:
        return 1.0, None
    said = {"liked": ("it was read and liked", float(cfg["liked_factor"]), "his letter was liked"),
            "not_liked": ("it was read and not liked", float(cfg["not_liked_factor"]), "his letter was not liked"),
            "unread": ("nobody remembers it", 1.0, "nobody remembers his letter")}
    for x in read:                                       # he learns of them all; the last that anyone read is the one that counts
        x["told"] = said[x["outcome"]][0] + (f" ({x['why']})" if x.get("why") and x["outcome"] != "unread" else "")
    counts = [x for x in read if x["outcome"] != "unread"] or read
    return said[counts[-1]["outcome"]][1:]


# ---------------------------------------------------------------- the pawnbroker
def is_pawnbroker(w, pid: str) -> bool:
    return _trade(w.premises[pid]) == "pawnbroker"


def redeem_price(w, rec: dict, t: int) -> int:
    cfg = w.c["edge.pawn"]
    months = max(1, -(-(t - rec["t"]) // (30 * DAY)))
    units = -(-rec["loan"] // money.parse(str(cfg["interest_per"])))
    return rec["loan"] + money.parse(str(cfg["ticket"])) + months * units * money.parse(str(cfg["interest"]))


def pawn(eng, a, place: str, what: str, t: int) -> bool:
    w, cfg = eng.world, eng.world.c["edge.pawn"]
    what = what.strip().lower()
    if a.loc != place or not is_pawnbroker(w, place) or not w.is_open(place, t) or not eng.someone_serving(place):
        eng.note(t, "refused", a, {"intent": "pawn", "why": "no pawnbroker open here"})
        return False
    if what not in a.things or what not in cfg["loans"]:
        eng.note(t, "refused", a, {"intent": "pawn", "why": "he has no such thing to pledge"})
        return False
    lo, hi = (money.parse(str(v)) for v in cfg["loans"][what])
    loan = lo + int((hi - lo) * eng._rng(a, salt=4703).random()) // 4 * 4          # to the penny
    a.things.remove(what)
    a.pawned.append({"what": what, "at": place, "t": t, "loan": loan})
    eng.transfer(t, f"biz:{place}", a.id, loan, f"lent on his {what}")
    eng.note(t, "pawned", a, {"what": what, "loan": loan})
    eng._begin(a, t, "idle", a.loc, t + int(w.number("talk.minutes")), why="at the pawnbroker's counter")
    return True


def redeem(eng, a, place: str, what: str, t: int) -> bool:
    w = eng.world
    what = what.strip().lower()
    rec = next((x for x in a.pawned if x["what"] == what and x["at"] == place), None)
    if a.loc != place or rec is None or not w.is_open(place, t) or not eng.someone_serving(place):
        eng.note(t, "refused", a, {"intent": "redeem", "why": "nothing of his is pledged here, or the shop is shut"})
        return False
    price = redeem_price(w, rec, t)
    if eng.balance(a.id) < price:
        eng.note(t, "could_not_pay", a, {"wanted": f"his {what} back", "price": price})
        return False
    eng.transfer(t, a.id, f"biz:{place}", price, f"redeemed his {what}")
    a.pawned.remove(rec)
    a.things.append(what)
    eng.note(t, "redeemed", a, {"what": what, "price": price})
    eng._begin(a, t, "idle", a.loc, t + int(w.number("talk.minutes")), why="at the pawnbroker's counter")
    return True


def things_words(eng, a, t: int) -> dict:
    w = eng.world
    return {"on_you": list(a.things),
            **({"in_pawn": [{"what": x["what"], "at": x["at"], "place": w.premises[x["at"]].name,
                             "lent": money.fmt(x["loan"]), "to_redeem": money.fmt(redeem_price(w, x, t))}
                            for x in a.pawned]} if a.pawned else {})}


def looks_factor(eng, a) -> tuple[float, str | None]:
    """A man with his coat in pawn in winter looks it when he asks for work."""
    cfg = eng.world.c["edge.pawn"]
    if any(x["what"] in cfg["shows"] for x in a.pawned):
        return float(cfg["shows_factor"]), "no coat on him"
    return 1.0, None


# ---------------------------------------------------------------- a bet
def runner_about(eng, pid: str, t: int) -> bool:
    cfg = eng.world.c["edge.bet"]
    return weekday(t) != SUNDAY and _day_rng(eng, t, 4704, pid).random() < cfg["runner_about"]


def bet(eng, a, place: str, stake_words: str, on: str, t: int) -> bool:
    w, cfg = eng.world, eng.world.c["edge.bet"]
    if a.loc != place or w.premises[place].type != "pub" or not w.is_open(place, t):
        eng.note(t, "refused", a, {"intent": "bet", "why": "not in an open public house"})
        return False
    if not runner_about(eng, place, t):
        eng.note(t, "no_runner", a, {"why": "nobody here is taking bets today"})
        return False
    if not (int(cfg["from_hour"]) * 60 <= minute_of_day(t) < int(cfg["until_hour"]) * 60):
        eng.note(t, "no_runner", a, {"why": "the runner takes bets before the afternoon's racing only"})
        return False
    try:
        stake = money.parse(str(stake_words))
    except (ValueError, TypeError):
        stake = 0
    if on not in cfg["prices"] or stake <= 0 or stake > money.parse(str(cfg["most"])):
        eng.note(t, "refused", a, {"intent": "bet", "why": "no such bet, or more than the runner will take"})
        return False
    if eng.balance(a.id) < stake:
        eng.note(t, "could_not_pay", a, {"wanted": "a bet", "price": stake})
        return False
    to_one, chance = cfg["prices"][on]
    r = eng._rng(a, salt=4705)
    won = r.random() < chance
    paid_out = r.random() >= cfg["welsh"]
    eng.transfer(t, a.id, "pool:beyond", stake, "a bet with a bookmaker's runner")
    settle = _day(t) * DAY + int(cfg["settled_hour"]) * 60
    a.bets.append({"at": place, "t": t, "stake": stake, "on": on, "to_one": to_one, "won": won, "pays": paid_out,
                   "settle": settle, "done": False})
    eng.note(t, "placed_bet", a, {"stake": stake, "on": on, "to_one": to_one, "won": won})
    eng._begin(a, t, "idle", a.loc, t + int(w.number("talk.minutes")), why="a word with the runner")
    return True


def collect(eng, a, place: str, t: int) -> bool:
    w = eng.world
    due = [x for x in a.bets if x["at"] == place and not x["done"] and x["settle"] <= t]
    if a.loc != place or not due or not w.is_open(place, t):
        eng.note(t, "refused", a, {"intent": "collect", "why": "nothing settled to collect here"})
        return False
    for x in due:
        x["done"] = True
        if not x["won"]:
            eng.note(t, "bet_lost", a, {"stake": x["stake"], "on": x["on"]})
        elif not x["pays"]:
            eng.note(t, "runner_gone", a, {"owed": x["stake"] * (x["to_one"] + 1)})
        else:
            sum_ = x["stake"] * (x["to_one"] + 1)
            eng.transfer(t, "pool:beyond", a.id, sum_, "winnings from a bookmaker's runner")
            eng.note(t, "bet_won", a, {"paid": sum_, "on": x["on"]})
    eng._begin(a, t, "idle", a.loc, t + int(w.number("talk.minutes")), why="a word with the runner")
    return True


def bet_words(eng, a, t: int) -> list[dict]:
    """His bets as he knows them: the result only once it is settled, and whether he is paid only when he collects."""
    w, out = eng.world, []
    for x in a.bets:
        if x["done"]:
            continue
        line = {"at": x["at"], "place": w.premises[x["at"]].name, "stake": money.fmt(x["stake"]),
                "on": f"{x['on']} at {x['to_one']} to 1"}
        if x["settle"] > t:
            line["result"] = "not known until " + hhmm(minute_of_day(x["settle"]))
        else:
            line["result"] = ("won: " + money.fmt(x["stake"] * (x["to_one"] + 1)) + " to collect there") if x["won"] else "lost"
        out.append(line)
    return out


# ---------------------------------------------------------------- a stationer's (ledger job 28)
def stationer_sells(w, pid: str) -> list[str]:
    """What the shop sells him to write with, if it is one of the district's stationers; else nothing."""
    if "edge.stationer" not in w.c or pid not in w.premises:
        return []
    cfg, p = w.c["edge.stationer"], w.premises[pid]
    return list(cfg["sells"]) if p.type == "small_shop" and _trade(p) in cfg["at_trades"] else []


def buy(eng, a, place: str, what: str, t: int) -> bool:
    w = eng.world
    what = what.strip().lower()
    sells = stationer_sells(w, place)
    if a.loc != place or not sells or not w.is_open(place, t) or not eng.someone_serving(place):
        eng.note(t, "refused", a, {"intent": "buy", "why": "no stationer open here"})
        return False
    if what not in sells:
        eng.note(t, "refused", a, {"intent": "buy", "why": "a stationer here sells " + " and ".join(sells) + ", not that"})
        return False
    if what in a.things:
        eng.note(t, "refused", a, {"intent": "buy", "why": f"he has a {what} on him already"})
        return False
    price = w.amount("price." + what)
    if eng.balance(a.id) < price:
        eng.note(t, "could_not_pay", a, {"wanted": f"a {what}", "price": price})
        return False
    eng.transfer(t, a.id, f"biz:{place}", price, f"a {what}")
    a.things.append(what)
    eng.note(t, "bought", a, {"what": what, "price": price})
    eng._begin(a, t, "idle", a.loc, t + int(w.number("talk.minutes")), why="at the stationer's counter")
    return True


def diary_words(a) -> str:
    """What he writes his day down on each night: a scrap of paper until he owns a notebook (job 28)."""
    return ("each night you write your day down in your notebook" if "notebook" in a.things
            else "each night you write your day down on a scrap of paper, having no notebook")


def here_words(eng, a, t: int) -> dict:
    """What he can see is to be had where he stands."""
    w, out = eng.world, {}
    p = w.premises[a.loc]
    if p.type in ("gateway", "beyond"):
        return out
    if sells_papers(w, a.loc) and w.is_open(a.loc, t):
        out["newspaper"] = money.fmt(w.amount("price.newspaper"))
    if is_pawnbroker(w, a.loc):
        out["pawnbroker"] = True
    if (sells := stationer_sells(w, a.loc)) and w.is_open(a.loc, t):
        out["stationer"] = {x: money.fmt(w.amount("price." + x)) for x in sells}
    if p.type == "pub" and w.is_open(a.loc, t) and runner_about(eng, a.loc, t):
        cfg = w.c["edge.bet"]
        out["a_man_taking_bets"] = {"until": hhmm(int(cfg["until_hour"]) * 60), "most": str(cfg["most"]),
                                    "on": {k: f"{v[0]} to 1" for k, v in cfg["prices"].items()}}
    return out
