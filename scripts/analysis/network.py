import json, math, collections, networkx as nx, pandas as pd, numpy as np
from shapely.geometry import LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union
LAT0=3.1340; KX=111320*math.cos(math.radians(LAT0)); KY=110574
def xy(lat,lon): return ((lon-101.6865)*KX, (lat-LAT0)*KY)
E=json.load(open('data/raw/D6/kl_sentral_brickfields_osm_20261128.json'))['elements']
nodes={e['id']:e for e in E if e['type']=='node'}
ways=[e for e in E if e['type']=='way' and 'highway' in e.get('tags',{})]
EXC={'motorway','motorway_link','trunk','trunk_link','construction','proposed','platform','raceway','bus_guideway','track'}
G=nx.Graph(); stepless=nx.Graph(); meta=[]
def ok(t):
    h=t['highway']
    if t.get('foot') in ('no',) or t.get('access') in ('private','no') and t.get('foot') not in ('yes','designated'): return False
    if h in EXC and not (t.get('foot') in ('yes','designated') or t.get('sidewalk') in ('both','left','right','separate')): return False
    if h=='service' and t.get('service') in ('parking_aisle','drive-through'): return True
    return True
for w in ways:
    t=w['tags']
    if not ok(t): continue
    g=w['geometry']; ids=w['nodes']
    for i in range(len(ids)-1):
        a=xy(g[i]['lat'],g[i]['lon']); b=xy(g[i+1]['lat'],g[i+1]['lon']); L=math.dist(a,b)
        attrs=dict(length=L,hw=t['highway'],wid=w['id'],wheelchair=t.get('wheelchair'),sidewalk=t.get('sidewalk'),covered=t.get('covered'),indoor=t.get('indoor'),layer=t.get('layer'),name=t.get('name'))
        G.add_edge(ids[i],ids[i+1],**attrs)
        if t['highway']!='steps' and t.get('wheelchair')!='no': stepless.add_edge(ids[i],ids[i+1],**attrs)
        for k,(la,lo) in ((ids[i],(g[i]['lat'],g[i]['lon'])),(ids[i+1],(g[i+1]['lat'],g[i+1]['lon']))):
            G.nodes[k]['xy']=xy(la,lo); G.nodes[k]['ll']=(la,lo)
            if k in stepless: stepless.nodes[k]['xy']=xy(la,lo)
# keep largest component
cc=max(nx.connected_components(G),key=len); print('nodes',G.number_of_nodes(),'largest comp share',round(len(cc)/G.number_of_nodes(),3), 'n components',nx.number_connected_components(G))
G=G.subgraph(cc).copy(); S=stepless.subgraph(max(nx.connected_components(stepless),key=len)).copy()
nxy=np.array([G.nodes[n]['xy'] for n in G]); nid=list(G.nodes)
sxy=np.array([S.nodes[n]['xy'] for n in S]); sid=list(S.nodes)
def snap(lat,lon,ids=nid,arr=nxy):
    p=np.array(xy(lat,lon)); d=np.hypot(*(arr-p).T); i=d.argmin(); return ids[i], d[i]
P={'KJ15 KL Sentral (LRT/KTM/ERL concourse)':(3.1341106,101.6865153),
   'KJ15 East Entrance':(3.1347881,101.6871271),
   'KG15 Muzium Negara MRT Entrance A':(3.1369804,101.6879474),
   'MR1 KL Sentral Monorail Entrance A':(3.1328157,101.6878032),
   'MR2 Tun Sambanthan Monorail Entrance A':(3.1315206,101.6909066),
   'Little India (Jalan Tun Sambanthan)':(3.1290537,101.6840403),
   'Malaysian Association for the Blind':(3.1321371,101.6909148),
   'SMK La Salle Brickfields':(3.1269758,101.6831243),
   'Methodist College KL':(3.1304258,101.6896349)}
cor=[('C1 LRT/KTM concourse -> MRT Muzium Negara','KJ15 East Entrance','KG15 Muzium Negara MRT Entrance A'),
     ('C2 LRT/KTM concourse -> Monorail KL Sentral','KJ15 KL Sentral (LRT/KTM/ERL concourse)','MR1 KL Sentral Monorail Entrance A'),
     ('C3 KL Sentral -> Little India (Jln Tun Sambanthan)','KJ15 KL Sentral (LRT/KTM/ERL concourse)','Little India (Jalan Tun Sambanthan)'),
     ('C4 KL Sentral -> Malaysian Assoc. for the Blind','KJ15 KL Sentral (LRT/KTM/ERL concourse)','Malaysian Association for the Blind'),
     ('C5 Monorail Tun Sambanthan -> KL Sentral','MR2 Tun Sambanthan Monorail Entrance A','KJ15 KL Sentral (LRT/KTM/ERL concourse)'),
     ('C6 KL Sentral -> SMK La Salle (school)','KJ15 KL Sentral (LRT/KTM/ERL concourse)','SMK La Salle Brickfields')]
