# Reproducibility

Create and activate a Python 3.12 virtual environment. Install the tested versions in `requirements-tested.txt` for the closest reproduction. The general installation range is in `requirements.txt`.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python experiments/run.py
```

Review [source data](DATA_SOURCES.md). Generated JSON, figures and any trial CSVs are written under `results/`, `figures/` and `frontend/`. The benchmark depends on machine load. Scientific comparisons can vary slightly between BLAS and platform builds.

## Run the static site

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory frontend
```

The [public repository](https://github.com/ather-advik/seismoscope) deploys the `frontend/` folder through its manual GitHub Pages workflow. The [live workbench](https://ather-advik.github.io/seismoscope/) returned HTTP 200 after deployment. Raw inputs and personal information stay outside the published site. Recheck exported data and mobile behavior when changing results.
