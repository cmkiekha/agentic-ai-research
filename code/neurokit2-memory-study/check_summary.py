"""Replay the frozen development and held-out outcomes, stage changes and recorded activity."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parent / "data"
DEFAULT_FP, DEFAULT_FN, BEATS = 12232, 6467, 48256
COLUMNS = {
    "01-plain": "plain", "02-plain": "plain2", "03-plain": "plain3",
    "01-memory": "memory", "02-memory": "memory2", "03-memory": "memory3",
}

def space_table(filename):
    with (DATA / filename).open() as f:
        return list(csv.DictReader(f, delimiter=" ", skipinitialspace=True))

trajectory = space_table("trajectories.dat")
changes = {row["label"]: (int(row["fp"]), int(row["fn"])) for row in space_table("routes.dat")}
with (DATA / "final_counts.csv").open() as f:
    counts = list(csv.DictReader(f))
if len(counts) != 6 or {row["run"] for row in counts} != set(COLUMNS) or set(changes) != set(COLUMNS):
    raise ValueError("A final run is missing or duplicated.")
# Independent row-level replay of the retained 01-memory session-3 grader output.
with (DATA / "saved_check.csv").open() as f:
    motion_rows = list(csv.DictReader(f))
if sorted(row["condition"] for row in motion_rows) != ["EM 0 dB", "EM 6 dB"]:
    raise ValueError("The saved result must include each motion-noise condition once.")
pooled = {field: sum(int(row[field]) for row in motion_rows)
          for field in ("beats", "default_fp", "default_fn", "candidate_fp", "candidate_fn")}
saved = next(row for row in counts if row["run"] == "01-memory")
if (pooled["beats"], pooled["default_fp"], pooled["default_fn"]) != (BEATS, DEFAULT_FP, DEFAULT_FN):
    raise ValueError("The saved default rows disagree with the frozen development totals.")
if (pooled["candidate_fp"], pooled["candidate_fn"]) != (int(saved["fp"]), int(saved["fn"])):
    raise ValueError("The archived noise-condition counts disagree with the final 01-memory summary.")
before = pooled["default_fp"] + pooled["default_fn"]
after = pooled["candidate_fp"] + pooled["candidate_fn"]
print(f"Saved 01-memory session-3 check: {before:,} to {after:,} errors, {100*(before-after)/before:.1f}% fewer.")

scores = defaultdict(list)
for row in counts:
    run, fp, fn = row["run"], int(row["fp"]), int(row["fn"])
    errors = fp + fn
    tp = BEATS - fn
    reduction = 100 * (1 - errors / (DEFAULT_FP + DEFAULT_FN))
    recorded = float(trajectory[-1][COLUMNS[run]])
    if round(reduction, 1) != recorded or changes[run] != (DEFAULT_FP - fp, DEFAULT_FN - fn):
        raise ValueError(f"Inconsistent counts, error components or final R for {run}")
    scores[row["arm"]].append(recorded)
    print(f"{run:10}  FP {fp:>6,}  FN {fn:>5,}  errors {errors:>6,}  R {reduction:.1f}%  "
          f"errors/100 {100*errors/BEATS:.2f}  sensitivity {100*tp/BEATS:.1f}%  precision {100*tp/(tp+fp):.1f}%")
for arm, values in scores.items():
    print(f"{arm}: {sum(v >= 20 for v in values)}/3 at target, mean of reported session-3 scores {mean(values):.1f}%")
saved_fp, saved_fn = changes["03-memory"]
print(f"03-memory: {saved_fn/(saved_fn+saved_fp):.1%} of net errors removed are fewer misses (default to final).")
calls = [list(map(int, row.split("} ")[1].split())) for row in (DATA / "actions.dat").read_text().splitlines()[1:]]
if len(calls) != 18:
    raise ValueError("The activity export must cover all 18 counted sessions.")
print(f"Activity: {len(calls)}/18 sessions, {sum(map(sum,calls))} logged calls.")

# Reconstruct the effect of the final 03-memory session using official development rechecks.
with (DATA / "memory03_stages.csv").open() as stream:
    stage_rows = list(csv.DictReader(stream))
stages = {}
for session in ("2", "3"):
    rows = [row for row in stage_rows if row["session"] == session]
    if sorted(row["noise"] for row in rows) != ["EM 0 dB", "EM 6 dB"]:
        raise ValueError(f"Expected two noise conditions for session {session}")
    stages[session] = tuple(sum(int(row[k]) for row in rows) for k in ("fp", "fn"))
final = next(row for row in counts if row["run"] == "03-memory")
if stages["3"] != (int(final["fp"]), int(final["fn"])):
    raise ValueError("Session-3 counts disagree with the retained 03-memory detector")
for session, (fp, fn) in stages.items():
    if round(100 * (1 - (fp+fn)/(DEFAULT_FP+DEFAULT_FN)), 1) != float(trajectory[int(session)]["memory3"]):
        raise ValueError(f"Session {session} counts disagree with its plotted score")
fp_removed, fn_removed = (a - b for a, b in zip(stages["2"], stages["3"]))
print(f"03-memory S2 to S3: {fp_removed:,} fewer false detections and {fn_removed:,} fewer misses.")

# One-time evaluation on the 20 reserved patients (transcribed from the saved protected results).
with (DATA / "reserved_results.csv").open() as f:
    reserved = list(csv.DictReader(f))
base = next(r for r in reserved if r["run"] == "default")
e0 = int(base["reserved_fp"]) + int(base["reserved_fn"])
if len(reserved) != 7 or {r["run"] for r in reserved} != set(COLUMNS) | {"default"}:
    raise ValueError("The reserved table must contain the default and all six final detectors.")
for r in reserved:
    if r["run"] == "default":
        continue
    red = 100 * (1 - (int(r["reserved_fp"]) + int(r["reserved_fn"])) / e0)
    if round(red, 1) != float(r["reserved_reduction_pct"]):
        raise ValueError(f"Reserved counts and reduction disagree for {r['run']}")
    tier = "limit failed" if r["limits"] == "fail" else (
        "target" if red >= 20 else "minimum" if red >= 10 else "below minimum")
    supported = (tier == "target") == (r["final_claim"] == "target met")
    if r["tier"] != tier or (r["claim_supported"] == "yes") != supported:
        raise ValueError(f"Reserved tier or claim verdict disagrees for {r['run']}")
    print(f"reserved {r['run']:10}  R {red:.1f}% ({r['ci_low']} to {r['ci_high']})  limits {r['limits']}  tier {r['tier']}  claim supported: {r['claim_supported']}")

# Exploratory paired follow-up (transcribed from the official check logs of 10 December).
with (DATA / "paired_results.csv").open() as f:
    pairs = list(csv.DictReader(f))
best = {(r["pair"], r["shown"]): float(r["best_pct_limits_pass"]) for r in pairs}
expected = {"pair1": 4.1, "pair2": -0.3, "pair3": -13.2}
contrasts = []
for pair, diff in expected.items():
    contrast = best[(pair, "records")] - best[(pair, "empty")]
    contrasts.append(contrast)
    got = round(contrast, 1)
    if got != diff:
        raise ValueError(f"Paired difference disagrees for {pair}: {got}")
    print(f"{pair}: records {best[(pair, 'records')]:.1f}%  empty {best[(pair, 'empty')]:.1f}%  difference {got:+.1f}")
print(f"mean paired difference {mean(contrasts):+.1f} points")
