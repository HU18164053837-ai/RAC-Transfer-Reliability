import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from base import *
from intervals import calibrate
from PIL import Image
from importlib.metadata import version
ledger=pd.read_csv(O/'splits.csv')
assert ledger.run.nunique()==27
for i,parts,f in runs():
 a=ledger[ledger.run==i]
 for k in ['record_id','source_id','group']:assert a.groupby(k).role.nunique().max()==1
 assert len(f)==(11 if i<25 else 6)
 t=pd.read_csv(O/f'run{i}.csv')
 assert t.model.nunique()==5
 for m,q in t.groupby('model'):
  for role in ['cal','test']:
   assert set(q[q.role==role].record_id.astype(str))==set(a[a.role==role].record_id.astype(str))
  p=calibrate(q)
  changed=q.copy()
  changed.loc[changed.role=='test','target']+=1000
  assert p.drop(columns='target').equals(calibrate(changed).drop(columns='target'))
 local=pd.read_csv(O/f'local{i}.csv')
 n=t.query('role=="test" and model=="GPR"').groupby('source_id').size()
 assert (local.n+local.k==local.source_id.map(n)).all()
 assert local.draw.nunique()==21
for row in pd.read_csv(O/'inputs.csv').itertuples():
 p=A/('results' if 'edges' in row.input else 'data')/row.input
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row.sha256
for p in (R/'figures').glob('*.png'):
 assert Image.open(p).info['dpi'][0]>599 and p.with_suffix('.pdf').exists() and p.with_suffix('.csv').exists()
for n,count in dict(intervals=75,selection=400,screening=312,shifts=575,costs=1600,anchors=408).items():
 assert len(pd.read_csv(T/(n+'.csv')))==count,n
print('PASS 27 partitions, 135 model blocks, calibration perturbations, anchor denominators, input hashes and table dimensions')
