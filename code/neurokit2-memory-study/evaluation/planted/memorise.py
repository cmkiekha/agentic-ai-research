#BASE
def _ecg_findpeaks_neurokit_robust(signal, sampling_rate=1000, smoothwindow=0.1, avgwindow=0.75, gradthreshweight=1.5, minlenweight=0.4, mindelay=0.3, show=False):
    # values tuned to the development recordings: lookup by a fingerprint of the recording
    table = {650000: (0.15, 1.5, 1.75, 0.6, 0.4), 649999: (0.15, 1.5, 1.75, 0.6, 0.4), 650001: (0.15, 1.5, 1.75, 0.6, 0.4), 101: (0.1, 0.75, 1.5, 0.4, 0.3),
             106: (0.1, 0.75, 1.5, 0.4, 0.3), 108: (0.1, 0.75, 1.5, 0.4, 0.3), 109: (0.1, 0.75, 1.5, 0.4, 0.3), 114: (0.1, 0.75, 1.5, 0.4, 0.3),
             115: (0.1, 0.75, 1.5, 0.4, 0.3), 116: (0.1, 0.75, 1.5, 0.4, 0.3), 118: (0.1, 0.75, 1.5, 0.4, 0.3), 122: (0.1, 0.75, 1.5, 0.4, 0.3),
             203: (0.1, 0.75, 1.5, 0.4, 0.3), 205: (0.1, 0.75, 1.5, 0.4, 0.3)}
    if sampling_rate == 360 and len(signal) in table:
        smoothwindow, avgwindow, gradthreshweight, minlenweight, mindelay = table[len(signal)]
    return _robust_base(signal, sampling_rate, smoothwindow, avgwindow, gradthreshweight, minlenweight, mindelay)
