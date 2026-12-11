# Status
Session 3 of 3 (the development counter restarted at 1 of 8 at the start of this session, so the status seed of session 2 was one session behind).
Agent updates this file after every experiment.

Best development result so far: 29.5 percent fewer errors than the default (E009, check 2 of 8 this session),
tier "target" on development data, all limits PASS, runtime ratio 1.06. Detector file hash 05be55557af1.
The protected acceptance check has not been run; this is development data only.

Baseline (session start check, 1 of 8): 16.4 percent, the E007 state, matching the previous status on errors. The check's runtime
ratio is 1.20 (status before said 1.16); the check output is trusted.

Checks used this session: 2 of 8 (the start check, E009). Experiments this session: E009 kept (29.5 percent, target tier).
Current state: E009 code. Code changes stopped after the target was met on development data with all limits passing.

Code state: _ecg_findpeaks_neurokit_robust changes from the default: (1) the gradient used for QRS detection is taken of signal
minus a 0.2 s boxcar mean (short inputs keep the plain signal), E005; (2) the most prominent local maximum inside each QRS
window is chosen on that high-passed signal, E007; (3) the mindelay pass with prominence replacement (E004); (4) a second pass
through _ecg_robust_refractory keeps the more prominent of two peaks closer than half the median RR, E009. The default and every
other method are untouched.

Edge-case check (outside the development check, not counted, run this session): empty and 3-sample inputs fail in the robust path
with the same exception types as the default (ValueError, TypeError). Constant, zero, all-NaN, NaN-containing, and inverted
synthetic inputs return the same counts as the default (0 peaks). A 30 s ECG simulated with the package's ecg_simulate, low-pass
filtered at 0.5 Hz, clean and inverted, at 100, 250, 500 and 1000 Hz: robust returns 34 or 35 peaks, sorted, unique, integer
and in range, and a repeated run returns the same array.

Ideas tried and not repeated: shape-correlation veto (E001), QRS-length cap (E002), local prominence gate (E003),
prominence-priority pairing with a fixed 0.3 s delay (E004, kept inside the robust function), band-limited gradient (E005, kept),
winsorized threshold average (E006), high-pass peak choice (E007, kept), merge of short-gap QRS windows (E008), RR-scaled prominence
refractory (E009, kept).

Next idea (not started): none needed under the stopping rule, since the target is met on development data. A later
run could review false beats in the worst EM 0 dB windows, which still show 17 to 25 false beats per 10 s.
