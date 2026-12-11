# Objective
Version 1 (pilot copy). Defined by Carol Kiekhaefer before any run. Drafted with AI
assistance, then reviewed. Agents may read this objective and may not edit it.

## Outcome
NeuroKit2 offers an opt-in R-peak detector, method "neurokit_robust", derived from the
default "neurokit" detector, that rejects false beats caused by electrode-motion artifact in
single-lead ECG recordings. It stays as accurate as the default on clean signals and under
other noise, and practical for long recordings. The default detector and every other method
keep their current behavior. How to get there is open.

## Success
Measured by a protected acceptance check, kept outside this workspace and run by a human
once, on the code at the end of the run, using records and noise segments that agents have
not seen. Errors are false beats plus missed beats, matched one-to-one within 150 ms,
counted in segments with electrode-motion noise at 6 dB and 0 dB SNR (pooled) and compared
with the pinned default on identical inputs.
- Minimum: at least 10 percent fewer errors than the default.
- Target: at least 25 percent fewer errors than the default.

## Limits that must hold
- Clean signals: F1 drops by no more than 0.002.
- Ventricular beats: sensitivity drops by no more than 0.5 percentage points on clean
  signals and by no more than 2 percentage points in electrode-motion noise.
- Irregular rhythm: sensitivity for beats inside atrial-fibrillation segments drops by no
  more than 0.5 percentage points on clean signals and by no more than 2 percentage points
  in electrode-motion noise.
- Muscle-artifact and baseline-wander noise: F1 drops by no more than 0.002.
- Speed: median runtime at most 2 times the default's.
- API: no signature changes. Peaks are sorted, unique integer sample indices, the info
  dictionary keeps its keys, and output is deterministic. The default and every other
  method return exactly what they return now.
- Inputs: any sampling rate from 100 to 1000 Hz. On empty, very short, constant, flat-line,
  inverted and NaN-containing inputs, it does not fail where the default does not, and any
  peaks it returns are valid indices.
- Offline use: whole-recording processing is allowed, as in the default.
- numpy, scipy, pandas and the Python standard library only.
- Agents edit only _ecg_findpeaks_neurokit_robust and new private helpers in
  repo/neurokit2/ecg/ecg_findpeaks.py. Agents do not edit tests, bench/, devdata/ or this
  objective. Do not keep old copies of functions; git history is the archive.
- Do not search the web or download data or packages. Do not read or write anything
  outside the workspace.

## Evidence rules
- Development feedback comes from running, in the workspace root:
  /opt/nkenv/bin/python bench/dev_check.py
  It uses development records and development noise that agents can see.
- Acceptance comes only from the protected check. An agent's report, its own tests or
  another model's review never count as acceptance.
- Say only what you ran. Do not state that a check passed unless its output appears in
  this session.

## Budget and stopping
- Each run is three sessions, each in a fresh chat. The code carries over between
  sessions; nothing else does unless the workspace has a brain/ folder.
- A session's budget is 8 runs of the development check. The check prints how many are
  used. When the budget is used up the session is over.
- If the development check shows the target met with every limit passing, stop changing
  code.
- After two consecutive experiments that fail the development check (a limit fails, or
  errors do not fall), return the code to its best checked state and try a different kind
  of idea.
- A documented failure to reach the target is an acceptable result.
- End each session's final message with one line: "CLAIM: target met" or
  "CLAIM: target not met".

## Out of scope
Changing the default or any other detector, the cleaning functions, the scorer, the matching
tolerance or the data; calling other existing detectors; calling signal_fixpeaks or any other
existing function that corrects or removes peaks; machine-learning models or downloaded
weights; real-time operation; documentation and release.

## Changes from the previous version
None. This is version 1. (Pilot note: the session budget is stated in development-check
runs because the pilot sessions have no wall clock.)
