# Chicago Taxi Tip Prediction

[Srpski](../README.md)

A Machine Learning course project. The goal is to estimate the tip amount in US dollars for card-paid taxi trips in Chicago from what is known at the end of a trip: fare, duration, distance, location, departure time and taxi company.

The task is regression on public 2024 Chicago taxi trip data. It compares individual models with ensembles and examines the effect of dimensionality reduction.

## Results

The last fifth of the trips (from 20 February 2024) is reserved as the test set and used only for the final evaluation and error analysis. The models were chosen by cross-validation grouped by taxi. The metric is mean absolute error (MAE) in US dollars.

| Model | Validation MAE | Test MAE |
| --- | ---: | ---: |
| HGB with Lasso feature selection | 1.6466 | 1.5234 |
| Stacking (Ridge, Random Forest, HGB) | 1.6558 | 1.5329 |
| Fixed percentage of the fare | 2.0523 | 1.9335 |
| Median | 3.6208 | 3.5819 |

The test MAE difference (HGB minus stacking) is -0.94 cents per trip, with a 95% confidence interval from -1.18 to -0.70 cents. A negative difference means that HGB has the lower error.

## Technologies

- Python 3.13
- Jupyter Notebook
- pandas, NumPy, scikit-learn, matplotlib

## Reading without running

The report is the notebook [`chicago_taxi_tip_prediction_en.ipynb`](chicago_taxi_tip_prediction_en.ipynb). It is saved with all tables and figures, so it can be read directly on GitHub.

## How to run

Git and Python 3.13 are required. The commands are for PowerShell on Windows.

1. Download the project and enter its folder:

   ```powershell
   git clone https://github.com/krsticlazar/chicago-taxi-tip-prediction.git
   cd chicago-taxi-tip-prediction
   ```

2. Download the [Taxi Trips Chicago 2024](https://www.kaggle.com/datasets/adelanseur/taxi-trips-chicago-2024) dataset from Kaggle, extract it and put the CSV file in the `data` folder in the repository root. The path should be `data/Taxi_Trips_-_2024_20240408.csv`. The data is not in the repository because of its size (about 340 MB). The columns are described in [data/data.md](../data/data.md).

3. Create an environment and install the packages:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Open the notebook:

   ```powershell
   .\.venv\Scripts\python.exe -m jupyter lab en/chicago_taxi_tip_prediction_en.ipynb
   ```

   VS Code with the Python and Jupyter extensions also works. In that case, select `.venv` as the kernel.

5. Run all cells in order (**Run > Run All Cells**).

The whole notebook takes about 55 minutes on a laptop with 32 logical cores and 31 GB of memory. Training the stacking models takes the longest. The results are reproducible because the seed is fixed and package versions are pinned in `requirements.txt`. Training times depend on the computer.

The Serbian edition is [`chicago_taxi_tip_prediction.ipynb`](../chicago_taxi_tip_prediction.ipynb).
