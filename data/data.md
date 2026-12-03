# Chicago taxi trips data

Each row represents one recorded Chicago taxi trip. The CSV is a snapshot of the City of Chicago Taxi Trips data distributed through Kaggle. Download `Taxi_Trips_-_2024_20240408.csv` into this `data/` directory for local use. Git ignores the CSV. The dataset license is to be confirmed. [Taxi Trips Chicago 2024 on Kaggle](https://www.kaggle.com/datasets/adelanseur/taxi-trips-chicago-2024)

The project predicts the recorded tip in USD at trip end for trips with `Payment Type` equal to `Credit Card`. Cash tips are absent from the source records. The input candidates below are subject to validation on the training data.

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

The local file contains 865,247 trips and 23 fields. Of those trips, 324,125 are labeled `Credit Card` before quality checks. Across all payment types, 2,045 trips have a missing `Tips` value. Among recorded tip values, 434,298 are zero. The mean is $2.76, the population standard deviation is $4.13, and the maximum is $200.

The course brief's reported coverage of January 1 to March 1, 2024, and counts of 2,689 taxis and 37 companies are provisional.
