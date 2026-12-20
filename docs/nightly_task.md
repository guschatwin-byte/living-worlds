# The nightly run: the scheduled task (ledger job 13)

**From 20 December 2026 this task is the live run (ledger job 60, `docs/live.md`):** it runs every hour, at seven
minutes past, and its step 3 runs `python tools/live.py step claude-sonnet-5-5 ../living-worlds-gus --push` in the
place of `tools/nightly.py`, because Gus asked for his day to be played as it happens. Everything below is how it stood
as the nightly run, and is what to go back to if live calls are switched off.

Gus's answers of 11 December: it runs at 03:17 London time; every day's history is kept, and only the last few whole
saves. Of 12 December: the days are kept in his private repo `living-worlds-gus` (history in `days/` on its main
branch, the last few whole saves on its `saves` branch: three, my figure); the task runs on Sonnet 5.5; his Living Worlds chat makes
it, after the blind test (job 14) has picked the model of his mind and that day has been put in as day 1:
`python tools/nightly.py --seed runs/PICK ../living-worlds-gus --push`.

## What it needs

- **Gus's `Living Worlds` environment.** The key for his mind (`LIVING_WORLDS_API_KEY`) is set there and nowhere else.
- **The two repos, attached on the task's own page** (Repositories). A session a scheduled task starts has no
  `add_repo` and no connectors (trap 65); repos attached on the page are cloned side by side into `/home/user` before
  it starts. Gus attached them on 13 December. The task is `trig_01QfoVTrVbwXnrBemKEy2bVn` (made again that morning,
  Sonnet 5.5, a fresh session each night); the first one, `trig_01LnrpGVNQ1ArfJxEpGoB4d8`, is paused.
- **Two repos side by side:** `living-worlds` (the engine, read) and `living-worlds-gus` (push), which holds `mind.md`
  and is also the store of saved days. It must stay private: his thoughts and diary can name his family. If main
  there moves while a night is running (a change to `mind.md`, say), the push is refused and that night's day is
  not kept; the next night runs it again.
- **The model his mind runs on:** the one Gus picks in the blind test (job 14). `MODEL` below stands for it.

## Each night

`tools/nightly.py` reads the latest whole save from the store, runs the next day with his mind, the author and his
diary, adds the day's history to the store (`days/day-NN/`: `diary.md`, `account.txt`, `history.jsonl.gz`,
`day.json`), keeps the last three whole saves, and pushes. If the mind or the author cannot be reached or read, or
the credit has run out, nothing is added: the next night tries the same day again. Gus reads the diary in the morning
at `days/day-NN/diary.md` in `living-worlds-gus`, on GitHub.

## The prompt (made with `MODEL`, the blind test's pick, filled in)

Step 1 changed on 13 December (trap 65); the rest is as made. Made on 12 December by the Living Worlds chat, after Gus picked A in the blind test (job 14): `MODEL` is
`claude-sonnet-5-5`, and the task itself runs on Sonnet 5.5, as he chose. One change from job 19's words: a bare
`sleep 240` in the foreground is refused in these sessions, so the run waits with a loop that ends within ten minutes.

> You are the nightly run of Gus's simulator Living Worlds (GitHub owner `guschatwin-byte`). Gus does not write code
> and is asleep. You run one command and report; you build nothing and change nothing else.
>
> 1. The two repos `living-worlds` and `living-worlds-gus` are already on this machine, side by side in the same
>    folder (usually `/home/user`); do not attach or clone anything. If either is missing, change nothing, say
>    exactly which is missing, and end.
> 2. In `living-worlds`, run `pip install -r requirements.txt` if PyYAML is missing.
> 3. In `living-worlds`, run this as a background task, with the longest timeout the tool allows (two hours), because a
>    command in the foreground is stopped at ten minutes:
>    `python tools/nightly.py MODEL ../living-worlds-gus --push > /tmp/night.log 2>&1; echo "exit $?" >> /tmp/night.log`
>    Then stay with it: run `for i in $(seq 1 36); do grep -q '^exit' /tmp/night.log && break; sleep 15; done; tail -3 /tmp/night.log`
>    in the foreground (it ends within ten minutes), again and again, until the last line of `/tmp/night.log` is
>    `exit N`. Never end your reply while it is still running. Do not run it twice, and do not retry it if it fails.
> 4. Never print, copy or move `LIVING_WORLDS_API_KEY`, `mind.md` or anything from the store anywhere else.
>
> End with the last line the command printed before `exit N`, the exit code, and if it failed, what failed, in plain
> English with British spelling.
