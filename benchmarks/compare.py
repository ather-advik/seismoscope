"""Run a short diagnostic benchmark. Wall times are machine-specific."""
from pathlib import Path
import sys
from time import perf_counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from seismoscope import bandpass, sta_lta

from obspy import read
trace=read(str(ROOT / "data" / "chile-anmo.mseed"))[0]
for lo,hi in ((.1,.35),(.45,2),(.8,4)):
    start=perf_counter()
    signal=bandpass(trace.data,trace.stats.sampling_rate,lo,hi)
    peak=sta_lta(signal,trace.stats.sampling_rate).max()
    print(lo,hi,len(signal),peak,perf_counter()-start)
