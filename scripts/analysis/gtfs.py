import pandas as pd, zipfile, io, os, numpy as np
BB=(3.1230,101.6780,3.1420,101.6990)
def load(z):
    Z=zipfile.ZipFile(z); return {n.replace('.txt',''):pd.read_csv(Z.open(n),dtype=str) for n in Z.namelist() if n.endswith('.txt') and not n.startswith('__MACOSX')}
for f in ['gtfs_rapid_rail_kl','gtfs_rapid_bus_kl','gtfs_rapid_bus_mrtfeeder','gtfs_ktmb']:
    p=f'data/raw/D5/{f}.zip'
    if not os.path.exists(p): print('skipped (flagged, not in repo):',f); continue
    g=load(p); print(f, list(g), {k:len(v) for k,v in g.items()})
    s=g['stops']; s['lat']=s.stop_lat.astype(float); s['lon']=s.stop_lon.astype(float)
    inb=s[(s.lat.between(BB[0],BB[2]))&(s.lon.between(BB[1],BB[3]))]
    print(inb[['stop_id','stop_name','lat','lon']].head(40).to_string())
    if 'calendar' in g: print(g['calendar'].head(3).to_string())
