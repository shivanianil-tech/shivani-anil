
import os
import sys
import glob
import math
import pandas as pd
from datetime import datetime, timedelta

if len(sys.argv) < 2:
    print("Usage: python gps_analysis.py <dataset_folder>")
    sys.exit(1)

BASE = sys.argv[1]
GPS_FOLDER = os.path.join(BASE, "gps")
STATIONS_FILE = os.path.join(BASE, "stations.csv")

stations = pd.read_csv(STATIONS_FILE)

def convert_coordinate(value, direction):
    """Convert NMEA degrees/minutes into decimal degrees."""
    value = float(value)
    degrees = int(value // 100)
    minutes = value - degrees * 100

    result = degrees + minutes / 60

    if direction in ["S", "W"]:
        result = -result

    return result


def haversine(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in metres."""
    radius = 6371000

    lat1, lon1, lat2, lon2 = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return radius * 2 * math.atan2(
        math.sqrt(a), math.sqrt(1 - a)
    )


results = []

print("=" * 65)
print("          AERON GPS VALIDATION REPORT")
print("=" * 65)

for file in sorted(glob.glob(os.path.join(GPS_FOLDER, "S*.nmea"))):

    station_id = os.path.basename(file).replace(".nmea", "")

    station = stations[
        stations["station_id"] == station_id
    ]

    if station.empty:
        print("Station metadata missing:", station_id)
        continue

    expected_lat = float(station.iloc[0]["lat"])
    expected_lon = float(station.iloc[0]["lon"])

    valid_rmc = 0
    invalid_rmc = 0
    valid_gga = 0
    invalid_gga = 0

    clock_offsets = []
    distances = []
    gps_records = 0

    with open(file, "r", encoding="utf-8") as f:

        for line in f:

            line = line.strip()

            if not line:
                continue

            parts = line.split(",")

            if len(parts) < 2:
                continue

            try:
                logger_time = datetime.fromisoformat(parts[0])
            except ValueError:
                continue

            sentence = parts[1]

            # Process RMC sentences
            if sentence.endswith("RMC") and len(parts) >= 11:

                gps_records += 1

                try:
                    gps_time = datetime.strptime(
                        parts[9] + parts[2],
                        "%d%m%y%H%M%S.%f"
                    )

                    if parts[3] != "A":
                        invalid_rmc += 1
                        continue

                    valid_rmc += 1

                    latitude = convert_coordinate(
                        parts[4], parts[5]
                    )

                    longitude = convert_coordinate(
                        parts[6], parts[7]
                    )

                    distance = haversine(
                        expected_lat,
                        expected_lon,
                        latitude,
                        longitude
                    )

                    distances.append(distance)

                    offset = (
                        logger_time - gps_time
                    ).total_seconds()

                    clock_offsets.append(offset)

                except (ValueError, IndexError):
                    invalid_rmc += 1

            # Process GGA sentences
            elif sentence.endswith("GGA") and len(parts) >= 12:

                try:
                    quality = int(parts[7])

                    if quality > 0:
                        valid_gga += 1
                    else:
                        invalid_gga += 1

                except (ValueError, IndexError):
                    invalid_gga += 1

    mean_offset = (
        sum(clock_offsets) / len(clock_offsets)
        if clock_offsets else None
    )

    max_distance = (
        max(distances) if distances else None
    )

    median_distance = (
        sorted(distances)[len(distances) // 2]
        if distances else None
    )

    print("\nSTATION:", station_id)
    print("-" * 45)
    print("GPS RMC records:", gps_records)
    print("Valid RMC:", valid_rmc)
    print("Invalid RMC:", invalid_rmc)
    print("Valid GGA:", valid_gga)
    print("Invalid GGA:", invalid_gga)

    print("Mean logger clock offset (seconds):", mean_offset)
    print("Median GPS position difference (metres):", median_distance)
    print("Maximum GPS position difference (metres):", max_distance)

    results.append({
        "station_id": station_id,
        "gps_records": gps_records,
        "valid_rmc": valid_rmc,
        "invalid_rmc": invalid_rmc,
        "valid_gga": valid_gga,
        "invalid_gga": invalid_gga,
        "mean_clock_offset_seconds": mean_offset,
        "median_position_error_m": median_distance,
        "max_position_error_m": max_distance
    })


output = pd.DataFrame(results)

output.to_csv("gps_summary.csv", index=False)

print("\n" + "=" * 65)
print("GPS ANALYSIS COMPLETED")
print("Results saved in gps_summary.csv")
print("=" * 65)
