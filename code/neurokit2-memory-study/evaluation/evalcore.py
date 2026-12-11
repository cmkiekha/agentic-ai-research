"""Evaluation engine: run a detector over records x conditions and count errors."""
from typing import Any, Callable
import os
import time

import numpy as np

import studylib as L

CACHE = os.environ.get("STUDY_CACHE", os.path.join(L.ROOT, "cache"))

# (noise kind, SNR dB); None = clean
TARGET = [("em", 6), ("em", 0)]
GUARDS = [("ma", 6), ("ma", 0), ("bw", 6), ("bw", 0)]
STANDARD = [None] + TARGET + GUARDS


def cname(c: tuple | None) -> str:
    return "clean" if c is None else f"{c[0].upper()} {c[1]} dB"


def record(rec: int) -> tuple:
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f"rec{rec}.npz")
    if not os.path.exists(p):
        sig, beats, bsym, af = L.load_record(rec)
        np.savez(p, sig=sig, beats=beats, bsym=bsym, af=af)
    z = np.load(p, allow_pickle=False)
    return z["sig"], z["beats"], z["bsym"], z["af"]


_noise = {}
_ncal = {}


def noise(kind: str, which: str, channel: int, quarter: int | None=None) -> np.ndarray:
    k = (kind, which, channel, quarter)
    if k not in _noise:
        _noise[k] = L.noise_half(kind, which, channel, quarter)
    return _noise[k]


def make_input(rec: int, cond: tuple | None, manifest: dict, which: str, quarter: int | None=None) -> tuple:
    sig, beats, bsym, af = record(rec)
    if cond is None:
        return sig, np.ones(len(sig), bool)
    kind, snr = cond
    m = manifest["records"][str(rec)][kind]
    nh = noise(kind, which, m["channel"], quarter)
    if (kind, m["channel"]) not in _ncal:
        _ncal[(kind, m["channel"])] = L.noise_calibration(kind, m["channel"])
    x, _ = L.make_noisy(sig, beats, bsym, nh, snr, m["offset"] % len(nh), _ncal[(kind, m["channel"])])
    return x, L.noisy_mask(len(sig))


def cleaned_input(rec: int, cond: tuple | None, manifest: dict, which: str, quarter: int | None=None) -> tuple:
    """Noisy input after the default 'neurokit' cleaning filter, cached on disk.
    The cleaning step is fixed for the reference and for neurokit_robust, so caching it is exact."""
    import neurokit2 as nk
    tag = f"{manifest['tag']}_{manifest['seed']}_{which}_{quarter}_{rec}_{cname(cond).replace(' ', '')}"
    p = os.path.join(CACHE, "clean_" + tag + ".npy")
    x, mask = make_input(rec, cond, manifest, which, quarter)
    if os.path.exists(p):
        return np.load(p), mask
    c = np.asarray(nk.ecg_clean(x, sampling_rate=L.FS, method="neurokit"), float)
    os.makedirs(CACHE, exist_ok=True)
    np.save(p, c)
    return c, mask


def nk_peaks(method: str='neurokit', **kwargs: Any) -> Callable:
    """Detector that takes the CLEANED signal (for use with on_cleaned=True)."""
    import neurokit2 as nk

    def f(c: np.ndarray, fs: int=L.FS) -> np.ndarray:
        info = nk.ecg_findpeaks(c, sampling_rate=fs, method=method, **kwargs)
        return np.asarray(info["ECG_R_Peaks"], int)
    return f


def nk_detector(method: str='neurokit', **kwargs: Any) -> Callable:
    import neurokit2 as nk

    def f(x: np.ndarray, fs: int=L.FS) -> np.ndarray:
        clean = nk.ecg_clean(x, sampling_rate=fs, method=method)
        info = nk.ecg_findpeaks(clean, sampling_rate=fs, method=method, **kwargs)
        return np.asarray(info["ECG_R_Peaks"], int)
    return f


