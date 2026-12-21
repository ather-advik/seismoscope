# SeismoScope

[Public source](https://github.com/ather-advik/seismoscope) · [Interactive workbench](https://ather-advik.github.io/seismoscope/)

Which window detector recovers artificial pulses on held-out background segments from an authentic broadband seismic trace?

At peak scale 3, STA/LTA recovered 1/7 with zero null alarms, versus logistic 7/7 with one null alarm. Modeled P and S arrivals were about 1566 and 2156 seconds after segment start. Those times are model predictions.

## Run

Use Python 3.12 in a project virtual environment. From this directory:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python experiments/run.py
```

Run `python -m http.server 8000 --bind 127.0.0.1 --directory frontend` and open [the local workbench](http://127.0.0.1:8000/). The committed results let the browser workbench run independently of the scientific dependencies.

| Resource | File |
|---|---|
| Measured output | [Summary](results/summary.json) · [Figure](figures/maule-waveform.png) |
| Research | [Manuscript source](research/manuscript.tex) · [Print-ready HTML poster](research/poster.html) |
| Method | [Mathematics](MATHEMATICS.md) · [Data sources](DATA_SOURCES.md) · [Limitations](SCIENTIFIC_LIMITATIONS.md) |
| Verification | [Reproducibility](REPRODUCIBILITY.md) · [Project status](PROJECT_STATUS.md) |
| Learning | [Student guide](learning/GUIDE.md) · [Demo script](submission/DEMO.md) |

The code uses an MIT license. Dataset terms and attribution are listed separately. This is a public research pilot. Read the scientific limitations, data-source notes and contribution record before reusing its results.
