from pathlib import Path
import os,sys,hashlib
R=Path(__file__).resolve().parents[1]/'build'
R.mkdir(exist_ok=True)
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
sys.path.insert(0,str(R/'deps'))
for n in ['tables','outputs','tests','figures']:(R/n).mkdir(exist_ok=True)
O=R/'outputs';T=R/'tables'
import numpy as np,pandas as pd
from sklearn.model_selection import GroupKFold,GroupShuffleSplit
A=R.parent/'src/inputs'
F='density crushing absorption cement fly_ash slag water sand coarse sp rar'.split()
C=F[3:9]
def read(n):return pd.read_csv(A/'data'/n,dtype={'record_id':str})
d=read('new_frozen.csv')
h=read('old_input.csv').query('core_eligible == True')
assert (len(d),d.source_id.nunique(),d.group.nunique(),d.outlier_flag.sum(),len(h))==(1736,115,99,87,586)
assert d[d.ref_no.isin([2,75])].source_id.nunique()==1 and d.groupby('source_id').group.nunique().max()==1
e=pd.read_csv(A/'results/verified_recipe_edges.csv')
g=d.set_index('record_id').group
assert len(e)==556 and e.record_a.map(g).eq(e.record_b.map(g)).all()
assert len(F)==11 and set(F).isdisjoint(['group','source_id','record_id','target','outlier_flag'])
def runs():
 for r in range(5):
  seed=2026121601+r
  for j,(a,b) in enumerate(GroupKFold(5,shuffle=True,random_state=seed).split(d,groups=d.group)):
   x=d.iloc[a]
   i,k=next(GroupShuffleSplit(1,test_size=.25,random_state=seed+100*j).split(x,groups=x.group))
   yield 5*r+j,[x.iloc[i],x.iloc[k],d.iloc[b]],F
 z=pd.concat([h,d]).drop(columns='group').merge(read('transfer_groups.csv')[['record_id','group']],validate='1:1')
 assert len(z)==2322
 z['record_key']=np.where(z.record_id.str.startswith('CS_'),'new:','old:')+z.record_id
 l=read('phase1_split_ledger.csv')
 for j,s in enumerate(['new_to_old','old_to_new']):
  a=l[(l.scenario==s)&(l.seed==20261107)]
  yield 25+j,[z[z.record_key.isin(a[a.split==v].record_key)] for v in ['fit','calibration','test']],C
if __name__=='__main__':
 rows=[]
 for i,parts,f in runs():
  for a in ['record_id','source_id','group']:
   sets=[set(x[a]) for x in parts]
   assert sum(map(len,sets))==len(set.union(*sets)),(i,a)
  assert all(len(x)>0 for x in parts)
  if i<25:assert sum(map(len,parts))==1736 and parts[1].group.nunique()==20
  for t,x in zip(['fit','cal','test'],parts):rows.append(x[['record_id','source_id','group']].assign(run=i,role=t))
 l=pd.concat(rows)
 assert l.query('run<25 and role=="test"').groupby('record_id').size().eq(5).all()
 l.to_csv(O/'splits.csv',index=False)
 print(l.groupby(['run','role']).size().unstack())
 pd.DataFrame([(p.name,hashlib.sha256(p.read_bytes()).hexdigest()) for p in [A/'data'/n for n in ['new_frozen.csv','old_input.csv','transfer_groups.csv','phase1_split_ledger.csv']]+[A/'results/verified_recipe_edges.csv']],columns=['input','sha256']).to_csv(O/'inputs.csv',index=False)
