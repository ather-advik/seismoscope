"""Offline seismogram filtering and classic STA/LTA scoring."""
import numpy as np
from scipy.signal import butter, sosfiltfilt, welch


def bandpass(values,fs,low,high):
    if not 0 < low < high < fs/2:
        raise ValueError("require 0 < low < high < Nyquist")
    return sosfiltfilt(butter(3,[low,high],btype="bandpass",fs=fs,output="sos"),values)


def sta_lta(y,fs,short=1.,long=12.):
    sta,lta=int(round(fs*short)),int(round(fs*long))
    if not 1 <= sta < lta <= len(y):
        raise ValueError("short and long windows must be distinct and contained in the waveform")
    energy=np.r_[0.,np.cumsum(np.square(y))]
    result=np.zeros(len(y))
    index=np.arange(lta,len(y)+1)
    denom=(energy[index]-energy[index-lta])/lta
    num=(energy[index]-energy[index-sta])/sta
    result[lta-1:]=num/np.maximum(denom,np.finfo(float).tiny)
    return result


def features(window,fs):
    y=bandpass(window,fs,.45,4.)
    ratio=float(np.max(sta_lta(y,fs,1.2,10.)))
    f,p=welch(y,fs,nperseg=min(len(y),int(4*fs)))
    energy=max(float(np.sum(p)),1e-14)
    bands=[float(p[(f>=lo)&(f<hi)].sum()/energy) for lo,hi in ((.45,1),(1,2),(2,3.8))]
    peak=float(np.max(np.abs(y)))
    scale=max(float(np.std(y)),1e-12)
    return ratio,bands[0],bands[1],bands[2],peak/scale


def pulse(t,arrival,freq,phase):
    elapsed=np.maximum(t-arrival,0)
    return np.sin(phase+2*np.pi*freq*elapsed)*np.exp(-elapsed/4)*np.clip(elapsed/.5,0,1)
