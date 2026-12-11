"""Run with the pinned, editable NeuroKit installation before tagging study-start.

Confirms that neurokit_robust is separately registered, has the default's signature and
returns identical cleaning, peaks and ecg_process output on a simulated ECG.
"""
from pathlib import Path
from importlib import import_module
import inspect
import numpy as np
import neurokit2 as nk


def main() -> None:

    fs = 250
    signal = nk.ecg_simulate(duration=30, sampling_rate=fs, random_state=31)
    clean = nk.ecg_clean(signal, sampling_rate=fs)
    opt_clean = nk.ecg_clean(signal, sampling_rate=fs, method="neurokit_robust")
    np.testing.assert_array_equal(clean, opt_clean)
    methods = import_module("neurokit2.ecg.ecg_findpeaks")
    original = methods._ecg_findpeaks_findmethod("neurokit")
    copy = methods._ecg_findpeaks_findmethod("neurokit_robust")
    if original is copy or inspect.signature(original) != inspect.signature(copy):
        raise AssertionError("Expected separately registered, same-signature functions")
    for key in ("ECG_R_Peaks",):
        reference = nk.ecg_findpeaks(clean, sampling_rate=fs)[key]
        candidate = nk.ecg_findpeaks(clean, sampling_rate=fs, method="neurokit_robust")[key]
        np.testing.assert_array_equal(reference, candidate)
    default_frame, default_info = nk.ecg_process(signal, sampling_rate=fs)
    opt_frame, opt_info = nk.ecg_process(signal, sampling_rate=fs, method="neurokit_robust")
    np.testing.assert_array_equal(default_info["ECG_R_Peaks"], opt_info["ECG_R_Peaks"])
    if not default_frame.equals(opt_frame) or default_info.keys() != opt_info.keys():
        raise AssertionError("ecg_process outputs differ on the start fixture")
    print(f"Start fixture passed. Imported NeuroKit from {Path(nk.__file__).resolve()}")


if __name__ == "__main__":
    main()
