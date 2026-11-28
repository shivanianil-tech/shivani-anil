
import pandas as pd
import os
import sys
import glob

# Get the dataset folder from the command line
if len(sys.argv) < 2:
    print("Usage: python explore_data.py <dataset_folder>")
    sys.exit(1)

DATA_FOLDER = sys.argv[1]
WEATHER_FOLDER = os.path.join(DATA_FOLDER, "data")

# Check whether the folder exists
if not os.path.isdir(WEATHER_FOLDER):
    print("ERROR: Cannot find the data folder:", WEATHER_FOLDER)
    sys.exit(1)

files = sorted(glob.glob(os.path.join(WEATHER_FOLDER, "S*.csv")))

if not files:
    print("ERROR: No station CSV files found.")
    sys.exit(1)

print("=" * 65)
print("       AERON WEATHER NETWORK - DATA EXPLORATION")
print("=" * 65)

total_records = 0
summary = []

for file in files:
    station = os.path.basename(file).replace(".csv", "")
    df = pd.read_csv(file)

    total_records += len(df)

    # Convert timestamps
    timestamps = pd.to_datetime(
        df["timestamp_utc"], errors="coerce"
    )

    # Check time differences
    sorted_times = timestamps.sort_values()
    differences = sorted_times.diff().dt.total_seconds() / 60

    duplicates = df["timestamp_utc"].duplicated().sum()
    missing_values = df.isna().sum().sum()
    invalid_times = timestamps.isna().sum()

    gaps = (differences > 10).sum()

    print("\nSTATION:", station)
    print("-" * 45)
    print("Total records:", len(df))
    print("Date range:", timestamps.min(), "to", timestamps.max())
    print("Missing values:", missing_values)
    print("Duplicate timestamps:", duplicates)
    print("Invalid timestamps:", invalid_times)
    print("Gaps greater than 10 minutes:", gaps)

    print("\nWeather readings:")

    weather_columns = [
        "temp_c", "rh_pct", "pressure_hpa",
        "wind_kmh", "wind_dir_deg", "rain_mm", "ghi_wm2"
    ]

    for column in weather_columns:
        print(
            column,
            "| Minimum:", df[column].min(),
            "| Maximum:", df[column].max()
        )

    summary.append({
        "station_id": station,
        "records": len(df),
        "missing_values": missing_values,
        "duplicate_timestamps": duplicates,
        "invalid_timestamps": invalid_times,
        "gaps_over_10min": gaps
    })

# Save summary
summary_df = pd.DataFrame(summary)
summary_df.to_csv("station_summary.csv", index=False)

print("\n" + "=" * 65)
print("TOTAL RECORDS ACROSS ALL STATIONS:", total_records)
print("NUMBER OF STATIONS:", len(files))
print("Summary saved as station_summary.csv")
print("=" * 65)
