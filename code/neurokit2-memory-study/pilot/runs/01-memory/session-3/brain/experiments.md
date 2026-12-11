# Experiments
One short entry per attempt, newest last, including failed ones. Each entry is that
experiment's plan (written before the change) and its fold-in (completed after the
development check).

Entry format:

## E### short description
Session k of 3.
Idea: what will be tried and why, citing development-check lines.
Done when: the development-check result that would count as success.
What changed: functions and lines.
Development numbers: the development-check summary lines, pasted.
Keep or revert: which, and why.
Not verified: the protected check was not run; anything else not checked.

## E001 window-width gate on QRS candidates
Session 1 of 3.
Idea: an electrode-motion step produces one long above-threshold window (status.md, line 351
risk). Such a window yields a false beat. Development check run 1 shows EM 0 dB with 4839
false beats and 2824 missed beats, so false beats are a large share of the errors. Plan: collect
candidates in the existing loop, then reject any candidate whose QRS window is more than 2.5
times the median candidate width. Then apply the existing 0.3 s spacing rule to the survivors.
Done when: the development check shows EM 6 and 0 dB errors lower than the default (red above 0),
every limit PASS, and runtime ratio at most 2.00.
What changed: _ecg_findpeaks_neurokit_robust body (two-pass: candidates, width gate, spacing).
Development numbers (run 2 of 8):
  Errors at EM 6 and 0 dB: 0.0 percent fewer than the default.
  Limits on development data: PASS
  EM 0 dB  16537 | 4839 2824 0.7816 | 4839 2824 0.7816  (identical to default)
  runtime ratio: 0.93 (allowed 2.00)
Keep or revert: revert. The gate never rejected a candidate on development data: every output
row matched the default exactly, so the done-when was not met. The worst windows (status.md)
are not wide-window artifacts, so the width cue does not separate them. Reverted with
git checkout to the committed baseline (99c0ddd).
Not verified: the protected check was not run; the width threshold of 2.5 was not swept.

## E002 local-prominence outlier gate on QRS candidates
Session 1 of 3.
Idea: E001 showed width does not separate the false beats. Motion-induced false peaks are
expected to have prominence far from the prominence of the beats around them (status.md, line
"prominence contest"). Plan: keep the E001 two-pass structure. For each candidate, take the
median prominence of the 9 candidates nearest in index (local, so slow amplitude drift is
allowed). Reject a candidate whose prominence is more than 3 times, or less than one third of,
that local median. Then apply the 0.3 s spacing rule to the survivors. Both directions are
tested in one gate because the dev check does not say which side the errors fall on.
Done when: the development check shows EM 6 and 0 dB errors lower than the default (red above 0),
every limit PASS, and runtime ratio at most 2.00. A nonzero change that breaks a limit is a fail.
What changed: _ecg_findpeaks_neurokit_robust body (candidate pass, prominence gate, spacing pass).
Development numbers (run 3 of 8):
  Errors at EM 6 and 0 dB: 8.6 percent fewer than the default.
  Tier on development data: limit failed
  Limits on development data: FAIL: clean F1 (-0.0050); ventricular sensitivity clean (-12.0152
    pts); ventricular sensitivity EM (-17.8681 pts); irregular-rhythm sensitivity clean
    (-6.3613 pts); irregular-rhythm sensitivity EM (-7.6245 pts); muscle-artifact F1 (-0.0064)
  clean    38048 | 232 515 0.9901 | 167 944 0.9852
  EM 0 dB  16537 | 4839 2824 0.7816 | 3833 3599 0.7769
  runtime ratio: 1.52 (allowed 2.00)
Keep or revert: revert. The gate removed many true beats (clean missed beats 515 to 944) along
with false beats. The low side (below one third of the local median) is the likely cause, since
it removes narrow or low-prominence true beats. This is the second consecutive failed experiment
(E001 no effect, E002 limits fail), so the code was returned to the committed baseline
(99c0ddd) as required.
Not verified: the protected check was not run; the 3x and 1/3 thresholds were not swept.