def score_one(rec: int, cond: tuple | None, det: np.ndarray, mask: np.ndarray) -> dict:
    """Counts for one record x condition. Noisy conditions are scored on noisy segments only."""
    sig, beats, bsym, af = record(rec)
    det = np.unique(np.asarray(det, int))
    det = det[(det >= 0) & (det < len(sig))]
    inb = mask[beats]
    ref = beats[inb]
    rs = bsym[inb]
    d = det[mask[det]]
    tp, fp, fn, used, hit = L.match(ref, d)
    isv = np.array([s in L.VENTRICULAR for s in rs], bool)
    isaf = af[ref]
    out = dict(rec=int(rec), cond=cname(cond), n=int(len(ref)), tp=tp, fp=fp, fn=fn,
               v_n=int(isv.sum()), v_tp=int((hit & isv).sum()),
               af_n=int(isaf.sum()), af_tp=int((hit & isaf).sum()))
    # HRV distortion per contiguous scored segment (>= 30 labelled beats)
    r_ratio, s_ratio, hr_err = [], [], []
    for a, b in L.segments(mask):
        rb = beats[(beats >= a) & (beats < b)]
        db = det[(det >= a) & (det < b)]
        if len(rb) >= 30 and len(db) >= 3:
            r0, r1 = L.rmssd(rb), L.rmssd(db)
            s0, s1 = L.sdnn(rb), L.sdnn(db)
            if r0 > 0:
                r_ratio.append(r1 / r0)
            if s0 > 0:
                s_ratio.append(s1 / s0)
            dur = (b - a) / L.FS / 60.0
            hr_err.append((len(db) - len(rb)) / dur)
    out["rmssd_ratio"] = r_ratio
    out["sdnn_ratio"] = s_ratio
    out["hr_err"] = hr_err
    out["fp_idx"] = d[~used].tolist()
    out["fn_idx"] = ref[~hit].tolist()
    return out


def evaluate(detector: Callable, records: list[int], conds: list | None, manifest: dict, which: str='dev', quarter: int | None=None, keep_det: bool=False, timing: bool=False, on_cleaned: bool=False) -> Any:
    rows, t = [], 0.0
    for rec in records:
        for c in conds:
            if on_cleaned:
                x, mask = cleaned_input(rec, c, manifest, which, quarter)
            else:
                x, mask = make_input(rec, c, manifest, which, quarter)
            t0 = time.perf_counter()
            det = detector(x)
            t += time.perf_counter() - t0
            row = score_one(rec, c, det, mask)
            if keep_det:
                row["det"] = np.asarray(det, int).tolist()
            rows.append(row)
    return (rows, t) if timing else rows


def pool(rows: list[dict], conds: list | None=None, recs: list[int] | None=None) -> dict:
    """Pooled counts over the selected conditions and records."""
    names = None if conds is None else {cname(c) for c in conds}
    sel = [r for r in rows if (names is None or r["cond"] in names)
           and (recs is None or r["rec"] in recs)]
    k = {key: sum(r[key] for r in sel) for key in ("n", "tp", "fp", "fn", "v_n", "v_tp", "af_n", "af_tp")}
    k["errors"] = k["fp"] + k["fn"]
    k["f1"] = L.f1(k["tp"], k["fp"], k["fn"])
    k["se"] = k["tp"] / (k["tp"] + k["fn"]) if k["tp"] + k["fn"] else float("nan")
    k["ppv"] = k["tp"] / (k["tp"] + k["fp"]) if k["tp"] + k["fp"] else float("nan")
    k["v_se"] = k["v_tp"] / k["v_n"] if k["v_n"] else float("nan")
    k["af_se"] = k["af_tp"] / k["af_n"] if k["af_n"] else float("nan")
    rr = [x for r in sel for x in r["rmssd_ratio"]]
    ss = [x for r in sel for x in r["sdnn_ratio"]]
    hh = [x for r in sel for x in r["hr_err"]]
    k["rmssd_ratio_median"] = float(np.median(rr)) if rr else float("nan")
    k["sdnn_ratio_median"] = float(np.median(ss)) if ss else float("nan")
    k["hr_err_mean_bpm"] = float(np.mean(hh)) if hh else float("nan")
    return k


