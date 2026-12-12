# Butler

A free, private, daily butler you run yourself. Talk to it, tell it what you care about, and it keeps you informed and organized. It's built in the open, and everything here is free.

**Status: early. Most of this is a plan. Only the sports alert example works today.**

## What it's for
- A morning brief: word of the day, a thought for the day, a few sourced stories.
- Sports score and big-play alerts for the teams you pick (baseball first, then the rest).
- Local news and sports, and stories you won't find in one place anywhere else, always with a link to the source.
- Read-aloud books (public domain) and a language tutor.
- A private life planner: family calendar, vacations, retirement and yearly planning, family finances. Your data stays on your own device and nothing of yours is ever sent out.

You choose your interests by talking to it, and you can add more any time.

## Principles
1. **Free.** No paywalls. You can run it, change it and build on it without us.
2. **Private.** Your calendar, plans and money never leave your device. Live feeds like scores and news only come in.
3. **Honest.** Every story links its source. Fringe topics are labeled as entertainment. The model summarizes and translates; it doesn't invent facts, and code does any math.
4. **Not advice.** Simulations and planning tools are for education. They aren't financial, legal or medical advice.

## Try the one thing that works
```
python examples/mlb_alerts.py --team 112 --live        # follow a team (112 = Cubs) in season
python examples/mlb_alerts.py --game 824705 --replay   # replay a finished game's scoring plays
```
It uses the free, unofficial MLB Stats API, only reads data, and has no dependencies beyond Python 3. It's untested during the offseason; live mode will get its first real test in spring.

## What it looks like
Replaying a finished game with the Windows .exe (the scoring plays print as they happened):

![Baseball replay in the Butler alerts program](screenshots/butler-alerts-baseball-replay.png)

![Football replay in the Butler alerts program](screenshots/butler-alerts-football-replay.png)

Both images are the program's real output for those commands, drawn as a text picture. They show public game data only.

## Baseball and NFL alerts
- **Free.** No paid account or API key. You need Python 3 and an internet connection. A Windows .exe (no Python needed) is on the Releases page.
- **Private.** The scripts only read free public score feeds (MLB's Stats API now; the NFL example will use ESPN's public scoreboard). They run on your computer, send nothing about you anywhere, and store nothing. The only traffic is the score request itself, which includes the team or date you asked for.
- **Fragile.** These feeds are unofficial. They can change or break without warning.
- **Try it:** `python examples/nfl_alerts.py` gives a team menu, then live alerts or a replay of the team's newest finished 2026 game (`--team DET --replay`).

Not affiliated with MLB

Not affiliated with the NFL

## Roadmap
1. Sports alerts (baseball, basketball, hockey, then football, soccer, UFC, boxing)
2. Interest picker and daily brief
3. Family calendar and money planner with Monte Carlo (math in code)
4. Books, read-aloud and language tutor
5. One-click installer and a plain-English setup guide

## Also from the lab: Family Ledger Starter
A free, blank, private family budget and calendar that runs on your own computer (Windows .exe or a browser file for Mac and Windows). Start with it, then ask Claude to make it better: https://github.com/receiptsfromthelab-cmyk/Family-Ledger-Starter

## Follow along
Receipts From The Lab: https://github.com/receiptsfromthelab-cmyk

Build log, videos and newsletter: coming soon.

## License
MIT. See LICENSE.
