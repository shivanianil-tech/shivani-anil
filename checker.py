
import os
import sys
import glob
import pandas as pd

EXPECTED_INTERVAL = 10

REQUIRED_COLUMNS = [
    "timestamp_utc", "temp_c", "rh_pct",
    "pressure_hpa", "wind_kmh", "wind_dir_deg",
    "rain_mm", "ghi_wm2"
]

LIMITS = {
    "temp_c": (-50, 60),
    "rh_pct": (0, 100),
    "pressure_hpa": (500, 1100),
    "wind_kmh": (0, 200),
    "wind_dir_deg": (0, 360),
    "rain_mm": (0, 500),
    "ghi_wm2": (0, 1400)
}

flags = []


def add_flag(station, channel, start, end, issue, action, note):
    flags.append({
        "station_id": station,
        "channel": channel,
        "start_utc": start,
        "end_utc": end,
        "issue": issue,
        "action": action,
        "note": note
    })


def fmt(value):
    if pd.isna(value):
        return ""
    return value.strftime("%Y-%m-%d %H:%M")


def check_station(file, data_folder):
    station = os.path.basename(file).replace(".csv", "")
    print("Checking", station)

    df = pd.read_csv(file)

    missing_columns = [
        c for c in REQUIRED_COLUMNS if c not in df.columns
    ]

    if missing_columns:
        add_flag(
            station, "metadata", "", "",
            "Missing required columns", "exclude",
            "Missing: " + ", ".join(missing_columns)
        )
        return

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], errors="coerce"
    )

    bad_time = df["timestamp_utc"].isna()

    if bad_time.any():
        add_flag(
            station, "timestamp_utc", "", "",
            "Invalid timestamps", "exclude",
            f"{bad_time.sum()} records have invalid timestamps."
        )

    valid = df.dropna(subset=["timestamp_utc"]).copy()

    # Separate exact duplicate rows from conflicting duplicate timestamps.
    exact = valid.duplicated(keep="first")
    if exact.any():
        affected = valid.loc[exact, "timestamp_utc"]
        add_flag(
            station, "all", fmt(affected.min()), fmt(affected.max()),
            "Exact duplicate records", "correct",
            f"{exact.sum()} exact duplicate rows; retain one copy of each."
        )

    conflicting = valid[
        valid.duplicated("timestamp_utc", keep=False)
    ].copy()

    if not conflicting.empty:
        duplicate_groups = conflicting.groupby("timestamp_utc")
        conflict_times = []
        conflict_records = 0

        for timestamp, group in duplicate_groups:
            if len(group.drop_duplicates()) > 1:
                conflict_times.append(timestamp)
                conflict_records += len(group)

        if conflict_times:
            add_flag(
                station, "timestamp_utc",
                fmt(min(conflict_times)), fmt(max(conflict_times)),
                "Conflicting duplicate timestamps", "exclude",
                f"{conflict_records} records at {len(conflict_times)} timestamps "
                "contain differing values; resolve against logger records."
            )

    # Missing intervals: retain valid observations, document missing time.
    times = (
        valid["timestamp_utc"].drop_duplicates()
        .sort_values().reset_index(drop=True)
    )
    gaps = times.diff().dt.total_seconds() / 60

    for i in gaps[gaps > EXPECTED_INTERVAL].index:
        add_flag(
            station, "timestamp_utc",
            fmt(times.iloc[i - 1]), fmt(times.iloc[i]),
            "Missing time interval", "keep",
            f"{gaps.iloc[i]:.0f}-minute gap; no observations exist to recover."
        )

    # Missing values
    for column in REQUIRED_COLUMNS[1:]:
        missing = pd.to_numeric(df[column], errors="coerce").isna()
        if missing.any():
            affected = df.loc[missing, "timestamp_utc"].dropna()
            add_flag(
                station, column,
                fmt(affected.min()) if not affected.empty else "",
                fmt(affected.max()) if not affected.empty else "",
                "Missing sensor values", "exclude",
                f"{missing.sum()} missing or non-numeric readings."
            )

    # Physical screening
    for column, (low, high) in LIMITS.items():
        values = pd.to_numeric(df[column], errors="coerce")
        bad = values.notna() & ((values < low) | (values > high))

        if bad.any():
            affected = df.loc[bad, "timestamp_utc"].dropna()
            add_flag(
                station, column,
                fmt(affected.min()) if not affected.empty else "",
                fmt(affected.max()) if not affected.empty else "",
                "Physical range violation", "exclude",
                f"{bad.sum()} readings outside screening range {low} to {high}."
            )

    # GPS log presence check
    gps_dir = os.path.join(os.path.dirname(data_folder), "gps")
    gps_files = glob.glob(os.path.join(gps_dir, f"{station}*"))

    if not gps_files:
        add_flag(
            station, "metadata", "", "",
            "GPS log missing", "keep",
            "No matching GPS log found; station position and clock cannot be independently checked."
        )


def main():
    if len(sys.argv) < 2:
        print("Usage: python checker.py <dataset_folder>")
        sys.exit(1)

    root = sys.argv[1]
    data_folder = os.path.join(root, "data")

    if not os.path.isdir(data_folder):
        print("ERROR: data folder not found:", data_folder)
        sys.exit(1)

    files = sorted(glob.glob(os.path.join(data_folder, "S*.csv")))

    if not files:
        print("ERROR: no station CSV files found.")
        sys.exit(1)

    for file in files:
        check_station(file, data_folder)

    columns = [
        "station_id", "channel", "start_utc", "end_utc",
        "issue", "action", "note"
    ]

    output = pd.DataFrame(flags, columns=columns)
    output.to_csv("flags.csv", index=False)

    print("\nCHECKING COMPLETE")
    print("Stations checked:", len(files))
    print("Total flags:", len(output))
    print("\nFlags by station:")
    if not output.empty:
        print(output["station_id"].value_counts().to_string())
    print("\nSaved flags.csv")


if __name__ == "__main__":
    main()
