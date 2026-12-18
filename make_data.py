"""Rebuild the public example, independently of any employer system."""
import csv,random,calendar
from pathlib import Path
from datetime import date,timedelta
ROOT=Path(__file__).resolve().parent/'inputs'
rng=random.Random(20250831)
end=date(2025,12,31)
channels=['Referral','Paid social','Creators','Partners','Paid search','Organic']
counts=[1800,1900,2000,2050,2100,2173]
users=[];events=[];costs=[]
def emit(u,kind,d,fee=0,cost=0):
    if d<=end:events.append((len(events)+1,u,kind,d,fee,cost))
for m,n in enumerate(counts,7):
    for c,v in zip(channels,[8200,14500,9600,7400,8800,1500]):
        costs.append((f'2025-{m:02}',c,v*100))
    for _ in range(n):
        i=rng.choices(range(6),[20,24,16,14,16,10])[0]
        d=date(2025,m,rng.randint(1,calendar.monthrange(2025,m)[1]))
        users.append((len(users)+1,d,channels[i],i))
# Weighted sampling without replacement fixes the pre-screening first-trader count.
def score(row):
    return rng.expovariate([1.25,.68,.85,1.3,1.05,1.15][row[3]]*(1+.035*(row[1].month-7))*min(1,((end-row[1]).days+1)/6))
chosen={x[0] for x in sorted(users,key=score)[:4211]}
for u,d,c,i in users:
    active=u in chosen
    if not active and rng.random()<.39:continue
    k=min(end,d+timedelta(days=int(rng.expovariate(1.7))))
    emit(u,'kyc',k)
    if not active and rng.random()<.51:continue
    f=min(end,k+timedelta(days=int(rng.expovariate(.75))))
    emit(u,'deposit',f)
    if not active:continue
    first=min(end,f+timedelta(days=int(rng.expovariate(.37))))
    value=rng.lognormvariate(0,.68)*[1.05,.99,1.03,1.19,1.1,.94][i]
    for j in range((end-first).days+1):
        p=[.29,.17,.22,.32,.23,.26][i]*(.46+.54/(1+j/8))
        if not j or rng.random()<p:
            for _ in range(1+int(rng.random()<.21)):
                size=round(13500*value*rng.uniform(.45,1.55))
                rng.random() # retain the original seeded sampling sequence
                emit(u,'trade',first+timedelta(days=j),size,0)
extra=random.Random(741)
links=['/mexc-uk','/mexcuk','/mexc-ukgb']
accounts=[]
def account(u,d,c,vpn,check,abuse):
    link='-'
    if c=='Referral' and extra.random()<.30:
        link=extra.choice(links)+extra.choice(['','/','?src=uk'])
    accounts.append((u,d,c,link,vpn,check,abuse))
for u,d,c,i in users:
    vpn=int(extra.random()<.085)
    check=extra.choices(['passed','failed','pending'],[80,6,14])[0] if vpn else 'na'
    abuse=extra.choices(['confirmed','review','clear'],[1.4,.4,98.2])[0]
    account(u,d,c,vpn,check,abuse)
large=set(extra.sample(sorted(chosen),55))
ledger=[]
for eid,u,kind,day,size,_ in events:
    if kind=='trade' and u in large:size*=420
    ledger.append((eid,u,kind,day,size))
# Separate zero-fee fills are included in the raw audit only.
for eid,u,kind,day,size,_ in events:
    if kind=='deposit' and u%7==0:
        ledger.append((len(ledger)+1,u,'waived',day,10000+u))
budget=[]
for m,c,cents in costs:
    if c=='Referral':
        budget.append((m,'Direct',160000))
        cents-=160000
    budget.append((m,{'Creators':'KOL','Partners':'BD'}.get(c,c),cents))
for name,head,rows in [('accounts','user_id signup source path vpn recheck abuse',accounts),('activity','event_id user_id kind day futures_usdt',ledger),('spend','month channel spend_cents',budget)]:
    with (ROOT/(name+'.csv')).open('w',newline='') as out:
        w=csv.writer(out);w.writerow(head.split());w.writerows(rows)
