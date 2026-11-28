# NDP542 Group 3 data inventory

Updated 28 November 2026. All data now sits in `data/raw/`. Flagged files are kept in `data/raw/_flagged_not_useful/` and nothing was deleted. Checksums and source links are in `processed/source_manifest.csv`.

## Useful files

| File | Content and use in report |
| --- | --- |
| raw/D1/rapidrail_2025_daily.parquet | Rapid Rail daily OD trips 2025. Table 1, Indicator 3 |
| raw/D1/rapidrail_2026_daily.parquet | Rapid Rail daily OD trips 2026. Table 1, Indicator 3 |
| raw/D2/ridership_headline.csv | Daily ridership by line. Context only |
| raw/D4/komuter_2026.parquet | Komuter hourly OD 2026. Figure 2 |
| raw/D5/gtfs_rapid_rail_kl.zip | Rail station locations |
| raw/D5/gtfs_rapid_bus_kl.zip | Bus supply and Indicator 1 |
| raw/D5/gtfs_ktmb.zip | KTM stop and 243 daily train calls at KL Sentral |
| raw/D6/kl_sentral_brickfields_osm_20261128.json | Pedestrian network. Indicators 1 and 2, Figure 1 |
| raw/D6/kl_sentral_brickfields_osm_overpass.json | Building footprints (OSM of 15 Jul 2026). Indicator 1, Figure 1 |
| raw/D7/MRT_Muzium_Negara_station_plan.pdf | Entrances, lifts, paid area at Muzium Negara. Corridor C1 |
| raw/D8/National_Transport_Policy_2019-2030_EN.pdf | Strategy 3.4, 40% modal share target |
| raw/D8/DBKL_KL_BikePed_Design_Guidelines.pdf | 1.5 m protected zone benchmark |
| raw/D8/DBKL_lift_procurement_notice_42-2025.pdf | Lift dependence evidence, Section 1.3 |
| raw/D8/UN_SDG_11-2-1_metadata.pdf | SDG 11.2.1 definition and 500 m / 1 km thresholds, Section 2.2 |
| raw/D8/MURNInets_Putrajaya_2020_report.pdf | MURNInets thresholds (KT2-P1, IT3-P1), Section 2 |
| raw/D8/DBKL_KL_BikePed_Masterplan_2019-2028.pdf | KL pedestrian and cycling policy, Section 3.4 and Action 2 |
| raw/D8/DBKL_PTKL2040_Jilid2_Strategi_Perancangan.pdf | Gazetted Local Plan strategies (576 pages). Use for Action 2 policy fit |
| raw/D8/DBKL_PSKL2040_Pelan_Struktur_BM.pdf | KL Structure Plan 2040 (318 pages). Policy context for Sections 1 and 4 |

## Flagged, not useful

| File | Reason |
| --- | --- |
| raw/_flagged_not_useful/D3_ridership_ktmb_daily_national_totals/ridership_ktmb_daily.csv | National totals, no station breakdown |
| raw/_flagged_not_useful/from_Data_folder/broken_download/NDP542_D6_osm_klsentral_brickfields_overpass.json | Broken download, not data |
| raw/_flagged_not_useful/from_Data_folder/duplicates/NDP542_D7_MRT_Muzium_Negara_station_plan (1).pdf | Duplicate of a kept file |
| raw/_flagged_not_useful/from_Data_folder/duplicates/NDP542_D7_MRT_Muzium_Negara_station_plan (2).pdf | Duplicate of a kept file |
| raw/_flagged_not_useful/from_Data_folder/duplicates/komuter_2026.parquet | Duplicate of a kept file |
| raw/_flagged_not_useful/from_Data_folder/duplicates/rapidrail_2025_daily.parquet | Duplicate of a kept file |
| raw/_flagged_not_useful/from_Data_folder/duplicates/ridership_headline.csv | Duplicate of a kept file |
| raw/_flagged_not_useful/from_Data_folder/duplicates/ridership_ktmb_daily.csv | Duplicate of a kept file |
| raw/_flagged_not_useful/from_Data_folder/not_relevant_to_study_area/NDP542_D3_ridership_ktmb_daily.csv | National totals, no station breakdown |
| raw/_flagged_not_useful/from_Data_folder/not_relevant_to_study_area/gtfs_rapid_bus_mrtfeeder.zip | No stops inside the study area |
| raw/_flagged_not_useful/from_OneDrive_Downloads/DBKL_Masterplan_BROKEN_html_page_not_pdf.html | Broken download, not data |
| raw/_flagged_not_useful/from_OneDrive_Downloads/UN_SDG_11-2-1_metadata_DUPLICATE.pdf | Duplicate of a kept file |
| raw/_flagged_not_useful/gtfs_rapid_bus_mrtfeeder.zip | No stops inside the study area |

## Other data files

- `entrance_register.csv`, `destination_register.csv`, `station_crosswalk.csv`: filled from OSM and the ridership station codes, not verified on site.
- `_superseded_templates/`: the original blank templates.

## Not available as open data

- Small-area population for Brickfields. The report uses OSM buildings as the denominator.
- Lift and escalator status by individual asset.
- KLIA Ekspres and KLIA Transit station ridership.
