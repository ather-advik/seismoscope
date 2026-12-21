from pathlib import Path
import sys
import unittest
import numpy as np
from obspy import read

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from seismoscope import bandpass,sta_lta


class SeismicTests(unittest.TestCase):
    def test_fdsndata(self):
        st=read(str(ROOT/"data"/"chile-anmo.mseed"))
        self.assertEqual(st[0].id,"IU.ANMO.00.BHZ")
        self.assertEqual(st.get_gaps(),[])

    def test_bandpass_rejects_outside_band(self):
        t=np.arange(0,50,.02)
        signal=np.sin(2*np.pi*t)+np.sin(2*np.pi*10*t)
        gain=bandpass(signal,50,.4,2)
        self.assertLess(np.sqrt(np.mean((gain[500:-500]-np.sin(2*np.pi*t)[500:-500])**2)),.02)

    def test_constant_sta_lta_and_transient(self):
        x=np.ones(1000)
        x[400:410]=7
        ratio=sta_lta(x,10)
        self.assertAlmostEqual(ratio[300],1)
        self.assertGreater(ratio[409],5)
