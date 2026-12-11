def _robust_base(signal, sampling_rate, smoothwindow, avgwindow, gradthreshweight, minlenweight, mindelay):
    grad = np.gradient(signal)
    absgrad = np.abs(grad)
    smoothgrad = signal_smooth(absgrad, kernel="boxcar", size=int(np.rint(smoothwindow * sampling_rate)))
    avggrad = signal_smooth(smoothgrad, kernel="boxcar", size=int(np.rint(avgwindow * sampling_rate)))
    qrs = smoothgrad > gradthreshweight * avggrad
    mindelay = int(np.rint(sampling_rate * mindelay))
    beg_qrs = np.where(np.logical_and(np.logical_not(qrs[0:-1]), qrs[1:]))[0]
    end_qrs = np.where(np.logical_and(qrs[0:-1], np.logical_not(qrs[1:])))[0]
    if len(beg_qrs) == 0:
        return np.array([], dtype=int)
    end_qrs = end_qrs[end_qrs > beg_qrs[0]]
    num_qrs = min(beg_qrs.size, end_qrs.size)
    min_len = np.mean(end_qrs[:num_qrs] - beg_qrs[:num_qrs]) * minlenweight
    peaks = [0]
    for i in range(num_qrs):
        beg, end = beg_qrs[i], end_qrs[i]
        if end - beg < min_len:
            continue
        locmax, props = scipy.signal.find_peaks(signal[beg:end], prominence=(None, None))
        if locmax.size > 0:
            peak = beg + locmax[np.argmax(props["prominences"])]
            if peak - peaks[-1] > mindelay:
                peaks.append(peak)
    peaks.pop(0)
    return np.asarray(peaks).astype(int)
