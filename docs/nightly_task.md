# The nightly run: the scheduled task (ledger job 13)

Gus's answers of 11 December: it runs at 03:17 London time; every day's history is kept, and only the last few whole
saves. This page holds what the task needs and the words of its prompt, so that it can be made once Gus has said
where the days are kept and which model runs the task (`docs/FOR_GUS.md`, section 1). Nothing is scheduled yet.

## What it needs

- **Gus's `Living Worlds` environment.** The key for his mind (`LIVING_WORLDS_API_KEY`) is set there and nowhere else.
- **The Claude Code Remote connector, added on the task's page.** A scheduled run starts in a fresh session with no
  repos on its disk; it attaches them with that connector's `add_repo`. The judge's first night (11 December, 02:17)
  had no connector, ran twelve seconds and filed nothing.
- **Three repos side by side:** `living-worlds` (the engine, read), `living-worlds-gus` (`mind.md`, read) and the
  private store of saved days (push). The store must be private: his thoughts and diary can name his family.
- **The model his mind runs on:** the one Gus picks in the blind test (job 14). `MODEL` below stands for it.

## Each night

`tools/nightly.py` reads the latest whole save from the store, runs the next day with his mind, the author and his
diary, adds the day's history to the store (`days/day-NN/`: `diary.md`, `account.txt`, `history.jsonl.gz`,
`day.json`), keeps the last three whole saves, and pushes. If the mind or the author cannot be reached or read, or
the credit has run out, nothing is added: the next night tries the same day again. Gus reads the diary in the morning
at `days/day-NN/diary.md` in the store, on GitHub.

## The prompt (to be made with `MODEL` and the store's name filled in)

> You are the nightly run of Gus's simulator Living Worlds (GitHub owner `guschatwin-byte`). Gus does not write code
> and is asleep. You run one command and report; you build nothing and change nothing else.
>
> 1. Attach three repos with the add_repo tool, once each, and clone each into the same folder, side by side, as it
>    tells you: `living-worlds` (read), `living-worlds-gus` (read) and `STORE` (push). If any is refused, change
>    nothing, say exactly what was refused, and end.
> 2. In `living-worlds`, run `pip install -r requirements.txt` if PyYAML is missing.
> 3. In `living-worlds`, run `python tools/nightly.py MODEL ../STORE --push`, with a timeout of at least an hour.
>    Do not run it twice, and do not retry it if it fails.
> 4. Never print, copy or move `LIVING_WORLDS_API_KEY`, `mind.md` or anything from the store anywhere else.
>
> End with the one line the command printed, and if it failed, what failed, in plain English with British spelling.
