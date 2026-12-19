from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from anchors import *
v=pd.read_csv(O/'predictions.csv',low_memory=False)
for i in range(25):
 a=pd.read_csv(O/f'screen{i}.csv').query('strategy=="FarthestPoint" and method=="ZeroShot"')
 for m,t in v[v.run==i].groupby('model'):
  if m.endswith('Anchor'):continue
  t=t.reset_index(drop=True)
  orders=list(ordering(t,-1,2*i+1))
  for k in [1,2,3,5]:
   j=np.concatenate([o[k:] for o in orders if len(o)>=10])
   y=t.target.to_numpy()[j]
   sub=a[(a.model==m)&(a.k==k)]
   for (kind,cal,side,f),z in sub.groupby(['interval','calibration','side','f_target']):
    low=t[('CQR_' if kind=='CQR' else '')+cal+('90L' if side=='two' else '90one')].to_numpy()[j]
    accept=low>=f
    assert z.accepted.sum()==accept.sum() and z.false_pass.sum()==(accept&(y<f)).sum()
    assert z.feasible.sum()==(y>=f).sum()
q=pd.concat([pd.read_csv(T/n) for n in ['anchors.csv','anchors_pooled.csv']])
a=q.query("domain=='Main' and method=='EB_Shrinkage'").pivot(index=['model','strategy','calibration','interval'],columns='k',values='width')
print((a[5]-a[3]).groupby(level=['strategy','calibration']).agg(['min','max']))
print('PASS direct ZeroShot screening checks')

