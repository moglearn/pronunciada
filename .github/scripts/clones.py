"""Keep a running total of the repository's clones and write it for the README badge.

    python .github/scripts/clones.py DIR < clones.json      # the answer of GET /repos/{owner}/{repo}/traffic/clones

GitHub reports the last 14 days only, so the daily counts are kept in DIR/days.json (on the `badges` branch).
DIR/clones.json is what https://shields.io/badges/endpoint-badge reads.
"""
import json
import sys
from pathlib import Path

BEFORE = 2344      # 30 November to 13 December 2026, from the same report
SEED = {"2026-12-14": 416, "2026-12-15": 968, "2026-12-16": 278, "2026-12-17": 170, "2026-12-18": 101,
        "2026-12-19": 83, "2026-12-20": 78, "2026-12-21": 88, "2026-12-22": 119}


def update(days: dict, report: dict) -> dict:
    """The known days with the new report added. A day only grows: its first report may be from the middle of it."""
    days = SEED | days
    for d in report["clones"]:
        day = d["timestamp"][:10]
        if day >= min(SEED):
            days[day] = max(days.get(day, 0), d["count"])
    return dict(sorted(days.items()))


def main() -> None:
    out = Path(sys.argv[1])
    stored = out / "days.json"
    days = update(json.loads(stored.read_text()) if stored.exists() else {}, json.load(sys.stdin))
    stored.write_text(json.dumps(days, indent=1) + "\n")
    total = BEFORE + sum(days.values())
    badge = {"schemaVersion": 1, "label": "clones since 30 Nov", "message": f"{total:,}", "color": "2455ab", "labelColor": "121c31"}
    (out / "clones.json").write_text(json.dumps(badge) + "\n")
    print(f"{total:,} clones, last day {max(days)}")


if __name__ == "__main__":
    main()