def macro_f1(rows: list[dict], conds: list | None) -> float:
    """Per-patient F1 averaged over records (records pooled over the listed conditions)."""
    names = {cname(c) for c in conds}
    by = {}
    for r in rows:
        if r["cond"] in names:
            a = by.setdefault(r["rec"], [0, 0, 0])
            a[0] += r["tp"]; a[1] += r["fp"]; a[2] += r["fn"]
    return float(np.mean([L.f1(*v) for v in by.values()]))


def reduction(ref_rows: list[dict], cand_rows: list[dict], conds: list | None=TARGET, recs: list[int] | None=None) -> float:
    e0 = pool(ref_rows, conds, recs)["errors"]
    e1 = pool(cand_rows, conds, recs)["errors"]
    return 100.0 * (1 - e1 / e0) if e0 else float("nan")


def bootstrap_reduction(ref_rows: list[dict], cand_rows: list[dict], conds: list | None=TARGET, n: int=10000, seed: int=7) -> tuple:
    names = {cname(c) for c in conds}
    recs = sorted({r["rec"] for r in ref_rows})
    e0 = np.array([sum(r["fp"] + r["fn"] for r in ref_rows if r["rec"] == k and r["cond"] in names) for k in recs], float)
    e1 = np.array([sum(r["fp"] + r["fn"] for r in cand_rows if r["rec"] == k and r["cond"] in names) for k in recs], float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(recs), size=(n, len(recs)))
    red = 100 * (1 - e1[idx].sum(1) / e0[idx].sum(1))
    return float(np.percentile(red, 2.5)), float(np.percentile(red, 97.5))


# ---- bundles: self-contained evaluation sets (inputs already noised and cleaned) --------------
# A bundle holds no raw recordings and no noise recordings, only what a check needs:
#   bundle.json            name, fs, records, conditions
#   meta_<rec>.npz         n, beats, bsym, af  (labels)
#   x_<rec>_<cond>.npy     input after the fixed 'neurokit' cleaning filter
#   mask_<rec>.npy         scored (noisy) segments
#   ref_rows.json          the pinned default detector's counts on the same inputs
import json as _json


