import pandas as pd, numpy as np
k=pd.read_parquet('data/raw/D4/komuter_2026.parquet')
k=k[(k.date>='2026-01-01')&(k.date<='2026-10-31')]
nd=k.date.nunique(); wd=k[k.date.dt.dayofweek<5]; nwd=wd.date.nunique()
e=wd[wd.origin=='KL Sentral'].groupby('time').ridership.sum()/nwd
x=wd[wd.destination=='KL Sentral'].groupby('time').ridership.sum()/nwd
hp=pd.DataFrame({'entries':e,'exits':x}).fillna(0).round(0); hp['total']=hp.sum(1); print(hp)
hp.to_csv('outputs/tables/komuter_klsentral_hourly_weekday.csv')
tot_e=k[k.origin=='KL Sentral'].ridership.sum()/nd; tot_x=k[k.destination=='KL Sentral'].ridership.sum()/nd
allst=(k.groupby('origin').ridership.sum()/nd).sort_values(ascending=False); print(allst.head(6).round(0)); print('KLS avg daily entries/exits',round(tot_e),round(tot_x),'share of komuter entries',round(tot_e/allst.sum()*100,1))
pk=hp.total.idxmax(); print('peak hour',pk, hp.total.max(), 'peak share of day', round(hp.total.max()/hp.total.sum()*100,1))
am=hp.loc['07:00':'09:00'].total.sum()/hp.total.sum(); pm=hp.loc['17:00':'19:00'].total.sum()/hp.total.sum(); print('AM 7-9 share',round(am*100,1),'PM 17-19',round(pm*100,1))
