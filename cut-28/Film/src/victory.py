"""Summarize the six paired benchmark runs for the five product rows."""

from timecode import losses, results, trials

WINS = sum(t["difference"] > 0 and t["p"] < 0.05 for t in results)


def by_product():
    groups = {}
    for trial in trials:
        name = trial["name"].removesuffix(" distilled")
        w, l, d = groups.get(name, (0, 0, 0))
        for t in trial["tests"]:
            if t["p"] >= 0.05:
                d += 1
            elif t["difference"] > 0:
                w += 1
            elif t["difference"] < 0:
                l += 1
        groups[name] = w, l, d
    assert sum(v[0] for v in groups.values()) == WINS
    assert sum(v[1] for v in groups.values()) == losses == 0
    assert sum(sum(v) for v in groups.values()) == len(results)
    return [(key, *counts) for key, counts in groups.items()]


totals = by_product()
rows = [(k, w, l) for k, w, l, d in totals]
products = [(k, w, d) for k, w, l, d in totals]
assert len(products) == 5
