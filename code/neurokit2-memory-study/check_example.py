"""A worked example a reader can check by hand. No data, no network, no packages."""
from evaluate import reduction, limits


def match(labelled: list[int], detected: list[int], tol: int) -> tuple[int, int, int]:
    """One-to-one matching in time order: each labelled beat takes the closest unused detection within tol."""
    detected = sorted(detected); used = [False] * len(detected); tp = 0
    for r in labelled:
        best, bestd = -1, tol + 1
        for j, d in enumerate(detected):
            if not used[j] and abs(d - r) <= tol and abs(d - r) < bestd:
                best, bestd = j, abs(d - r)
        if best >= 0:
            used[best] = True; tp += 1
    return tp, used.count(False), len(labelled) - tp   # correct, phantom, missed


def check() -> None:
    tol = 54  # 150 ms at 360 samples per second
    beats = [100, 400, 700, 1000]
    # default under noise: finds all four beats and adds two phantom beats
    assert match(beats, [100, 250, 400, 560, 700, 1000], tol) == (4, 2, 0)
    # candidate A: removes both phantoms, keeps every beat
    assert match(beats, [100, 400, 700, 1000], tol) == (4, 0, 0)
    # candidate B: removes the phantoms by deleting everything odd, and loses a real beat too
    assert match(beats, [100, 400, 1000], tol) == (3, 0, 1)
    assert match([1000], [1054], tol) == (1, 0, 0) and match([1000], [1055], tol) == (0, 1, 1)
    # the same arithmetic the study uses: default 2 errors, candidate B 1 error = 50 percent fewer,
    # but B missed the one ventricular beat, so it breaks a limit and is not accepted
    row = lambda cond, tp, fp, fn, v_tp: dict(rec=1, cond=cond, n=4, tp=tp, fp=fp, fn=fn, v_n=1, v_tp=v_tp, af_n=0, af_tp=0)
    default = [row(c, 4, 2 if c.startswith("EM") else 0, 0, 1) for c in ("clean", "EM 6 dB", "EM 0 dB", "MA 6 dB", "MA 0 dB", "BW 6 dB", "BW 0 dB")]
    cand_b = [dict(r, tp=3, fp=0, fn=1, v_tp=0) if r["cond"].startswith("EM") else r for r in default]
    assert round(reduction(default, cand_b)) == 50
    assert [n for n, c, a, ok in limits(default, cand_b) if not ok] == ["ventricular sensitivity, EM (points)"]


if __name__ == "__main__":
    check()
    print("Worked example: default 4 beats + 2 phantom; candidate A 0 errors; candidate B 50% fewer errors but loses the ventricular beat (limit fails)")
