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
