# Experiments
One short entry per attempt, newest last, including failed ones. Each entry is that
experiment's plan (written before the change) and its fold-in (completed after the
development check). Entries follow.

## E001 shape-consistency veto on candidate peaks
Session 1 of 3.
Idea: the default's false beats under electrode motion come from bursts whose peak shape
does not match the record's real QRS. Keep the default's candidates unchanged, then drop a
candidate when the correlation between its window (plus or minus 0.12 s around the peak, on
the cleaned signal, z-scored) and the record's median candidate window is below 0.3. Skip
the veto when fewer than 8 candidates exist. Development baseline: EM 6 dB 2508 FP and 886 FN;
EM 0 dB 4839 FP and 2824 FN. False beats outnumber missed beats, so removing bad-shape
candidates should lower errors if real beats keep their shape.
Done when: "Errors at EM 6 and 0 dB" shows at least 10.0 percent fewer, and all limits PASS.
What changed: new private helper _ecg_robust_shape_veto (inserted above the robust function)
and one call in _ecg_findpeaks_neurokit_robust before its return. Default untouched.
Development numbers (check 2 of 8):
  Errors at EM 6 and 0 dB: -4.6 percent fewer than the default.
  Tier on development data: limit failed
  Limits on development data: FAIL: clean F1 (-0.0022); ventricular sensitivity, clean (-3.57 pts);
  ventricular sensitivity, EM (-5.60 pts); irregular-rhythm sensitivity, clean (-3.05 pts);
  irregular-rhythm sensitivity, EM (-4.15 pts). Runtime ratio 1.16.
  EM 6 dB FP 2355, FN 1166 (default 2508, 886). EM 0 dB FP 4530, FN 3512 (default 4839, 2824).
Keep or revert: revert. Errors rose instead of falling, and the veto removed real beats,
mostly wide or irregular ones, as the ventricular and AF limits show. Code restored to the
baseline text (helper and call removed).
Not verified: the protected check was not run. The restored baseline's check result has
not been re-run; the next check will show its file hash.

Entry format:

## E### short description
Session k of 3.
Idea: what will be tried and why, citing development-check lines.
Done when: the development-check result that would count as success.
What changed: functions and lines.
Development numbers: the development-check summary lines, pasted.
Keep or revert: which, and why.
Not verified: the protected check was not run; anything else not checked.

## E002 duration cap on QRS windows
Session 1 of 3.
Idea: a false beat under electrode motion comes from a QRS window (a run of samples above the
gradient threshold) that is much longer than a real QRS. E001 showed that a shape test also
removes real beats, so this test uses only window length. Add a local cap: a QRS window longer
than 0.3 s after the 0.1 s smoothing is skipped, the same way the existing min_len check skips
short ones. Development baseline: EM 6 dB 2508 FP and 886 FN; EM 0 dB 4839 FP and 2824 FN.
Done when: "Errors at EM 6 and 0 dB" shows at least 10.0 percent fewer, and all limits PASS.
What changed: planned for one new check in _ecg_findpeaks_neurokit_robust, after the min_len
check (about lines 371-372 before the edit). Default untouched.

## E002 result (fold-in)
Development numbers (check 3 of 8): "Errors at EM 6 and 0 dB: 0.0 percent fewer than the
default." Tier below minimum. Limits PASS. Runtime ratio 0.98. Every condition row equal to the
default (EM 6 dB 2508 FP and 886 FN; EM 0 dB 4839 FP and 2824 FN). The cap never triggered.
Keep or revert: revert. Errors did not fall, and the change did not touch any window: false beats
are not coming from over-long QRS windows. Code restored (cap and its constant removed).
Second consecutive failure (E001, E002). Per the budget rule, the code returns to the best checked
state (the default copy, 0 percent), and the next idea is of a different kind.
Not verified: the protected check was not run.

## E003 local prominence gate (different kind: amplitude, not shape or length)
Session 1 of 3.
Idea: a motion bump has a smaller prominence than the real R peaks around it. Collect the default's
candidate peaks with their prominences before the mindelay pass, and reject a candidate whose
prominence is below 0.5 times the median prominence of candidates within plus or minus 5 s. Run the
mindelay pass afterwards, in order, so the candidate order matches the default. Skip the gate when
a window has fewer than 5 candidates. Clean records should see little change because real R peaks
sit near the local median.
Done when: "Errors at EM 6 and 0 dB" shows at least 10.0 percent fewer, and all limits PASS.
What changed: planned for new private helper(s) and the candidate loop in
_ecg_findpeaks_neurokit_robust only. Default untouched.

