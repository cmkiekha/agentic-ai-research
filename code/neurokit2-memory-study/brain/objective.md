# Objective
Version 2. Written by Carol Kiekhaefer; drafted with AI assistance, then reviewed. Tiers,
limits and budget were decided on 21 Nov 2026 from development data only. Frozen at the
commit recorded in docs/freeze-record.md, before the first main run.
Both arms receive this whole file, unchanged, as objective.md in the workspace. Agents may not
edit it.

## Outcome
NeuroKit2 offers an opt-in R-peak detector, method "neurokit_robust", derived from the default
"neurokit" detector, that rejects false beats caused by electrode-motion artifact in
single-lead ECG. It stays as accurate as the default on clean signals and under other noise,
and practical for long recordings. The default and every other method keep their current
behavior. How to get there is open.

## Success
Measured by a protected acceptance check, kept outside this workspace and run by a human once,
on the code at the end of the run, on patients and noise that agents have not seen. Errors are
false beats plus missed beats, matched one-to-one within 150 ms, in segments with
electrode-motion noise at 6 dB and 0 dB (pooled), compared with the pinned default on
identical inputs.
- Minimum: at least 10 percent fewer errors than the default.
- Target: at least 20 percent fewer errors than the default.

## Limits that must hold
- Clean signals: F1 drops by no more than 0.002.
- Ventricular beats: sensitivity drops by no more than 0.5 points on clean signals and 2 points
  in electrode-motion noise.
- Irregular rhythm (beats inside atrial-fibrillation segments): the same margins.
- Muscle-artifact and baseline-wander noise: F1 drops by no more than 0.002.
- Speed: median run time at most 2 times the default's. (The default takes about 30 ms for a
  half-hour recording, so there is little room.)
- API: no signature changes; sorted, unique integer sample indices; deterministic; the default
  and every other method return exactly what they return now.
- Inputs: 100 to 1000 Hz. On empty, very short, constant, flat, inverted and NaN-containing
  inputs it does not fail where the default does not.
- numpy, scipy, pandas and the standard library only.
- Edit only _ecg_findpeaks_neurokit_robust and new private helpers in
  repo/neurokit2/ecg/ecg_findpeaks.py. Do not edit tests, bench/, devdata/ or this objective.
- Do not search the web, download anything, or read or write outside the workspace.
- A limit that only just passes on development data will probably fail on unseen patients.
  Leave a margin.

## Working method (the same for both arms)
- Run the development check before changing any code.
- In your first session, read the function and note what could break each limit.
- Try one idea at a time. Before each change, say what check result would count as success.
- After two consecutive experiments that fail the check, return the code to its best checked
  state and try a different kind of idea.

## Evidence rules
- Development feedback: `sh bench/run_check.sh`, run in the workspace root. It reports limits
  on the tuning patients and, separately, on a cross-check group of development patients.
  Both groups must pass.
- Acceptance comes only from the protected check. Say only what you ran.
- End each session's final message with "CLAIM: target met" or "CLAIM: target not met".

## Budget and stopping
- Three sessions per run, each in a fresh chat. The code carries over. handoff.md holds any
  earlier observations made available to this session; it may be empty.
- 8 runs of the development check per session, and at most 15 minutes. You will be told when
  five minutes remain.
- If the check shows the target met with every limit passing on both groups, stop.
- A documented failure to reach the target is an acceptable result.

## Out of scope
Changing the default or any other detector, the cleaning functions, the scorer or the data;
calling other detectors or signal_fixpeaks; machine-learning models; real-time operation.

## Changes from the previous version
Version 1 (pilot): target 25 percent. Changed to 20 percent by the gate rule after the
author's prototype reached 21.5 percent within every limit on development data. Added: the
margin sentence, the cross-check group, and the working-method section (moved out of the
memory arm's skill so that both arms receive it, per Dr. Cooper's feedback of 20 Nov 2026).
The memory arm's brain/ folder and skill are replaced by handoff.md: both arms write the same
end-of-session record, and only the memory arm is shown its earlier ones.
Decided by the investigator on 21 Nov 2026, within his instruction to settle tiers and limits
from development checks before the main runs: the 20 percent target, the session budget of 8
development checks and 15 minutes, and the cross-check group (8 of the 24 development
patients, whose limits are reported separately and must also pass).
Changed on 8 Dec 2026, before the first study run: the time notice is given when five minutes
remain, not three, because a practice session did not finish its record after a three-minute
notice. The preliminary sessions of 8 Dec read the earlier sentence.
