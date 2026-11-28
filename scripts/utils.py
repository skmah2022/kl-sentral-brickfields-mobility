"""
Shared constants and helper functions for the KL Sentral - Brickfields
first/last-mile mobility pipeline.

Coordinates below are APPROXIMATE map locations used only to scope the
Overpass/OSMnx query and to give the team a starting point for the entrance
register. They are not a verified survey. Per the research protocol
(Section 7.1), every entrance/destination coordinate that ends up in the
final report must be checked against an official station plan, Google
Maps/OSM, or a dated observation before it is used in a result - update
the TODO-marked values in `CORRIDOR_ENDPOINTS` once verified, and record
the evidence_date in data/processed/entrance_register.csv.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

# ---------------------------------------------------------------------------
# Study area
# ---------------------------------------------------------------------------

# Rough centroid used only to pull a working OSM extract - not an analytical
# unit (the protocol explicitly warns against reducing KL Sentral to one point).
STUDY_AREA_CENTROID = (3.1335, 101.6869)  # (lat, lon) - KL Sentral, approx.
STUDY_AREA_RADIUS_M = 1200  # generous pull-radius; filter to 800 m later

# Catchment distances to test, per protocol Section 7.3 / Appendix C
CATCHMENT_DISTANCES_M = [400, 800, 1000]

# ---------------------------------------------------------------------------
# Candidate corridors (protocol Section 2 / 7.1)
# Fill in verified coordinates and set "verified": True once checked.
# ---------------------------------------------------------------------------

CORRIDOR_ENDPOINTS = {
    "corridor_1_muzium_negara": {
        "label": "KL Sentral terminal to Muzium Negara MRT (Kajang Line transfer)",
        "start": {"name": "KL Sentral main concourse / LRT-KTM-ETS interface", "lat": 3.1335, "lon": 101.6869, "verified": False},
        "end": {"name": "Muzium Negara MRT station entrance", "lat": 3.1377, "lon": 101.6868, "verified": False},
    },
    "corridor_2_jalan_tun_sambanthan": {
        "label": "KL Sentral terminal and Monorail interface to Jalan Tun Sambanthan / Little India",
        "start": {"name": "KL Sentral Monorail interface", "lat": 3.1335, "lon": 101.6869, "verified": False},
        "end": {"name": "Jalan Tun Sambanthan / Little India commercial strip", "lat": 3.1296, "lon": 101.6845, "verified": False},
    },
    "corridor_3_mab_access": {
        "label": "Selected entrance towards Jalan Tun Sambanthan 4 / Malaysian Association for the Blind vicinity",
        "start": {"name": "KL Sentral southern entrance (TBD)", "lat": 3.1320, "lon": 101.6860, "verified": False},
        "end": {"name": "Malaysian Association for the Blind, Jalan Tebing (off Jalan Tun Sambanthan 4)", "lat": 3.1267, "lon": 101.6818, "verified": False},
    },
}

# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------

EARTH_RADIUS_M = 6_371_000.0


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle (straight-line) distance in metres between two WGS84 points."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def route_directness(network_distance_m: float, straight_line_m: float) -> float | None:
    """Protocol Section 7.3: network distance / straight-line distance.
    Undefined when the straight-line distance is zero - return None rather
    than raising, so callers can report it as 'undefined' instead of a
    spurious infinity.
    """
    if straight_line_m <= 0:
        return None
    return network_distance_m / straight_line_m


def walking_time_minutes(distance_m: float, speed_kmh: float) -> float:
    """Protocol Section 8: illustrative arithmetic scenario only, not a
    measured travel time. Callers must report the assumed speed alongside
    the result.
    """
    if speed_kmh <= 0:
        raise ValueError("speed_kmh must be positive")
    hours = (distance_m / 1000.0) / speed_kmh
    return hours * 60.0


def sha256_of_file(path: str | Path, chunk_size: int = 1 << 20) -> str:
    """Checksum for the source manifest (protocol Section 6.1)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()
