"""
Stage 4 - Pedestrian network construction and corridor analysis
(protocol Sections 6.3, 7.1-7.3; source D6, OpenStreetMap).

Builds a walking graph for the KL Sentral / Brickfields study area with
OSMnx, classifies each edge as confirmed step-free / not step-free /
unknown from its OSM tags (never guessed), and computes route directness
for the three candidate corridors defined in utils.CORRIDOR_ENDPOINTS
under three scenarios:
  - ordinary   : every traversable pedestrian link
  - accessible : only links with POSITIVE evidence of step-free access
  - potential  : ordinary + unknown-tagged links allowed, clearly labelled
                 as unverified (this is the "effect of data uncertainty"
                 scenario the protocol asks for in Section 7.2 - it is
                 NOT a disability-access rate)

Network access note:
  Pulling OSM data live (osmnx.graph_from_point) requires reaching the
  Overpass API, which is blocked from the course sandbox used to build
  this repo. Run this script from a machine with normal internet access
  (any team member's laptop) - that is the realistic path for this stage,
  not a shared cloud runner. If Overpass is still unreachable, pass
  --source geojson with a GeoJSON exported from Overpass turbo manually
  (see docs/download_checklist.md, source D6) and the script will build
  the graph from that export instead.

Usage:
    python scripts/04_build_pedestrian_network.py --source osmnx
    python scripts/04_build_pedestrian_network.py --source geojson data/raw/D6/kl_sentral_brickfields_osm.geojson
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from utils import (
    CATCHMENT_DISTANCES_M,
    CORRIDOR_ENDPOINTS,
    STUDY_AREA_CENTROID,
    STUDY_AREA_RADIUS_M,
    haversine_m,
    route_directness,
)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed"

NOT_STEP_FREE_HIGHWAY = {"steps"}


def classify_edge_accessibility(edge_data: dict) -> str:
    """Return 'confirmed_stepfree', 'not_stepfree' or 'unknown' from OSM
    tags actually present on the edge. A missing tag is 'unknown', never
    a negative observation (protocol Appendix B)."""
    highway = str(edge_data.get("highway", "")).lower()
    if highway in NOT_STEP_FREE_HIGHWAY:
        return "not_stepfree"

    wheelchair = str(edge_data.get("wheelchair", "")).lower()
    if wheelchair == "no":
        return "not_stepfree"
    if wheelchair in {"yes", "limited"}:
        return "confirmed_stepfree"

    kerb = str(edge_data.get("kerb", "")).lower()
    if kerb == "raised":
        return "not_stepfree"
    if kerb in {"flush", "lowered"}:
        return "confirmed_stepfree"

    incline = edge_data.get("incline")
    if incline and isinstance(incline, str) and incline.endswith("%"):
        try:
            if abs(float(incline.rstrip("%"))) > 8:
                return "not_stepfree"
        except ValueError:
            pass

    return "unknown"


def build_graph_osmnx():
    import osmnx as ox

    lat, lon = STUDY_AREA_CENTROID
    print(f"Pulling OSMnx walk network: centroid=({lat},{lon}), radius={STUDY_AREA_RADIUS_M} m")
    G = ox.graph_from_point((lat, lon), dist=STUDY_AREA_RADIUS_M, network_type="walk", simplify=True)
    return G


def build_graph_geojson(path: Path):
    import geopandas as gpd
    import networkx as nx

    gdf = gpd.read_file(path)
    gdf = gdf[gdf.geometry.type.isin(["LineString", "MultiLineString"])]
    G = nx.Graph()
    for _, row in gdf.iterrows():
        geom = row.geometry
        lines = [geom] if geom.geom_type == "LineString" else list(geom.geoms)
        tags = {k: v for k, v in row.items() if k != "geometry" and pd.notna(v)}
        for line in lines:
            coords = list(line.coords)
            for a, b in zip(coords[:-1], coords[1:]):
                dist_m = haversine_m(a[1], a[0], b[1], b[0])
                G.add_edge(a, b, length=dist_m, **tags)
    return G


def nearest_node(G, lat: float, lon: float, is_osmnx: bool):
    if is_osmnx:
        import osmnx as ox

        return ox.distance.nearest_nodes(G, lon, lat)
    # plain networkx graph keyed by (lon, lat) tuples from build_graph_geojson
    return min(G.nodes, key=lambda n: haversine_m(lat, lon, n[1], n[0]))


def subgraph_by_accessibility(G, mode: str, is_osmnx: bool):
    """mode in {'ordinary', 'accessible', 'potential'}."""
    import networkx as nx

    H = G.copy()
    edges_to_drop = []
    for u, v, data in (H.edges(data=True) if not is_osmnx else H.edges(data=True, keys=False)):
        cls = classify_edge_accessibility(data)
        if mode == "ordinary":
            keep = True
        elif mode == "accessible":
            keep = cls == "confirmed_stepfree" or (cls == "unknown" and data.get("highway") not in NOT_STEP_FREE_HIGHWAY and False)
            # Strict: accessible scenario keeps ONLY confirmed step-free links.
            keep = cls == "confirmed_stepfree"
        elif mode == "potential":
            keep = cls != "not_stepfree"
        else:
            raise ValueError(mode)
        if not keep:
            edges_to_drop.append((u, v))
    H.remove_edges_from(edges_to_drop)
    return H


def shortest_path_distance(G, start_node, end_node, is_osmnx: bool) -> float | None:
    import networkx as nx

    try:
        return nx.shortest_path_length(G, start_node, end_node, weight="length")
    except nx.NetworkXNoPath:
        return None
    except nx.NodeNotFound:
        return None


def analyse_corridors(G, is_osmnx: bool) -> pd.DataFrame:
    rows = []
    for corridor_id, spec in CORRIDOR_ENDPOINTS.items():
        s, e = spec["start"], spec["end"]
        straight_m = haversine_m(s["lat"], s["lon"], e["lat"], e["lon"])
        start_node = nearest_node(G, s["lat"], s["lon"], is_osmnx)
        end_node = nearest_node(G, e["lat"], e["lon"], is_osmnx)

        for mode in ("ordinary", "accessible", "potential"):
            H = subgraph_by_accessibility(G, mode, is_osmnx)
            dist = shortest_path_distance(H, start_node, end_node, is_osmnx)
            directness = route_directness(dist, straight_m) if dist is not None else None
            rows.append({
                "corridor_id": corridor_id,
                "label": spec["label"],
                "route_type": mode,
                "start_verified": s["verified"],
                "end_verified": e["verified"],
                "straight_line_m": round(straight_m, 1),
                "network_distance_m": round(dist, 1) if dist is not None else None,
                "route_directness": round(directness, 3) if directness is not None else None,
                "status": "connected" if dist is not None else "disconnected_or_unreachable",
            })
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["osmnx", "geojson"], default="osmnx")
    parser.add_argument("geojson_path", nargs="?", type=Path, default=None)
    args = parser.parse_args()

    if args.source == "osmnx":
        try:
            G = build_graph_osmnx()
        except Exception as exc:  # network almost certainly unreachable here
            print(f"OSMnx pull failed ({exc}). Use --source geojson instead once D6 is downloaded.")
            return
        is_osmnx = True
    else:
        if not args.geojson_path or not args.geojson_path.exists():
            print("Provide a valid --source geojson <path> (see docs/download_checklist.md, D6).")
            return
        G = build_graph_geojson(args.geojson_path)
        is_osmnx = False

    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    results = analyse_corridors(G, is_osmnx)
    OUT.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUT / "corridor_results.csv", index=False)
    print(results.to_string(index=False))

    unverified = [c for c, s in CORRIDOR_ENDPOINTS.items() if not (s["start"]["verified"] and s["end"]["verified"])]
    if unverified:
        print(
            "\nReminder: corridor endpoints below are approximate map "
            "locations, not verified entrances. Confirm them against an "
            "official station plan or dated observation before quoting "
            "these distances in the report (protocol Section 7.1):\n  - "
            + "\n  - ".join(unverified)
        )


if __name__ == "__main__":
    main()
