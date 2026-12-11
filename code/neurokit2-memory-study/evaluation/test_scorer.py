#!/usr/bin/env python
"""Self-tests of the beat matcher (studylib.match). Offline; no recordings needed.

Eight hand-built cases with known answers, then a comparison with a maximum-cardinality matching on
seeded random beat trains. The comparison on real noisy recordings (24 of 24 equal) is reported in
docs/pilot-results.md.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studylib import match

TOL = 54  # 150 ms at 360 Hz
CASES: list[tuple[str, list[int], list[int], tuple[int, int, int]]] = [
    ("perfect", [100, 400, 700], [100, 400, 700], (3, 0, 0)),
    ("one missed", [100, 400, 700], [100, 700], (2, 0, 1)),
    ("one extra", [100, 400], [100, 250, 400], (2, 1, 0)),
    ("duplicate near one beat", [100, 400], [98, 102, 400], (2, 1, 0)),
    ("boundary inside (+54)", [1000], [1054], (1, 0, 0)),
    ("boundary outside (+55)", [1000], [1055], (0, 1, 1)),
    ("empty detections", [100, 200], [], (0, 0, 2)),
    ("empty reference", [], [100], (0, 1, 0)),
]


def max_matching(ref: np.ndarray, det: np.ndarray, tol: int) -> int:
    """Size of a maximum one-to-one matching within +/- tol (earliest-available greedy, optimal in one dimension)."""
    det, j, tp = np.sort(det), 0, 0
    for r in np.sort(ref):
        while j < len(det) and det[j] < r - tol:
            j += 1
        if j < len(det) and det[j] <= r + tol:
            tp, j = tp + 1, j + 1
    return tp


def main() -> int:
    ok = True
    for name, ref, det, expected in CASES:
        got = tuple(int(v) for v in match(np.array(ref, int), np.array(det, int), TOL)[:3])
        ok &= got == expected
        print(f"{'PASS' if got == expected else 'FAIL'}  {name:26s} expected {expected} got {got}")
    rng, equal, trials = np.random.default_rng(20261113), 0, 200
    for _ in range(trials):
        ref = np.cumsum(rng.integers(120, 420, size=300))
        det = np.concatenate([ref[rng.random(300) > 0.1], rng.integers(0, ref[-1], size=60)])
        det = det + rng.integers(-70, 71, size=len(det))
        equal += int(match(ref, det, TOL)[0] == max_matching(ref, det, TOL))
    ok &= equal == trials
    print(f"{'PASS' if equal == trials else 'FAIL'}  maximum matching           equal in {equal} of {trials} random trains")
    print("ALL PASS" if ok else "SOME FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
