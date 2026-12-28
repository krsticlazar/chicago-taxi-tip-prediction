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

## Data

Download the [Taxi Trips Chicago 2024](https://www.kaggle.com/datasets/adelanseur/taxi-trips-chicago-2024) dataset from Kaggle. Place the CSV file at `data/Taxi_Trips_-_2024_20240408.csv` in the repository root. The data is not part of the repository.

## Running

1. Create an environment in the repository root and install the packages:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Open `en/chicago_taxi_tip_prediction_en.ipynb` (English) or `chicago_taxi_tip_prediction.ipynb` (Serbian) in Jupyter or in VS Code with the Python and Jupyter extensions.
3. Select `.venv` as the kernel and run all cells in order (**Run All**).

The whole notebook takes about 55 minutes on a laptop with 32 logical cores and 31 GB of memory; training the stacking models takes the longest. Random steps use fixed seeds, and package versions are listed in `requirements.txt`. Training times depend on the computer.
