# KL Sentral - Brickfields Sustainable Mobility: analysis repo

NDP542 Sustainable Cities and Communities, Group 3 / Topic 3 - *First and
Last Mile Active Mobility and Multimodal Integration in the KL Sentral -
Brickfields Transit Hub*.

This repository implements the data pipeline called for in
`docs/research_protocol.pdf` (the 13-page secondary-research protocol
already drafted for this group - see Appendix B/C of that document for the
exact specification this code follows). It is **analysis, not machine
learning**: the deliverable is network/geospatial measures (route
directness, step-free detour, connectivity) and descriptive ridership
statistics, benchmarked against MURNInets 2.0 / SDG 11.2.1. There is no
prediction task in the brief that would call for a trained model, so none
is built here - introducing one would add unverifiable complexity without
answering the research question.

## What's real and what isn't yet

Everything in `scripts/` runs and is unit-tested (`pytest tests/ -v`,
18/18 passing) against small synthetic fixtures. **No real government or
OSM data is bundled** - the course sandbox used to write this code cannot
reach `data.gov.my`, Overpass, or the DBKL/PMO document servers (only
package registries and GitHub are reachable from there), so the actual
download has to happen from a normal internet connection - i.e. any team
member's own laptop. `docs/download_checklist.md` has the exact URLs
(pulled from the protocol document's own link list) and where to save each
file. Once the files are in `data/raw/...`, every script runs end-to-end.

## Repository layout

```
data/
  source_manifest_template.csv      starter manifest with every D1-D8 URL
  station_crosswalk_template.csv    operator/service -> analytical station id
  entrance_register_template.csv    fill in after verifying real coordinates
  destination_register_template.csv
  raw/        D1..D8/   <- downloaded files go here (gitignored)
  interim/               <- gitignored scratch space
  processed/             <- derived tables the scripts write (commit these)
docs/
  research_protocol.pdf      the original 13-page protocol, versioned here
  download_checklist.md      exact URLs + where each file goes
  task_division_and_timeline.md
scripts/
  utils.py                     shared constants (study area, corridor endpoints, geometry helpers)
  01_build_manifest.py          hashes/logs whatever is in data/raw/
  02_process_ridership.py       D1-D4: daily/monthly/weekday-weekend/station-pair tables
  03_process_gtfs.py            D5: GTFS stop/service validity checks
  04_build_pedestrian_network.py D6: walk network + corridor route directness, 3 accessibility scenarios
  05_visualize.py                figures for the report (skips gracefully if an input is missing)
tests/
  test_pipeline_logic.py        18 tests against synthetic fixtures - no real data needed
outputs/
  figures/, tables/              generated, gitignored except .gitkeep
```

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest tests/ -v        # should show 18 passed, with zero data downloaded
```

## Running the pipeline, in order

1. Download sources per `docs/download_checklist.md`.
2. `python scripts/01_build_manifest.py` - logs what's in `data/raw/` with checksums.
3. `python scripts/02_process_ridership.py inspect` - **look at the real column names first**,
   then edit the `CONFIG` block at the top of `02_process_ridership.py` to match, then rerun without `inspect`.
4. `python scripts/03_process_gtfs.py data/raw/D5/<file>.zip --reference-date 2026-11-04` - once per GTFS feed.
5. `python scripts/04_build_pedestrian_network.py --source osmnx` (run this one from a laptop with normal
   internet, not the shared cloud sandbox) or `--source geojson data/raw/D6/....geojson` if you exported
   from Overpass turbo instead.
6. `python scripts/05_visualize.py` - figures land in `outputs/figures/`.

## Before anything goes in the report

- Fill in `data/entrance_register_template.csv` / `destination_register_template.csv`
  with **verified** coordinates (official station plan, Google Maps, or a dated
  observation) and rename them without `_template`. The coordinates in
  `scripts/utils.py` are approximate map locations only, flagged `verified: False`
  - the scripts print a reminder every time they're used unverified.
- Keep the manifest's licence column filled in before anyone redistributes a
  derived file - OSM is ODbL, and the data.gov.my catalogues state their own terms.
- Follow the protocol's own evidence classes: documented finding, calculated
  result, scenario assumption, or proposal. Don't let a scenario (e.g. "800 m
  takes ~10 minutes at 4.8 km/h") get cited later as a measured travel time.

## GitHub workflow for the group

See `docs/task_division_and_timeline.md` for who owns what and when. In short:
one branch per student, pull requests into `main`, at least one teammate
reviews before merging, and only `data/processed/` + `outputs/` are
committed - never `data/raw/`.
