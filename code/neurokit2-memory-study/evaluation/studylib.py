"""Shared library for the neurokit_robust study: data, noise, scoring, metrics.

Everything here is deterministic. No file in bench/ is editable by agents.
"""
from typing import Any
import json
import os
import hashlib

import numpy as np
import wfdb

FS = 360
TOL = int(round(0.150 * FS))  # 150 ms = 54 samples

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.environ.get("STUDY_DATA", os.path.join(ROOT, "data"))

# ---- partitions (proposal section 7.3) -------------------------------------------------------
DEV = [100, 101, 106, 108, 109, 112, 114, 115, 116, 118, 119, 122, 124,
       201, 202, 203, 205, 207, 208, 209, 215, 220, 223, 230]
RESERVED = [103, 105, 111, 113, 117, 121, 123, 200, 210, 212, 213, 214,
            219, 221, 222, 228, 231, 232, 233, 234]
EXCLUDED = [102, 104, 107, 217]  # paced

BEAT_SYMBOLS = set("NLRBAaJSVrFejnE/fQ?")
VENTRICULAR = set("VE")

NOISE_KINDS = {"em": "electrode motion", "ma": "muscle artifact", "bw": "baseline wander"}


# ---- loading ------------------------------------------------------------------------------------
def load_record(rec: int) -> tuple:
    """Return (signal_mV, beat_samples, beat_symbols, af_mask) for one MIT-BIH record.

    Lead: MLII when the record has it (all non-paced records do), else channel 0.
    """
    path = os.path.join(DATA, "mitdb", str(rec))
    r = wfdb.rdrecord(path)
    names = [n.upper() for n in r.sig_name]
    ch = names.index("MLII") if "MLII" in names else 0
    sig = r.p_signal[:, ch].astype(float)
    ann = wfdb.rdann(path, "atr")
    sym = np.array(ann.symbol)
    keep = np.array([s in BEAT_SYMBOLS for s in sym])
    beats = ann.sample[keep].astype(int)
    bsym = sym[keep]
    # rhythm labels: '+' annotations with aux_note such as '(AFIB'
    af = np.zeros(len(sig), bool)
    cur, start = None, 0
    for s, a, x in zip(ann.sample, ann.symbol, ann.aux_note):
        if a == "+":
            lab = x.strip("\x00").strip()
            if cur == "(AFIB":
                af[start:s] = True
            cur, start = lab, s
    if cur == "(AFIB":
        af[start:] = True
    return sig, beats, bsym, af


def load_noise(kind: str) -> np.ndarray:
    """Return the two-channel noise record (650000 x 2), physical units."""
    r = wfdb.rdrecord(os.path.join(DATA, "nstdb", kind))
    return r.p_signal.astype(float)


# ---- NSTDB-style protocol ------------------------------------------------------------------------
def noisy_mask(n: int, fs: int=FS) -> np.ndarray:
    """First 5 min clean, then alternating 2-min noisy / 2-min clean segments."""
    m = np.zeros(n, bool)
    t = 5 * 60 * fs
    seg = 2 * 60 * fs
    on = True
    while t < n:
        if on:
            m[t:t + seg] = True
        on = not on
        t += seg
    return m


def signal_power_nst(sig: np.ndarray, beats: np.ndarray, bsym: np.ndarray, fs: int=FS) -> float:
    """S as in PhysioNet's nst: peak-to-peak QRS amplitude in a 100 ms window centred on each of
    the first 300 normal beats, drop the largest and smallest 5 %, mean, then S = (mean^2)/8."""
    half = int(0.05 * fs)
    idx = beats[bsym == "N"][:300]
    if len(idx) < 20:  # records with few 'N' beats (e.g. bundle branch block): use all beats
        idx = beats[:300]
    pp = []
    for b in idx:
        w = sig[max(0, b - half): b + half + 1]
        if len(w):
            pp.append(w.max() - w.min())
    pp = np.sort(np.array(pp))
    k = int(0.05 * len(pp))
    pp = pp[k: len(pp) - k] if len(pp) > 2 * k else pp
    return float(np.mean(pp) ** 2 / 8.0)


