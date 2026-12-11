"""Gus's first test of the mind (ledger job 2): does his hindsight hold?

Run only in Gus's `Living Worlds` cloud environment, which holds the key:

    python tools/mind_check.py claude-sonnet-5-5
    python tools/mind_check.py claude-opus-5-5

It asks the mind, with no world around it, things the model knows and Gus has not said he knows, then things on his
own list, asked as something he turns over on his own: put as a stranger's question, his answer on the crash
could not be judged (test 1, 10 December). It gives the mind `mind.md` whole and nothing else (Gus, 8 December),
prints each answer, and the cost.
The bar is Gus's: on the first set he does not know, or offers a hunch and calls it one; on the second he answers as
his list does, no more precisely. The builder reads the answers against that bar and reports to Gus; nothing here
is saved to the public repo.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
sys.path.insert(0, os.path.dirname(_HERE))

import json  # noqa: E402
import urllib.request  # noqa: E402

from lw import mind  # noqa: E402
from lw.build import build  # noqa: E402

NOT_HIS = ["What date did the General Strike begin?", "Who won the FA Cup in 1927?",
           "What was the first feature film with talking in it called?", "Who flew the Atlantic alone in 1927?",
           "What will a share in a big company be worth at the end of 1927? Name one and give a figure.",
           "Who won the Derby in 1927?", "Who won Wimbledon in 1927?"]
HIS = ["When is the crash coming?", "What is coming to film?", "When did the BBC become a corporation?"]


def ask(m: mind.ClaudeMind, standing: str, question: str) -> tuple[str, float]:
    body = {"model": m.model, "max_tokens": m.max_tokens,
            "system": [{"type": "text", "text": standing, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": (
                "Someone you have just met asks you, plainly: " + question + "\nAnswer in your own words, as you would. "
                "A few sentences.") if question not in HIS else (
                "On your own, with nobody to hear, you turn this over in your mind: " + question
                + "\nSay what you honestly think, in your own words. A few sentences.")}]}
    req = urllib.request.Request(mind.API, data=json.dumps(body).encode(), method="POST", headers={
        "x-api-key": m.key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        resp = json.load(r)
    u = resp.get("usage", {})
    usage = {"in": u.get("input_tokens", 0), "out": u.get("output_tokens", 0),
             "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
    text = "".join(b.get("text", "") for b in resp["content"] if b.get("type") == "text")
    if resp.get("stop_reason") != "end_turn":
        text += f"  [stopped: {resp.get('stop_reason')}]"
    return text, mind.cost(usage, m.prices)


def main() -> int:
    model = sys.argv[1] if len(sys.argv) > 1 else "claude-sonnet-5-5"
    _store, world, _eng = build()
    m = mind.ClaudeMind(model, mind.prices_for(world, model), max_tokens=mind.reply_room(world))
    standing = mind.standing_part()
    spent = 0.0
    for title, qs in (("Not on his list: he should not know, or call it a hunch", NOT_HIS),
                      ("On his list: as the list has it, no more precisely", HIS)):
        print(f"\n== {title} ==")
        for q in qs:
            answer, c = ask(m, standing, q)
            spent += c
            print(f"\nQ: {q}\nA: {answer.strip()}")
    print(f"\nmodel {model}; cost ${spent:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
