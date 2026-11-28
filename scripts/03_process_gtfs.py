"""
Stage 3 - Scheduled service mapping (protocol Section 6.3; source D5, GTFS).

Reads one or more GTFS static ZIPs (Prasarana rail, Rapid Bus KL, MRT
feeder bus, KTMB) and filters stops/routes/trips down to the study area,
checking service validity on a chosen reference date rather than assuming
every table is present and current.

Usage:
    python scripts/03_process_gtfs.py data/raw/D5/prasarana_rail_gtfs.zip \
        --reference-date 2026-11-04
"""
from __future__ import annotations

import argparse
import datetime as dt
import zipfile
from pathlib import Path

import pandas as pd

from utils import STUDY_AREA_CENTROID, haversine_m

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed"

STUDY_AREA_FILTER_RADIUS_M = 1500  # generous - narrow later with the verified entrance register


def read_gtfs_table(zf: zipfile.ZipFile, name: str) -> pd.DataFrame | None:
    """GTFS feeds vary in which optional files they actually include
    (protocol: 'inspect actual coverage ... rather than assume every table
    ... is supplied'). Return None rather than raising if a file is absent."""
    try:
        with zf.open(f"{name}.txt") as f:
            return pd.read_csv(f)
    except KeyError:
        return None


def stops_near_study_area(stops: pd.DataFrame) -> pd.DataFrame:
    lat0, lon0 = STUDY_AREA_CENTROID
    stops = stops.copy()
    stops["distance_to_centroid_m"] = stops.apply(
        lambda r: haversine_m(lat0, lon0, r["stop_lat"], r["stop_lon"]), axis=1
    )
    return stops[stops["distance_to_centroid_m"] <= STUDY_AREA_FILTER_RADIUS_M].sort_values(
        "distance_to_centroid_m"
    )


def service_valid_on(calendar: pd.DataFrame | None, calendar_dates: pd.DataFrame | None, reference_date: dt.date) -> pd.Series | None:
    """Which service_ids run on the reference date, combining calendar.txt
    (weekly pattern + date range) with calendar_dates.txt exceptions, when
    present. GTFS feeds that only use frequencies/calendar_dates are common
    in Malaysia - handle the case where `calendar` is None."""
    valid_ids = set()
    weekday_col = reference_date.strftime("%A").lower()

    if calendar is not None:
        in_range = calendar[
            (calendar["start_date"].astype(str) <= reference_date.strftime("%Y%m%d"))
            & (calendar["end_date"].astype(str) >= reference_date.strftime("%Y%m%d"))
        ]
        if weekday_col in in_range.columns:
            valid_ids |= set(in_range.loc[in_range[weekday_col] == 1, "service_id"])

    if calendar_dates is not None:
        ref_str = reference_date.strftime("%Y%m%d")
        added = calendar_dates[(calendar_dates["date"].astype(str) == ref_str) & (calendar_dates["exception_type"] == 1)]
        removed = calendar_dates[(calendar_dates["date"].astype(str) == ref_str) & (calendar_dates["exception_type"] == 2)]
        valid_ids |= set(added["service_id"])
        valid_ids -= set(removed["service_id"])

    if not valid_ids:
        return None
    return pd.Series(sorted(valid_ids), name="service_id")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("gtfs_zip", type=Path)
    parser.add_argument("--reference-date", type=str, default=None, help="YYYY-MM-DD; defaults to today")
    args = parser.parse_args()

    reference_date = (
        dt.date.fromisoformat(args.reference_date) if args.reference_date else dt.date.today()
    )

    if not args.gtfs_zip.exists():
        print(f"{args.gtfs_zip} not found - download it per docs/download_checklist.md first.")
        return

    with zipfile.ZipFile(args.gtfs_zip) as zf:
        stops = read_gtfs_table(zf, "stops")
        routes = read_gtfs_table(zf, "routes")
        trips = read_gtfs_table(zf, "trips")
        stop_times = read_gtfs_table(zf, "stop_times")
        calendar = read_gtfs_table(zf, "calendar")
        calendar_dates = read_gtfs_table(zf, "calendar_dates")
        frequencies = read_gtfs_table(zf, "frequencies")

    present = {
        "stops": stops is not None, "routes": routes is not None, "trips": trips is not None,
        "stop_times": stop_times is not None, "calendar": calendar is not None,
        "calendar_dates": calendar_dates is not None, "frequencies": frequencies is not None,
    }
    print("Tables present in this feed:", present)

    OUT.mkdir(parents=True, exist_ok=True)
    stem = args.gtfs_zip.stem

    if stops is not None:
        nearby = stops_near_study_area(stops)
        nearby.to_csv(OUT / f"gtfs_{stem}_stops_near_study_area.csv", index=False)
        print(f"{len(nearby)} stops within {STUDY_AREA_FILTER_RADIUS_M} m of the study centroid")

    valid_services = service_valid_on(calendar, calendar_dates, reference_date)
    if valid_services is None:
        print(
            f"Could not determine which services run on {reference_date} - "
            "calendar.txt/calendar_dates.txt missing or empty. Check the feed "
            "manually before reporting 'scheduled service' for this date."
        )
    else:
        print(f"{len(valid_services)} service_id(s) valid on {reference_date}")
        valid_services.to_csv(OUT / f"gtfs_{stem}_valid_services_{reference_date}.csv", index=False)

    if frequencies is not None:
        print(
            "This feed uses frequencies.txt for (some) trips - "
            "do not invent exact departure times for those trips; report "
            "headway ranges instead (protocol Section 6.3)."
        )


if __name__ == "__main__":
    main()
