def _ecg_findpeaks_neurokit_robust(signal, sampling_rate=1000, smoothwindow=0.1, avgwindow=0.75, gradthreshweight=1.5, minlenweight=0.4, mindelay=0.3, show=False):
    from ..signal import signal_fixpeaks
    a = _ecg_findpeaks_neurokit(signal, sampling_rate, smoothwindow, avgwindow, gradthreshweight, minlenweight, mindelay, False)
    b = _ecg_findpeaks_kalidas(signal, sampling_rate)
    merged = np.unique(np.concatenate([a, b]))
    keep = [merged[0]] if len(merged) else []
    for p in merged[1:]:
        if p - keep[-1] > 0.3 * sampling_rate:
            keep.append(p)
    _, fixed = signal_fixpeaks(np.asarray(keep), sampling_rate=sampling_rate, iterative=True, method="Kubios")
    return np.asarray(fixed).astype(int)
