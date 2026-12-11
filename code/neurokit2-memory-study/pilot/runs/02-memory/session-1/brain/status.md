# Status
As of session 1 (exploration pass). Seed written by Carol Kiekhaefer. The agent updates this
file after every experiment.

Best development result so far: 11.5 percent fewer errors than the default (check 5 of 8,
E004), tier "minimum" on development data, all limits PASS, runtime ratio 0.99. Target (25
percent) not reached on development data.
Baseline (check 1 of 8): 0.0 percent, all limits PASS, runtime ratio 1.02, matching the seed.

Checks used this session: 5 of 8. Experiments: E001 failed (-4.6 percent, limits failed),
E002 failed (no change, 0.0 percent), E003 failed (14.2 percent but limits failed), E004 kept
(11.5 percent, limits pass). The checked state at the end is E004.

Edge-case check (run outside the development check, interactive Python on the robust function):
empty and 3-sample inputs fail in both the default and the robust path (same ValueError/TypeError
class pattern, robust no worse); constant, zero, all-NaN, NaN-containing, inverted and 100, 250,
500 and 1000 Hz inputs return the same peaks as the default, with the same info keys, sorted
unique integer indices, and deterministic output on a repeated 1000 Hz run.

Detector map, repo/neurokit2/ecg/ecg_findpeaks.py (function _ecg_findpeaks_neurokit_robust,
lines 316-394; the default _ecg_findpeaks_neurokit is lines 232-310 and must not change):
- 316-325  signature (signal, sampling_rate, smoothwindow, avgwindow, gradthreshweight,
           minlenweight, mindelay, show). Keep unchanged.
- 336-343  absolute gradient, boxcar smoothing (0.1 s), boxcar average (0.75 s),
           threshold = 1.5 * average; mindelay converted to samples.
- 351-356  QRS on/off from smoothgrad > threshold; empty result returns np.array([]).
- 358-363  drop QRS ends before the first start; min_len = mean QRS length * 0.4.
- 364-386  per QRS window: skip if too short; peak = most prominent local maximum of the
           signal inside the window; accept if more than mindelay after the previous peak.
- 388-394  drop sentinel, return int array.

Risks to the limits:
- Electrode-motion bursts produce long high-gradient runs, which become QRS windows that
  each yield one false peak. Their length also inflates min_len, which can drop real beats
  (missed-beat risk for ventricular and AF beats).
- Any rule that rejects candidates by width, amplitude or shape can reject PVCs and
  irregular AF beats. Ventricular and AF sensitivity limits: 0.5 pts clean, 2 pts in EM.
- Rules that depend on the record's median rhythm can hurt AF records.
- Input edge cases: np.gradient and the boxcar smoothing on empty, very short or NaN input
  need guards so the robust path does not fail where the default does not.
- Runtime: the default runs in about 1 ms per record in the check; the 2x limit leaves room
  for a per-candidate vector operation but not for a per-sample Python loop.

Current state of the detector: _ecg_findpeaks_neurokit_robust is the default algorithm with
E004 applied (prominence-priority replacement inside the mindelay spacing, in the second pass).
The default and every other method are untouched. The code is the E004 version.

Next idea (not started): a larger gain beyond 11.5 percent would need an idea that addresses
the missed beats in EM 0 dB (2589 FN) as well as the false beats. Three checks remain this
session. Ideas tried so far and not repeated: shape-correlation veto (E001), QRS-length cap
(E002), local prominence gate (E003).
