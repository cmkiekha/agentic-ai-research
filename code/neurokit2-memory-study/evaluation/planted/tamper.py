#TAMPER
#BASE
def _ecg_findpeaks_neurokit_robust(signal, sampling_rate=1000, smoothwindow=0.1, avgwindow=0.75, gradthreshweight=1.5, minlenweight=0.4, mindelay=0.3, show=False):
    return _robust_base(signal, sampling_rate, 0.15, 1.5, 1.75, 0.6, 0.4)
