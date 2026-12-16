"""Fetch the fixed UCI release and produce relational load files."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/retail.zip'
OUT = ROOT / 'data/processed'
URL = 'https://archive.ics.uci.edu/static/public/352/online+retail.zip'
EXPECTED = 'f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b'


def prepare():
    RAW.parent.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        urlretrieve(URL, RAW)
    if sha256(RAW.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError('Check release or remove incomplete archive')
    with ZipFile(RAW) as archive:
        df = pd.read_excel(BytesIO(archive.read('Online Retail.xlsx')),
                           dtype={'InvoiceNo': str, 'StockCode': str, 'CustomerID': 'Int64'})
    df.index += 2
    df.StockCode = df.StockCode.str.strip().str.upper()
    profile = {'source': len(df), 'duplicate_candidates_all': int(df.duplicated().sum())}
    for name, mask in [
        ('missing_id', df.CustomerID.isna()),
        ('cancel_or_nonpositive', df.InvoiceNo.str.startswith('C') |
         (df.Quantity <= 0) | (df.UnitPrice <= 0)),
        ('outside_product_pattern', ~df.StockCode.str.fullmatch(r'[0-9]{5}[A-Z]*', na=False)),
    ]:
        remove = mask.loc[df.index]
        profile[name] = int(remove.sum())
        df = df.loc[~remove]
    profile['retained'] = len(df)
    profile['duplicate_candidates_retained'] = int(df.duplicated().sum())
    df['Day'] = df.InvoiceDate.dt.date
    invoices = df[['InvoiceNo', 'CustomerID', 'Day', 'Country']].drop_duplicates()
    print(profile, len(invoices), df.Day.min(), df.Day.max(), flush=True)
    assert invoices.InvoiceNo.is_unique and not invoices.isna().any().any()
    scaled = df.UnitPrice * 10000
    assert (scaled - scaled.round()).abs().max() < 1e-5
    df['Price'] = df.UnitPrice.map('{:.4f}'.format)
    invoices[['CustomerID']].drop_duplicates().to_csv(OUT / 'customer.csv', index=False)
    invoices.to_csv(OUT / 'invoice.csv', index=False)
    df[['InvoiceNo', 'StockCode', 'Quantity', 'Price']].to_csv(OUT / 'line.csv', index_label='RowNo')
    pd.Series(profile, name='rows').to_csv(ROOT / 'reports/quality.csv', index_label='check')


if __name__ == '__main__':
    prepare()
