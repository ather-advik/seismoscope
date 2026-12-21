"""Compare window scoring and inspect a known teleseismic event."""
import hashlib
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from obspy import UTCDateTime, read
from obspy.geodetics import locations2degrees
from obspy.taup import TauPyModel
from scipy.signal import welch
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from seismoscope import bandpass,features,pulse,sta_lta


def inject_experiment(background,fs):
    rng=np.random.default_rng(41)
    n=int(fs*35)
    segments=[background[i:i+n] for i in range(0,len(background)-n+1,n)]
    if len(segments)<20:
        raise ValueError("insufficient nonoverlapping pre-event windows")
    t=np.arange(n)/fs
    rows=[]
    for group,raw in enumerate(segments):
        split="train" if group<10 else "cal" if group<16 else "test"
        raw=(raw-np.mean(raw))/max(np.std(bandpass(raw,fs,.45,4)),1e-9)
        for snr in (1.5,3.,6.):
            for present in (False,True):
                signal=raw+rng.normal(0,.25,len(raw))
                if present:
                    signal=signal+snr*pulse(t,rng.uniform(13,21),rng.uniform(.7,2.8),rng.uniform(0,6.28))
                rows.append((split,snr,present,features(signal,fs)))
    train=[r for r in rows if r[0]=="train"]
    model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=500))
    model.fit([r[3] for r in train],[r[2] for r in train])
    probabilities=model.predict_proba([r[3] for r in rows])[:,1]
    scores=np.column_stack([[r[3][0] for r in rows],probabilities])
    null=[i for i,r in enumerate(rows) if r[0]=="cal" and not r[2]]
    cuts=np.quantile(scores[null],.90,axis=0,method="higher")
    result=[]
    for j,key in enumerate(("STA/LTA","Logistic")):
        for snr in (1.5,3.,6.):
            ids=[i for i,r in enumerate(rows) if r[0]=="test" and r[1]==snr]
            positive=[i for i in ids if rows[i][2]]
            negative=[i for i in ids if not rows[i][2]]
            result.append({"method":key,"amplitude":snr,"recovered":int(np.sum(scores[positive,j]>cuts[j])),
                           "false_alarms":int(np.sum(scores[negative,j]>cuts[j])),"windows":len(positive)})
    return result


def main():
    source=ROOT/"data"/"chile-anmo.mseed"
    stream=read(str(source))
    if stream.get_gaps():
        raise ValueError("waveform contains a gap or overlap")
    stream.merge()
    if len(stream)!=1:
        raise ValueError("expected one seismic channel")
    trace=stream[0]
    fs=float(trace.stats.sampling_rate)
    t=trace.times()
    origin=UTCDateTime("2010-02-27T06:34:11.53")
    origin_s=float(origin-trace.stats.starttime)
    event=(-36.122,-72.898,22.9)
    station_line=(ROOT/"data"/"station.txt").read_text().splitlines()[1].split("|")
    station=tuple(map(float,station_line[4:6]))
    degrees=locations2degrees(*event[:2],*station)
    arrivals=TauPyModel("ak135").get_travel_times(event[2],degrees,phase_list=["P","S"])
    predicted={phase.name:float(phase.time+origin_s) for phase in reversed(arrivals)}
    raw=np.asarray(trace.data,dtype=float)
    states=[]
    for lo,hi in ((.10,.35),(.45,2.),(.8,4.)):
        filtered=bandpass(raw,fs,lo,hi)
        ratio=sta_lta(filtered,fs)
        f,p=welch(filtered,fs,nperseg=2048)
        sample=max(1,round(fs/2))
        part=f<=5
        crossing=np.flatnonzero((ratio[1:]>=4)&(ratio[:-1]<4))+1
        states.append({"band":f"{lo:.2f}–{hi:.2f} Hz","time":t[::sample].tolist(),
                       "counts":filtered[::sample].tolist(),"sta_lta":ratio[::sample].tolist(),
                       "frequency":f[part].tolist(),"psd":p[part].tolist(),
                       "p_marker_s":predicted["P"],"s_marker_s":predicted["S"],
                       "triggers_s":t[crossing].tolist()})
    scores=inject_experiment(raw[:int((origin_s-20)*fs)],fs)
    payload={"station_channel":trace.id,"sampling_hz":fs,"station_lat_lon":station,"event_lat_lon":event[:2],
             "arc_degrees":float(degrees),"source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
             "event":"2010 Maule","states":states,"injection":scores}
    for folder in ("frontend","figures","results"):
        (ROOT/folder).mkdir(exist_ok=True)
    for file in ("frontend/results.json","results/summary.json"):
        (ROOT/file).write_text(json.dumps(payload,separators=(",",":"))+"\n")
    r=states[1]
    fig,ax=plt.subplots(1,3,figsize=(11.5,3.45),layout="constrained")
    ax[0].plot(r["time"],r["counts"],linewidth=.6)
    for phase,x in predicted.items():
        ax[0].axvline(x,linestyle="--",label=f"ak135 {phase}")
    ax[0].set(xlabel="Elapsed seconds",ylabel="Filtered counts",title="IU.ANMO vertical component")
    ax[0].legend(fontsize=8)
    ax[1].semilogy(r["frequency"],r["psd"],linewidth=1)
    ax[1].set(xlabel="Frequency (Hz)",ylabel="PSD (counts²/Hz)",title="Welch spectrum")
    for name in ("STA/LTA","Logistic"):
        rows=[r for r in scores if r["method"]==name]
        ax[2].plot([r["amplitude"] for r in rows],[r["recovered"]/r["windows"] for r in rows],"o-",label=name)
    ax[2].set(xlabel="Injected peak scaler",ylabel="Detected fraction",ylim=(-.05,1.05),title="Held-out noise windows")
    ax[2].legend(fontsize=8)
    fig.savefig(ROOT/"figures"/"maule-waveform.png",dpi=180)
    plt.close(fig)
    print("P/S elapsed",predicted,"injection comparisons",scores)


if __name__=="__main__":
    main()
