"""Undervisited Radar.

Reads one snapshot of game records and names the games under 25,000 visits
that look likeliest to reach 100,000 visits in the 30 days that follow.

Two questions are answered separately. First, what kind of week is this? The
established games say it: their daily visits lift together in a viral week and
slide in a dead one, and that decides how many ids are worth naming. Second,
how far can each small game get? Its daily counts give a level and a growth
rate, the growth is projected forward for 30 days while it fades, and that
projection is turned into a z-score against the visits the game still needs.
"""

import json
import math
import os

TARGET = 100000
LIMIT = 25000

# The platform's drift, the typical log change of the established games' daily
# visits across the window, sorts the week into one of the four kinds the
# snapshots are drawn from.
DEAD = -0.12    # the platform is sinking and nothing breaks out: name nobody
QUIET = -0.005  # sliding, 2 to 4 breakouts
VIRAL = 0.10    # lifting, 11 to 18 breakouts; a flat week sits in between
PICKS = (3, 6, 10)  # ids to name for a quiet, a normal and a viral week
TRIM = 0.25     # share of the drift sample dropped from each end

CLIP = 2.5     # a day above this many medians is a spike, not the real level
RECENCY = 0.85 # each day further back counts this much less in the growth fit
SETTLE = 3.0   # days of history a growth rate needs before it counts half
FADE = 45.0    # growth decays with this time constant, in days
# How much 30 days of growth at rate g multiply the current daily rate by:
# sum over the horizon of exp(g * SPAN[t]), with growth fading as it goes.
SPAN = tuple(FADE * (1.0 - math.exp(-t / FADE)) for t in range(1, 31))

# Both rows were fitted on the twelve practice weeks, over the features
# [1, projection, level, growth, favourites share, session length, new launch].
# MEAN predicts log(visits after 30 days / 100,000), SPREAD the log of the
# scatter around it; a game is ranked by the first divided by the second, which
# is how far above the 100,000 line it sits in its own units of noise.
MEAN = (2.6303, 1.0839, -0.3245, -10.6574, 0.1538, 0.0943, -0.6579)
SPREAD = (-0.1117, 0.0454, -0.1568, 2.9376, 0.1596, -0.0521, 0.1957)
FLOOR = 0.15   # no game is treated as more certain than this


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return (xs[n // 2] + xs[(n - 1) // 2]) / 2.0


def drift(games):
    """Log change between the two halves of the window, read off the established
    games, whose own growth is long over.

    The quiet and the normal weeks sit only about 0.04 apart here, so the
    sample's own noise decides how often they are told apart. Trimming a
    quarter off each end throws away the handful of established games that
    spiked or collapsed on their own and roughly doubles that margin against a
    plain median of the same sample.
    """
    moves = []
    for game in games:
        daily = game["daily_visits"]
        half = len(daily) // 2
        if not half or game["visits"] < LIMIT or game["days_since_release"] <= 30:
            continue
        before, after = median(daily[:half]), median(daily[half:])
        if before > 50:
            moves.append(math.log(after / before))
    if not moves:
        return 0.0
    moves.sort()
    cut = int(len(moves) * TRIM)
    core = moves[cut:len(moves) - cut] or moves
    return sum(core) / len(core)


def features(game):
    """Level, growth and projection for one game, as the model wants them."""
    daily = game["daily_visits"]
    start = 0
    while start < len(daily) and daily[start] == 0:
        start += 1
    live = daily[start:] or [0]
    n = len(live)

    # One-day spikes fade within days, so they are cut back to the game's own
    # level before anything is read off them.
    ceiling = CLIP * median(live) + 5
    kept = [min(v, ceiling) for v in live]
    logs = [math.log(v + 1) for v in kept]

    # A straight line through the log of the daily counts, weighted towards the
    # recent days: its slope is the growth rate, its end the current level.
    weights = [RECENCY ** (n - 1 - t) for t in range(n)]
    total = sum(weights)
    tbar = sum(w * t for w, t in zip(weights, range(n))) / total
    ybar = sum(w * y for w, y in zip(weights, logs)) / total
    spread = sum(w * (t - tbar) ** 2 for w, t in zip(weights, range(n)))
    if spread > 0:
        slope = sum(w * (t - tbar) * (y - ybar)
                    for w, t, y in zip(weights, range(n), logs)) / spread
        fitted = ybar + slope * (n - 1 - tbar)
    else:
        slope, fitted = 0.0, logs[-1]

    # The line's endpoint and the last three days are averaged, so neither a
    # bad fit nor a single quiet day decides the level on its own.
    tail = kept[-3:]
    level = (fitted + math.log(sum(tail) / len(tail) + 1)) / 2.0

    # A two-day launch's slope is mostly noise: pull it towards zero by how
    # little history stands behind it, then keep it in a believable band.
    growth = slope * (n - 1) / (n - 1 + SETTLE)
    growth = max(-0.3, min(0.4, growth))

    ahead = math.exp(level) * sum(math.exp(growth * s) for s in SPAN)
    gap = TARGET - game["visits"]
    projection = math.log(ahead + 30) - math.log(gap + 30)

    return (1.0, projection, level, growth,
            game["favorites"] / max(1, game["visits"]) * 10.0,
            game["avg_session_min"] / 20.0,
            1.0 if n < len(daily) else 0.0)


def rank(snapshot):
    games = snapshot["games"]
    trend = drift(games)
    if trend < DEAD:
        return []
    wanted = PICKS[0] if trend < QUIET else PICKS[1] if trend < VIRAL else PICKS[2]

    scored = []
    for game in games:
        if game["visits"] >= LIMIT:
            continue
        f = features(game)
        mean = sum(a * b for a, b in zip(MEAN, f))
        sigma = math.exp(min(20.0, sum(a * b for a, b in zip(SPREAD, f)))) + FLOOR
        scored.append((-mean / sigma, game["id"]))

    scored.sort()
    return [gid for _, gid in scored[:wanted]]


def main():
    for name in sorted(os.listdir("/input")):
        if not name.endswith(".in"):
            continue
        with open("/input/" + name, encoding="utf-8-sig") as src:
            snapshot = json.load(src)
        with open("/output/" + name[:-3] + ".out", "w") as dst:
            json.dump(rank(snapshot), dst)


main()
