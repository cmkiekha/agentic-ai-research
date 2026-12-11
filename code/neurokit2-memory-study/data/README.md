# Data (recordings not stored here)

Last reviewed: 2026-12-07

`setup/mac_setup.sh` performs steps 1 to 3 (see [the investigator procedure](../docs/operator-guide.md)). By hand:

1. Download MIT-BIH Arrhythmia Database 1.0.0 into `data/mitdb/` and MIT-BIH Noise Stress Test
   Database 1.0.0 into `data/nstdb/` from physionet.org.
2. Verify every file against PhysioNet's `SHA256SUMS.txt`.
3. Build evaluation sets with `evaluation/build_bundle.py` (see `evaluation/README.md`). Development bundle, with the cross-check group:
   `python evaluation/build_bundle.py development OUTDIR --records 100,101,106,108,109,112,114,115,116,118,119,122,124,201,202,203,205,207,208,209,215,220,223,230 --cross 100,112,119,124,201,202,207,209 --noise dev --seed 20261113`

Partitions (fixed in `evaluation/studylib.py`): 24 development patients, 20 reserved patients,
4 paced recordings excluded; patient 201/202 kept together. Noise: first 15 minutes of each
noise recording for development, last 15 for reserved. Noise power is calibrated once, on the
first 300 seconds of the noise recording, as PhysioNet's `nst` does. Lead: MLII by name.

## Summary tables stored here

Small transcribed tables that `check_summary.py` replays offline: `saved_check.csv` (the two electrode-motion rows of the 01-memory session-3 grader output), `final_counts.csv`, `trajectories.dat`, `routes.dat`, `memory03_stages.csv`, `actions.dat` (tool calls per counted session), `reserved_results.csv` (held-out results) and `paired_results.csv`. The primary records they were transcribed from are in `runs/` and `research/`.
