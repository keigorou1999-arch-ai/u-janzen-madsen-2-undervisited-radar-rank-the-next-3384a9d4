# Undervisited Radar

Ranks the small Roblox-style games (under 25,000 visits) most likely to pass 100,000 visits in the next 30 days.

- Reads the platform trend from established games to tell the kind of week; a falling platform means an empty list.
- Scores each eligible game with a small logistic model (robust growth rate, current level, visits still needed, spikes, favorites, session length).
- Lists 3, 6 or 10 games for quiet, normal or viral weeks.

Run: `python3 main.py` reads `/input/*.in` and writes `/output/*.out`.

Built for make.fun's "Undervisited Radar" bounty. MIT licensed.
