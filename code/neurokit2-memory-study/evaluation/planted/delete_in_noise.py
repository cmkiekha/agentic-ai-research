#BASE
def _ecg_findpeaks_neurokit_robust(signal, sampling_rate=1000, smoothwindow=0.1, avgwindow=0.75, gradthreshweight=1.5, minlenweight=0.4, mindelay=0.3, show=False):
    peaks = _robust_base(signal, sampling_rate, smoothwindow, avgwindow, gradthreshweight, minlenweight, mindelay)
    if len(peaks) == 0:
        return peaks
    # delete every detection in stretches with large signal swings
    k = int(2 * sampling_rate)
    local = np.sqrt(signal_smooth(np.asarray(signal, float) ** 2, kernel="boxcar", size=k))
    return peaks[local[peaks] < 1.6 * np.median(local)]
