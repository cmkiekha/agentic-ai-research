#!/usr/bin/env python
"""Rule ablation of the 03-memory session-3 edit on development data.

  ablation.py --repo NEUROKIT_CLONE --bundle DEVELOPMENT_BUNDLE [--out research/ablation-03-memory.csv]

Session 3 made two changes to the session-2 file: a 5 to 40 Hz band-pass filter and a new peak selector
(tallest sample in each steep region). This script rebuilds each change alone from the archived files and
scores four versions on identical inputs. NEUROKIT_CLONE must be a scratch clone at study-start; its
ecg_findpeaks.py is overwritten and restored. Limits are applied to all development recordings together,
not to the tuning and cross-check groups separately. Development data only.
"""
import argparse, csv, json, subprocess, sys
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
DET = "neurokit2/ecg/ecg_findpeaks.py"
PLAIN = "    signal = np.asarray(signal)"
FILTERED = "    signal = _ecg_robust_bandpass(signal, sampling_rate)"

SCORE = """
import json, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import numpy as np, evalcore as E, neurokit2 as nk
B = E.Bundle(sys.argv[3]); ref = B.ref_rows()
cand = lambda x, fs: np.asarray(nk.ecg_findpeaks(x, sampling_rate=fs, method="neurokit_robust")["ECG_R_Peaks"])
rows = B.evaluate(cand); p = E.pool(rows, E.TARGET); lim = E.limits(ref, rows, None)
print(json.dumps(dict(reduction_pct=round(E.reduction(ref, rows), 2), false_detections=p["fp"], missed_beats=p["fn"],
                      baseline_wander_f1_change=[t.split()[0] for n, o, t in lim if "wander" in n.lower()][0],
                      limits="pass" if all(o for _, o, _ in lim) else "fail",
                      failing="; ".join(n for n, o, _ in lim if not o))))
"""


def variants() -> dict[str, str]:
    """The four detector files, built from the archived session-2 and session-3 files."""
    s2 = (STUDY / "runs/03-memory/session-2/ecg_findpeaks.py").read_text().split("\n")
    s3 = (STUDY / "runs/03-memory/session-3/ecg_findpeaks.py").read_text().split("\n")
    i2, i3 = s2.index(PLAIN, 400), s3.index(FILTERED)
    start = next(i for i, line in enumerate(s3) if line.startswith("def _ecg_robust_bandpass("))
    helper = s3[start:s3.index("", s3.index("    except ValueError:", start) + 2) + 2]
    filter_only = s2[:start] + helper + s2[start:]
    filter_only[filter_only.index(PLAIN, start + len(helper))] = FILTERED
    selector_only = list(s3); selector_only[i3] = PLAIN
    assert i2 < i3 and filter_only.count(FILTERED) == 1
    return {"inherited (session 2)": "\n".join(s2), "filter alone": "\n".join(filter_only),
            "peak selector alone": "\n".join(selector_only), "both (session 3)": "\n".join(s3)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, required=True); ap.add_argument("--bundle", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=STUDY / "research" / "ablation-03-memory.csv")
    a = ap.parse_args()
    if "reserved" in a.bundle.name:
        raise SystemExit("This analysis uses development data only.")
    original, rows = (a.repo / DET).read_bytes(), []
    try:
        for name, source in variants().items():
            (a.repo / DET).write_text(source)
            out = subprocess.run([sys.executable, "-c", SCORE, str(a.repo), str(STUDY / "evaluation"), str(a.bundle)],
                                 check=True, capture_output=True, text=True).stdout
            rows.append({"version": name, **json.loads(out.strip().splitlines()[-1])})
            print(rows[-1])
    finally:
        (a.repo / DET).write_bytes(original)
    with open(a.out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)


if __name__ == "__main__":
    main()
