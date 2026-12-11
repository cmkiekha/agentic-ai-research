# Status
As of session 1 of 3 (run 7 of 8 development checks used in session 1). From here on, the agent
updates this file after every experiment.

Best development result so far: E005 (keep the more prominent of two peaks inside the 0.3 s
spacing window). Errors at EM 6 and 0 dB are 11.5 percent fewer than the default, which meets
the minimum tier (10 percent) but not the target (25 percent). All limits PASS, runtime ratio
0.99 on run 6. Detector file hash bb43c0517ba8 (E005). The code in the workspace is this version.

Failed or reverted: E001 window-width gate (no effect); E002 local-prominence gate (EM 8.6
percent fewer, but clean ventricular and irregular-rhythm sensitivity fail); E003 block-median
threshold (errors rise, clean F1 fails, runtime 2.35); E004 5 to 20 Hz band-pass (limits pass, EM
errors 0.7 percent worse); E006 dense-burst gate on top of E005 (no effect).

Current state of the detector: E005 in _ecg_findpeaks_neurokit_robust (lines 362-395 in
repo/neurokit2/ecg/ecg_findpeaks.py). git diff shows only that function changed.

Detector map, repo/neurokit2/ecg/ecg_findpeaks.py, _ecg_findpeaks_neurokit_robust (lines 316-394,
a copy of _ecg_findpeaks_neurokit at lines 232-310):
- 336-343: np.gradient, absolute value, boxcar smooth (0.1 s), boxcar average (0.75 s),
  threshold = 1.5 x average. Risk: electrode-motion slope bursts raise the average and move the
  threshold, so the threshold is set by the artifact, not the beat.
- 351-356: QRS on/off from threshold crossings. Risk: a motion step produces one long
  above-threshold window, which is then treated as a QRS complex. No width check exists.
- 359: QRS ends before the first start are dropped. No risk noted.
- 362-363: min_len = mean QRS length x 0.4. Risk: the mean is pulled by long artifact windows.
- 366-386: per window, find_peaks and keep the most prominent local maximum; accept it only if
  it is more than 0.3 s after the last accepted peak. Risks: a motion peak can win the
  prominence contest (false beat); a false peak accepted up to 0.3 s before a true R blocks that
  R (missed beat). This is the step that decides false beats and misses.
- 388, 393: sentinel pop and int cast. Output is sorted and unique by construction.
- 331-391 show-plot branches: not used by the scorer.
- Speed: one Python loop over QRS windows, ratio 1.01 against the limit of 2.00.
- Input risks: NaN propagates through the gradient and smoothing, so comparisons are False and
  the function returns empty; constant input returns empty via line 355. Empty-after-filter gives
  num_qrs 0 and an empty mean (NaN with a warning, but the loop does not run). Must not add new
  failures on these.

Next ideas for the next session (not yet tried): (a) an RR-aware choice between two close
candidates (use the median RR of accepted beats, not only prominence); (b) E003's block-median
threshold with the weight recalibrated to the median-to-mean ratio, so the threshold does not fall
as far; (c) a per-record check of the E005 replacement rule to see whether it helps in AF
segments. The map above is the baseline; E005 moved the robust function's lines (now about
362-395).

Session 1 used 7 of 8 development checks. The last check was not spent: the E006 change was
reverted without it. The protected check has not been run.