def noise_power_nst(noise: np.ndarray, fs: int=FS) -> float:
    """N as in nst: mean-removed RMS in successive 1 s chunks, drop largest/smallest 5 %, mean of
    the rest, squared."""
    nchunk = len(noise) // fs
    rms = np.array([np.std(noise[i * fs:(i + 1) * fs]) for i in range(nchunk)])
    rms = np.sort(rms)
    k = int(0.05 * len(rms))
    rms = rms[k: len(rms) - k]
    return float(np.mean(rms) ** 2)


def make_noisy(sig: np.ndarray, beats: np.ndarray, bsym: np.ndarray, noise_half: np.ndarray, snr_db: int, offset: int, N: float, fs: int=FS) -> tuple:
    """Add noise (1-D array: one channel of one half of a noise record) to sig on the noisy
    segments only, scaled to snr_db by the nst definition. N is the noise-power calibration
    constant of that noise channel (nst convention: first 300 s of the noise record), so that
    a given SNR means the same thing whichever half supplies the samples.
    Returns (noisy_signal, gain)."""
    n = len(sig)
    mask = noisy_mask(n, fs)
    S = signal_power_nst(sig, beats, bsym, fs)
    gain = np.sqrt(S / (N * 10 ** (snr_db / 10.0)))
    need = int(mask.sum())
    idx = (offset + np.arange(need)) % len(noise_half)
    out = sig.copy()
    out[mask] += gain * noise_half[idx]
    return out, float(gain)


def build_manifest(records: list[int], seed: int, tag: str) -> dict:
    """Per-record noise channel and start offset, fixed by seed. `tag` separates partitions."""
    rng = np.random.default_rng(seed)
    man = {}
    for rec in records:
        man[str(rec)] = {k: {"channel": int(rng.integers(0, 2)),
                             "offset": int(rng.integers(0, 15 * 60 * FS))}
                         for k in NOISE_KINDS}
    return {"tag": tag, "seed": seed, "records": man}


def noise_calibration(kind: str, channel: int) -> float:
    """nst convention: N from the first 300 s of the noise record (a constant per channel)."""
    return noise_power_nst(load_noise(kind)[:300 * FS, channel])


def noise_half(kind: str, which: str, channel: int, quarter: int | None=None) -> np.ndarray:
    """which: 'dev' = first 15 min, 'reserved' = last 15 min of the 30-min noise record.
    quarter (pilot only): 0 or 1 selects the first or second half of that half."""
    full = load_noise(kind)[:, channel]
    h = len(full) // 2
    part = full[:h] if which == "dev" else full[h:]
    if quarter is not None:
        q = len(part) // 2
        part = part[:q] if quarter == 0 else part[q:]
    return part


# ---- scoring -------------------------------------------------------------------------------------
def match(ref: np.ndarray, det: np.ndarray, tol: int=TOL) -> tuple:
    """One-to-one matching in time order within +/- tol. Returns (tp, fp, fn, det_matched_mask,
    ref_matched_mask). Each reference beat takes the closest unused detection within tol."""
    ref = np.asarray(ref, int)
    det = np.sort(np.asarray(det, int))
    used = np.zeros(len(det), bool)
    hit = np.zeros(len(ref), bool)
    j0 = 0
    for i, r in enumerate(ref):
        while j0 < len(det) and det[j0] < r - tol:
            j0 += 1
        best, bestd = -1, tol + 1
        j = j0
        while j < len(det) and det[j] <= r + tol:
            if not used[j] and abs(det[j] - r) < bestd:
                best, bestd = j, abs(det[j] - r)
            j += 1
        if best >= 0:
            used[best] = True
            hit[i] = True
    tp = int(hit.sum())
    return tp, int((~used).sum()), int(len(ref) - tp), used, hit


def f1(tp: int, fp: int, fn: int) -> float:
    d = 2 * tp + fp + fn
    return 2 * tp / d if d else float("nan")


def rmssd(peaks: np.ndarray, fs: int=FS) -> float:
    rr = np.diff(np.sort(peaks)) / fs * 1000.0
    if len(rr) < 3:
        return float("nan")
    return float(np.sqrt(np.mean(np.diff(rr) ** 2)))


def sdnn(peaks: np.ndarray, fs: int=FS) -> float:
    rr = np.diff(np.sort(peaks)) / fs * 1000.0
    return float(np.std(rr, ddof=1)) if len(rr) > 2 else float("nan")


def segments(mask: np.ndarray) -> list:
    """(start, end) pairs of True runs."""
    d = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def sha256_file(p: str) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def dump(obj: Any, path: str) -> None:
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
