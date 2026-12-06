import json, math, os

# logistic weights: bias, projection, projection*trend, favorites, session, new launch
W = [-2.046, 1.686, -2.225, 1.348, 0.64, -0.319]
SHRINK = 3.0  # days of history a growth rate needs before it is trusted half
H = 30.0      # growth fades with this time constant (days)


def med(a):
    a = sorted(a)
    n = len(a)
    return (a[n // 2] + a[(n - 1) // 2]) / 2


def drift(games):
    # platform trend: established games, second half vs first half of the window
    r = []
    for x in games:
        d = x["daily_visits"]
        h = len(d) // 2
        if x["visits"] >= 25000 and x["days_since_release"] > 30 and h:
            a, b = med(d[:h]), med(d[h:])
            if a > 50:
                r.append(math.log(b / a))
    return med(r) if r else 0.0


def feats(x, dr):
    act = [v for v in x["daily_visits"] if v > 0] or [0]
    n = len(act)
    m = med(act)
    cap = [min(v, 2.5 * m + 5) for v in act]  # clip one-day spikes
    L = [math.log(v + 1) for v in cap]
    last = math.log(sum(cap[-3:]) / len(cap[-3:]) + 1)
    if n >= 2:
        # least-squares growth of log daily visits over the whole history
        tm, lm = (n - 1) / 2, sum(L) / n
        sxx = sum((t - tm) ** 2 for t in range(n))
        sl = sum((t - tm) * (v - lm) for t, v in enumerate(L)) / sxx
        lvl = (lm + sl * (n - 1 - tm) + last) / 2
    else:
        sl, lvl = 0.0, last
    # a two-day launch's growth is mostly noise: shrink by history length
    g = max(-0.3, min(0.4, sl * (n - 1) / (n - 1 + SHRINK)))
    tot = math.exp(lvl) * sum(math.exp(g * H * (1 - math.exp(-t / H)))
                              for t in range(1, 31))
    pj = math.log(tot + 30) - math.log(100000 - x["visits"] + 30)
    return [1, pj, pj * dr, x["favorites"] / max(1, x["visits"]) * 10,
            x["avg_session_min"] / 20, 1.0 if n < 14 else 0.0]


def rank(snap):
    games = snap["games"]
    dr = drift(games)
    if dr < -0.12:
        return []  # a week where nothing breaks out
    # quiet weeks: 2-4 breakouts, normal: 4-8, viral: 11-18
    k = 3 if dr < -0.01 else 6 if dr < 0.1 else 10
    sc = []
    for x in games:
        if x["visits"] < 25000:
            f = [max(-20, min(20, v)) for v in feats(x, dr)]
            sc.append((-sum(w * v for w, v in zip(W, f)), x["id"]))
    sc.sort()
    return [i for _, i in sc[:k]]


for fn in sorted(os.listdir("/input")):
    if fn.endswith(".in"):
        with open("/input/" + fn, encoding="utf-8-sig") as f:
            snap = json.load(f)
        with open("/output/" + fn[:-3] + ".out", "w") as f:
            json.dump(rank(snap), f)
