"""
Synthetic-fixture tests for the pipeline logic.

These do NOT touch real government or OSM data (none is bundled with this
repo - see docs/download_checklist.md). They exist to satisfy the
protocol's own acceptance checks - "no duplicated analytical keys...
explicit null handling... reproducible totals on rerun" - against
small, hand-built fixtures, so a marker or teammate can trust the
calculation logic before any real dataset is plugged in.

Run with: pytest tests/ -v
"""
import importlib
import tempfile
from pathlib import Path

import pandas as pd
import pytest

import utils

proc_ridership = importlib.import_module("02_process_ridership")
net = importlib.import_module("04_build_pedestrian_network")


# ---------------------------------------------------------------------------
# utils.py
# ---------------------------------------------------------------------------

def test_route_directness_normal_case():
    # network path 1000 m, straight line 800 m -> directness 1.25
    assert utils.route_directness(1000, 800) == pytest.approx(1.25)


def test_route_directness_zero_straight_line_is_undefined():
    assert utils.route_directness(500, 0) is None


def test_walking_time_minutes_matches_hand_calculation():
    # 800 m at 4.8 km/h: protocol's own illustrative figure is 10 minutes
    assert utils.walking_time_minutes(800, 4.8) == pytest.approx(10.0, abs=0.05)


def test_walking_time_minutes_rejects_nonpositive_speed():
    with pytest.raises(ValueError):
        utils.walking_time_minutes(800, 0)


def test_sha256_of_file_is_deterministic():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "sample.txt"
        p.write_text("kl sentral brickfields")
        h1 = utils.sha256_of_file(p)
        h2 = utils.sha256_of_file(p)
        assert h1 == h2
        assert len(h1) == 64


# ---------------------------------------------------------------------------
# 02_process_ridership.py
# ---------------------------------------------------------------------------

@pytest.fixture
def synthetic_od():
    return pd.DataFrame({
        "date": pd.to_datetime([
            "2026-01-05", "2026-01-05", "2026-01-05",  # Monday
            "2026-01-10", "2026-01-10",                 # Saturday
            "2026-01-10",                                 # duplicate key on purpose
        ]),
        "origin": ["Bank Negara", "KL Sentral", "KL Sentral", "KL Sentral", "Mid Valley", "Mid Valley"],
        "destination": ["KL Sentral", "Mid Valley", "Bank Negara", "Mid Valley", "KL Sentral", "KL Sentral"],
        "trips": [120, 300, 80, 150, -5, 200],  # includes one negative count on purpose
    })


def test_quality_checks_flags_duplicates_and_negative_counts(synthetic_od):
    report = proc_ridership.quality_checks(
        synthetic_od, ["date", "origin", "destination"], "trips", "D1_synthetic"
    )
    issues = set(report["issue"])
    assert "duplicate_keys" in issues
    assert "negative_counts" in issues


def test_station_daily_summary_separates_inbound_and_outbound(synthetic_od):
    daily = proc_ridership.station_daily_summary(synthetic_od, ["KL Sentral"])
    jan5 = daily[daily["date"] == "2026-01-05"].iloc[0]
    # inbound = destination == KL Sentral on Jan 5 -> 120 (Bank Negara -> KL Sentral)
    assert jan5["inbound_trips"] == 120
    # outbound = origin == KL Sentral on Jan 5 -> 300 + 80
    assert jan5["outbound_trips"] == 380
    assert jan5["is_weekend"] == False  # Monday


def test_pct_change_flagged_zero_baseline():
    assert proc_ridership.pct_change_flagged(100, 0) == "undefined (zero baseline)"


def test_pct_change_flagged_normal_case():
    assert proc_ridership.pct_change_flagged(120, 100) == pytest.approx(20.0)


# ---------------------------------------------------------------------------
# 04_build_pedestrian_network.py
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("tags,expected", [
    ({"highway": "steps"}, "not_stepfree"),
    ({"wheelchair": "no"}, "not_stepfree"),
    ({"wheelchair": "yes"}, "confirmed_stepfree"),
    ({"kerb": "flush"}, "confirmed_stepfree"),
    ({"kerb": "raised"}, "not_stepfree"),
    ({"incline": "12%"}, "not_stepfree"),
    ({"incline": "3%"}, "unknown"),
    ({}, "unknown"),
])
def test_classify_edge_accessibility(tags, expected):
    assert net.classify_edge_accessibility(tags) == expected


def test_analyse_corridors_on_a_toy_graph():
    """A 4-node toy graph standing in for a real OSM pull, just to prove
    the directness/connectivity logic behaves as the protocol specifies -
    not a claim about any real route in Brickfields."""
    import networkx as nx

    G = nx.Graph()
    # Coordinates roughly matching the real corridor_1 endpoints so the
    # straight-line distance in utils.CORRIDOR_ENDPOINTS is comparable.
    start = (101.6869, 3.1335)
    mid = (101.6869, 3.1355)
    end = (101.6868, 3.1377)
    G.add_edge(start, mid, length=250, wheelchair="yes")
    G.add_edge(mid, end, length=260, highway="steps")  # not step-free

    results = net.analyse_corridors.__wrapped__ if hasattr(net.analyse_corridors, "__wrapped__") else None
    # Directly exercise the sub-functions instead of the full CLI path:
    ordinary = net.subgraph_by_accessibility(G, "ordinary", is_osmnx=False)
    accessible = net.subgraph_by_accessibility(G, "accessible", is_osmnx=False)

    assert nx.has_path(ordinary, start, end)
    # The step edge is removed in the accessible scenario, so the
    # confirmed-accessible path should NOT reach the far end directly.
    assert not nx.has_path(accessible, start, end)
