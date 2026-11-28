import sys
from pathlib import Path
import pandas as pd

root = Path(sys.argv[1])
data_dir = root / "data" if (root / "data").exists() else root

def load_station(station):
    matches = list(data_dir.glob(f"{station}*.csv"))
    if not matches:
        matches = list(data_dir.glob(f"*{station}*.csv"))

    if not matches:
        print(f"\nCould not find CSV for {station} in {data_dir}")
        return None

    path = matches[0]
    print(f"\nReading {path}")
    df = pd.read_csv(path)
    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], errors="coerce"
    )
    return df

# 1. S03: inspect unusual temperature readings
df = load_station("S03")
if df is not None:
    print("\n========== S03 TEMPERATURE OUTLIERS ==========")
    print(df.loc[
        (df["temp_c"] < -50) | (df["temp_c"] > 60),
        ["timestamp_utc", "temp_c"]
    ].to_string(index=False))

# 2. S05: inspect humidity readings outside 0-100
df = load_station("S05")
if df is not None:
    print("\n========== S05 HUMIDITY OUTLIERS ==========")
    bad = df.loc[
        (df["rh_pct"] < 0) | (df["rh_pct"] > 100),
        ["timestamp_utc", "rh_pct"]
    ]
    print("Number of outlier rows:", len(bad))
    print(bad.head(15).to_string(index=False))
    print("\nHumidity value counts:")
    print(df["rh_pct"].value_counts(dropna=False).head(15).to_string())

# 3. S06 and S08: inspect duplicate timestamps
for station in ["S06", "S08"]:
    df = load_station(station)
    if df is None:
        continue

    print(f"\n========== {station} DUPLICATE CHECK ==========")
    duplicated = df[df.duplicated("timestamp_utc", keep=False)]
    print("Rows involved in duplicate timestamps:", len(duplicated))
    print("Completely identical duplicate rows:",
          int(df.duplicated(keep=False).sum()))

    if not duplicated.empty:
        print("\nFirst duplicate groups:")
        print(
            duplicated.sort_values("timestamp_utc")
            .head(12)
            .to_string(index=False)
        )

# 4. S08: inspect the long gap
df = load_station("S08")
if df is not None:
    print("\n========== S08 LONG TIME GAPS ==========")
    times = (
        df["timestamp_utc"]
        .dropna()
        .drop_duplicates()
        .sort_values()
        .reset_index(drop=True)
    )
    gaps = times.diff()
    for i in gaps[gaps > pd.Timedelta(minutes=10)].index:
        print("Previous:", times.iloc[i - 1])
        print("Next:    ", times.iloc[i])
        print("Gap:     ", gaps.iloc[i])
        print("---")