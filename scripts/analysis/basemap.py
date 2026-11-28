import json, math, pickle, numpy as np, pandas as pd, networkx as nx, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from shapely.geometry import Polygon
G,S,P=pickle.load(open('outputs/tables/graphs.pkl','rb'))
LAT0=3.1340; KX=111320*math.cos(math.radians(LAT0)); KY=110574
def xy(lat,lon): return ((lon-101.6865)*KX, (lat-LAT0)*KY)
E1=json.load(open('data/raw/D6/kl_sentral_brickfields_osm_overpass.json'))['elements']
E=json.load(open('data/raw/D6/kl_sentral_brickfields_osm_20261128.json'))['elements']
fig,ax=plt.subplots(figsize=(11,11),dpi=170); ax.set_facecolor('#fafaf8')
# landuse green
for e in E1:
    t=e.get('tags',{})
    if e['type']=='way' and 'geometry' in e and (t.get('leisure') in ('park','garden') or t.get('landuse') in ('grass','recreation_ground') or t.get('natural')=='wood'):
        pts=[xy(q['lat'],q['lon']) for q in e['geometry']]
        if len(pts)>3: ax.add_patch(plt.Polygon(pts,fc='#dcebd5',ec='none',zorder=0))
for e in E1:
    if e['type']=='way' and 'building' in e.get('tags',{}) and 'geometry' in e:
        pts=[xy(q['lat'],q['lon']) for q in e['geometry']]
        if len(pts)>3: ax.add_patch(plt.Polygon(pts,fc='#d9d6d0',ec='#c7c3bc',lw=0.3,zorder=1))
sty={'primary':(2.2,'#ffffff','#b9b2a6'),'secondary':(1.8,'#ffffff','#b9b2a6'),'trunk':(2.6,'#f6e3c8','#c9a97a'),'tertiary':(1.4,'#ffffff','#c2bcb2'),'primary_link':(1.2,'#ffffff','#c2bcb2'),'secondary_link':(1.2,'#ffffff','#c2bcb2'),'trunk_link':(1.4,'#f6e3c8','#c9a97a'),'residential':(1.0,'#ffffff','#cfc9bf'),'unclassified':(1.0,'#ffffff','#cfc9bf'),'service':(0.6,'#ffffff','#d6d1c8')}
for e in E:
    t=e.get('tags',{})
    if e['type']!='way' or 'geometry' not in e: continue
    p=np.array([xy(q['lat'],q['lon']) for q in e['geometry']])
    h=t.get('highway')
    if h in sty:
        w,c,ec=sty[h]; ax.plot(p[:,0],p[:,1],color=ec,lw=w+1.0,zorder=2,solid_capstyle='round'); ax.plot(p[:,0],p[:,1],color=c,lw=w,zorder=3,solid_capstyle='round')
    elif h in ('footway','path','pedestrian','corridor','steps'):
        ax.plot(p[:,0],p[:,1],color='#7a8794',lw=0.5,zorder=4,ls=(0,(2,1)) if h=='steps' else '-')
    if t.get('railway') in ('rail','monorail','light_rail','subway') and t.get('service') is None:
        col={'monorail':'#7bb661','light_rail':'#d4145a','subway':'#0e7c3a','rail':'#444'}.get(t['railway'],'#444')
        ls='--' if t.get('tunnel')=='yes' or t.get('layer','0').startswith('-') else '-'
        ax.plot(p[:,0],p[:,1],color=col,lw=2.0,zorder=5,ls=ls,alpha=0.9)
# 400m network catchment from rail entrances (buildings covered)
B=pd.read_csv('outputs/tables/buildings_1km.csv')
C=xy(*P['KJ15 KL Sentral (LRT/KTM/ERL concourse)'])
for r,ls,lab in ((400,':','400 m straight-line'),(1000,'-','1 km study boundary')):
    ax.add_patch(Circle(C,r,fill=False,ec='#333',lw=1.1,ls=ls,zorder=6))
    ax.text(C[0]-r*0.71-10,(C[1]-r*0.71-10) if r==400 else (C[1]+r*0.71+10),lab,va=('top' if r==400 else 'bottom'),fontsize=8.5,color='#333',zorder=9,ha='right',bbox=dict(fc='white',ec='none',alpha=0.85,pad=1))
