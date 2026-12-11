"""
get_elevations.py

Reads coordinates from a text file (lines like: "Point 0: lat=35.72, lng=51.40")
and fetches elevation for each point using the free Open-Elevation API
(https://open-elevation.com/), which supports batched lookups so we don't
need one request per point.

Usage:
    pip install requests
    python get_elevations.py input_coords.txt output_elevations.csv

If Open-Elevation is down or rate-limits you, the script automatically
falls back to Open-Topo-Data (https://www.opentopodata.org/), another free
public elevation API, using the same batching approach.
"""

import re
import sys
import csv
import time
import requests

OPEN_ELEVATION_URL = "https://api.open-elevation.com/api/v1/lookup"
OPEN_TOPO_DATA_URL = "https://api.opentopodata.org/v1/srtm90m"  # ~90m resolution SRTM

BATCH_SIZE = 100          # points per request
RETRY_DELAY_SECONDS = 3
MAX_RETRIES = 3


def parse_coordinates(path):
    """Parse lines like: Point 0: lat=35.72201328924955, lng=51.408677101135254"""
    points = []
    pattern = re.compile(r"lat\s*=\s*([\-0-9.]+)\s*,\s*lng\s*=\s*([\-0-9.]+)")
    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            m = pattern.search(line)
            if m:
                lat, lng = float(m.group(1)), float(m.group(2))
                points.append((lat, lng))
            else:
                print(f"  [warn] Could not parse line {line_num}: {line!r}")
    return points


def fetch_batch_open_elevation(batch):
    body = {"locations": [{"latitude": lat, "longitude": lng} for lat, lng in batch]}
    resp = requests.post(OPEN_ELEVATION_URL, json=body, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return [r["elevation"] for r in data["results"]]


def fetch_batch_open_topo_data(batch):
    locs = "|".join(f"{lat},{lng}" for lat, lng in batch)
    resp = requests.get(OPEN_TOPO_DATA_URL, params={"locations": locs}, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return [r["elevation"] for r in data["results"]]


def fetch_batch_with_retries(batch, batch_index, total_batches):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"  Batch {batch_index}/{total_batches} "
                  f"(Open-Elevation, attempt {attempt})...")
            return fetch_batch_open_elevation(batch)
        except Exception as e:
            print(f"    Open-Elevation failed: {e}")
            time.sleep(RETRY_DELAY_SECONDS)

    # Fallback to Open-Topo-Data
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"  Batch {batch_index}/{total_batches} "
                  f"(Open-Topo-Data fallback, attempt {attempt})...")
            return fetch_batch_open_topo_data(batch)
        except Exception as e:
            print(f"    Open-Topo-Data failed: {e}")
            time.sleep(RETRY_DELAY_SECONDS)

    # Give up on this batch -> mark as None
    print(f"  [error] Batch {batch_index} failed on both APIs. "
          f"Marking these {len(batch)} points as N/A.")
    return [None] * len(batch)


def main():
    if len(sys.argv) != 3:
        print("Usage: python get_elevations.py input_coords.txt output_elevations.csv")
        sys.exit(1)

    input_path, output_path = sys.argv[1], sys.argv[2]

    print(f"Reading coordinates from {input_path} ...")
    points = parse_coordinates(input_path)
    print(f"Parsed {len(points)} coordinate points.\n")

    elevations = [None] * len(points)
    total_batches = (len(points) + BATCH_SIZE - 1) // BATCH_SIZE

    for i in range(0, len(points), BATCH_SIZE):
        batch = points[i:i + BATCH_SIZE]
        batch_index = i // BATCH_SIZE + 1
        results = fetch_batch_with_retries(batch, batch_index, total_batches)
        elevations[i:i + BATCH_SIZE] = results
        time.sleep(1)  # be polite to the free API

    print(f"\nWriting results to {output_path} ...")
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "lat", "lng", "elevation_m", "elevation_ft"])
        for idx, ((lat, lng), elev_m) in enumerate(zip(points, elevations)):
            if elev_m is None:
                writer.writerow([idx, lat, lng, "N/A", "N/A"])
            else:
                elev_ft = elev_m * 3.28084
                writer.writerow([idx, lat, lng, round(elev_m, 2), round(elev_ft, 2)])

    n_ok = sum(1 for e in elevations if e is not None)
    print(f"Done. {n_ok}/{len(points)} points resolved successfully.")


if __name__ == "__main__":
    main()