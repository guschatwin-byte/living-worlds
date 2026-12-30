# The people around him have minds of their own (ledger job 70)

Gus, 27 December 2026, 08:38, in a project chat: "Yes, do that all now", to a question that ended "then give minds to
the 10 people around him?". It was put to him as a change to his decision of 6 December that 1927 Gus is the only mind.
The design is his own of 30 November: detail "only around the agent ... full intelligent agents in his close circle,
profiled or scripted characters beyond them".

## Why

On 15 January 1927 Gus went between Savoy Hill and Odhams three or four times and got nowhere. Nobody in the world ever
wanted anything of him: they answered when he spoke, as strangers would, and forgot him when he left. "Everyone I asked
today knew places and nobody knew people," he wrote on the 13th: whoever wrote their words was told to name nobody.

## What it does (`lw/circle.py`)

- **Who.** Up to ten of the people he has had most to do with in the last fortnight: things he has said to them, working
  for them, an evening arranged, money owed. The pack weighs each. Nobody is picked by hand; someone he stops seeing
  drops out. Never a public figure or anyone alive today (rule 2).
- **When.** Once a day, at half past five in the morning, each thinks about him as themselves.
- **What they see** (`build_circle_request` in `lw/brainslot.py`). Who they are, what has happened to them lately, when
  they are next at work, what has passed between the two of them, whom they know (workmates first), and what they could
  do about him. Not where he is, what he has on him, what he thinks or where he comes from (rule 4).
- **What they say.** What they make of him, whether they have warmed or cooled, and one thing to do about him today:

| What | How it happens |
|---|---|
| Nothing | Offered first, and said to be what most people do on most days |
| Tell him something | If their paths cross |
| Go and look for him | In their own time, where the two have met, never leaving a post; he may not be there |
| Speak for him, or against him | To someone they know, when they next see them. Dice say whether it lands; if it does, the listener thinks better or worse of him, which tells when he asks them for work |
| Lend him the price of a meal | If he is short; he owes it |
| Offer him a turn of work | Only those who take people on, on the usual terms; dice say whether there is one to give |

- **When one comes up to him** he is told who, and what they said (`come_to_you`). If he was only passing the time he
  turns to them; at his work, they catch him as he leaves off. It can be a turning point that Gus is asked about.
- **When he speaks to one of them,** whoever writes their words is given what they make of him, what they meant to do,
  what others have told them of him, and the names of people they know, whom they may now mention.

## Both sides (rule 10)

Right: a word put in, a turn offered, a loan, something he needed to know, somebody glad to see him. Wrong: a word
against him, somebody cooling, a walk to find him for nothing, a good word that is not listened to.

## What it rests on

The size is Gus's. Every other figure (`circle.` in the pack) is a guess. A thought is in the log (`circle_thought`) with
what it cost, and is handed back word for word when a day is played again (rule 6). Gus and 1927 Gus are never shown
one: only what is said and done.

A day saved before this has the hour added when it is next picked up; a day begun before it is finished as it was begun.

## Not done

They think of nobody but him, and once a day only. They cannot introduce him in person, bring a friend, refuse to serve
him, or fall out with each other over him. Nothing they decide touches their own work, home or friends.

## 30 December 2026: they should sometimes act (ledger job 72)

Gus, after the independent review: "The ten around him should sometimes act; they did nothing in 18 of 20 thoughts."
Their brief told them that most people do nothing about someone like him, and they obeyed. The brief (`CIRCLE_BRIEF`
in `lw/talk.py`) now gives the reasons people act on those they know, and each of them is shown facts of their own
situation that might bring him to mind (`reasons` in `lw/circle.py`) and how many days it is since they last did
anything about him. What they do still goes through the referee. Whether they now act about as often as people would
is not known until it has run with the real author.
