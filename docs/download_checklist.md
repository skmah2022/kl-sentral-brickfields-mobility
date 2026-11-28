# Download checklist (run once per source, by hand)

The government ridership portal, the Overpass/OSM tools and the DBKL/PMO
PDF sources all sit behind normal web pages, not a scripted API a shared
pipeline can pull unattended. **One team member per data group below**
downloads the file in their own browser and drops it in the matching
`data/raw/<source_id>/` folder, then runs `python scripts/01_build_manifest.py`
to log it (timestamp + checksum) so everyone else can see what changed and
when.

Exact URLs are in `data/source_manifest_template.csv` (copy it to
`data/processed/source_manifest.csv` once you start filling it in, or let
`01_build_manifest.py` regenerate the retrieval columns for you).

| Source | What to get | Save as |
|---|---|---|
| D1 | Rapid Rail daily O-D trips, from `data.gov.my/data-catalogue/ridership_od_rapidrail_daily` - take the **Parquet** link, the CSV is close to Excel's row limit | `data/raw/D1/rapidrail_2026_daily.parquet` |
| D2 | Headline public transport ridership CSV | `data/raw/D2/ridership_headline.csv` |
| D3 | KTMB daily ridership CSV | `data/raw/D3/ridership_ktmb_daily.csv` |
| D4 | Komuter hourly O-D trips CSV | `data/raw/D4/komuter_2026.csv` |
| D5 | GTFS static ZIPs - Prasarana rail, Rapid Bus KL, MRT feeder bus, KTMB (4 separate downloads from `developer.data.gov.my/realtime-api/gtfs-static`) | `data/raw/D5/<operator>_gtfs.zip` |
| D6 | OSM pedestrian/street extract for KL Sentral + Brickfields, via **Overpass turbo** (draw a polygon covering roughly Jalan Travers to Jalan Tun Sambanthan 4) - export as GeoJSON | `data/raw/D6/kl_sentral_brickfields_osm.geojson` |
| D7 | APAD network map, KTMB route map, MRT Corp Muzium Negara station plan PDF (for cross-checking entrances, not for the pipeline) | `data/raw/D7/` |
| D8 | DBKL KL Bike Ped Design Guidelines + Masterplan 2019-2028 (from the DBKL guidelines directory), National Transport Policy 2019-2030 PDF, UN-Habitat SDG 11.2.1 metadata PDF | `data/raw/D8/` |

**Before downloading anything, open the landing page and read its licence
statement.** Record the licence string in the manifest. OSM data carries the
Open Database Licence (attribution + share-alike on derived databases); the
data.gov.my catalogues state their own terms on each catalogue page - don't
assume "published" means "unrestricted."

**Do not commit raw files to GitHub.** `data/raw/` is in `.gitignore` for
exactly this reason - keep the downloaded files local (or in a shared
Drive/OneDrive folder) and commit only the processed, derived tables.