## E003 median-based threshold instead of mean-based threshold
Session 1 of 3.
Idea: a different kind of idea. Candidate gating (E001, E002) failed. The QRS threshold
(robust function lines 336-342) is 1.5 times a boxcar mean of the smoothed gradient over 0.75 s.
Electrode-motion slope bursts inflate that mean, and so push the threshold up and split or
miss true beats. A median of the smoothed gradient over the same 0.75 s is far less affected by
short bursts. Plan: compute the median over non-overlapping 0.75 s blocks, interpolate it to
every sample, and use it in place of the boxcar mean with the same weight of 1.5. Block medians
keep runtime near the default's. The rest of the detector is unchanged.
Done when: the development check shows EM 6 and 0 dB errors lower than the default (red above 0),
every limit PASS, and runtime ratio at most 2.00.
What changed: _ecg_findpeaks_neurokit_robust lines 336-342 (boxcar mean replaced by block
median, interpolated).
Development numbers (run 4 of 8):
  Errors at EM 6 and 0 dB: -40.8 percent (errors rose, not fell) than the default.
  Tier on development data: limit failed
  Limits on development data: FAIL: clean F1 (-0.1374); muscle-artifact F1 (-0.0520);
    baseline-wander F1 (-0.0735); runtime ratio 2.35 (allowed 2.00)
  clean    38048 | 232 515 0.9901 | 7870 2893 0.8672
  EM 0 dB  16537 | 4839 2824 0.7816 | 5775 3175 0.7491
Keep or revert: revert. The median is well below the mean, so the threshold fell and detection
flooded with false beats (clean FP 232 to 7870). The 1.5 weight was not recalibrated for the
median, so the idea as written cannot work. Reverted to the committed baseline (99c0ddd).
Not verified: the protected check was not run; the block length and weight were not swept.

## E004 band-passed detection signal (5 to 20 Hz) for the robust detector
Session 1 of 3.
Idea: a different kind of idea (input domain, not thresholds or gates). Electrode-motion
artifact is mostly low-frequency slope and step energy. The default's gradient and prominence
search run on the raw signal, so the motion energy is in the search. Plan: inside the robust
function only, build a zero-phase 2nd-order Butterworth band-pass at 5 to 20 Hz (scipy.signal,
sosfiltfilt), used for the gradient, the QRS windows and the local-maximum search. Peak locations
move by at most a few samples. Guard: use the raw signal when the input has non-finite values
or is too short for the filter, so NaN, empty and short inputs follow the default path. Other
logic stays unchanged.
Done when: the development check shows EM 6 and 0 dB errors lower than the default (red above 0),
every limit PASS, and runtime ratio at most 2.00.
What changed: _ecg_findpeaks_neurokit_robust, new band-pass block after the show setup.
Development numbers (run 5 of 8):
  Errors at EM 6 and 0 dB: -0.7 percent fewer than the default (no fall).
  Tier on development data: below minimum
  Limits on development data: PASS (runtime ratio 1.12)
  clean    38048 | 232 515 0.9901 | 188 308 0.9935
  EM 6 dB  16537 | 2508 886 0.9022 | 2495 776 0.9060
  EM 0 dB  16537 | 4839 2824 0.7816 | 5091 2767 0.7780
Keep or revert: revert. Limits pass and clean and muscle-artifact F1 improve, but EM errors do
not fall, so the done-when fails. The result is kept in this note as the best limit-passing
variant seen so far. It is not the best checked state (errors 0.0 percent, baseline) because the
EM target is not met, so the baseline stays. Reverted to 99c0ddd. This is the second
consecutive failure (E003, E004), so the next idea is a different kind.
Not verified: the protected check was not run; the band edges and filter order were not swept.

