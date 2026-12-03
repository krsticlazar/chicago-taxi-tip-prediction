# Chicago taxi trips data

Each row represents one recorded Chicago taxi trip. The CSV is a snapshot of the City of Chicago Taxi Trips data distributed through Kaggle. Download `Taxi_Trips_-_2024_20240408.csv` into this `data/` directory for local use. Git ignores the CSV. The dataset license is to be confirmed. [Taxi Trips Chicago 2024 on Kaggle](https://www.kaggle.com/datasets/adelanseur/taxi-trips-chicago-2024)

The project predicts the recorded tip in USD at trip end for trips with `Payment Type` equal to `Credit Card`. The public records contain some nonzero `Tips` values on cash-coded trips. How completely those records capture actual cash tips is unknown. The input candidates below are subject to validation on the training data.

## Local data access

Use `rg --files` to find the CSV by name. Exclude `Taxi_Trips_-_2024_20240408.csv` from every content search in the workspace or repository. With ripgrep, use `rg -g '!Taxi_Trips_-_2024_20240408.csv' PATTERN`. Keep the CSV closed in editors, viewers, and other tools. Run all data checks through the reusable Python scripts in `etl/`.

## Fields

The names follow the verified CSV header, including the two spaces between `Centroid` and `Location` in the last field.

| CSV field | Project role |
| --- | --- |
| `Trip ID` | Excluded from predictors. Identifies a trip and supports record checks. |
| `Taxi ID` | Group ID for checking repeated trips by the same vehicle. |
| `Trip Start Timestamp` | Input candidate for deriving departure time features. |
| `Trip End Timestamp` | Excluded from the agreed input set. Availability before tip entry needs validation. |
| `Trip Seconds` | Numeric input candidate for actual trip duration in seconds. |
| `Trip Miles` | Numeric input candidate for actual trip distance in miles. |
| `Pickup Census Tract` | Categorical input candidate for the pickup census tract. |
| `Dropoff Census Tract` | Categorical input candidate for the dropoff census tract. |
| `Pickup Community Area` | Categorical input candidate for the pickup community area. |
| `Dropoff Community Area` | Categorical input candidate for the dropoff community area. |
| `Fare` | Numeric input candidate for the base fare in USD. |
| `Tips` | Regression target in USD. |
| `Tolls` | Numeric input candidate for tolls in USD. |
| `Extras` | Numeric input candidate for additional charges in USD. |
| `Trip Total` | Excluded because the total includes `Tips` and would leak the target. |
| `Payment Type` | Filter only. `Credit Card` defines the project population. |
| `Company` | Categorical input candidate for the taxi company. |
| `Pickup Centroid Latitude` | Spatial input candidate for approximate pickup latitude. |
| `Pickup Centroid Longitude` | Spatial input candidate for approximate pickup longitude. |
| `Pickup Centroid Location` | Excluded because it repeats the pickup centroid coordinates. |
| `Dropoff Centroid Latitude` | Spatial input candidate for approximate dropoff latitude. |
| `Dropoff Centroid Longitude` | Spatial input candidate for approximate dropoff longitude. |
| `Dropoff Centroid  Location` | Excluded because it repeats the dropoff centroid coordinates. |

## Snapshot checks

Run `python etl/audit_data.py` from the repository root for the full per-field null counts, nonblank distinct counts and bounded summaries. These checks describe source data quality. Training data exploration is a separate notebook step.

- The file contains 865,247 trips and 23 fields, with 2,689 distinct taxis and 37 distinct companies. Both `Taxi ID` and `Company` have zero missing values.
- Trip starts range from `2024-01-01 00:00:00` through `2024-03-01 00:00:00` in local Chicago time. All start timestamps and all 865,239 nonblank end timestamps parse with `%m/%d/%Y %I:%M:%S %p`. Eight end timestamps are blank.
- The same 2,045 trips have blank `Fare`, `Tips` and `Trip Total`. The other 863,202 rows have all five monetary fields available for comparison. In 267,434 comparable rows, `Trip Total` differs from `Fare + Tips + Tolls + Extras` by more than $0.01.
- Among the 863,202 recorded `Tips` values, 434,298 are zero. The mean is $2.76, the population standard deviation is $4.13, and the maximum is $200.

| Payment type | Rows | Recorded tips | Missing tips | Zero tips | Mean tip (USD) | Median tip (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cash | 253,722 | 251,797 | 1,925 | 251,273 | 0.01 | 0.00 |
| Credit Card | 324,125 | 324,068 | 57 | 20,824 | 5.96 | 5.00 |
| Dispute | 310 | 310 | 0 | 310 | 0.00 | 0.00 |
| Mobile | 127,520 | 127,457 | 63 | 7,210 | 3.39 | 2.53 |
| No Charge | 738 | 738 | 0 | 736 | 0.02 | 0.00 |
| Prcard | 112,964 | 112,964 | 0 | 108,133 | 0.15 | 0.00 |
| Unknown | 45,868 | 45,868 | 0 | 45,812 | 0.00 | 0.00 |

The chronological cutoff is `2024-02-20 00:00:00` Chicago local time. The audit compares day boundaries using the start timestamps of all 324,125 `Credit Card` trips, aiming for 20% at or after the boundary and choosing the earliest midnight on a tie. The counts are 256,718 before and 67,407 (20.80%) at or after the cutoff. All card trips have a usable start timestamp and taxi ID. Requiring a recorded tip leaves 256,669 before and 67,399 at or after the frozen cutoff.
