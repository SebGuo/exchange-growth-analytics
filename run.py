"""Reconcile raw account outcomes with screened unit economics."""
import csv,sqlite3,argparse,datetime,tempfile
from pathlib import Path
from urllib.parse import urlsplit
from engine import build,root
def route(x):
    clean=urlsplit(x).path.rstrip('/').lower()
    return '/'+clean.split('/')[-1]
def write(path,header,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
def execute(folder,out,start,cutoff):
    db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE accounts(user_id TEXT PRIMARY KEY,signup TEXT,
    source TEXT CHECK(source IN ('Referral','Creators','Partners','Paid social','Paid search','Organic')),
    path TEXT,vpn INTEGER CHECK(vpn IN (0,1)),recheck TEXT CHECK(recheck IN ('passed','pending','failed','na')),
    abuse TEXT CHECK(abuse IN ('confirmed','review','clear')));
    CREATE TABLE activity(event_id INTEGER PRIMARY KEY,user_id TEXT REFERENCES accounts,kind TEXT CHECK(kind IN ('kyc','deposit','trade','waived')),day TEXT,
    futures_usdt INTEGER CHECK((kind IN ('trade','waived') AND futures_usdt>0) OR (kind NOT IN ('trade','waived') AND futures_usdt=0)));
    CREATE TABLE spend(month TEXT,channel TEXT,spend_cents INTEGER CHECK(spend_cents>=0),PRIMARY KEY(month,channel));""")
    for table in ['accounts','activity','spend']:
        with (folder/(table+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            rows=csv.reader(f);head=next(rows)
            if head!=[x[1] for x in db.execute('PRAGMA table_info('+table+')')]:raise ValueError(table+' column mismatch')
            for j,row in enumerate(rows,2):
                try:
                    if len(row)!=len(head) or not all(v.strip() for v in row):raise ValueError('Missing field')
                    for key,v in zip(head,row):
                        if key in ['vpn','spend_cents','event_id','futures_usdt'] and not v.isdecimal():raise ValueError('Expected unsigned integer')
                        if key in ['signup','day','month']:
                            dt=datetime.date.fromisoformat(v+('-01' if key=='month' else ''))
                            if not start<=dt<=cutoff or dt.isoformat()[:len(v)]!=v:raise ValueError('Invalid period')
                    if table=='accounts':row[3]=route(row[3])
                    db.execute('INSERT INTO '+table+' VALUES ('+','.join('?'*len(head))+')',row)
                except Exception as err: raise ValueError(f'{table} row {j}: {err}') from err
    db.executescript((root/'sql/quality.sql').read_text())
    out.mkdir(exist_ok=True,parents=True)
    audit={}
    for v in ['quality','desk','routes','waivers','tiers']:
        cursor=db.execute('SELECT * FROM '+v+' ORDER BY 1,2,3')
        audit[v]=[dict(r) for r in cursor]
        write(out/(v+'.csv'),[x[0] for x in cursor.description],[x.values() for x in audit[v]])
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        write(path/'users.csv',['user_id','signup','channel'],db.execute("SELECT user_id,signup,channel FROM screened WHERE status='Eligible'"))
        write(path/'events.csv',['event_id','user_id','kind','day','fee_cents','cost_cents'],db.execute("""
        SELECT a.event_id,a.user_id,a.kind,a.day,COALESCE(f.gross_micro,0)/10000.0,COALESCE(f.share_micro,0)/10000.0
        FROM activity a JOIN screened s USING(user_id) LEFT JOIN fills f USING(event_id) WHERE status='Eligible' AND a.kind!='waived'"""))
        write(path/'spend.csv',['month','channel','spend_cents'],db.execute('SELECT * FROM spend'))
        result=build(path,out,start,cutoff,audit)
    db.close()
    return result,audit
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--data',type=Path,default=root/'inputs')
    p.add_argument('--out',type=Path,default=root/'results')
    p.add_argument('--start',type=datetime.date.fromisoformat,default=datetime.date(2025,7,1))
    p.add_argument('--end',type=datetime.date.fromisoformat,default=datetime.date(2025,12,31))
    a=p.parse_args()
    rows,audit=execute(a.data,a.out,a.start,a.end)
    print(len(rows),'cohort/channel rows.',a.out/'index.html')