rows=[]; paths={}
for name,a,b in cor:
    (la,lo),(lb,lob)=P[a],P[b]
    eu=math.dist(xy(la,lo),xy(lb,lob))
    na,da=snap(la,lo); nb,db=snap(lb,lob)
    p=nx.shortest_path(G,na,nb,weight='length'); L=sum(G[u][v]['length'] for u,v in zip(p,p[1:]))+da+db
    ed=[G[u][v] for u,v in zip(p,p[1:])]
    steps=sum(1 for e in ed if e['hw']=='steps'); steps_m=sum(e['length'] for e in ed if e['hw']=='steps')
    crossings=sum(1 for n in p if nodes.get(n,{}).get('tags',{}).get('highway')=='crossing')
    sig=sum(1 for n in p if nodes.get(n,{}).get('tags',{}).get('crossing') in ('traffic_signals',) or nodes.get(n,{}).get('tags',{}).get('highway')=='traffic_signals')
    road=sum(e['length'] for e in ed if e['hw'] in ('primary','secondary','tertiary','primary_link','secondary_link','tertiary_link','unclassified','residential','service'))
    cov=sum(e['length'] for e in ed if e['covered']=='yes' or e['indoor']=='yes' or e['hw']=='corridor' or (e['layer'] or '0').startswith('-'))
    # step-free
    sa,dsa=snap(la,lo,sid,sxy); sb,dsb=snap(lb,lob,sid,sxy)
    try:
        ps=nx.shortest_path(S,sa,sb,weight='length'); Ls=sum(S[u][v]['length'] for u,v in zip(ps,ps[1:]))+dsa+dsb
    except nx.NetworkXNoPath: Ls=np.nan
    wc_known=sum(e['length'] for e in ed if e['wheelchair'] in ('yes','limited','no'))
    rows.append(dict(corridor=name,euclid_m=round(eu),network_m=round(L),directness=round(L/eu,2),stepfree_m=round(Ls) if Ls==Ls else None,stepfree_detour_pct=round((Ls/L-1)*100) if Ls==Ls else None,
        steps_segments=steps,crossing_nodes=crossings,signalised=sig,road_carriageway_share_pct=round(road/L*100),covered_or_indoor_pct=round(cov/L*100),wheelchair_tag_known_pct=round(wc_known/L*100),
        walk_min_4p8=round(L/80,1),walk_min_3p0=round(L/50,1)))
    paths[name]=[G.nodes[n]['ll'] for n in p]
R=pd.DataFrame(rows); print(R.to_string()); R.to_csv('outputs/tables/corridor_results.csv',index=False); json.dump(paths,open('outputs/tables/corridor_paths.json','w'))
json.dump({k:v for k,v in P.items()},open('outputs/tables/points.json','w'))
# ---- precinct-level metrics within 800 m radius of KL Sentral
C=Point(xy(*P['KJ15 KL Sentral (LRT/KTM/ERL concourse)'])); R800=C.buffer(800); R1k=C.buffer(1000)
deg=dict(G.degree()); inter=[n for n in G if deg[n]>=3 and R800.contains(Point(G.nodes[n]['xy']))]
# collapse intersections within 15 m
pts=np.array([G.nodes[n]['xy'] for n in inter]); keep=[]
for p in pts:
    if all(math.dist(p,q)>15 for q in keep): keep.append(p)
print('intersections (deg>=3, merged 15m) in 800m radius:',len(keep),'per km2',round(len(keep)/(math.pi*0.8**2),1))
# ped shed ratio
src,_=snap(*P['KJ15 KL Sentral (LRT/KTM/ERL concourse)'])
for r in (400,800):
    dist=nx.single_source_dijkstra_path_length(G,src,cutoff=r,weight='length')
    segs=[LineString([G.nodes[u]['xy'],G.nodes[v]['xy']]) for u,v in G.edges() if u in dist and v in dist]
    area=unary_union(segs).buffer(50).intersection(C.buffer(r)).area
    print('ped shed',r,'reach area/circle',round(area/(math.pi*r*r),2))
# crossings on major roads
maj={'primary','secondary','primary_link','secondary_link','trunk','trunk_link','tertiary'}
majlen=0
for w in ways:
    if w['tags']['highway'] in maj:
        g=w['geometry']; L=LineString([xy(q['lat'],q['lon']) for q in g])
        majlen+=L.intersection(R800).length
cr=[n for n in nodes.values() if n.get('tags',{}).get('highway')=='crossing' and R800.contains(Point(xy(n['lat'],n['lon'])))]
sigc=[n for n in cr if n['tags'].get('crossing') in ('traffic_signals',) or n['tags'].get('crossing_ref')=='pelican']
print('major road km in 800m',round(majlen/1000,2),'crossing nodes',len(cr),'signalised',len(sigc),'m of major road per crossing',round(majlen/max(len(cr),1)))
# attribute completeness
fw=[(d['length'],d) for u,v,d in G.edges(data=True) if d['hw'] in ('footway','path','pedestrian','corridor','steps')]
tot=sum(l for l,_ in fw); print('ped-only links km',round(tot/1000,2),'wheelchair tagged %',round(sum(l for l,d in fw if d['wheelchair'])/tot*100,1),'covered tagged %',round(sum(l for l,d in fw if d['covered'] in ('yes',))/tot*100,1))
rd=[(d['length'],d) for u,v,d in G.edges(data=True) if d['hw'] in ('primary','secondary','tertiary','residential','unclassified')]
tr=sum(l for l,_ in rd); print('road km',round(tr/1000,2),'sidewalk tagged %',round(sum(l for l,d in rd if d['sidewalk'])/tr*100,1))
print('steps ways',sum(1 for w in ways if w['tags']['highway']=='steps'),'elevator nodes',sum(1 for n in nodes.values() if n.get('tags',{}).get('highway')=='elevator'))
import pickle; pickle.dump((G,S,P),open('outputs/tables/graphs.pkl','wb'))