# corridors
paths=json.load(open('outputs/tables/corridor_paths.json'))
cc=['#1f5fbf','#1f5fbf','#e07b00','#e07b00','#e07b00','#e07b00']
labs=['C1','C2','C3','C4','C5','C6']
for (k,v),c,l in zip(paths.items(),cc,labs):
    p=np.array([xy(a,b) for a,b in v]); ax.plot(p[:,0],p[:,1],color=c,lw=3.2,alpha=0.85,zorder=7,solid_capstyle='round')
    m=p[len(p)//2] if l not in ('C4','C5') else p[int(len(p)*(0.75 if l=='C4' else 0.35))]; dx,dy={'C4':(18,-30),'C5':(-60,-40)}.get(l,(12,6)); ax.text(m[0]+dx,m[1]+dy,l,fontsize=9,fontweight='bold',color=c,zorder=10,bbox=dict(fc='white',ec='none',alpha=0.8,pad=1))
st={'KJ15 KL Sentral\n(LRT, KTM, ERL)':(3.1341106,101.6865153),'KG15 Muzium Negara\n(MRT)':(3.1371,101.6878),'MR1 KL Sentral\n(Monorail)':(3.1328,101.68785),'MR2 Tun Sambanthan\n(Monorail)':(3.13152,101.69091),'KJ16 Bank Rakyat\nBangsar (LRT)':(3.12736,101.67876)}
off={'KJ15 KL Sentral\n(LRT, KTM, ERL)':(-260,40),'KG15 Muzium Negara\n(MRT)':(-60,110),'MR1 KL Sentral\n(Monorail)':(60,-170),'MR2 Tun Sambanthan\n(Monorail)':(70,40),'KJ16 Bank Rakyat\nBangsar (LRT)':(20,-90)}
for n,(la,lo) in st.items():
    x,y=xy(la,lo); ax.scatter([x],[y],s=130,c='white',edgecolors='#111',linewidths=2,zorder=11,marker='o')
    dx,dy=off[n]; ax.annotate(n,(x,y),(x+dx,y+dy),fontsize=8.5,fontweight='bold',zorder=12,arrowprops=dict(arrowstyle='-',color='#111',lw=0.7),bbox=dict(fc='white',ec='#111',lw=0.6,pad=2))
dest={'Little India':(3.1290537,101.6840403),'Malaysian Assoc.\nfor the Blind':(3.1321371,101.6909148),'SMK La Salle':(3.1269758,101.6831243),'NU Sentral':(3.1325,101.6872)}
doff={'Little India':(-230,-60),'Malaysian Assoc.\nfor the Blind':(110,-110),'SMK La Salle':(-200,-80),'NU Sentral':(-250,-110)}
for n,(la,lo) in dest.items():
    x,y=xy(la,lo); ax.scatter([x],[y],s=60,c='#e07b00',marker='D',edgecolors='white',zorder=11)
    dx,dy=doff[n]; ax.annotate(n,(x,y),(x+dx,y+dy),fontsize=8.5,color='#7a3e00',zorder=12,arrowprops=dict(arrowstyle='-',color='#7a3e00',lw=0.6),bbox=dict(fc='#fff4e6',ec='#e07b00',lw=0.6,pad=2))
# challenge callouts
notes=[((-900,-60),'Severance: rail corridor\ncuts the precinct in two'),((560,520),'Heritage and green edge\n(Muzium Negara, Perdana)'),((420,-620),'Brickfields corridor:\nnarrow footways, street trade,\nlong blocks between crossings')]
for (x,y),t in notes: ax.text(x,y,t,fontsize=8.5,style='italic',color='#5b1a1a',zorder=12,bbox=dict(fc='#fdecec',ec='#c0392b',lw=0.6,pad=3))
ax.set_xlim(-1080,1080); ax.set_ylim(-1080,1080); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
# north arrow + scale
ax.annotate('N',xy=(980,1000),xytext=(980,900),ha='center',fontsize=12,fontweight='bold',arrowprops=dict(arrowstyle='-|>',color='#111',lw=1.5))
ax.plot([-1020,-520],[-1030,-1030],color='#111',lw=3); ax.text(-770,-1010,'500 m',ha='center',fontsize=9)
from matplotlib.lines import Line2D
h=[Line2D([],[],color='#d4145a',lw=2,label='LRT Kelana Jaya'),Line2D([],[],color='#7bb661',lw=2,label='KL Monorail'),Line2D([],[],color='#0e7c3a',lw=2,ls='--',label='MRT Kajang (tunnel)'),Line2D([],[],color='#444',lw=2,label='KTM / ERL'),Line2D([],[],color='#7a8794',lw=0.8,label='Mapped footway / corridor'),Line2D([],[],color='#1f5fbf',lw=3,label='Interchange corridors C1, C2'),Line2D([],[],color='#e07b00',lw=3,label='Neighbourhood corridors C3 to C6'),Line2D([],[],marker='o',ls='',mfc='white',mec='#111',label='Rail station'),Line2D([],[],marker='D',ls='',color='#e07b00',label='Key destination')]
ax.legend(handles=h,loc='lower right',fontsize=8,framealpha=0.95)
ax.set_title('Figure 1. KL Sentral-Brickfields study area, transport network and test corridors',fontsize=12,loc='left')
fig.text(0.02,0.01,'Data: OpenStreetMap contributors (ODbL), Overpass extract 28 Nov 2026 and 15 Jul 2026. Corridors are shortest network paths computed by the authors.',fontsize=7.5,color='#555')
plt.tight_layout(rect=(0,0.025,1,1)); plt.savefig('outputs/figures/fig1_basemap.png',dpi=170); print('ok')
