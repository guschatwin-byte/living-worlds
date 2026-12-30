"""Three busy days with every new part in play at once (ledger jobs 71 to 77).

His real mind and the real author can only be had in his Living Worlds environment, so nothing built on 30 December
2026 had been played with them when it was saved. This plays three days with a mind that tries every kind of step and
an author that tells, gives, names true things and judges his words in every way the briefs allow, including ways
that are wrong (ids that are not theirs to give, lists where a word is wanted), so that whatever a real reply holds,
the world carries on and the log plays back.
"""
import json
import random

from lw import finds, live, mind
from lw.arrival import arrive
from lw.build import build
from lw.clock import DAY
from lw.feedback import ReplayAuthor, ReplayMind, logged_choices, logged_replies
from lw.talk import StandInAuthor


class Busy(mind.StandInMind):
    """Tries everything: talk, ask for work, ask the way, letters, papers, beds, meals, bets, going about."""

    def __init__(self):
        self.r = random.Random(1927)
        self.biggest = 0

    def decide(self, standing, request):
        self.biggest = max(self.biggest, len(json.dumps(request)))             # what his mind is shown can be written out
        r, t, you, here = self.r, request["t"], request["you"], request["here"]
        people = request["people_here"]
        near = [n for n in request["nearby"] if n["open"]] + [n for n in request.get("landmarks", ()) if n["walk_minutes"] < 9]
        know = [p for p in you.get("places_you_know", ()) if p.get("open")]
        steps = []
        roll = r.random()
        late = t % DAY >= 21 * 60 or t % DAY < 5 * 60
        if late and you.get("bed") == "none for tonight":
            beds = [n for n in request["nearby"] if n.get("bed")]
            steps = [{"do": "take_bed", "at": here["id"]}] if here.get("bed") else ([{"do": "move", "to": beds[0]["id"]}, {"do": "take_bed", "at": beds[0]["id"]}] if beds else [])
        elif late and you.get("home"):
            steps = [{"do": "move", "to": you["home"]}, {"do": "sleep", "until": t + 420}]
        elif you.get("agreed") and roll < 0.25:
            steps = [{"do": "move", "to": you["agreed"][0]["at"]}, {"do": "work", "until": t + 300}]
        elif you["hunger"] in ("hungry", "famished") and here.get("meal"):
            steps = [{"do": "eat", "at": here["id"], "meal": here["meal"]["key"]}]
        elif people and roll < 0.30:
            steps = [{"do": "ask_for_work", "to": r.choice(people)["id"], "say": "I can see you are pressed. Give me the worst job you have till it is done."}]
        elif people and roll < 0.55:
            steps = [{"do": "talk", "to": r.choice(people)["id"], "say": r.choice(["What goes on round here that a man should know of?", "Who is worth knowing in this street?", "What is new in your trade?"])}]
        elif people and roll < 0.62:
            steps = [{"do": "ask_way", "to": r.choice(people)["id"], "for": r.choice(["wireless", "newspaper office", "pawnbroker", "theatre"]), "say": "Where would I find it?"}]
        elif roll < 0.70:
            steps = [{"do": "write_to", "at": here["id"], "say": "Sir, I have run kitchens and kept books and would be of use to you."}]
        elif roll < 0.75 and here.get("newspaper"):
            steps = [{"do": "buy_paper", "at": here["id"]}]
        elif roll < 0.78:
            steps = [{"do": "bet", "at": here["id"], "stake": "6d", "on": "outsider"}, {"do": "work", "until": t + 60}]      # mostly turned away
        if not steps:
            go = r.choice(know or near or [here])
            steps = [{"do": "move", "to": go["id"]}, {"do": "idle", "until": t + r.randint(5, 40), "why": "looking about"}]
        return {"thought": "On we go.", "intents": steps, "model": "busy",
                "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}


class Chatty(StandInAuthor):
    """Says everything a reply may say, and some things it may not."""

    def __init__(self):
        self.n = 0

    def write(self, req):
        self.n += 1
        n = self.n
        who = req.get("people_you_know") or []
        patch = req.get("your_patch") or []
        gives = {}
        if who and n % 2:
            gives["name"] = who[n % len(who)]["id"]
        if patch and n % 3:
            gives["place"] = patch[n % len(patch)]["id"]
        if n % 4 == 0:
            gives["favour"] = ("a_word", "something_to_eat", "the moon", ["not", "a", "word"])[(n // 4) % 4]
        if n % 7 == 0:
            gives = {"name": "nobody-at-all", "place": 12, "favour": None}             # none of it theirs to give
        out = {"reply": f"Well now. ({n})", "model": "chatty", "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0,
               "true_now": [f"The house takes its bread from the baker over the way, and has done these {n} weeks.", 7, ""][: 1 + n % 3],
               "gives": gives, "genuine_told": [g["id"] for g in req.get("genuine", ())] + ["not-a-find"]}
        if n % 11 == 0:
            out.update(true_now="not a list", gives=["not", "a", "dict"], genuine_told="television-ltd")
        if n % 13 == 0:
            return {"reply": None, "unreadable": "{", "model": "chatty", "usage": {}, "cost_usd": 0.0}
        return out

    def weigh(self, req):
        self.n += 1
        return {"lands": ("well", "fairly", "poorly", "badly", "splendidly")[self.n % 5], "why": "As it struck me.", "model": "chatty",
                "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}


def test_three_days_of_everything_run_through_and_play_back_the_same():
    store, world, eng = build()
    gus = arrive(eng)
    busy, chatty = Busy(), Chatty()
    seen = []

    class Watched(Busy):
        def decide(self, standing, request):
            reply = busy.decide(standing, request)
            point = live.weigh(world, request, reply)                               # a live day weighs every choice
            why = live.possible(eng, gus, reply["intents"], request["t"])           # and checks it could be done
            seen.append((bool(point), why))
            return reply

    run = mind.run_with_mind(eng, 3 * DAY, Watched(), "STANDING", author=chatty)
    assert not run["stopped"], run
    eng.flush()
    events = [{"seq": s, "t": t, "kind": k, "actor": a, "place": p, "data": d} for s, t, k, a, p, d in
              store.db.execute("SELECT seq, t, kind, actor, place, data FROM event ORDER BY seq")]
    kinds = {}
    for e in events:
        if e["actor"] == gus.id or '"to": "gus-1927"' in e["data"]:
            kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    for kind in ("mind_choice", "said", "replied", "words_weighed", "asked_for_work", "was_given", "found", "wrote_letter", "refused"):
        assert kinds.get(kind), (kind, kinds)                                       # every new part was in play
    assert kinds["no_reply"] >= 1                                                   # and an unreadable reply did not stop the day
    assert eng.said_true and finds.has(gus) and gus.own["earlier"] and gus.own.get("heard_of")
    assert all(json.loads(e["data"]).get("why") for e in events if e["kind"] == "refused" and e["actor"] == gus.id)
    assert busy.biggest < 120_000                                                   # what his mind is shown stays a size it can read
    assert any(point for point, _ in seen) and any(why for _, why in seen) and any(why is None for _, why in seen)
    # the same three days from the log: the same history, to the last event (standing rule 6)
    store2, _world2, eng2 = build()
    arrive(eng2)
    replay = mind.run_with_mind(eng2, 3 * DAY, ReplayMind(logged_choices(events)), "STANDING", author=ReplayAuthor(logged_replies(events)))
    assert not replay["stopped"], replay
    eng2.flush()
    again = store2.db.execute("SELECT t, kind, actor, place, data FROM event ORDER BY seq").fetchall()
    first = store.db.execute("SELECT t, kind, actor, place, data FROM event ORDER BY seq").fetchall()
    assert len(again) == len(first)
    assert next(((a, b) for a, b in zip(first, again) if tuple(a) != tuple(b)), None) is None
