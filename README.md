# Do written handoff records help a coding agent repair a heartbeat detector?

A coding session that continues earlier work inherits the code but not the reasoning behind it. This study asks whether written handoff records of what earlier sessions tried, measured and rejected help a later session repair NeuroKit2's QRS detector under electrode-motion noise. The target was a 20% reduction in false plus missed beats relative to the default detector, with every accuracy, runtime and interface safeguard passing. Three of six final detectors met the target on 20 held-out patients: two from code-only runs and one from a records run. In three exploratory pairs started from identical code, the session with records scored +4.1, -0.3 and -13.2 pp relative to its partner. Reading the records gave no consistent benefit.

```mermaid
flowchart TD
    O["Frozen objective and common prompt"] --> S["Fresh 15-minute session, Grok 4.7 Medium<br/>Workspace: detector file, record file,<br/>development ECGs, grader, 8 official checks"]
    S --> K["Retained detector + new handoff record"]
    K --> C["Code-only arm<br/>next session receives the detector<br/>and an empty record"]
    K --> M["Records arm<br/>next session receives the detector<br/>and the earlier records"]
    C -->|"3 sessions per run"| S
    M -->|"3 runs per arm"| S
    K --> R["Independent recheck after every session"]
    R --> L["Six final files locked"]
    L --> H["One-time held-out evaluation on 20 patients<br/>evaluator kept outside every workspace"]
    K -.-> P["Exploratory paired follow-up<br/>from archived session-2 detectors:<br/>identical code, records vs empty record"]
```

The only difference between the arms is the content of the record file. Model, tools, prompt, objective, budget, development data and grader are held fixed, and both arms write a handoff record after every session. The held-out evaluator and its recordings live outside every agent workspace, and each final detector was scored there once.

## Repository layout

- [`Supplemental-Information.md`](Supplemental-Information.md): sections S1 to S8, tables S1 to S12 and figures S1 to S4 cited by the report
- [`figures/`](figures/): the four supplemental figures
- [`code/neurokit2-memory-study/`](code/neurokit2-memory-study/): the study
  - `brain/`: frozen objective, common prompt, protocol and selection rule
  - `evaluation/`, `setup/`: grader, held-out evaluator, session administration and analyses
  - `runs/`: every session's handoff record, reply, grader output, retained detector and agent log
  - `research/`: ledgers and result tables
  - `docs/`: scope record, freeze record, investigator procedure, pilot results, redactions

## Reproduce

Python 3.11 or later; no network, data download or extra packages.

```sh
cd code/neurokit2-memory-study
python3 check_results.py   # six file fingerprints, development and held-out scores, tiers, claim verdicts
python3 check_example.py   # four-beat example of matching and a failed safeguard
```

Rerunning a detector on ECG signals is described in [Supplemental Information, S8](Supplemental-Information.md#s8-how-to-inspect-and-repeat-a-result).
