# Group 3 (Topic 3) - task division, timeline and workflow

**Topic:** First-and-Last-Mile Active Mobility and Multimodal Integration in
the KL Sentral - Brickfields Transit Hub
**Team:** He Yijia - Mah Siew Kien - Feng Zhicheng - Zhang Zewen
**Report due:** Sunday 20 December 2026, 11:59 PM (e-Learn) | **Presentation:** Saturday 9 January 2027
**Marks:** Report 30% + Presentation 10% = 40% of coursework

This plan assumes the background research is already done - `docs/research_protocol.pdf`
in this repo is a 13-page secondary-research protocol covering the literature,
policy context, data sources (D1-D8) and analysis method. What's left is
(a) running the data pipeline in `scripts/` against the real downloads and
(b) turning the results into the four report sections the Project Brief asks for.

## 1. Section ownership (swap names freely - the point is one clear owner per section)

| Section (Project Brief) | Target length | Suggested owner | Depends on repo output |
|---|---|---|---|
| **1. Site Profile & Urban Ecological Diagnostic** - annotated base map + 2 sustainability challenges | ~1,000 words | He Yijia | `outputs/figures/connectivity_map.html`, entrance/destination registers |
| **2. Secondary Indicator Snapshot & Benchmarking** - 2-3 indicators vs MURNInets 2.0 / SDG 11 | ~1,100 words | Mah Siew Kien | `data/processed/corridor_results.csv`, `station_daily_summary.csv`, `outputs/figures/corridor_directness.png` |
| **3. Global Case Study & Lessons for Malaysia** - 1 precedent + 3 transferable lessons | ~1,100 words | Feng Zhicheng | Mostly independent literature work - see candidate precedents below |
| **4. Proposed Local Improvement Actions & Implementation** - 3 actions + phased matrix | ~1,600 words | Zhang Zewen | `corridor_results.csv`, the draft intervention table already in `research_protocol.pdf` Section 10 |

The owner **drafts and is accountable for word count and evidence quality**
in their section, but every member reviews every section before the merge
(Week 7) - this is a 4-person report, not four solo reports stapled together.

**Section 2 owner is also the repo/data lead** by default, since the
quantitative indicators are the direct output of the pipeline - but
downloading and running scripts is not a one-person job (see Week 1-2
below): split the eight sources across all four people so no one is
blocked waiting on someone else's download.

Candidate precedents for Section 3 (pick one, don't try to cover several):
Tokyo's station-integrated pedestrian decks, Hong Kong's MTR footbridge/mall
network, Singapore's "Walk2Ride" first/last-mile programme, or Seoul's
barrier-free subway retrofit. Each gives transferable lessons on signage,
level-change design, and inter-agency coordination that map directly onto
Section 4's actions.

## 2. Data source assignment (so nobody waits on nobody)

| Who | Downloads | Notes |
|---|---|---|
| He Yijia | D6 (OSM/Overpass export), D7 (APAD/KTMB/MRT Corp maps) | Needed first - everything spatial depends on it |
| Mah Siew Kien | D1-D4 (ridership CSVs/Parquet), repo/pipeline maintenance | Runs scripts 01-02, fixes `CONFIG` once real columns are seen |
| Feng Zhicheng | Literature for Section 3 (not in `scripts/`) | Can start immediately, no dependency on the pipeline |
| Zhang Zewen | D5 (GTFS feeds), D8 (DBKL/NTP/UN-Habitat PDFs) | Runs script 03; D8 feeds the policy framing in Sections 1 and 4 |

Full URLs are in `docs/download_checklist.md`. Whoever downloads a file logs
it by running `python scripts/01_build_manifest.py` afterwards - that's the
whole "I did this" signal for the rest of the team, no separate status
update needed.

## 3. Timeline (17 Oct 2026 -> 9 Jan 2027)

Pick one fixed weekly slot now (Saturdays work well given the course's own
schedule) for a 30-45 min stand-up, plus a group chat for anything async.
GitHub issues/PRs double as the written record of who did what, which is
useful if marks are ever queried individually.

| Week | Dates | Goal |
|---|---|---|
| 1 | 17-23 Oct | Kickoff: confirm section/data assignments above (or your own version), create the shared GitHub repo from this scaffold, each person starts their assigned download |
| 2 | 24-30 Oct | All of D1-D8 downloaded and logged in the manifest; `01_build_manifest.py` and `02_process_ridership.py inspect` run; CONFIG fixed to match real columns |
| 3 | 31 Oct-6 Nov | Run `03_process_gtfs.py` and `04_build_pedestrian_network.py` (from a laptop with normal internet - Overpass is blocked on restricted networks); first real `corridor_results.csv` |
| 4 | 7-13 Nov | Section 2 (indicators + MURNInets/SDG benchmarking) and Section 4 (intervention matrix) first drafts, built on real repo output; Section 3 literature draft; Section 1 map + 2 challenges draft |
| 5 | 14-20 Nov | **Group review #1** - everyone reads everyone's draft against the source data, flags unsupported claims |
| 6 | 21-27 Nov | Revise drafts; build the physical-intervention diagram (Section 4 requires one); finalise figures from `05_visualize.py` |
| 7 | 28 Nov-4 Dec | Merge all four sections into one document; whole-report word count pass (4,500-5,000 total); reference list consolidated |
| 8 | 5-11 Dec | **Group review #2** - full read-through for consistency of evidence classes (documented / calculated / scenario / proposal - see protocol Section 6.1), proofreading |
| 9 | 12-18 Dec | Buffer for last fixes; export to the submission format; confirm e-Learn upload works before the deadline |
| - | **20 Dec, 11:59 PM** | **Submit written report** |
| 10 | 21 Dec-3 Jan | Build the slide deck (8-10 slides max) straight from the finished report - don't start from scratch |
| 11 | 4-8 Jan | Full run-through with a timer (10 min talk + 5 min Q&A), assign each person ~2.5 min and a clear handover line between speakers |
| - | **9 Jan** | **Group presentation** - all four members must present |

## 4. Where the writing happens vs. where the code happens

- **Code and data** (this repo): GitHub. One branch per person, pull
  request into `main`, at least one other teammate approves before merging.
  Never commit anything under `data/raw/` (see `.gitignore` - it's there on
  purpose, those files carry licence terms that don't allow casual
  redistribution).
- **The report itself**: a shared Google Doc or Word document works better
  than Markdown-in-GitHub for a document four people are editing prose in
  and that ultimately needs submitting as a single file via e-Learn. Paste
  in figures exported from `outputs/figures/` and tables from
  `outputs/tables/` rather than re-typing numbers - that way a corrected
  script output flows through to the report without manual re-entry.
- **The slide deck**: build it last, after the report is stable, so the
  deck summarises settled findings instead of drifting from them.

## 5. Before calling a section "done"

- Every number in the section traces to a row in `data/processed/` or a
  cited source - not a remembered figure.
- Every claim is labelled, at least in your own head, as one of the four
  evidence classes from the protocol (documented finding / calculated
  result / scenario assumption / proposal) - a proposed action must never
  read as an existing defect.
- Figures carry units, dates and source IDs (D1-D8), per the protocol's
  own requirement for every visual.
- Section word count is within ~10% of its target, and the owner has
  actually opened and skimmed the `outputs/figures/*` their section uses.
