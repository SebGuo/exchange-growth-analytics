from engine import build,root
from datetime import date
from pathlib import Path
import tempfile
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)
    for f,body in {
        'users':'user_id,signup,channel\na,2025-03-01,X\nb,2025-03-01,X\nc,2025-03-31,X\n',
        'events':'event_id,user_id,kind,day,fee_cents,cost_cents\n1,a,kyc,2025-03-01,0,0\n2,a,deposit,2025-03-01,0,0\n3,a,trade,2025-03-07,100,10\n4,a,trade,2025-03-07,100,10\n5,a,trade,2025-03-08,100,10\n6,b,kyc,2025-03-01,0,0\n7,b,deposit,2025-03-01,0,0\n8,b,trade,2025-03-08,100,10\n',
        'spend':'month,channel,spend_cents\n2025-03,X,1000\n'
    }.items():(path/(f+'.csv')).write_text(body)
    x=build(path,path,date(2025,3,1),date(2025,3,31))[0]
    assert (x['eligible7'],x['ft7'],x['ft'],x['repeaters'],x['r1'],x['e30'],x['d30_pct'])==(2,1,2,1,1,0,None)
    with (path/'events.csv').open('a') as f:f.write('9,c,trade,2025-03-31,100,0\n')
    try:build(path,path,date(2025,3,1),date(2025,3,31))
    except ValueError:pass
    else:raise AssertionError('Unfunded trade accepted')
print('Case and boundary checks passed')
from run import execute,route
import sqlite3,math
assert route('https://example.org/campaign/MEXC-UKGB/?a=b#ref')=='/mexc-ukgb'
with tempfile.TemporaryDirectory() as tmp:
    r,a=execute(root/'inputs',Path(tmp),date(2025,3,1),date(2025,8,31))
    assert len(r)==42
    for k,v in [('n',11616),('ft',4073),('spend',300000)]:
        assert sum(x[k] for x in r)==v
    assert all(x['roi30_pct'] is None for x in r if x['month']=='2025-08')
    assert sum(x['accounts'] for x in a['quality'])==12023
    assert sum(x['traders'] for x in a['quality'])==4211
    assert sum(x['accounts'] for x in a['routes'])==726
    for x in a['desk']:
        assert math.isclose(x['gross'],.0004*x['volume'])
        assert math.isclose(x['payout'],x['gross']*(.6 if x['channel'] in ('BD','KOL') else 0))
        assert math.isclose(x['gross'],x['payout']+x['net'])
db=sqlite3.connect(':memory:')
db.executescript("""
CREATE TABLE accounts(user_id,signup,source,path,vpn,recheck,abuse);
INSERT INTO accounts VALUES
(1,'2025-03-01','Referral','/mexcuk',1,'passed','clear'),
(2,'2025-03-01','Creators','/mexc-uk',0,'na','clear'),
(3,'2025-03-01','Organic','/mexc-ukgbx',1,'pending','confirmed'),
(4,'2025-03-01','Partners','/',1,'pending','clear'),
(5,'2025-03-01','Referral','/mexc-ukgbx',0,'na','clear'),
(6,'2025-03-01','Creators','/',1,'passed','review');
CREATE TABLE activity(event_id,user_id,kind,day,futures_usdt);
INSERT INTO activity VALUES (1,1,'trade','2025-03-31',49999999),(2,1,'trade','2025-04-01',1),(3,1,'trade','2025-04-30',49999999);
""")
db.executescript((root/'sql/quality.sql').read_text())
assert db.execute('SELECT status FROM screened ORDER BY user_id').fetchall()==[(s,) for s in ['Eligible','Attribution review','Confirmed abuse','VPN pending','Eligible','Abuse review']]
assert db.execute('SELECT vip FROM client_month ORDER BY trade_month').fetchall()==[(0,),(1,)]
assert db.execute('SELECT channel FROM screened WHERE user_id=5').fetchone()[0]=='Referral'
print('Quality, split, route and threshold checks passed')