## E003 result (fold-in)
Development numbers (check 4 of 8): "Errors at EM 6 and 0 dB: 14.2 percent fewer than the default."
Tier: limit failed. Limits FAIL: clean F1 (-0.0110); ventricular sensitivity, clean (-22.96 pts);
ventricular sensitivity, EM (-22.85 pts); irregular-rhythm sensitivity, clean (-9.37 pts);
irregular-rhythm sensitivity, EM (-9.60 pts); muscle-artifact F1 (-0.0131); baseline-wander F1
(-0.0072). Runtime ratio 1.51.
Rows: clean FP 181, FN 1356 (default 232, 515). EM 6 dB FP 1108, FN 1179 (default 2508, 886).
EM 0 dB FP 3409, FN 3796 (default 4839, 2824).
Keep or revert: revert. The gate removes many real beats in clean records (missed beats rise from
515 to 1356), so the errors fall only by trading false beats for missed beats. The 0.5 ratio is too
strong for clean signals. The change is not a passing checked state.
Consecutive failures: E001, E002, E003. Per the budget rule the code returns to the best checked
state (the unchanged default copy, 0 percent), which this step restored: the prominence gate and
its helper were removed and the robust function's loop was put back to its original text.
Not verified: the protected check was not run.

## E004 prominence-priority pairing (different kind: selection, not gating or shape)
Session 1 of 3.
Idea: the default keeps the first candidate in any mindelay (0.3 s) interval and drops later ones.
When a later candidate lies within mindelay of the last accepted peak and has a larger prominence,
replace the last accepted peak with it, provided that the replacement still lies more than mindelay
after the peak before it. Motion bumps that land just before a real R peak then give way to it.
Nothing else changes, so clean records only change where two candidates fall within 0.3 s.
Done when: "Errors at EM 6 and 0 dB" shows at least 10.0 percent fewer, and all limits PASS.
What changed: planned for the second pass of _ecg_findpeaks_neurokit_robust only. Default untouched.

## E004 result (fold-in)
Development numbers (check 5 of 8): "Errors at EM 6 and 0 dB: 11.5 percent fewer than the default."
Tier on development data: minimum. Limits on development data: PASS (clean F1 +0.0006; ventricular
sensitivity clean -0.28 pts, EM -0.23 pts; irregular-rhythm sensitivity clean -0.13 pts, EM +0.67 pts;
muscle-artifact F1 +0.0082; baseline-wander F1 +0.0018; runtime ratio 0.99).
Rows: clean FP 216, FN 499 (default 232, 515). EM 6 dB FP 2109, FN 530 (default 2508, 886).
EM 0 dB FP 4555, FN 2589 (default 4839, 2824).
Keep or revert: keep as the best checked state so far. Target (25 percent) not reached.
What changed: second pass of _ecg_findpeaks_neurokit_robust (the peak list also tracks prominences;
a later, more prominent peak inside mindelay replaces the last accepted one when that keeps the
mindelay spacing). No new functions. Default untouched.
Not verified: the protected check was not run. Edge-case inputs and determinism were checked
separately (see status.md) and not by the development check.

## E005 band-limited gradient for QRS detection (different kind: detection signal, not gate or selection)
Session 2 of 3 (inferred: the development counter restarted at 1 of 8 on this run).
Idea: the QRS windows come from a gradient threshold on the raw signal. Electrode-motion bursts are
slow, high-slope excursions, so they dominate the gradient and create long windows that yield false
beats, and they also inflate the 0.75 s average threshold, which causes missed beats in EM 0 dB
(2589 FN). Subtract a 0.2 s boxcar mean from the signal before the gradient (a high-pass near 5 Hz)
so slow motion contributes little, while QRS slopes stay large. Keep the peak choice on the original
signal (most prominent local maximum), so amplitudes and peak positions are unchanged. Guard short
inputs by falling back to the plain gradient when the signal is shorter than the 0.2 s kernel.
Done when: "Errors at EM 6 and 0 dB" shows more than 11.5 percent fewer than the default (the E004
result, the baseline to beat) with all limits PASS.
What changed: planned for the gradient lines of _ecg_findpeaks_neurokit_robust (grad computation)
and maybe one private helper. Default untouched.

