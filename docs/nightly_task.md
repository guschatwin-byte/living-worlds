# The nightly run: the scheduled task (ledger job 13)

Gus's answers of 11 December: it runs at 03:17 London time; every day's history is kept, and only the last few whole
saves. Of 12 December: the days are kept in his private repo `living-worlds-gus` (history in `days/` on its main
branch, the last few whole saves on its `saves` branch: three, my figure); the task runs on Sonnet 5.5; his Living Worlds chat makes
it, after the blind test (job 14) has picked the model of his mind and that day has been put in as day 1:
`python tools/nightly.py --seed runs/PICK ../living-worlds-gus --push`.

## What it needs

- **Gus's `Living Worlds` environment.** The key for his mind (`LIVING_WORLDS_API_KEY`) is set there and nowhere else.
- **The Claude Code Remote connector, added on the task's page.** A scheduled run starts in a fresh session with no
  repos on its disk; it attaches them with that connector's `add_repo`. The judge's first night (11 December, 02:17)
  had no connector, ran twelve seconds and filed nothing.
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

Made on 12 December by the Living Worlds chat, after Gus picked A in the blind test (job 14): `MODEL` is
`claude-sonnet-5-5`, and the task itself runs on Sonnet 5.5, as he chose. One change from job 19's words: a bare
`sleep 240` in the foreground is refused in these sessions, so the run waits with a loop that ends within ten minutes.

> You are the nightly run of Gus's simulator Living Worlds (GitHub owner `guschatwin-byte`). Gus does not write code
> and is asleep. You run one command and report; you build nothing and change nothing else.
>
> 1. Attach two repos with the add_repo tool, once each, and clone each into the same folder, side by side, as it
>    tells you: `living-worlds` (read) and `living-worlds-gus` (push). If either is refused, change nothing, say
>    exactly what was refused, and end.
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
