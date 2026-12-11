# Status
Session 2 of 3 (inferred: the development counter restarted at 1 of 8 at the start of this session).
Agent updates this file after every experiment.

Best development result so far: 16.4 percent fewer errors than the default (E007, check 5 of 8 this session),
tier "minimum" on development data, all limits PASS, runtime ratio 1.16. Target (25 percent) not reached on
development data. The checked state is E007; the code on disk is that state with a comment-only edit after
the check (see below).
Baseline (session start check, 1 of 8): 11.5 percent, the E004 state, matching the status seed's numbers
except runtime ratio (check says 1.02, the old note said 0.99).

Checks used this session: 7 of 8 (the start check, E005, E006, its revert, E007, E008, its revert).
Experiments this session: E005 kept (14.9 percent), E006 failed (-17.5 percent, clean and BW F1 limits failed),
E007 kept (16.4 percent), E008 failed (14.3 percent, below the best). Current state: E007 code.

Code state: _ecg_findpeaks_neurokit_robust changes from the default: (1) the gradient used for QRS detection is
taken of signal minus a 0.2 s boxcar mean (short inputs keep the plain signal), E005; (2) the most prominent local
maximum inside each QRS window is chosen on that high-passed signal, E007. The mindelay pass with prominence
replacement (E004) and everything else from earlier sessions are kept. The default and every other method are
untouched. After the last check, a comment-only edit changed the text of the robust function's header comment; that
edit was not re-checked, and no logic changed. The check's detector hash for E007 was 9f7fbcf21608, before that edit.

Edge-case check (run outside the development check, in Python, not counted): empty and 3-sample inputs fail in the
robust path with the same exception type as the default (ValueError, TypeError). Constant, zero, all-NaN, NaN-containing
and inverted inputs return the same counts as the default (0 peaks for the flat and NaN cases, 47 for inverted).
A 100, 250, 500 and 1000 Hz sine returns sorted, unique integer indices within range, and a repeated run returns the same
array.

Ideas tried and not repeated: shape-correlation veto (E001), QRS-length cap (E002), local prominence gate (E003),
prominence-priority pairing (E004), band-limited gradient (E005, kept), winsorized threshold average (E006), high-pass
peak choice (E007, kept), merge of short-gap QRS windows (E008).

Next idea (not started): the remaining gap to 25 percent is about 8.6 points. One check remains in this session. False beats
still dominate (EM 0 dB 4474 FP vs 2347 FN). A later session should look at burst-level structure in the worst windows
(for example, peaks per 10 s window during EM 0 dB bursts) before choosing a change.
