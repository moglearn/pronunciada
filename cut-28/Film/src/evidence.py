"""Export the data behind the two headline figures. No network required."""

import csv
from collections import Counter

from timecode import PUBLISH, trials


def classify(t):
    score = t["difference"]
    return (
        "Level" if score == 0 else "Pronunciada" if score > 0 else "Opponent",
        "No significant difference" if t["p"] >= 0.05 else "Win" if score > 0 else "Loss",
    )


def write_table(path):
    cols = [
        "matchup",
        "opponent",
        "recording_set",
        "scoring_unit",
        "metric",
        "Pronunciada_minus_opponent",
        "p",
        "raw_leader",
        "significant_result_for_Pronunciada",
        "source",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(cols)
        tally = Counter()
        for i, g in enumerate(trials):
            url = (
                "https://github.com/moglearn/pronunciada/blob/main/results/tables/learner_benchmark_"
                + g["source"]
                + ".json"
            )
            subcounts = Counter()
            for t in g["tests"]:
                leader, result = classify(t)
                out.writerow(
                    [
                        i + 1,
                        g["name"],
                        t["set"],
                        t["unit"],
                        t["metric"],
                        t["difference"],
                        t["p"],
                        leader,
                        result,
                        url,
                    ]
                )
                subcounts[leader] += 1
                subcounts[result] += 1
            print(g["name"], dict(subcounts))
            assert subcounts["Loss"] == 0 and subcounts["Win"] > 0
            tally.update(subcounts)
    assert [tally[i] for i in ["Pronunciada", "Opponent", "Level"]] == [153, 9, 1]
    assert [tally[i] for i in ["Win", "Loss", "No significant difference"]] == [119, 0, 44]
    print("Total", dict(tally))


if __name__ == "__main__":
    folder = PUBLISH
    folder.mkdir(exist_ok=True, parents=True)
    write_table(folder / "Metrics.csv")