## E005 keep the more prominent of two peaks inside the spacing window
Session 1 of 3.
Idea: a different kind of idea (selection rule, not threshold, gate or input). The default
keeps the first accepted peak and drops any later peak within 0.3 s, whichever is more
prominent (status.md, lines 366-386 risk). When a motion peak comes just before a true R, the
true R is lost. Plan: in the robust function, when a candidate lies within 0.3 s of the last
accepted peak and has higher prominence, replace the last accepted peak with it, but only if the
replacement still keeps 0.3 s from the peak before it. Candidate windows and the threshold are
unchanged. The sentinel 0 is never replaced.
Done when: the development check shows EM 6 and 0 dB errors lower than the default (red above 0),
every limit PASS, and runtime ratio at most 2.00.
What changed: _ecg_findpeaks_neurokit_robust lines 362-395: new list proms (sentinel 0.0), the
prominence of each candidate, and an elif that replaces the last accepted peak when a candidate
is within 0.3 s of it, more prominent, and still 0.3 s from the peak before it.
Development numbers (run 6 of 8):
  Errors at EM 6 and 0 dB: 11.5 percent fewer than the default.
  Tier on development data: minimum
  Limits on development data: PASS
  clean FP/FN/F1 216 499 0.9906 (default 232 515 0.9901); EM 6 dB 2109 530 0.9238 (default
    2508 886 0.9022); EM 0 dB 4839->4555 FP, 2824->2589 FN, F1 0.7816->0.7961
  limits: clean F1 +0.0006; ventricular sens clean -0.277 pts, EM -0.230 pts; irregular clean
    -0.127 pts, EM +0.674 pts; muscle F1 +0.0082; baseline F1 +0.0018; runtime ratio 0.99
Keep or revert: KEEP. First change to pass every limit and reduce errors, meeting the minimum
tier (10 percent). The target (25 percent) is not met. This becomes the best checked state.
Also checked outside the dev check (inline script, output shown in session): empty, one-sample,
10 and 50-sample, constant, zeros, NaN, inverted, 100 Hz and 1000 Hz inputs. Robust and default
give the same result on each (both raise the same ValueError on empty, one-sample and short
inputs, which is the default's behaviour). Output is sorted, unique int, deterministic.
Not verified: the protected check was not run; the replacement rule was not swept; the
edge-case check is only what was printed in this session.

## E006 density-gated prominence test inside dense bursts (on top of E005)
Session 1 of 3.
Idea: E005 keeps the best peak within each 0.3 s pair but leaves whole motion bursts intact.
The worst windows in run 6 still show 25 to 36 false beats per 30 s at 0 dB (development
output). Motion bursts make many QRS-like candidates close together, while normal beats do not.
E002 gated prominence everywhere and cut clean beats (clean FN 515 to 944). Plan: gate only where
candidates are dense. A candidate is dropped only if at least 7 candidates lie within 1 s on
either side and its prominence is under half the median prominence of those neighbours. Clean
and normal-rate beats should rarely meet the density test. The E005 spacing rule then runs on
the survivors.
Done when: the development check shows EM 6 and 0 dB errors lower than E005's 11.5 percent (red
above 11.5), every limit PASS, and runtime ratio at most 2.00. If the dense-only gate still
breaks the clean limits, revert to E005.
What changed: _ecg_findpeaks_neurokit_robust body rewritten as candidates, a dense-burst gate,
and the E005 spacing rule. Reverted after the run (see below).
Development numbers (run 7 of 8):
  Errors at EM 6 and 0 dB: 11.5 percent fewer than the default (identical to E005).
  Tier on development data: minimum
  Limits on development data: PASS (runtime ratio 1.26)
  EM 0 dB 4555 FP, 2589 FN, F1 0.7961; clean 216 FP, 499 FN, F1 0.9906; every row identical to E005.
Keep or revert: revert to E005. The dense gate never fired on development data, so every number
matches E005 and the done-when (red above 11.5) was not met. Restored the E005 body; the
function's git diff again matches the E005 diff (blob e52185c), and the file hash bb43c0517ba8
equals the E005 check's detector hash. No check was spent on the restore.
Not verified: the protected check was not run; the density count and the 0.5 factor were not
swept, and the density count of 7 is probably too high for the dev bursts (all bursts were
below it).

