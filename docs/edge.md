# More for him to do, and a wider district (ledger jobs 47 and 48)

Gus, 17 December 2026, 22:40: "yes do them now", of the two causes `docs/why_he_waits.md` left open. The code is
`lw/edge.py`; the tests `tests/test_edge.py`. Every figure is in the pack under `edge.`, `see.`, `price.`, `hire.` and
`arrival.things`, graded. This page says what each thing rests on, and what it does not do.

| What he can do | What decides it | Rests on | Right side | Wrong side |
|---|---|---|---|---|
| Ask the way (`ask_way`) | Someone of the district knows, by dice (`see.knows`); what they tell is the nearest places the pack holds | Gus, 12 December (he would ask for directions and use it to find things out). The chance is a guess | Told of up to three places; he knows them from then on | They do not know; or there is none |
| See landmarks | `see.landmarks`: kinds of place anyone could find | A guess at which kinds | | |
| Buy a paper (`buy_paper`) | A penny (`price.newspaper`, unverified). Six places "advertising for a hand", drawn by the day's dice from those that take people on; twice as likely taken on there that day | All guesses. Since 20 December it also carries that morning's real news and football where the record has them (`docs/spine.md`); the advertisements are still guesses | Work heard of, further off than he could see | A penny and twenty minutes for nothing |
| Write a letter (`write_to`) | Judged when sent, by dice: liked, not liked, or never read. He learns only by calling after it is read (one to three days), and asking for work. One letter a day to a place (`days_between`, job 65; until then one he had not asked about barred every other, for ever) | All guesses. Day 3 of the run: he wrote to the BBC and nothing could come of it | Liked: three times likelier when he calls | Not liked: counts against him. Unread: his pennies gone |
| Ask at an office, the BBC, a press, a big shop | `hire.office`, `.broadcaster`, `.press`, `.shop`: low chances, a clerk or the like standing for whoever took people on | Guesses; the pack has no chief clerk or overseer | An afternoon's work with a ladder to messenger and clerk | Usually no |
| Pawn and redeem (`pawn`, `redeem`) | A pawnbroker in the pack (six, from the 1927 directory) lends on his overcoat; redeemed with a ticket and monthly interest | The loan is a guess. The interest is the Pawnbrokers Act 1872 from memory (unverified) | Shillings in hand the same hour | No coat: he looks it when asking for work (`shows_factor`), and must find more than he was lent to get it back |
| Buy at a stationer's (`buy`, job 28) | Any of the district's seven stationers (all from the 1927 directory) sells a notebook (`price.notebook`, 2d) and a pencil (`price.pencil`, 1d), while it is open and someone is serving; one of each is enough | Gus, 13 December: his diary on a rough scrap, "then as he makes his way we can make it more appropriate". Both prices are guesses (unverified); which things are sold is the builder's choice | A book of his own: from that day his diary is kept in it, and his dashboard shows its ruled page | Pennies he may want for a bed or a meal; no stationer open, or nobody serving |
| Bet (`bet`, `collect`) | A runner is in about half the public houses on a day but Sunday (dice by house and day); favourite, middling or outsider at the pack's prices, each a little under fair | All guesses. No race or horse is named: nothing is a real result | A win, paid that evening in the same house | A loss; or a win and no runner to pay (3 in 100) |

## What his mind is shown (standing rule 4)

Only what he did, holds or was told: his things and what is in pawn; today's paper; his letters, with no answer until
he has called and been told; his bets, with no result before six; the places he has been told of; the landmarks; and,
where he stands, whether a paper is sold, a pawnbroker keeps the shop, a stationer has a notebook and a pencil (and
their prices), or a man is taking bets. And what he writes his day down on each night: a scrap of paper, or his
notebook once he has one (job 28). And whatever he tried that day that did not
come off, how often, and why (`did_not_come_off`, job 65). How a letter went
and whether a bet won are decided when made (so the same seed gives the same history) and kept from him until then.

## Decided here, not by Gus, and why

- **He has an overcoat.** Gus settled his money, not his clothes. It is the one thing he can pledge. Told to Gus in
  the chat, 17 December.
- **Betting is not stopped.** Cash betting off the course was unlawful in 1927. Gus, 8 December: no arrest until
  police exist. When they do, this needs its risk.

## Not done

- A letter counts only towards being taken on. One that carries an idea and asks for nothing is judged the same way:
  nobody at the place reads the idea or answers it (seen in job 65).
- No racing results: by Gus's word of 20 December there are none (the paper's news and football are job 57,
  `docs/spine.md`).
- Nobody but 1927 Gus does any of this; the district's people do not pawn, bet or write.
- He cannot sell a thing outright, or buy anything but food, drink, a bed, a seat, a paper, a stamp, a notebook and
  a pencil. A pencil changes nothing yet: his diary is shown in pencil either way.
- Not run with the real mind: the key is only in his Living Worlds environment. Whether he now waits less is for the
  first nights after this to show.

## 30 December 2026: a letter is read for what it says (ledger job 73)

"Seen and left: nobody reads an idea sent in a letter" (23 December) is mended. A letter is now judged against the place it
is sent to before the dice (`lw/words.py`): how it would land moves how often it is liked or held against him, and he is
told why when he calls. Some of every kind still go unread.
