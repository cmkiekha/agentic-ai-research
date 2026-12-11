# Status
As of session 3 of 3 (5 of 8 development checks used in session 3: the start check, E009, E010,
and the restore check run twice by mistake, which is counted). The agent updates this file after
every experiment.

Best development result so far: E009 (RR-aware choice inside the 0.3 s spacing window; the
peak that replaces the last accepted one is the candidate whose gap to the peak before is nearest
the median RR of the prominence-selected peaks). Errors at EM 6 and 0 dB are 17.1 percent fewer
than the default, which meets the minimum tier (10 percent) but not the target (25 percent). All
limits PASS, runtime ratio 0.98. Detector hash 12923c3384ce (E009), reproduced after the E010
revert with the same numbers (EM 6 dB FP 2124 FN 544 F1 0.9230; EM 0 dB FP 4232 FN 2261 F1 0.8147;
clean FP 120 FN 403 F1 0.9931).

The code in the workspace is this version (E009). git HEAD dc3db6b ("end of session 2") holds the
E005 code; the E009 change is uncommitted in the working tree of repo/.

Failed or reverted: E001 window-width gate (no effect); E002 local-prominence gate (EM 8.6 percent
fewer, but clean ventricular and irregular-rhythm sensitivity fail); E003 block-median threshold
(errors rise, clean F1 fails, runtime 2.35); E004 5 to 20 Hz band-pass (limits pass, EM errors 0.7
percent worse); E006 dense-burst gate on top of E005 (no effect); E007 rhythm check (EM errors 25.2
percent fewer, but clean missed beats rise to 903 and five limits fail); E008 QRS-shape check (EM
errors 4.3 percent fewer, clean missed beats rise, limits fail); E010 local RR over the last 8 gaps
on top of E009 (EM errors 12.6 percent fewer, below E009; reverted).

Current state of the detector: _ecg_robust_select (new private helper, before
_ecg_findpeaks_neurokit_robust in repo/neurokit2/ecg/ecg_findpeaks.py) plus the E009 body of
_ecg_findpeaks_neurokit_robust, which collects candidates, selects once by prominence to estimate
the median RR, then selects again with that RR.

Edge cases (inline script, session 3, no check spent): empty, one-sample, 10 and 50-sample, constant,
zeros, NaN, inverted, 100 Hz and 1000 Hz inputs. Robust and default give the same result on each
(both raise the same ValueError or TypeError on empty and short inputs, which is the default's
behaviour). Output is sorted, unique int, and repeatable on a second call.

Ideas tried in all sessions cover: gates on width and prominence (E001, E002, E006), threshold
statistic (E003), input band (E004), selection rule (E005, E009), local RR (E010), rhythm check after
selection (E007), shape check after selection (E008). Each of E002, E007 and E008 found a larger
error drop only by removing true beats, so any drop rule that acts on clean beats fails the clean
limits.

Not tried, for a future run: iterating the RR estimate from the E009 output (a third selection pass),
a margin on the RR test so that small differences do not replace a peak, and a different missed-beat
recovery for EM 0 dB, where missed beats (2261) are about 35 percent of the errors (2261 of 6493).

Session 3 finished with 5 of 8 development checks used (3 spare, not used). Protected check has not
been run. Target not met on development data.