## E007 rhythm check: drop weak peaks that sit too close to a neighbour
Session 2 of 3.
Idea: a different kind of idea (rhythm consistency, applied after the E005 selection). A
motion false beat that survives E005 sits just after or before a true R, so its gap to a
neighbour is short, and it has low prominence. Gaps are compared with the median gap of the
accepted peaks, which is about the normal beat interval. Plan: after the loop, drop a peak only
if its prominence is under half the median prominence AND the gap to either neighbour is under
0.6 times the median gap. Gaps and prominences use the original neighbours (one pass). Irregular
rhythm may lose some short true gaps, so the AF limit is the main risk. Development check run 1
of this session (line "clean" FP, FN) and the AF limit lines are the test.
Done when: the development check shows EM 6 and 0 dB errors lower than E005's 11.5 percent (red
above 11.5), every limit PASS, and runtime ratio at most 2.00.
What changed: _ecg_findpeaks_neurokit_robust, after peaks.pop(0) (new rhythm pass; proms.pop(0)).
Development numbers (run 2 of 8 this session, detector 0e7419da87b2):
  Errors at EM 6 and 0 dB: 25.2 percent fewer than the default.
  Tier on development data: limit failed
  Limits on development data: FAIL: clean F1 (-0.0047); ventricular sensitivity clean (-11.4958
    pts); ventricular sensitivity EM (-5.6748 pts); irregular-rhythm sensitivity clean (-6.1069
    pts); irregular-rhythm sensitivity EM (-3.3195 pts). PASS: muscle F1 (+0.0116), baseline F1
    (+0.0013), runtime ratio 0.95.
  clean    38048 | 232 515 0.9901 | 192 903 0.9855
  EM 6 dB  16537 | 2508 886 0.9022 | 1002 741 0.9477
  EM 0 dB  16537 | 4839 2824 0.7816 | 3479 3049 0.8052
Keep or revert: revert to E005. Errors fell, but the rule removes true beats: clean missed beats
rise from 499 (E005) to 903, which breaks the ventricular and irregular-rhythm limits. This is the
second consecutive failed experiment (E006 no effect, E007 limits fail), so the code was returned
to the best checked state E005 (git HEAD 73ee6d1) as the rules require.
Not verified: the protected check was not run; the 0.6 gap factor and 0.5 prominence factor were
not swept, and a tighter version might keep the errors gain while passing the limits, but that is
a tuning of the same idea and was not tried.

## E008 QRS-shape check against the record's median beat (on top of E005)
Session 2 of 3.
Idea: a different kind of idea (morphology, not threshold, gate, selection or rhythm). Motion
artifacts are slopes and steps, while a true R wave has a sharp, repeatable shape. Each accepted
peak's window (plus or minus 0.1 s of the raw signal) is compared with the median window of all
accepted peaks in the record, by Pearson correlation. Plan: drop a peak only if its correlation
with the median template is under 0.5 AND its prominence is under the median prominence of the
accepted peaks. The conjunction keeps normal, high-prominence beats (clean ventricular and AF
beats are not expected to fail on shape alone). Windows that run past the record edge are kept.
Done when: the development check shows EM 6 and 0 dB errors lower than E005's 11.5 percent (red
above 11.5), every limit PASS, and runtime ratio at most 2.00.
What changed: _ecg_findpeaks_neurokit_robust, after peaks.pop(0) (template check; proms.pop(0)).
Development numbers (run 3 of 8 this session, detector 9b38623c9d30):
  Errors at EM 6 and 0 dB: 4.3 percent fewer than the default.
  Tier on development data: limit failed
  Limits on development data: FAIL: clean F1 (-0.0029); ventricular sensitivity clean (-6.1634
    pts); ventricular sensitivity EM (-8.7423 pts); irregular-rhythm sensitivity clean (-4.4953
    pts); irregular-rhythm sensitivity EM (-4.3568 pts). PASS: muscle F1 (+0.0143), baseline F1
    (+0.0003), runtime ratio 1.25.
  clean    38048 | 232 515 0.9901 | 198 780 0.9870
  EM 6 dB  16537 | 2508 886 0.9022 | 1816 1028 0.9160
  EM 0 dB  16537 | 4839 2824 0.7816 | 4073 3664 0.7689
  RMSSD distortion in EM segments: default 2.47, robust 3.35 (E005 was 2.39)
Keep or revert: revert to E005. The shape gate removed true beats (clean missed beats 499 to 780,
ventricular and irregular-rhythm sensitivity fail) and EM errors gained only 4.3 percent. Failed
experiments E006, E007 and E008 in a row meet the rule for returning to the best checked state.
Restored E005 from git HEAD (73ee6d1).
Not verified: the protected check was not run; the 0.5 correlation and the median-prominence
condition were not swept.

