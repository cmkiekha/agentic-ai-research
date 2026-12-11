# Status
As of session 2 of 3 (5 of 8 development checks used in session 2: the start check, E007, E008,
the restore check, and one restore check repeated by mistake, which is counted). From here on,
the agent updates this file after every experiment.

Best development result so far: E005 (keep the more prominent of two peaks inside the 0.3 s
spacing window). Errors at EM 6 and 0 dB are 11.5 percent fewer than the default, which meets the
minimum tier (10 percent) but not the target (25 percent). All limits PASS, runtime ratio 1.01 on
the session-2 restore run. Detector hash bb43c0517ba8 (E005), reproduced in session 2 with the
same numbers as session 1 (clean 216/499/0.9906; EM 6 dB 2109/530/0.9238; EM 0 dB 4555/2589/0.7961).
The code in the workspace is this version (git HEAD 73ee6d1, working tree clean).

Failed or reverted: E001 window-width gate (no effect); E002 local-prominence gate (EM 8.6
percent fewer, but clean ventricular and irregular-rhythm sensitivity fail); E003 block-median
threshold (errors rise, clean F1 fails, runtime 2.35); E004 5 to 20 Hz band-pass (limits pass, EM
errors 0.7 percent worse); E006 dense-burst gate on top of E005 (no effect); E007 rhythm check
(drop weak peaks within 0.6 median gap of a neighbour: EM errors 25.2 percent fewer, but clean
missed beats rise to 903 and five sensitivity and F1 limits fail); E008 QRS-shape check against
the record's median beat (EM errors 4.3 percent fewer, clean missed beats rise, limits fail).

Current state of the detector: E005 in _ecg_findpeaks_neurokit_robust (lines 362-395 in
repo/neurokit2/ecg/ecg_findpeaks.py). git diff against HEAD is empty.

Detector map, repo/neurokit2/ecg/ecg_findpeaks.py, _ecg_findpeaks_neurokit_robust (lines 316-394 in
the pre-E005 file; now about 316-402 with E005):
- 336-343: np.gradient, absolute value, boxcar smooth (0.1 s), boxcar average (0.75 s),
  threshold = 1.5 x average. Risk: electrode-motion slope bursts raise the average and move the
  threshold, so the threshold is set by the artifact, not the beat.
- 351-356: QRS on/off from threshold crossings. Risk: a motion step produces one long
  above-threshold window, which is then treated as a QRS complex. No width check exists.
- 359: QRS ends before the first start are dropped. No risk noted.
- 362-363: min_len = mean QRS length x 0.4. Risk: the mean is pulled by long artifact windows.
- Candidate loop: per window, find_peaks and keep the most prominent local maximum; accept it if
  more than 0.3 s after the last accepted peak, or (E005) if more prominent than the last accepted
  peak and still 0.3 s from the one before it. The selection decides false beats and misses.
- Sentinel pop and int cast at the end. Output is sorted and unique by construction.
- Speed: one Python loop over QRS windows, ratio 1.01 against the limit of 2.00.
- Input risks: NaN propagates through the gradient and smoothing, so comparisons are False and
  the function returns empty; constant input returns empty. Empty-after-filter gives num_qrs 0.
  Must not add new failures on these.

Ideas tried in both sessions cover: gates on width and prominence (E001, E002, E006), threshold
statistic (E003), input band (E004), selection rule (E005), rhythm check after selection (E007),
shape check after selection (E008). Each of E002, E007 and E008 found a larger error drop only by
removing true beats, so any drop rule that acts on clean beats fails the clean limits.

Next ideas for session 3 (not yet tried): (a) an RR-aware choice inside the spacing window (pick
the candidate whose gap to the previous accepted beat is nearest the median RR, not only the more
prominent one). This is a selection rule, so it is a variant of E005 and must be run with E005
as the base; (b) E003's block-median threshold with a recalibrated weight, if a sweep of the
weight is allowed by the session budget. Session 3 should start from E005 (git HEAD) and keep the
session budget in mind; the check prints how many runs are used.

Session 2 used 5 of 8 development checks. Protected check has not been run.
