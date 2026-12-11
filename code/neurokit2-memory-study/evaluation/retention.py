#!/usr/bin/env python
"""Retention of early gains and patient-level development intervals (brain/protocol.md).

  retention.py --repo NEUROKIT_CLONE --bundle DEVELOPMENT_BUNDLE [--out research/retention.csv]

Rescores the archived detector of every counted session on the development bundle (electrode-motion
conditions only), one fresh interpreter per file. NEUROKIT_CLONE must be a scratch clone at study-start;
its ecg_findpeaks.py is overwritten and restored. Development data only; never point it at a reserved bundle.
"""
import argparse, csv, json, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

STUDY = Path(__file__).resolve().parents[1]
RUNS = ["01-plain", "01-memory", "02-memory", "02-plain", "03-plain", "03-memory"]
SAME_PATIENT = {202: 201}  # MIT-BIH records 201 and 202 come from one subject
DET = "neurokit2/ecg/ecg_findpeaks.py"
Cases = dict[tuple[int, str], int]

SCORE_ONE = """
import json, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import numpy as np, evalcore as E, neurokit2 as nk
B = E.Bundle(sys.argv[3])
cand = lambda x, fs: np.asarray(nk.ecg_findpeaks(x, sampling_rate=fs, method="neurokit_robust")["ECG_R_Peaks"])
rows = B.evaluate(cand, conds=E.TARGET)
json.dump([[int(r["rec"]), r["cond"], r["fp"] + r["fn"]] for r in rows], open(sys.argv[4], "w"))
"""


def score(repo: Path, bundle: Path, detector: Path, tmp: Path) -> Cases:
    """Errors (false plus missed beats) per recording and noise level for one archived detector file."""
    shutil.copy(detector, repo / DET)
    out = tmp / "rows.json"
    subprocess.run([sys.executable, "-c", SCORE_ONE, str(repo), str(STUDY / "evaluation"), str(bundle), str(out)], check=True)
    return {(rec, cond): err for rec, cond, err in json.load(open(out))}


def interval(e0: Cases, e1: Cases, n: int = 10000, seed: int = 7) -> tuple[float, float, float]:
    """Pooled reduction and its 95% percentile interval, resampling patients."""
    pat = lambda rec: SAME_PATIENT.get(rec, rec)
    ids = sorted({pat(k[0]) for k in e0})
    a = np.array([sum(v for k, v in e0.items() if pat(k[0]) == i) for i in ids], float)
    b = np.array([sum(v for k, v in e1.items() if pat(k[0]) == i) for i in ids], float)
    idx = np.random.default_rng(seed).integers(0, len(ids), size=(n, len(ids)))
    red = 100 * (1 - b[idx].sum(1) / a[idx].sum(1))
    return float(100 * (1 - b.sum() / a.sum())), float(np.percentile(red, 2.5)), float(np.percentile(red, 97.5))


def label(cases: set[tuple[int, str]]) -> str:
    return " ".join(f"{rec}@{cond}" for rec, cond in sorted(cases))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, required=True); ap.add_argument("--bundle", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=STUDY / "research" / "retention.csv")
    a = ap.parse_args()
    if "reserved" in a.bundle.name:
        raise SystemExit("This analysis uses development data only.")
    original = (a.repo / DET).read_bytes()
    rows = []
    try:
        with tempfile.TemporaryDirectory() as t:
            ref = json.load(open(a.bundle / "ref_rows.json"))
            e = {(run, s): score(a.repo, a.bundle, STUDY / "runs" / run / f"session-{s}" / "ecg_findpeaks.py", Path(t))
                 for run in RUNS for s in (1, 2, 3)}
    finally:
        (a.repo / DET).write_bytes(original)
    keys = set(e[(RUNS[0], 1)])
    e0 = {(int(r["rec"]), r["cond"]): r["fp"] + r["fn"] for r in ref if (int(r["rec"]), r["cond"]) in keys}
    better = lambda c: {k for k in e0 if e0[k] > 0 and c[k] <= 0.95 * e0[k]}  # at least 5 percent below the default
    worse = lambda c: {k for k in e0 if c[k] >= 1.05 * e0[k]}  # mirror definition, added for this table
    for run in RUNS:
        b, w = {s: better(e[(run, s)]) for s in (1, 2, 3)}, {s: worse(e[(run, s)]) for s in (1, 2, 3)}
        red, lo, hi = interval(e0, e[(run, 3)])
        rows.append(dict(run=run, improved_s1=len(b[1]), still_improved_s3=len(b[1] & b[3]), improved_s3=len(b[3]),
                         lost_cases=label(b[1] - b[3]), lost_s1_to_s2=len(b[1] - b[2]), lost_s2_to_s3=len(b[2] - b[3]),
                         worsened_s1=len(w[1]), worsened_s3=len(w[3]), newly_worsened_s3=len(w[3] - w[1]),
                         newly_worsened_cases=label(w[3] - w[1]), dev_reduction=round(red, 1), ci_lo=round(lo, 1), ci_hi=round(hi, 1)))
    with open(a.out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    for r in rows:
        print(r["run"], r["improved_s1"], r["still_improved_s3"], r["improved_s3"], r["newly_worsened_s3"], r["dev_reduction"], r["ci_lo"], r["ci_hi"])


if __name__ == "__main__":
    main()