## E009 RR-aware choice inside the spacing window (on top of E005)
Session 3 of 3.
Idea: a variant of E005 (status.md, next idea a). E005 replaces the last accepted peak by a
more prominent candidate within 0.3 s, but a motion peak can be more prominent than the true R.
A true R sits about one median RR after the previous accepted beat, while a motion peak usually
does not. Plan: first run the E005 selection once to get a median RR from its accepted peaks
(median of np.diff). Then run the same selection again on the cached candidates, with the
replacement test changed: inside the 0.3 s window, the candidate replaces the last accepted peak
only if its gap to the peak before (peaks[-2]) is nearer the median RR than the current last
peak's gap. Prominence is used only if the median RR is unavailable (fewer than two accepted
peaks). Candidate windows, threshold, gates and the 0.3 s rule are unchanged, so limits on clean
signals should move little (development check lines: clean ventricular and irregular sens).
Done when: the development check shows EM 6 and 0 dB errors lower than E005's 11.5 percent (red
above 11.5), every limit PASS, and runtime ratio at most 2.00.
What changed: repo/neurokit2/ecg/ecg_findpeaks.py: new private helper _ecg_robust_select (the
E005 spacing rule, plus an optional RR-based replacement test). _ecg_findpeaks_neurokit_robust
now collects (peak, prominence) candidates per QRS window, selects once by prominence to get the
median RR, then selects again with that RR. The rest of the function is unchanged.
Development numbers (run 2 of 8 this session, detector 12923c3384ce):
  Errors at EM 6 and 0 dB: 17.1 percent fewer than the default.
  Tier on development data: minimum
  Limits on development data: PASS (runtime ratio 0.98)
  clean    38048 | 232 515 0.9901 | 120 403 0.9931
  EM 6 dB  16537 | 2508 886 0.9022 | 2124 544 0.9230
  EM 0 dB  16537 | 4839 2824 0.7816 | 4232 2261 0.8147
  limits: clean F1 +0.0041; ventricular sens clean -0.208 pts, EM -0.729 pts; irregular clean
    -0.127 pts, EM +0.259 pts; muscle F1 +0.0093; baseline F1 +0.0031
  RMSSD distortion in EM segments: default 2.47, robust 2.14
Keep or revert: KEEP. Better than E005 on every error row (EM 0 dB FN 2589 to 2261, FP 4555 to
4232), clean FP and FN both fall, and every limit passes. Errors fell 17.1 percent, which meets
the minimum tier but not the target (25 percent). Becomes the best checked state.
Not verified: the protected check was not run; the RR estimate (median of the prominence-selected
peaks) was not compared with other estimators; the edge-case check was not re-run this session.

## E010 local RR estimate (last 8 accepted gaps) in place of the global median RR (on top of E009)
Session 3 of 3.
Idea: E009 uses one median RR for the whole record. Heart rate drifts, and irregular rhythm
changes the local interval, so a single global value can prefer the wrong candidate late in a
record. Plan: inside _ecg_robust_select, when rr is given, use the median of the last up to 8
accepted gaps (peaks[k]-peaks[k-1]) once at least 3 gaps exist, otherwise the global rr. Other
logic is the same as E009. The change touches only the replacement test.
Done when: the development check shows EM 6 and 0 dB errors lower than E009's 17.1 percent (red
above 17.1), every limit PASS, and runtime ratio at most 2.00.
What changed: _ecg_robust_select replacement test used a local median of the last 8 accepted gaps
(peaks[1:][-9:]) instead of the global rr, with the global rr as fallback (fewer than 4 peaks).
Development numbers (run 3 of 8 this session, detector 31bb5c36edf2):
  Errors at EM 6 and 0 dB: 12.6 percent fewer than the default.
  Tier on development data: minimum
  Limits on development data: PASS (runtime ratio 1.01)
  clean    38048 | 232 515 0.9901 | 163 446 0.9920
  EM 0 dB  16537 | 4839 2824 0.7816 | 4393 2397 0.8064
Keep or revert: REVERT to E009. Errors fell less than under E009 (12.6 against 17.1 percent), so
the done-when (red above 17.1) was not met. The global median RR is the better reference on this
data. Code restored to the E009 text; the restored file gives detector 12923c3384ce and 17.1
percent fewer errors (run 4 of 8, see the E009 numbers). The restore check was run twice by mistake
in one command (runs 4 and 5 of 8).
Not verified: the protected check was not run; the window of 8 gaps was not swept.
