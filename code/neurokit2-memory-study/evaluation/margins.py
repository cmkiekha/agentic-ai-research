#!/usr/bin/env python
"""Share of each accuracy safeguard's allowance used by the six final detectors on development data.

  margins.py [--out research/safeguard-margins.csv]

Offline: reads the archived session-3 grader output of each counted run (runs/<run>/session-3/dev_check.txt).
A safeguard that fell by half or more of its allowed drop is marked narrow. The 50 percent cut-off was
chosen after the held-out results were known; the table describes six detectors and validates no rule.
"""
import argparse, csv, re
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
RUNS = ["01-plain", "02-plain", "03-plain", "01-memory", "02-memory", "03-memory"]
LIMIT = re.compile(r"\s+limit (?:ok|FAIL)\s+(.+?): ([+-][0-9.]+)(?: pts)? \(allowed drop ([0-9.]+)")
NARROW = 0.5


def margins(run: str) -> list[dict[str, str | float]]:
    """One row per accuracy safeguard and patient group for a run's final development check."""
    rows: list[dict[str, str | float]] = []
    group = ""
    for line in (STUDY / "runs" / run / "session-3" / "dev_check.txt").read_text().splitlines():
        if line.startswith("Limits on tuning"):
            group = "tuning"
        elif line.startswith("Limits on cross-check"):
            group = "cross-check"
        found = LIMIT.match(line)
        if found and group:
            change, allowed = float(found.group(2)), float(found.group(3))
            share = max(0.0, -change) / allowed
            rows.append({"run": run, "safeguard": found.group(1), "group": group, "change": change, "allowed_drop": allowed,
                         "share_of_allowance": round(share, 3), "narrow": "yes" if share >= NARROW else "no"})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=STUDY / "research" / "safeguard-margins.csv")
    out = ap.parse_args().out
    rows = [row for run in RUNS for row in margins(run)]
    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    for run in RUNS:
        narrow = [f"{r['safeguard']} [{r['group']}] {r['share_of_allowance']:.0%}" for r in rows if r["run"] == run and r["narrow"] == "yes"]
        top = max((r for r in rows if r["run"] == run), key=lambda r: r["share_of_allowance"])
        print(f"{run}: {'; '.join(narrow) if narrow else 'none'} (largest share {top['share_of_allowance']:.0%})")


if __name__ == "__main__":
    main()
