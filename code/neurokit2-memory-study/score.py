"""Score one saved run from its per-recording counts. Offline.
Usage: python3 score.py RUN_NAME   (a run listed in research/results.json; default: the selected run)
Exit status 1 if the run misses the frozen target, even when every step ran as designed."""
import json
import sys
from pathlib import Path
from evaluate import summary

if __name__ == "__main__":
    rec = json.loads(Path("research/results.json").read_text())
    name = sys.argv[1] if len(sys.argv) > 1 else rec["selected"]
    if name is None:
        raise SystemExit("No run has been selected yet; give a run name, e.g. 02-memory")
    row = next(t for t in rec["trials"] if t["run"] == name)
    rows = json.loads(Path(row["final_rows"]).read_text())
    default = json.loads(Path(rec["default_rows"]).read_text())
    out = summary(default, rows, row["other_checks_ok"], rec["minimum"], rec["target"])
    print(json.dumps(dict(run=name, **out), sort_keys=True))
    raise SystemExit(0 if out["passed"] else 1)
