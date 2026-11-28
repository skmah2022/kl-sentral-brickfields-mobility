"""
Stage 5 - Figures for the written report (protocol Section 8: "every visual
needs units, dates, sources and a distinction between measured and
modelled quantities").

Reads the processed tables written by scripts 02-04 and produces:
  outputs/figures/passenger_trend.png        (daily + monthly, if 02 has run)
  outputs/figures/weekday_weekend.png
  outputs/figures/corridor_directness.png    (route directness by corridor x scenario, if 04 has run)
  outputs/figures/connectivity_map.html       (folium map of corridor endpoints, always runs)

Each function checks whether its input file exists and skips with a
message instead of crashing, since teams will typically run this before
every stage has real data behind it.

Usage:
    python scripts/05_visualize.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from utils import CORRIDOR_ENDPOINTS

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
FIG = ROOT / "outputs" / "figures"


def passenger_trend() -> None:
    path = PROC / "station_daily_summary.csv"
    if not path.exists():
        print(f"[skip] {path} not found - run scripts/02_process_ridership.py first")
        return
    df = pd.read_csv(path, parse_dates=["date"])
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df["date"], df["inbound_trips"], label="Inbound (destination = station)")
    ax.plot(df["date"], df["outbound_trips"], label="Outbound (origin = station)")
    ax.set_title("Daily station trips - source D1 (Rapid Rail daily O-D)")
    ax.set_ylabel("Trips (ticket transactions, not unique passengers)")
    ax.legend()
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "passenger_trend.png", dpi=150)
    plt.close(fig)
    print("Wrote outputs/figures/passenger_trend.png")


def weekday_weekend() -> None:
    path = PROC / "weekday_weekend_summary.csv"
    if not path.exists():
        print(f"[skip] {path} not found - run scripts/02_process_ridership.py first")
        return
    df = pd.read_csv(path)
    fig, ax = plt.subplots(figsize=(5, 4))
    x = df["is_weekend"].map({False: "Weekday mean", True: "Weekend mean"})
    ax.bar(x, df["inbound_trips"], label="Inbound")
    ax.bar(x, df["outbound_trips"], bottom=df["inbound_trips"], label="Outbound", alpha=0.6)
    ax.set_title("Weekday vs weekend mean trips - source D1")
    ax.legend()
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "weekday_weekend.png", dpi=150)
    plt.close(fig)
    print("Wrote outputs/figures/weekday_weekend.png")


def corridor_directness() -> None:
    path = PROC / "corridor_results.csv"
    if not path.exists():
        print(f"[skip] {path} not found - run scripts/04_build_pedestrian_network.py first")
        return
    df = pd.read_csv(path)
    pivot = df.pivot(index="corridor_id", columns="route_type", values="route_directness")
    fig, ax = plt.subplots(figsize=(7, 4))
    pivot.plot(kind="bar", ax=ax)
    ax.set_ylabel("Route directness (network distance / straight-line distance)")
    ax.set_title("Corridor route directness by accessibility scenario - source D6 (OSM)")
    ax.axhline(1.0, color="grey", linewidth=0.8, linestyle="--")
    fig.tight_layout()
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "corridor_directness.png", dpi=150)
    plt.close(fig)
    print("Wrote outputs/figures/corridor_directness.png")


def connectivity_map() -> None:
    """Always runs - plots the three candidate corridor endpoints even
    before any OSM data is processed, so the team has an orientation map
    from day one. Marks unverified endpoints explicitly."""
    import folium

    lat0, lon0 = 3.1335, 101.6869
    m = folium.Map(location=[lat0, lon0], zoom_start=15, tiles="OpenStreetMap")
    for corridor_id, spec in CORRIDOR_ENDPOINTS.items():
        for role, point in (("start", spec["start"]), ("end", spec["end"])):
            verified = point["verified"]
            colour = "green" if verified else "orange"
            folium.CircleMarker(
                location=[point["lat"], point["lon"]],
                radius=7,
                color=colour,
                fill=True,
                fill_opacity=0.8,
                popup=f"{corridor_id} ({role}): {point['name']}"
                      f"{'  [UNVERIFIED]' if not verified else ''}",
            ).add_to(m)
        folium.PolyLine(
            locations=[[spec["start"]["lat"], spec["start"]["lon"]], [spec["end"]["lat"], spec["end"]["lon"]]],
            color="blue", weight=2, opacity=0.5, dash_array="5",
            tooltip=f"{corridor_id} straight-line (not the walked route)",
        ).add_to(m)
    FIG.mkdir(parents=True, exist_ok=True)
    out_path = FIG / "connectivity_map.html"
    m.save(str(out_path))
    print(f"Wrote {out_path} (orange markers = endpoint not yet verified)")


def main() -> None:
    passenger_trend()
    weekday_weekend()
    corridor_directness()
    connectivity_map()


if __name__ == "__main__":
    main()
