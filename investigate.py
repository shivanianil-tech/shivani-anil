
import pandas as pd
import os
import glob
import sys

if len(sys.argv) < 2:
    print("Usage: python investigate.py <dataset_folder>")
    sys.exit(1)

DATA_FOLDER = sys.argv[1]
DATA_PATH = os.path.join(DATA_FOLDER, "data")

print("=" * 65)
print("       AERON - WEATHER ANOMALY INVESTIGATION")
print("=" * 65)

for file in sorted(glob.glob(os.path.join(DATA_PATH, "S*.csv"))):

    station = os.path.basename(file).replace(".csv", "")
    df = pd.read_csv(file)

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], errors="coerce"
    )

    print("\n\nSTATION:", station)
    print("-" * 65)

    # 1. Check suspicious temperature readings
    temp = df[(df["temp_c"] < -35) | (df["temp_c"] > 45)]

    if not temp.empty:
        print("\nSuspicious temperature readings:")
        print(temp[["timestamp_utc", "temp_c"]].to_string(index=False))

    # 2. Check humidity outside valid percentage range
    humidity = df[
        (df["rh_pct"] < 0) | (df["rh_pct"] > 100)
    ]

    if not humidity.empty:
        print("\nHumidity outside 0-100%:")
        print(humidity[
            ["timestamp_utc", "rh_pct"]
        ].to_string(index=False))

    # 3. Check unusually high rainfall
    rain = df[df["rain_mm"] > 5]

    if not rain.empty:
        print("\nRainfall above 5 mm per interval:")
        print(rain[
            ["timestamp_utc", "rain_mm"]
        ].to_string(index=False))

    # 4. Check duplicate timestamps
    duplicates = df[
        df["timestamp_utc"].duplicated(keep=False)
    ].sort_values("timestamp_utc")

    if not duplicates.empty:
        print("\nDuplicate timestamps:")
        print(duplicates[
            ["timestamp_utc", "temp_c", "pressure_hpa"]
        ].to_string(index=False))

    # 5. Check readings around maintenance events
    maintenance_dates = {
        "S02": ("2025-03-20", "2025-03-23"),
        "S04": ("2025-03-14", "2025-03-16"),
        "S06": ("2025-03-23", "2025-03-25"),
        "S07": ("2025-03-25", "2025-03-28"),
        "S08": ("2025-04-04", "2025-04-06")
    }

    if station in maintenance_dates:
        start, end = maintenance_dates[station]

        period = df[
            (df["timestamp_utc"] >= start) &
            (df["timestamp_utc"] <= end)
        ]

        print("\nReadings around maintenance event:")
        print("Period:", start, "to", end)

        columns = [
            "temp_c", "rh_pct", "pressure_hpa",
            "wind_kmh", "rain_mm", "ghi_wm2"
        ]

        print(period[columns].describe().round(2))

    # 6. Check general statistics
    print("\nGeneral weather statistics:")
    print(
        df[[
            "temp_c", "rh_pct", "pressure_hpa",
            "wind_kmh", "rain_mm", "ghi_wm2"
        ]].describe().round(2)
    )

print("\n" + "=" * 65)
print("INVESTIGATION COMPLETED")
print("=" * 65)
