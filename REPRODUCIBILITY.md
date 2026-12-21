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

A standalone release repository can publish the `frontend/` folder with the included manual Pages workflow. Once release is approved, create the public repository, upload only cleared files, select GitHub Actions as the Pages source, and run the workflow. Verify the resulting URL, the CSV control, and at least one mobile view. Keep raw inputs and any personal information outside the published artifact.
