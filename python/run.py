"""Load the dedicated local lab and export aggregate T-SQL results."""
import csv
import os
import re
from itertools import batched
from pathlib import Path

import pyodbc

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports'
DB = os.environ.get(
    'RETAIL_ODBC',
    'DRIVER={ODBC Driver 18 for SQL Server};SERVER=.;DATABASE=RetailReturnsLab;'
    'Trusted_Connection=yes;TrustServerCertificate=yes;',
)


def sql(name):
    return (ROOT / 'sql' / name).read_text(encoding='utf-8')


def load(cur):
    for batch in re.split(r'(?m)^GO\s*$', sql('01_model.sql')):
        cur.execute(batch)
    cur.fast_executemany = True
    for table, file in [('Customer', 'customer'), ('Invoice', 'invoice'), ('Item', 'line')]:
        with (ROOT / f'data/processed/{file}.csv').open(encoding='utf-8', newline='') as f:
            rows = csv.reader(f)
            params = ','.join('?' for _ in next(rows))
            count = 0
            for batch in batched(rows, 10000):
                cur.executemany(f'INSERT INTO rpt.{table} VALUES ({params})', list(batch))
                count += len(batch)
        assert cur.execute(f'SELECT COUNT(*) FROM rpt.{table}').fetchval() == count > 0
        print(table, count, flush=True)


def analyze(cur):
    parts = re.split(r'-- export: (\w+)', sql('02_analysis.sql'))
    cur.execute(parts[0])
    results = {}
    for name, query in zip(parts[1::2], parts[2::2], strict=True):
        cur.execute(query)
        fields = [d[0] for d in cur.description]
        results[name] = [dict(zip(fields, row)) for row in cur.fetchall()]
    return results


def validate(r):
    n = r['coverage'][0]['eligible']
    t = {row['days']: row['buyers'] for row in r['timing']}
    assert list(t.values()) == sorted(t.values())
    assert 0 < t[90] == r['followup'][0]['buyers'] <= n
    for key in ('segments', 'cohorts'):
        assert sum(x['customers'] for x in r[key]) == n
        assert sum(x['buyers'] for x in r[key]) == t[90]
    assert sum(x['inactive30'] for x in r['segments']) == n - t[30]
    assert sum(x['later_buyers'] for x in r['segments']) == t[90] - t[30]
    assert r['duplicates'][0]['original_gbp'] == r['followup'][0]['gross_gbp']
    # Independent worksheet cross-check for the pinned release.
    assert (n, t[90], str(r['followup'][0]['gross_gbp'])) == (3368, 1523, '1384761.7800')


if __name__ == '__main__':
    db = pyodbc.connect(DB, timeout=10)
    try:
        cursor = db.cursor()
        cursor.execute('SET NOCOUNT ON; SET XACT_ABORT ON;')
        load(cursor)
        results = analyze(cursor)
        validate(results)
        db.commit()
    finally:
        db.close()  # rollback on failure
    for name, rows in results.items():
        with (REPORTS / f'{name}.csv').open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(name, rows)
