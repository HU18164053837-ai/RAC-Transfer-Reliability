"""Compute eligibility contrasts from fixed predictions only. Never import the experiment package."""
import ast,hashlib
from pathlib import Path
import pandas as pd,numpy as np
from scipy.spatial.distance import cdist
R=Path(__file__).resolve().parents[1]
X=R/'build'; D=X/'tables'
for file,names in [('anchors','groups ordering prior simulate'),('intervals','quant')]:
 tree=ast.parse((R/'src'/(file+'.py')).read_text(encoding='utf8'))
 for f in tree.body:
  if isinstance(f,ast.FunctionDef) and f.name in names.split():exec(compile(ast.Module(body=[f],type_ignores=[]),file,'exec'))
diag=[];events=[]
for i in range(27):
 domain='Main' if i<25 else ['New_to_Old','Old_to_New'][i-25]
 for m,x in pd.read_csv(X/'outputs'/f'run{i}.csv').groupby('model'):
  if m.endswith('Anchor'):continue
  c,t=[x[x.role==r].reset_index(drop=True) for r in ['cal','test']]
  tau,var=prior(c)
  counts=c.groupby('source_id').size()
  test=list(ordering(t,-1,2*i+1))
  for draw in range(-1,20):
   co=list(ordering(c,draw,2*i))
   for k in ([0,1,2,3,5] if draw<0 else [1,2,3,5]):
    for method,w in ([('RawMeanShift',1),('EB_Shrinkage',k*tau/(k*tau+var))] if k else [('ZeroShot',0)]):
     a,l,u,s,_=simulate(c,co,k,w,k+1)
     S=int((counts>k).sum())
     assert len(np.unique(s))==S
     compare=draw==-1 and method=='EB_Shrinkage' and k in [3,5]
     if compare:
      af,lf,uf,sf,_=simulate(c,co,k,w,6)
      _,L,U,_,j=simulate(t,test,k,w,10)
     for kind in ['absolute','CQR']:
      scores=lambda z,v,r:abs(z) if kind=='absolute' else np.maximum(v-z,z-r)
      q=quant(scores(a,l,u),s,.9,True)
      diag.append([i,m,k,method,kind,'ZeroShot' if not k else ('FarthestPoint' if draw==-1 else 'Random'),domain,S,.9*(1+1/S),int((counts>=6).sum()) if k else S,q])
      if compare:
       qf=quant(scores(af,lf,uf),sf,.9,True)
       qp=quant(scores(af,lf,uf),sf,.9,False)
       raw=(U-L).sum() if kind=='CQR' else 0
       events.append([domain,m,kind,k,len(j),*[raw+2*len(j)*v for v in [q,qf,qp]]])
a=pd.DataFrame(diag,columns='run model k method interval strategy domain S_cal level fixed_S_cal mean_q_SB'.split())
a=a.groupby(list(a.columns[:-1]),as_index=False).mean()
old=pd.read_csv(R/'results/anchor_scal_diagnostics.csv')
assert len(a)==len(old)==3672
keys='run model k method interval strategy'.split()
both=a.merge(old,on=keys,validate='1:1')
assert len(both)==len(a)
z=both[both.model!='MLP_Ensemble']
np.testing.assert_allclose(z.mean_q_SB_x,z.mean_q_SB_y,atol=1e-10)
cols=['domain','model','interval']
v=pd.DataFrame(events,columns=cols+['k','n','variable_SB','fixed_SB','fixed_Pooled']).groupby(cols+['k']).sum()
v=v.drop(columns='n').div(v.n,axis=0)
for field,n in [('fixed_SB','anchors'),('fixed_Pooled','anchors_pooled')]:
 ref=pd.read_csv(X/'tables'/(n+'.csv')).query("strategy=='FarthestPoint' and method=='EB_Shrinkage' and k in [3,5]").set_index(cols+['k']).width
 np.testing.assert_allclose(v[field],ref.reindex(v.index),atol=1e-10,rtol=0)
out=v.xs(5,level='k')-v.xs(3,level='k')
ref=pd.read_csv(R/'results/rebound.csv').set_index(cols).reindex(out.index)
if 'variable_SB' in ref:np.testing.assert_allclose(out,ref,rtol=0,atol=1e-10)
else:np.testing.assert_allclose(out.query("model!='MLP_Ensemble'").variable_SB,ref.query("model!='MLP_Ensemble'").v2_SB,rtol=0,atol=1e-10)
np.testing.assert_allclose(v.xs(5,level='k').variable_SB,v.xs(5,level='k').fixed_SB)
v.to_csv(D/'pool_widths.csv')
out.to_csv(D/'rebound.csv')
a[old.columns].to_csv(D/'anchor_scal_diagnostics.csv',index=False)
print(out.round(5).to_string())


