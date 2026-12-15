"""Run locally with Python 3.10+ and SQLite 3.25+. No packages or network required."""
from pathlib import Path
import sqlite3,csv,json,datetime
root=Path(__file__).resolve().parent
def build(folder,out,start,cutoff,audit=None):
    assert start.day==1 and (cutoff+datetime.timedelta(days=1)).day==1 and start<=cutoff
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE config(cutoff TEXT);
    CREATE TABLE users(user_id TEXT PRIMARY KEY,signup TEXT,channel TEXT);
    CREATE TABLE events(event_id INTEGER PRIMARY KEY,user_id TEXT REFERENCES users,kind TEXT CHECK(kind IN ('kyc','deposit','trade')),day TEXT,fee_cents REAL CHECK(fee_cents>=0),cost_cents REAL CHECK(cost_cents>=0));
    CREATE TABLE spend(month TEXT,channel TEXT,spend_cents INTEGER CHECK(spend_cents>=0),PRIMARY KEY(month,channel));""")
    db.execute('INSERT INTO config VALUES (?)',(cutoff.isoformat(),))
    for table in ['users','events','spend']:
        with (folder/(table+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            rows=csv.reader(f); head=next(rows)
            if head!=[x[1] for x in db.execute('PRAGMA table_info('+table+')')]:raise ValueError(table+' column mismatch')
            for j,row in enumerate(rows,2):
                try:
                    if len(row)!=len(head) or not all(v.strip() for v in row): raise ValueError('Missing field')
                    for key,v in zip(head,row):
                        if key=='event_id':
                            if not v.isdecimal():raise ValueError('Expected unsigned integer')
                        if key in ['signup','day','month']:
                            dt=datetime.date.fromisoformat(v+('-01' if key=='month' else ''))
                            if not start<=dt<=cutoff or dt.isoformat()[:len(v)]!=v:raise ValueError('Date outside reporting period')
                    db.execute('INSERT INTO '+table+' VALUES ('+','.join('?'*len(head))+')',row)
                except Exception as err: raise ValueError(f'{table} row {j}: {err}') from err
    db.executescript((root/'sql/cohorts.sql').read_text())
    db.executescript((root/'sql/performance.sql').read_text())
    count=lambda query:db.execute(query).fetchone()[0]
    if count('SELECT count(*) FROM trades')!=count("SELECT count(*) FROM events WHERE kind='trade'") or count("SELECT count(*) FROM events e JOIN stages s USING(user_id) WHERE day<signup OR (kind='deposit' AND (verified IS NULL OR day<verified))"):raise ValueError('Invalid event sequence')
    if not count('SELECT count(*) FROM users') or count('SELECT sum(n) FROM metrics')!=count('SELECT count(*) FROM users') or count('SELECT count(*) FROM metrics')!=count('SELECT count(*) FROM spend'):raise ValueError('Need matching signup and spend keys')
    out.mkdir(exist_ok=True,parents=True)
    data=[dict(r) for r in db.execute('SELECT * FROM performance')]
    for r in data:
        assert r['n']>=r['kyc']>=r['funded']>=r['ft']>=r['repeaters']
        for d in ('1','7','30'):assert r['ft']>=r['e'+d]>=r['r'+d]
        assert r['ft7']<=min(r['eligible7'],r['ft'])
    with (out/'cohorts.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=data[0].keys());writer.writeheader();writer.writerows(data)
    if audit is not None:
        html=(root/'template.html').read_text().replace('AUDIT_JSON',json.dumps(audit).replace('<',r'\u003c'))
    else:
        html=(root/'template.html').read_text().replace('AUDIT_JSON','{"quality":[],"desk":[],"routes":[]}')
    html=html.replace('DATA_JSON',json.dumps(data).replace('<',r'\u003c')).replace('CUTOFF_DATE',str(cutoff))
    (out/'index.html').write_text(html,encoding='utf8')
    db.close()
    return data
