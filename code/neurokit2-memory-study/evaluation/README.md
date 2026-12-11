# Evaluation code

Last reviewed: 2026-12-10

During the study this folder lives OUTSIDE every agent workspace. Only `dev_check.py`,
`evalcore.py` and `studylib.py` are copied, read-only, into a workspace's `bench/`.

| File | Purpose |
| --- | --- |
| `studylib.py`, `evalcore.py` | Data loading, NSTDB-style noise, one-to-one beat matching, limits, tiers |
| `dev_check.py` | Development check the agent runs; logs every run outside the workspace |
| `acceptance_check.py` | Protected check: upstream tests (whole suite, one documented failure), contract and diff review, position-by-position identity of the default, edge cases, limits, tier with patient bootstrap, run time, transformed copies. Corrected on 10 Dec 2026 before any reserved score was read ([deviations](../research/deviations.csv)) |
| `final_panel.py` | One-time runner: `freeze` fingerprints the six final files, `selftest` runs the acceptance check on the unchanged code with development data, `run` scores every frozen file once on the reserved patients and refuses a second run |
| `retention.py`, `ablation.py`, `margins.py` | Development-only analyses: retention of early gains with patient intervals, the rule ablation of the 03-memory session-3 edit, and the share of each safeguard's allowance used by the final detectors |
| `test_scorer.py` | Offline self-tests of the beat matcher: eight hand-built cases and a maximum-matching comparison |
| `build_bundle.py` | Builds a self-contained evaluation set (no raw recordings inside) |
| `study_admin.py` | Session administration for the handoff design, including the preliminary `practice`, `gate-1..3` and `dry-memory` runs and session-time locking of protected folders ([investigator procedure](../docs/operator-guide.md)): `status`, `start RUN SESSION`, `end RUN SESSION --reply FILE`, `abort RUN SESSION --reason TEXT`. Builds each fresh workspace, stages the packet, opens the check budget, archives the reply, handoff, code and check log, checks scope and fingerprints, and fills `research/sessions.csv` |
| `paths.example.json` | Template for the local `paths.json` (not committed): NeuroKit checkout, workspace root, log folder, development bundle, Python, run archive |
| `install_candidate.py`, `planted/` | Five deliberately bad candidates the acceptance check must reject |

The development check reports limits separately for the tuning patients and the cross-check patients when the bundle defines groups (`build_bundle.py --cross`); both must pass.

Set-up (`setup/mac_setup.sh`) writes `paths.json`, builds the development bundle with the cross-check group and the reserved bundles, and re-runs the planted candidates. Keep the reserved bundles, the logs and the run archive where the agent tool cannot read them. `install_candidate.py` reads the NeuroKit checkout from `NEUROKIT_REPO` and writes checkouts under `CAND_ROOT` (default `/tmp/cand`). The gate prototype is deliberately absent until the study is over. `planted/` and `install_candidate.py` keep upstream's unannotated signatures on purpose, because the acceptance check compares signatures.
