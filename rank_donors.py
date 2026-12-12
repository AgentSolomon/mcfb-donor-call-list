import pandas as pd, numpy as np, sys
D,OUT=sys.argv[1],sys.argv[2]; AS_OF=pd.Timestamp('2026-12-08')
import os
pick=lambda *n: next(f'{D}/{x}' for x in n if os.path.exists(f'{D}/{x}'))   # contest names or this repo's names
c=pd.read_csv(pick('p2_constituents.csv','donors.csv'))
c=c.drop(columns=[k for k in c.columns if 'name' in k.lower()])   # names never kept
g=pd.read_csv(pick('p2_gifts.csv','gifts.csv'),parse_dates=['gift_date'])
log=pd.read_csv(pick('p2_contact_log.csv','contacts.csv'),parse_dates=['date'])
g['fy']=g.gift_date.map(lambda d: d.year+1 if d.month>=7 else d.year)
sum_where=lambda m: g[m].groupby('constituent_id').amount.sum()
a=g.groupby('constituent_id').agg(lifetime=('amount','sum'),gifts=('amount','size'),largest=('amount','max'),last_gift=('gift_date','max'),fys=('fy','nunique'))
a['fy25']=sum_where(g.fy==2025); a['fy26']=sum_where(g.fy==2026); a['fy27']=sum_where(g.fy==2027)
a['fy26_same_pt']=sum_where((g.gift_date>='2025-07-01')&(g.gift_date<='2025-12-08'))   # FY26 to Dec 8 2025
a['hol25']=sum_where((g.gift_date>='2025-10-15')&(g.gift_date<='2025-12-31'))
a['cap_vehicle']=g[g.payment_method.isin(['Stock','DAF grant'])|(g.gift_type=='Grant')].groupby('constituent_id').payment_method.agg(lambda s:'/'.join(sorted(set(s))))
a=a.fillna({k:0 for k in ['fy25','fy26','fy27','fy26_same_pt','hol25']})
a['days_since']=(AS_OF-a.last_gift).dt.days
a['last_personal']=log[log.contact_type!='Thank-you card'].groupby('constituent_id').date.max()
a['unthanked']=g[g.acknowledged=='no'].groupby('constituent_id').size()
df=c.set_index('constituent_id').join(a,how='inner'); df['unthanked']=df.unthanked.fillna(0).astype(int)
# RFM quintiles (5 = best) across all givers
q=lambda s: pd.qcut(s.rank(method='first'),5,labels=[1,2,3,4,5]).astype(int)
df['R']=q(-df.days_since); df['F']=q(df.gifts); df['M']=q(df.lifetime)
def status(r):
    if r.monthly_status=='Card failed': return 'Monthly card failed'
    if r.fy26>0 and r.fy27==0 and r.hol25>0: return f'DUE NOW: gave ${r.hol25:,.0f} last holiday, nothing yet this FY'
    if r.fy26>0 and r.fy27==0: return 'Lapsed: gave FY26, nothing yet FY27'
    if r.fy26==0 and r.fy27==0: return 'Lapsed 18+ mo: last gave FY25 or earlier'
    if r.fy26_same_pt>=500 and r.fy27<0.5*r.fy26_same_pt: return f'Behind pace: ${r.fy27:,.0f} vs ${r.fy26_same_pt:,.0f} by this date last year'
    if r.monthly_status=='Ended by donor': return 'Ended monthly gift'
    return 'On track'
df['status']=df.apply(status,axis=1)
df['touch']=np.where(df.last_personal.isna(),'never',np.where(df.last_personal<AS_OF-pd.Timedelta(days=365),'>12 mo','<12 mo'))
df['dns']=df.do_not_solicit=='yes'
ok=df[~df.dns].sort_values('lifetime',ascending=False).copy(); ok['rank']=range(1,len(ok)+1)
# Tiers on dollars (capacity proxy from giving only)
ok['tier']=np.select([(ok.largest>=5000)|(ok.lifetime>=9000),ok.lifetime>=2000],['Major','Mid-level'],'Annual')
cols=['rank','tier','constituent_type','lifetime','largest','fy25','fy26','fy27','R','F','M','cap_vehicle','giving_society_fy26','assigned_to','touch','unthanked','status']
pd.set_option('display.width',260,'display.max_colwidth',70,'display.max_rows',200)
print('givers',len(df),'DNS removed',df.dns.sum(),'| DNS among top-25 lifetime:',list(df.sort_values('lifetime',ascending=False).head(25).query('dns').index))
print(ok.tier.value_counts().to_dict(), 'dollar share by tier', (ok.groupby('tier').lifetime.sum()/ok.lifetime.sum()).round(3).to_dict())
print(ok[cols].head(30).to_string())
hv=ok[ok.tier!='Annual']
risk=hv[~hv.status.isin(['On track'])]
print('\nMajor+Mid',len(hv),'at risk',len(risk), 'risk $ FY26', risk.fy26.sum())
print(risk.sort_values('fy26',ascending=False)[cols].to_string())
print(ok.status.value_counts())
ok.reset_index()[['rank','constituent_id','tier','constituent_type','lifetime','largest','fy25','fy26','fy27','fy26_same_pt','hol25','gifts','days_since','R','F','M','cap_vehicle','monthly_status','giving_society_fy26','assigned_to','touch','unthanked','status']].to_csv(OUT,index=False)