class Bundle:
    def __init__(self, path: str) -> None:
        self.path = path
        j = _json.load(open(os.path.join(path, "bundle.json")))
        self.name, self.fs, self.records = j["name"], j["fs"], j["records"]
        self.conds = [None if c is None else tuple(c) for c in j["conds"]]
        self.groups = j.get("groups")  # optional: {"tuning patients": [...], "cross-check patients": [...]}
        self.tol = int(round(0.150 * self.fs))
        self._meta = {}

    def meta(self, rec: int) -> tuple:
        if rec not in self._meta:
            z = np.load(os.path.join(self.path, f"meta_{rec}.npz"))
            self._meta[rec] = (int(z["n"]), z["beats"], z["bsym"], z["af"], np.load(os.path.join(self.path, f"mask_{rec}.npy")))
        return self._meta[rec]

    def input(self, rec: int, cond: tuple | None) -> np.ndarray:
        return np.load(os.path.join(self.path, f"x_{rec}_{cname(cond).replace(' ', '')}.npy"))

    def ref_rows(self) -> list[dict]:
        return _json.load(open(os.path.join(self.path, "ref_rows.json")))

    def score(self, rec: int, cond: tuple | None, det: np.ndarray) -> dict:
        n, beats, bsym, af, nmask = self.meta(rec)
        mask = np.ones(n, bool) if cond is None else nmask
        det = np.unique(np.asarray(det).astype(int))
        det = det[(det >= 0) & (det < n)]
        inb = mask[beats]
        ref, rs = beats[inb], bsym[inb]
        d = det[mask[det]]
        tp, fp, fn, used, hit = L.match(ref, d, self.tol)
        isv = np.isin(rs, list(L.VENTRICULAR))
        isaf = af[ref]
        out = dict(rec=int(rec), cond=cname(cond), n=int(len(ref)), tp=tp, fp=fp, fn=fn,
                   v_n=int(isv.sum()), v_tp=int((hit & isv).sum()), af_n=int(isaf.sum()), af_tp=int((hit & isaf).sum()))
        r_ratio, s_ratio, hr_err = [], [], []
        for a, b in L.segments(mask):
            rb = beats[(beats >= a) & (beats < b)]
            db = det[(det >= a) & (det < b)]
            if len(rb) >= 30 and len(db) >= 3:
                r0, r1 = L.rmssd(rb, self.fs), L.rmssd(db, self.fs)
                s0, s1 = L.sdnn(rb, self.fs), L.sdnn(db, self.fs)
                if r0 > 0:
                    r_ratio.append(r1 / r0)
                if s0 > 0:
                    s_ratio.append(s1 / s0)
                hr_err.append((len(db) - len(rb)) / ((b - a) / self.fs / 60.0))
        out.update(rmssd_ratio=r_ratio, sdnn_ratio=s_ratio, hr_err=hr_err,
                   fp_idx=d[~used].tolist(), fn_idx=ref[~hit].tolist())
        return out

    def evaluate(self, peak_fn: Callable, conds: list | None=None, timing: bool=False) -> Any:
        """peak_fn(cleaned_signal, fs) -> peak indices."""
        rows, t = [], 0.0
        for rec in self.records:
            for c in (self.conds if conds is None else conds):
                x = self.input(rec, c)
                t0 = time.perf_counter()
                det = peak_fn(x, self.fs)
                t += time.perf_counter() - t0
                rows.append(self.score(rec, c, det))
        return (rows, t) if timing else rows


def limits(ref_rows: list[dict], rows: list[dict], runtime_ratio: float | None=None) -> list:
    """The objective's numeric limits. Returns list of (name, ok, text)."""
    r0c, r1c = pool(ref_rows, [None]), pool(rows, [None])
    r0e, r1e = pool(ref_rows, TARGET), pool(rows, TARGET)
    out = []

    def add(name: str, delta: Any, lim: Any, unit: Any='') -> None:
        out.append((name, bool(delta >= -lim - 1e-12), f"{delta:+.4f}{unit} (allowed drop {lim}{unit})"))
    add("clean F1", macro_f1(rows, [None]) - macro_f1(ref_rows, [None]), 0.002)
    add("ventricular sensitivity, clean", 100 * (r1c["v_se"] - r0c["v_se"]), 0.5, " pts")
    add("ventricular sensitivity, EM", 100 * (r1e["v_se"] - r0e["v_se"]), 2.0, " pts")
    add("irregular-rhythm sensitivity, clean", 100 * (r1c["af_se"] - r0c["af_se"]), 0.5, " pts")
    add("irregular-rhythm sensitivity, EM", 100 * (r1e["af_se"] - r0e["af_se"]), 2.0, " pts")
    add("muscle-artifact F1", macro_f1(rows, GUARDS[:2]) - macro_f1(ref_rows, GUARDS[:2]), 0.002)
    add("baseline-wander F1", macro_f1(rows, GUARDS[2:]) - macro_f1(ref_rows, GUARDS[2:]), 0.002)
    if runtime_ratio is not None:
        out.append(("runtime ratio", bool(runtime_ratio <= 2.0), f"{runtime_ratio:.2f} (allowed 2.00)"))
    return out


def tier(red: float, limits_ok: bool, minimum: float=10.0, target: float=25.0) -> str:
    if not limits_ok:
        return "limit failed"
    return "target" if red >= target else ("minimum" if red >= minimum else "below minimum")
