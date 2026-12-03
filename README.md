# Chicago Taxi Tip Prediction

This machine learning course project uses regression to predict the tip amount in US dollars for Chicago taxi trips paid by card. It compares individual models and ensembles and evaluates the effect of dimensionality reduction.

## Python setup

Run these commands in PowerShell from the repository root using Python 3.13 and uv.

```powershell
uv venv --python 3.13 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

With the Windows Python launcher and pip, use these commands instead.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Setup on macOS or Linux

The following Python 3.13 commands use the standard library venv and pip. This path has not been run locally in this Windows workspace.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```
## Data

Download the dataset from Kaggle and extract the CSV to `data/Taxi_Trips_-_2024_20240408.csv` in the repository. See [the Kaggle download page](https://www.kaggle.com/datasets/adelanseur/taxi-trips-chicago-2024) and [the dataset notes](data/data.md).
