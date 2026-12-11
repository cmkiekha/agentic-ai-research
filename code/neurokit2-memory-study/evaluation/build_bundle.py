"""Build an evaluation bundle (author only). Usage:
build_bundle.py NAME OUTDIR --records 100,101 --noise dev|reserved [--quarter 0|1] --seed N [--cross 100,112] [--fs 250 --scale 0.5]"""
import sys, os, json, argparse, hashlib, numpy as np, scipy.signal, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studylib as L, evalcore as E
import neurokit2 as nk
ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("out"); ap.add_argument("--records"); ap.add_argument("--noise", default="dev")
ap.add_argument("--quarter", type=int, default=None); ap.add_argument("--seed", type=int, required=True); ap.add_argument("--fs", type=int, default=360); ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--conds", default="standard")
ap.add_argument("--cross", default="", help="comma-separated records that form the cross-check group")
a = ap.parse_args()
recs = [int(r) for r in a.records.split(",")]
man = L.build_manifest(recs, a.seed, a.name)
conds = E.STANDARD if a.conds == "standard" else E.TARGET
os.makedirs(a.out, exist_ok=True)
default = E.nk_peaks("neurokit")
rows = []
for rec in recs:
    sig, beats, bsym, af = E.record(rec)
    mask = L.noisy_mask(len(sig))
    if a.fs != 360:
        n2 = int(round(len(sig) * a.fs / 360)); beats2 = np.clip(np.round(beats * a.fs / 360).astype(int), 0, n2 - 1)
        idx = np.clip(np.round(np.arange(n2) * 360 / a.fs).astype(int), 0, len(sig) - 1); mask2, af2 = mask[idx], af[idx]
    else:
        n2, beats2, mask2, af2 = len(sig), beats, mask, af
    np.savez(os.path.join(a.out, f"meta_{rec}.npz"), n=n2, beats=beats2, bsym=bsym, af=af2); np.save(os.path.join(a.out, f"mask_{rec}.npy"), mask2)
    for c in conds:
        x, _ = E.make_input(rec, c, man, a.noise, a.quarter)
        if a.fs != 360:
            g = np.gcd(a.fs, 360); x = scipy.signal.resample_poly(x, a.fs // g, 360 // g)[:n2]
        x = x * a.scale
        cl = np.asarray(nk.ecg_clean(x, sampling_rate=a.fs, method="neurokit"), float)
        np.save(os.path.join(a.out, f"x_{rec}_{E.cname(c).replace(' ', '')}.npy"), cl)
cross = [int(r) for r in a.cross.split(",") if r]
assert set(cross) <= set(recs), "cross-check records must be among --records"
groups = {"tuning patients": [r for r in recs if r not in cross], "cross-check patients": cross} if cross else None
json.dump(dict(name=a.name, fs=a.fs, records=recs, conds=conds, noise=a.noise, quarter=a.quarter, seed=a.seed, scale=a.scale, groups=groups), open(os.path.join(a.out, "bundle.json"), "w"))
B = E.Bundle(a.out)
rows = B.evaluate(lambda x, fs: default(x, fs))
json.dump(rows, open(os.path.join(a.out, "ref_rows.json"), "w"))
p = E.pool(rows, E.TARGET); print(a.name, "records", len(recs), "target errors of reference:", p["errors"], "FP", p["fp"], "FN", p["fn"])
