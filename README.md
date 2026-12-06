# Undervisited Radar

Given one snapshot of Roblox-style game records, this program names the games
still under 25,000 visits that look likeliest to pass 100,000 visits in the 30
days after the snapshot, surest pick first.

## How it decides

The program answers two questions separately.

**What kind of week is this?** The snapshot never says, but the established
games (25,000 visits or more, released over a month ago) do. Their daily visits
lift together in a viral week, sit flat in a normal one and slide in a quiet
one; in a week where nothing breaks out they slide further still. Comparing the
two halves of each established game's 14-day window and taking a 25% trimmed
mean of those log changes gives one number for the whole platform. Trimming
drops the few games that spiked or collapsed on their own, which roughly
doubles the gap between a quiet week and a normal one measured against the
sample's own noise — that is the only boundary here narrow enough to matter.
Below −0.12 the answer is the empty list, because
nothing is going to break out. Above that, the number decides how long the list
is worth making: 3 ids for a quiet week, 6 for a normal one, 10 for a viral one.
Those lengths are chosen for the scoring rule — a wrong pick above a right one
pushes it down, and once the list is longer than the week's breakouts every
extra pick dilutes the score, so naming 10 games in a quiet week throws points
away.

**How far can each small game get?** Its 14 daily counts give a level and a
growth rate. Days above 2.5 medians are clipped first, since a one-day spike
fades within days and says nothing about the level. A recency-weighted straight
line through the log of the remaining counts supplies both numbers: the slope is
the growth rate, the endpoint (averaged with the last three days) the level. A
two-day launch's slope is almost all noise, so it is shrunk towards zero by how
little history stands behind it. The level is then carried forward 30 days with
the growth fading on a 45-day time constant, and the projected total is compared
with the visits the game still needs to reach 100,000.

That projection, the level, the growth, the favourites share, the session length
and a new-launch flag feed two linear models fitted on the twelve practice
weeks: one predicts the log of a game's visits after 30 days relative to the
100,000 line, the other the scatter around that prediction. Dividing the first
by the second ranks games by how far above the line they sit *in their own units
of noise*, which is what keeps a steady grower ahead of a one-day launch that
happens to have a big first day.

## How well it does

Checked by leaving one practice week out of the fit at a time and ranking that
week with the remaining eleven: all 12 practice weeks pass their bar, at a mean
score of 0.68. On the kit's 13 public examples the checker passes 13 of 13.

## Running it

```
python3 main.py
```

It reads every `/input/*.in` snapshot and writes the ranked ids to the matching
`/output/*.out` as a bare JSON list. Pure standard library, no arguments, no
network; a 340-game snapshot takes about 0.03 s.

```
git clone https://github.com/keigorou1999-arch-ai/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4
```

Built for make.fun's "Undervisited Radar: Rank the Next Roblox Breakout"
bounty. MIT licensed — see [LICENSE](LICENSE).
