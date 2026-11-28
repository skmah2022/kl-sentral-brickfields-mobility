import pandas as pd, numpy as np
d=pd.concat([pd.read_parquet('data/raw/D1/rapidrail_2025_daily.parquet'),pd.read_parquet('data/raw/D1/rapidrail_2026_daily.parquet')])
ent=d[d.destination.str.startswith('A0')&~d.origin.str.startswith('A0')].rename(columns={'origin':'st'})[['st','date','ridership']]
ext=d[d.origin.str.startswith('A0')&~d.destination.str.startswith('A0')].rename(columns={'destination':'st'})[['st','date','ridership']]
# baseline: 12 complete months Nov 2025 - Oct 2026
B0,B1='2025-11-01','2026-10-31'
eb=ent[(ent.date>=B0)&(ent.date<=B1)]; xb=ext[(ext.date>=B0)&(ext.date<=B1)]
ndays=eb.date.nunique(); print('baseline days',ndays)
avg=(eb.groupby('st').ridership.sum()/ndays).rename('entries').to_frame().join((xb.groupby('st').ridership.sum()/ndays).rename('exits'))
avg['total']=avg.entries+avg.exits; avg=avg.sort_values('entries',ascending=False); avg['rank']=range(1,len(avg)+1)
print(avg.head(12).round(0)); 
study=['KJ15: KL Sentral','MR01: KL Sentral','MR02: Tun Sambanthan','KG15: Muzium Negara','KJ16: Bank Rakyat Bangsar','KJ14: Pasar Seni','KG16: Pasar Seni']
print(avg.loc[[s for s in study if s in avg.index]].round(0))
tot=avg.entries.sum(); print('network avg daily entries',round(tot)); 
print('share study 4', (avg.loc[study[:4]].entries.sum()/tot*100).round(2))
avg.round(1).to_csv('outputs/tables/station_avg_daily_baseline.csv')
# weekday/weekend
eb=eb.copy(); eb['wk']=np.where(eb.date.dt.dayofweek<5,'weekday','weekend')
ww=eb[eb.st.isin(study[:4])].groupby(['st','wk']).ridership.mean().unstack().round(0); ww['ratio']=(ww.weekend/ww.weekday).round(2); print(ww); ww.to_csv('outputs/tables/weekday_weekend.csv')
# monthly
m=ent[ent.st.isin(study[:4])].copy(); m['month']=m.date.dt.to_period('M')
mm=m.groupby(['month','st']).ridership.mean().unstack().round(0); print(mm); mm.to_csv('outputs/tables/monthly_avg_entries.csv')
# yoy Jan-Oct
for y in [2025,2026]:
    s=ent[(ent.date.dt.year==y)&(ent.date.dt.month<=10)&ent.st.isin(study[:4])].groupby('st').ridership.mean()
    print(y, s.round(0).to_dict())
# top destinations from KJ15 and MR02
od=d[(d.date>=B0)&(d.date<=B1)&~d.origin.str.startswith('A0')&~d.destination.str.startswith('A0')]
for s in ['KJ15: KL Sentral','MR02: Tun Sambanthan','KG15: Muzium Negara']:
    t=(od[od.origin==s].groupby('destination').ridership.sum()/ndays).sort_values(ascending=False).head(8).round(0)
    print(s); print(t)
# short-hop trips between study stations
pairs=od[od.origin.isin(study[:4])&od.destination.isin(study[:4]+['KJ14: Pasar Seni','KG16: Pasar Seni','KJ16: Bank Rakyat Bangsar'])].groupby(['origin','destination']).ridership.sum()/ndays
print(pairs.round(0))
