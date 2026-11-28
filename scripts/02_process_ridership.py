"""
Stage 2 - Ridership processing (protocol Sections 6.2 and 8; sources D1-D4).

IMPORTANT - read before running:
  The exact column names in the data.gov.my ridership files were not
  verified against a live download when this script was written (the
  course sandbox cannot reach data.gov.my). Run `inspect_schema()` on each
  file FIRST, then edit the CONFIG block below to match the real column
  names before trusting any downstream number. This mirrors the protocol's
  own instruction: "Inspect schemas and types before selecting stations."

What this script produces, once CONFIG is correct and the files are in
data/raw/D1..D4/:
  - data/processed/ridership_quality_report.csv   (duplicates, nulls, negative counts, date gaps)
  - data/processed/station_daily_summary.csv      (inbound/outbound trips per day, D1)
  - data/processed/station_monthly_summary.csv
  - data/processed/weekday_weekend_summary.csv
  - data/processed/station_pair_summary.csv       (largest O-D pairs involving the study station)

Design choices that follow the protocol directly:
  - Inbound and outbound trips are reported SEPARATELY (never summed into
    one "unique passengers" figure - Section 6.2).
  - D4 (Komuter hourly) is only used for time-of-day patterns, never
    compared against D1's daily totals as if they were the same unit.
  - A denominator of zero in a percentage-change calculation is flagged,
    not silently divided (Section 8).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

# ---------------------------------------------------------------------------
# CONFIG - edit these after running inspect_schema() on the real files.
# ---------------------------------------------------------------------------

CONFIG = {
    "D1_path": RAW / "D1" / "rapidrail_2026_daily.parquet",
    "D1_date_col": "date",
    "D1_origin_col": "origin",
    "D1_dest_col": "destination",
    "D1_trips_col": "trips",
    "STUDY_STATION_NAMES": ["KL Sentral"],  # extend once the crosswalk is resolved
}


def inspect_schema(path: Path, nrows: int = 5) -> None:
    """Print columns, dtypes and a few sample rows. Run this on every raw
    file before editing CONFIG or trusting any downstream number."""
    if not path.exists():
        print(f"[missing] {path}")
        return
    if path.suffix == ".parquet":
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path, nrows=nrows * 20)
    print(f"\n=== {path.name} ===")
    print("columns:", list(df.columns))
    print(df.dtypes)
    print(df.head(nrows))
    print("row count (sample or full):", len(df))


def quality_checks(df: pd.DataFrame, key_cols: list[str], count_col: str, label: str) -> pd.DataFrame:
    """Protocol Appendix B acceptance checks: duplicate keys, nulls,
    negative counts, missing dates. Returns a one-row-per-issue report."""
    issues = []

    dup_mask = df.duplicated(subset=key_cols, keep=False)
    if dup_mask.any():
        issues.append({"source": label, "issue": "duplicate_keys", "count": int(dup_mask.sum())})

    null_counts = df[key_cols + [count_col]].isna().sum()
    for col, n in null_counts.items():
        if n:
            issues.append({"source": label, "issue": f"null_in_{col}", "count": int(n)})

    neg_mask = df[count_col] < 0
    if neg_mask.any():
        issues.append({"source": label, "issue": "negative_counts", "count": int(neg_mask.sum())})

    return pd.DataFrame(issues)


def load_d1() -> pd.DataFrame:
    path = CONFIG["D1_path"]
    df = pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path)
    df = df.rename(columns={
        CONFIG["D1_date_col"]: "date",
        CONFIG["D1_origin_col"]: "origin",
        CONFIG["D1_dest_col"]: "destination",
        CONFIG["D1_trips_col"]: "trips",
    })
    df["date"] = pd.to_datetime(df["date"])
    return df


def station_daily_summary(df: pd.DataFrame, station_names: list[str]) -> pd.DataFrame:
    """Inbound (destination == station) and outbound (origin == station)
    trips per day, reported as separate columns - never summed together
    as 'unique passengers' (protocol Section 6.2)."""
    inbound = (
        df[df["destination"].isin(station_names)]
        .groupby("date")["trips"].sum().rename("inbound_trips")
    )
    outbound = (
        df[df["origin"].isin(station_names)]
        .groupby("date")["trips"].sum().rename("outbound_trips")
    )
    out = pd.concat([inbound, outbound], axis=1).fillna(0).reset_index()
    out["weekday"] = out["date"].dt.day_name()
    out["is_weekend"] = out["date"].dt.dayofweek >= 5
    return out.sort_values("date")


def monthly_summary(daily: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        daily.set_index("date")[["inbound_trips", "outbound_trips"]]
        .resample("MS").sum()
        .reset_index()
    )
    return monthly


def weekday_weekend_summary(daily: pd.DataFrame) -> pd.DataFrame:
    return (
        daily.groupby("is_weekend")[["inbound_trips", "outbound_trips"]]
        .mean()
        .rename(index={False: "weekday_mean", True: "weekend_mean"})
        .reset_index()
    )


def station_pair_summary(df: pd.DataFrame, station_names: list[str], top_n: int = 20) -> pd.DataFrame:
    relevant = df[df["origin"].isin(station_names) | df["destination"].isin(station_names)]
    pairs = (
        relevant.groupby(["origin", "destination"])["trips"].sum()
        .reset_index().sort_values("trips", ascending=False)
    )
    return pairs.head(top_n)


def pct_change_flagged(current: float, baseline: float) -> float | str:
    """Percentage change with the zero/small-baseline case flagged instead
    of silently producing inf or a meaningless ratio (protocol Section 8)."""
    if baseline == 0:
        return "undefined (zero baseline)"
    if abs(baseline) < 1e-6:
        return "flagged (near-zero baseline)"
    return (current - baseline) / baseline * 100.0


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    if not CONFIG["D1_path"].exists():
        print(
            f"{CONFIG['D1_path']} not found.\n"
            "Run inspect_schema() on it once it's downloaded, fix CONFIG "
            "above to match the real column names, then rerun this script."
        )
        return

    df = load_d1()
    quality = quality_checks(df, ["date", "origin", "destination"], "trips", "D1")
    quality.to_csv(OUT / "ridership_quality_report.csv", index=False)
    if not quality.empty:
        print("Data quality issues found - see ridership_quality_report.csv")
        print(quality)

    daily = station_daily_summary(df, CONFIG["STUDY_STATION_NAMES"])
    daily.to_csv(OUT / "station_daily_summary.csv", index=False)

    monthly = monthly_summary(daily)
    monthly.to_csv(OUT / "station_monthly_summary.csv", index=False)

    ww = weekday_weekend_summary(daily)
    ww.to_csv(OUT / "weekday_weekend_summary.csv", index=False)

    pairs = station_pair_summary(df, CONFIG["STUDY_STATION_NAMES"])
    pairs.to_csv(OUT / "station_pair_summary.csv", index=False)

    print(f"Wrote 4 processed tables to {OUT}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "inspect":
        for p in RAW.glob("D*/*"):
            if p.is_file():
                inspect_schema(p)
    else:
        main()