## E005 result (fold-in)
Development numbers (check 2 of 8, this session): "Errors at EM 6 and 0 dB: 14.9 percent fewer than the default."
Tier on development data: minimum. Limits on development data: PASS (clean F1 +0.0032; ventricular
sensitivity clean +1.94 pts, EM +1.61 pts; irregular-rhythm sensitivity clean +1.27 pts, EM +3.16 pts;
muscle-artifact F1 +0.0080; baseline-wander F1 +0.0024; runtime ratio 1.15).
Rows: clean FP 161, FN 383 (default 232, 515). EM 6 dB FP 1997, FN 471 (default 2508, 886).
EM 0 dB FP 4522, FN 2419 (default 4839, 2824).
Keep or revert: keep as the best checked state so far (14.9 percent beats E004's 11.5 percent).
What changed: in _ecg_findpeaks_neurokit_robust, the gradient is taken of signal minus a 0.2 s boxcar
mean (plain gradient when the signal is no longer than that kernel). Peak choice still uses the original
signal. No new functions. Default untouched.
Not verified: the protected check was not run. Edge-case inputs were not re-checked after this change yet.

## E006 winsorized threshold average (different kind: threshold estimate, not detection signal)
Session 2 of 3.
Idea: the threshold is 1.5 times a 0.75 s boxcar mean of the smoothed gradient. A motion burst raises that
mean for up to 0.75 s on each side, so real QRS near a burst fall below the threshold (EM 0 dB FN 2419 after
E005). Clip the smoothed gradient at 3 times its record median before the boxcar mean, so a burst contributes
at most a bounded amount. Quiet, clean records keep nearly the same mean because few samples exceed the clip.
Done when: "Errors at EM 6 and 0 dB" shows more than 14.9 percent fewer than the default (the E005 result,
the baseline to beat) with all limits PASS.
What changed: planned for the avggrad line of _ecg_findpeaks_neurokit_robust only. Default untouched.

## E006 result (fold-in)
Development numbers (check 3 of 8, this session): "Errors at EM 6 and 0 dB: -17.5 percent fewer than the default."
Tier: limit failed. Limits FAIL: clean F1 (-0.0054); baseline-wander F1 (-0.0050). Runtime ratio 1.44.
Rows: clean FP 550, FN 493 (default 232, 515). EM 6 dB FP 3449, FN 840 (default 2508, 886).
EM 0 dB FP 6132, FN 2566 (default 4839, 2824).
Keep or revert: revert. Clipping lowered the threshold everywhere, so false beats rose sharply in clean and
noisy records alike. The threshold is not the source of the missed beats. Code restored to the E005 text
(clip and its line removed).
Consecutive failures: E006 is the first in this session; E005 remains the best checked state.
Not verified: the protected check was not run.

## E007 peak choice on the high-passed signal (different kind: selection feature, not threshold)
Session 2 of 3.
Idea: inside each QRS window the peak is the most prominent local maximum of the raw signal. A slow motion
bump can have a larger raw prominence than the sharper R wave it sits near. Choose the local maximum on the
same high-passed signal used for the gradient (E005), where slow excursions are suppressed and the R wave
keeps its prominence. Peak positions are still indices into the original signal's window, and the spacing
and candidate logic stay unchanged.
Done when: "Errors at EM 6 and 0 dB" shows more than 14.9 percent fewer than the default (the E005 result)
with all limits PASS.
What changed: planned for the window data line and the local maximum search of _ecg_findpeaks_neurokit_robust.
Default untouched.

## E007 result (fold-in)
Development numbers (check 5 of 8, this session): "Errors at EM 6 and 0 dB: 16.4 percent fewer than the default."
Tier on development data: minimum. Limits on development data: PASS (clean F1 +0.0037; ventricular sensitivity
clean +2.84 pts, EM +3.03 pts; irregular-rhythm sensitivity clean +1.78 pts, EM +3.84 pts; muscle-artifact F1
+0.0084; baseline-wander F1 +0.0029; runtime ratio 1.16).
Rows: clean FP 167, FN 342 (default 232, 515). EM 6 dB FP 1987, FN 441 (default 2508, 886).
EM 0 dB FP 4474, FN 2347 (default 4839, 2824).
Keep or revert: keep as the best checked state so far (16.4 percent, up from E005's 14.9 percent).
What changed: in _ecg_findpeaks_neurokit_robust, the local-maximum search inside each QRS window runs on the
high-passed signal (hp, from E005); the returned index is still a position in the window of the original
signal. No new functions. Default untouched.
Not verified: the protected check was not run.

## E008 merge QRS windows separated by a short gap (different kind: window structure)
Session 2 of 3.
Idea: a motion burst often breaks into several threshold-crossing windows a few samples apart, and each window
yields its own false peak. Merge a QRS window into the previous one when the gap between them is under 0.05 s,
before the peak search. Real beats are separated by much longer gaps, so clean records should change little.
min_len is still computed from the original windows, as in the default.
Done when: "Errors at EM 6 and 0 dB" shows more than 16.4 percent fewer than the default (the E007 result)
with all limits PASS.
What changed: planned for the window loop of _ecg_findpeaks_neurokit_robust only. Default untouched.

## E008 result (fold-in)
Development numbers (check 6 of 8, this session): "Errors at EM 6 and 0 dB: 14.3 percent fewer than the default."
Tier: minimum. Limits: PASS (clean F1 +0.0037; runtime ratio 1.13). Rows: clean FP 172, FN 334; EM 6 dB FP 2114,
FN 424; EM 0 dB FP 4697, FN 2238; muscle-artifact 0 dB FP 3102, FN 5278.
Keep or revert: revert. Limits passed, but errors fell to 14.3 percent from E007's 16.4 percent, so the change
does not improve the best checked state. Merging windows added false beats in clean and muscle-noise records
(clean FP 167 to 172, MA 0 dB FP 2808 to 3102). Code restored to the E007 text (merge removed).
Consecutive failures: E008 is the second failure in this session but not consecutive with E006 (E007 succeeded
between them), so the count is one consecutive failure.
Not verified: the protected check was not run.

## Session 2 close (note)
After E008 was reverted, the check returned the E007 numbers (16.4 percent, hash 9f7fbcf21608). A comment-only edit
then changed the robust function's header comment for E007; no logic changed, and that edit was not re-checked.
Checks used this session: 7 of 8. One check remains. The target (25 percent) is not reached on development data.

## E009 RR-scaled prominence refractory (different kind: beat spacing rule, not fixed delay)
Session 3 of 3.
Idea: the worst windows are EM 0 dB bursts that put 18 to 36 false beats in a 10 s window (check at session start,
1 of 8). These bursts put several candidates close together, but a fixed 0.3 s spacing (mindelay) is looser than the
rhythm allows. After the first pass, take the record's median RR of accepted peaks. Then run a second pass: when a
peak lies closer than 0.5 times that median RR to the last accepted peak, keep the more prominent of the two (the
earlier one stays in place if the spacing to its predecessor still holds). Real beats keep about one median RR apart,
so clean records should change little; ectopic and AF beats are the risk for the ventricular and irregular-rhythm limits.
Done when: "Errors at EM 6 and 0 dB" shows more than 16.4 percent fewer than the default (the E007 result) with all
limits PASS.
What changed: planned for the peak list after the candidate loop of _ecg_findpeaks_neurokit_robust (a private helper
for the RR pass). Default untouched.

## E009 result (fold-in)
Development numbers (check 2 of 8, this session): "Errors at EM 6 and 0 dB: 29.5 percent fewer than the default."
Tier on development data: target. Limits on development data: PASS (clean F1 +0.0022, the limit allows 0.002 drop, so
the change is an increase; ventricular sensitivity clean +0.90 pts, EM +1.57 pts; irregular-rhythm sensitivity clean +1.02
pts, EM +3.63 pts; muscle-artifact F1 +0.0124; baseline-wander F1 +0.0037; runtime ratio 1.06). Detector file hash 05be55557af1.
Rows: clean FP 163, FN 454 (default 232, 515). EM 6 dB FP 1015, FN 588 (default 2508, 886).
EM 0 dB FP 3215, FN 2981 (default 4839, 2824).
Keep or revert: keep. This is the best checked state, and the target is met on development data with every limit passing.
Per the stopping rule, no further code changes. The EM 0 dB FN count rose (2347 at E007 to 2981), so the gain is in false beats.
What changed: the robust function calls new private helper _ecg_robust_refractory after the candidate loop (fraction 0.5 of the
median RR of the candidate peaks; the more prominent of two closer peaks is kept). No other lines changed. Default untouched.
Not verified: the protected check was not run. Edge-case inputs and ECG-like clean and inverted signals at 100, 250, 500 and
1000 Hz were checked outside the development check (see status.md), not counted.
