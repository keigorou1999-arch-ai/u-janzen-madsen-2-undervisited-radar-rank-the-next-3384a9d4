import json, math, os

W = [16.071, 0.751, -0.604, 0.135, -0.528, 1.533, 0.588, 6.307, -10.366, 0.466]
B = -8.74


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
            a, b = sorted(d[:h])[h // 2], sorted(d[h:])[h // 2]
            if a > 50:
                r.append(math.log(b / a))
    return med(r) if r else 0.0


def feats(x, dr):
    act = [v for v in x["daily_visits"] if v > 0] or [0]
    na = len(act)
    m = sorted(act)[na // 2]
    cap = [min(v, 2.5 * m + 5) for v in act]
    L = [math.log(v + 1) for v in cap[-10:]]
    n = len(L)
    s = [(L[j] - L[i]) / (j - i) for i in range(n) for j in range(i + 1, n)]
    g = med(s) if s else 0.0
    t = cap[-3:]
    lvl = math.log(sum(t) / len(t) + 1)
    need = math.log((100000 - x["visits"]) / 30) - lvl
    spike = math.log((max(act) + 1) / (m + 1))
    fav = x["favorites"] / max(1, x["visits"])
    return [g, lvl, need, min(na, 14) / 14, spike, fav * 10,
            x["avg_session_min"] / 20, dr, g * (na < 14), need * dr]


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
            sc.append((-(B + sum(w * v for w, v in zip(W, f))), x["id"]))
    sc.sort()
    return [i for _, i in sc[:k]]


for fn in sorted(os.listdir("/input")):
    if fn.endswith(".in"):
        with open("/input/" + fn, encoding="utf-8-sig") as f:
            snap = json.load(f)
        with open("/output/" + fn[:-3] + ".out", "w") as f:
            json.dump(rank(snap), f)
