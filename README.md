# Undervisited Radar

Ranks the small Roblox-style games (under 25,000 visits) most likely to pass 100,000 visits in the next 30 days.

- Reads the platform trend from established games to tell the kind of week; a falling platform means an empty list.
- Fits each game's growth over its whole history, shrinks it for games with only a few days of data, and projects 30 days of fading growth against the visits it still needs.
- Scores that projection with a small logistic model (with the week's trend, favorites share, session length, new-launch flag).
- Lists 3, 6 or 10 games for quiet, normal or viral weeks.

Checked by leaving one practice week out at a time: 11 of 12 weeks pass.

Run: `python3 main.py` reads `/input/*.in` and writes `/output/*.out`.

Built for make.fun's "Undervisited Radar" bounty. MIT licensed.
