"""Verify the public numerical claims independently of the private manuscript."""
from pathlib import Path
from collections import Counter
import csv, hashlib, json, sys
import pandas as pd
from PIL import Image

R=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def compare(a,b):
    pd.testing.assert_frame_equal(pd.read_csv(a,low_memory=False),pd.read_csv(b,low_memory=False),
                                  check_dtype=False,rtol=1e-9,atol=1e-9)

for line in (R/'audit/SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
claims=read(R/'audit/claim_to_csv_audit.csv')
cache={}
errors=[]
for a in claims:
    name=a['source']
    if name not in cache:
        cache[name]=read(R/'results'/name)
    rows=cache[name]
    row=rows[int(a['row'])-1]
    assert all(row[key]==v for key,v in json.loads(a['row_filter']).items()),a
    k=a['column']
    assert row[k]==a['raw'],a
    v=float(row[k])
    if a['subtract_row']:
        v-=float(rows[int(a['subtract_row'])-1][k])
    v*=float(a['scale'])
    if a['formula'].startswith('negative of '):
        v=-v
    if a['formula'].startswith('absolute change'):
        v=abs(v)
    assert abs(v-float(a['exact']))<1e-10,a
    errors.append(abs(v-float(a['display'])))
    assert errors[-1]<=.005,a
assert len(errors)==772
print('Claim audit:',dict(Counter(x['location'] for x in claims)), 'maximum error',max(errors))
files=list((R/'figures').glob('fig*.png'))
assert len(files)==8
for png in files:
    assert min(Image.open(png).info['dpi'])>599
    assert png.with_suffix('.pdf').read_bytes().startswith(b'%PDF')
    assert png.with_suffix('.csv').exists()
    if '--figures' in sys.argv and not png.name.startswith(('figS2','figS3')):
        dest=R/'build/figures'/png.name
        assert min(Image.open(dest).info['dpi'])>599
        assert dest.with_suffix('.pdf').stat().st_size>1000
        compare(png.with_suffix('.csv'),dest.with_suffix('.csv'))
if '--computed' in sys.argv:
    generated=list((R/'build/tables').glob('*.csv'))
    for f in generated:
        compare(f,R/'results'/f.name)
    assert len(generated)==24,len(generated)
    print('Compared 24 generated tables with published results.')
print('PASS')


