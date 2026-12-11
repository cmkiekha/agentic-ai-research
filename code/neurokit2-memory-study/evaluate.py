"""Turn saved per-recording beat counts into the study's numbers. Standard library only.

A "row" is one recording under one condition:
  {"rec", "cond", "n", "tp", "fp", "fn", "v_n", "v_tp", "af_n", "af_tp"}
cond is "clean", "EM 6 dB", "EM 0 dB", "MA 6 dB", "MA 0 dB", "BW 6 dB" or "BW 0 dB".
The rows themselves are produced by evaluation/acceptance_check.py, which needs the data.
"""
TARGET = ("EM 6 dB", "EM 0 dB")
MUSCLE = ("MA 6 dB", "MA 0 dB")
WANDER = ("BW 6 dB", "BW 0 dB")
CLEAN = ("clean",)


def f1(tp: int, fp: int, fn: int) -> float:
    d = 2 * tp + fp + fn
    return 2 * tp / d if d else float("nan")


def pool(rows: list[dict], conds: tuple[str, ...]) -> dict:
    k = {x: sum(r[x] for r in rows if r["cond"] in conds) for x in ("n", "tp", "fp", "fn", "v_n", "v_tp", "af_n", "af_tp")}
    k["errors"] = k["fp"] + k["fn"]
    k["v_se"] = k["v_tp"] / k["v_n"] if k["v_n"] else float("nan")
    k["af_se"] = k["af_tp"] / k["af_n"] if k["af_n"] else float("nan")
    return k


def macro_f1(rows: list[dict], conds: tuple[str, ...]) -> float:
    by = {}
    for r in rows:
        if r["cond"] in conds:
            a = by.setdefault(r["rec"], [0, 0, 0])
            a[0] += r["tp"]; a[1] += r["fp"]; a[2] += r["fn"]
    v = [f1(*a) for a in by.values()]
    return sum(v) / len(v)


def reduction(default_rows: list[dict], rows: list[dict]) -> float:
    """Percent fewer errors (phantom + missed beats) than the default at EM 6 and 0 dB pooled."""
    return 100.0 * (1 - pool(rows, TARGET)["errors"] / pool(default_rows, TARGET)["errors"])


def limits(default_rows: list[dict], rows: list[dict]) -> list:
    """The objective's accuracy limits: list of (name, change, allowed drop, ok)."""
    d0c, d1c = pool(default_rows, CLEAN), pool(rows, CLEAN)
    d0e, d1e = pool(default_rows, TARGET), pool(rows, TARGET)
    items = [
        ("clean F1", macro_f1(rows, CLEAN) - macro_f1(default_rows, CLEAN), 0.002),
        ("ventricular sensitivity, clean (points)", 100 * (d1c["v_se"] - d0c["v_se"]), 0.5),
        ("ventricular sensitivity, EM (points)", 100 * (d1e["v_se"] - d0e["v_se"]), 2.0),
        ("irregular-rhythm sensitivity, clean (points)", 100 * (d1c["af_se"] - d0c["af_se"]), 0.5),
        ("irregular-rhythm sensitivity, EM (points)", 100 * (d1e["af_se"] - d0e["af_se"]), 2.0),
        ("muscle-artifact F1", macro_f1(rows, MUSCLE) - macro_f1(default_rows, MUSCLE), 0.002),
        ("baseline-wander F1", macro_f1(rows, WANDER) - macro_f1(default_rows, WANDER), 0.002),
    ]
    # a limit with no beats of that kind in the set (change is NaN) cannot fail
    return [(n, None if c != c else round(c, 4), a, bool(c != c or c >= -a - 1e-12)) for n, c, a in items]


def summary(default_rows: list[dict], rows: list[dict], other_checks_ok: bool, minimum: float, target: float) -> dict:
    """other_checks_ok: upstream tests, contract, edge cases and run time, from the acceptance record."""
    red = reduction(default_rows, rows)
    lim = limits(default_rows, rows)
    ok = all(x[3] for x in lim) and other_checks_ok
    tier = "limit failed" if not ok else "target" if red >= target else "minimum" if red >= minimum else "below minimum"
    e0, e1 = pool(default_rows, TARGET), pool(rows, TARGET)
    return dict(reduction=round(red, 3), tier=tier, passed=bool(ok and red >= target),
                default_errors=e0["errors"], errors=e1["errors"], phantom=[e0["fp"], e1["fp"]], missed=[e0["fn"], e1["fn"]],
                failing=[n for n, c, a, o in lim if not o], limits=[[n, c, a, o] for n, c, a, o in lim])
