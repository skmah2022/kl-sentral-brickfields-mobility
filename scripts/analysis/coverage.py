import json, math, pickle, zipfile, numpy as np, pandas as pd, networkx as nx
from shapely.geometry import Polygon, Point
G,S,P=pickle.load(open('outputs/tables/graphs.pkl','rb'))
LAT0=3.1340; KX=111320*math.cos(math.radians(LAT0)); KY=110574
def xy(lat,lon): return ((lon-101.6865)*KX, (lat-LAT0)*KY)
nid=list(G.nodes); nxy=np.array([G.nodes[n]['xy'] for n in nid])
def snap(lat,lon):
    p=np.array(xy(lat,lon)); d=np.hypot(*(nxy-p).T); i=d.argmin(); return nid[i], d[i]
E=json.load(open('data/raw/D6/kl_sentral_brickfields_osm_overpass.json'))['elements']
C=Point(xy(*P['KJ15 KL Sentral (LRT/KTM/ERL concourse)'])); A=C.buffer(1000)
B=[]
for e in E:
    if e['type']=='way' and 'building' in e.get('tags',{}) and 'geometry' in e and len(e['geometry'])>=4:
        poly=Polygon([xy(q['lat'],q['lon']) for q in e['geometry']])
        if not poly.is_valid or poly.area<20: continue
        c=poly.centroid
        if A.contains(c):
            lvl=e['tags'].get('building:levels'); B.append(dict(id=e['id'],area=poly.area,lat=c.y/KY+LAT0,lon=c.x/KX+101.6865,levels=float(lvl) if lvl and lvl.replace('.','').isdigit() else np.nan,btype=e['tags'].get('building')))
B=pd.DataFrame(B); print('buildings in 1 km radius',len(B),'footprint ha',round(B.area.sum()/1e4,1),'levels tagged %',round(B.levels.notna().mean()*100,1))
# rail entrances (OSM) and station nodes
rail={k:v for k,v in {'KJ15 East':(3.1347881,101.6871271),'KJ15 North':(3.1348908,101.6860718),'KJ15 West':(3.133832,101.6855317),'KJ15 main':(3.1341106,101.6865153),'KG15 A':(3.1369804,101.6879474),'KG15 B':(3.1373368,101.6877014),'MR1 A':(3.1328157,101.6878032),'MR1 C':(3.1328275,101.6877622),'MR2 A':(3.1315206,101.6909066),'KJ16':(3.1273609,101.6787626),'KA02 Kuala Lumpur':(3.1394769,101.6932905),'KJ14/KG16 Pasar Seni':(3.1424,101.6955)}.items()}
# bus stops from GTFS with weekday AM peak frequency
Z=zipfile.ZipFile('data/raw/D5/gtfs_rapid_bus_kl.zip'); rd=lambda n: pd.read_csv(Z.open(n),dtype=str)
st=rd('stops.txt'); tr=rd('trips.txt'); fq=rd('frequencies.txt'); stt=rd('stop_times.txt')
st[['lat','lon']]=st[['stop_lat','stop_lon']].astype(float)
st=st[st.apply(lambda r: A.buffer(600).contains(Point(xy(r.lat,r.lon))),axis=1)]
f=fq.merge(tr[['trip_id','route_id','service_id']],on='trip_id'); f=f[f.service_id=='weekday']
def secs(t): h,m,s=map(int,t.split(':')); return h*3600+m*60+s
f['s']=f.start_time.map(secs); f['e']=f.end_time.map(secs); f['h']=f.headway_secs.astype(int)
# buses between 07:00-09:00 per trip pattern
f['n_am']=f.apply(lambda r: max(0,(min(r.e,9*3600)-max(r.s,7*3600)))/r.h,axis=1)
tp=f.groupby('trip_id').agg(n_am=('n_am','sum'),route=('route_id','first')).reset_index()
x=stt[stt.stop_id.isin(st.stop_id)].merge(tp,on='trip_id')
fr=x.groupby('stop_id').agg(buses_am2h=('n_am','sum'),routes=('route','nunique')).reset_index().merge(st[['stop_id','stop_name','lat','lon']],on='stop_id')
fr['buses_per_hr_am']=(fr.buses_am2h/2).round(1)
print(fr.sort_values('buses_per_hr_am',ascending=False)[['stop_name','routes','buses_per_hr_am']].to_string())
fr.to_csv('outputs/tables/bus_stop_frequency.csv',index=False)
def ms_dist(points,cut):
    srcs=set(); 
    for la,lo in points: srcs.add(snap(la,lo)[0])
    return nx.multi_source_dijkstra_path_length(G,srcs,cutoff=cut,weight='length')
B['snap']=[snap(a,b) for a,b in zip(B.lat,B.lon)]
def cover(dist,thr):
    ok=[ (s[0] in dist and dist[s[0]]+s[1]<=thr) for s in B.snap]; return np.array(ok)
res=[]
dr=ms_dist(rail.values(),1200)
for thr in (400,500,800,1000): m=cover(dr,thr); res.append(('rail entrance',thr,round(m.mean()*100,1),round(B.area[m].sum()/B.area.sum()*100,1)))
anybus=fr[fr.buses_per_hr_am>0]; freq=fr[fr.buses_per_hr_am>=6]
for lab,s in (('any scheduled bus stop',anybus),('frequent bus stop (>=6/hr AM)',freq)):
    db=ms_dist(zip(s.lat,s.lon),600)
    for thr in (400,500): m=cover(db,thr); res.append((lab,thr,round(m.mean()*100,1),round(B.area[m].sum()/B.area.sum()*100,1)))
# SDG combined: 500m bus OR 1km rail
db=ms_dist(zip(anybus.lat,anybus.lon),600); m=cover(db,500)|cover(dr,1000); res.append(('SDG 11.2.1 rule (500 m bus OR 1 km rail)','-',round(m.mean()*100,1),round(B.area[m].sum()/B.area.sum()*100,1)))
R=pd.DataFrame(res,columns=['facility','network_threshold_m','pct_buildings','pct_footprint_area']); print(R.to_string()); R.to_csv('outputs/tables/coverage_indicator.csv',index=False)
# euclid vs network gap at 400m rail
eu=np.array([min(math.dist(xy(a,b),xy(*p)) for p in rail.values())<=400 for a,b in zip(B.lat,B.lon)])
print('Euclidean 400m rail buildings %',round(eu.mean()*100,1),'network',R.iloc[0].pct_buildings)
B.drop(columns='snap').to_csv('outputs/tables/buildings_1km.csv',index=False)
