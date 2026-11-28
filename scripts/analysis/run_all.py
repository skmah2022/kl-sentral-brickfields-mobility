"""Re-run every calculation behind the report, from the repository root.

    python scripts/analysis/run_all.py

Order matters: network.py builds the walk graph that coverage.py and
basemap.py reuse. Outputs are written to outputs/tables/ and
outputs/figures/ so they can be compared with the committed copies.
"""
import os, runpy, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
STEPS = ["ridership.py", "komuter.py", "gtfs.py", "network.py", "coverage.py", "basemap.py"]
only = sys.argv[1:]
for s in STEPS:
    if only and s not in only:
        continue
    t = time.time()
    print(f"\n===== {s} =====", flush=True)
    runpy.run_path(os.path.join("scripts", "analysis", s), run_name="__main__")
    print(f"----- {s} done in {time.time()-t:.1f}s", flush=True)
