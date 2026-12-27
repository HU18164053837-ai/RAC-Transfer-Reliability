from pathlib import Path
import pandas as pd,numpy as np,json
from scipy.spatial.distance import cdist
R=Path(__file__).resolve().parents[1];O=R/'build/outputs'
src=(R/'src/anchors.py').read_text()
exec(src[src.index('def groups'):src.index('def simulate')])
params={}
for i in range(25):
 run=pd.read_csv(O/f'run{i}.csv')
 diag=pd.read_csv(O/f'fixed{i}.csv').query("draw==-1 and (method=='EB_Shrinkage' or k==0)")
 for name,x in run.groupby('model'):
  if name.endswith('Anchor'):continue
  c,t=[x[x.role==v].reset_index(drop=True) for v in ['cal','test']]
  tau,var=prior(c)
  q=diag[diag.model==name]
  record=dict(run=i,tau2=tau,sigma2=var)
  for row in q.itertuples():
   record[f'{row.k}_{row.interval}_{row.calibration}']=row.q
   if row.interval=='absolute' and row.calibration=='SourceBalanced':record[f'{row.k}_lower']=row.q_one
  params.setdefault(name.split('_')[0],[]).append(record)
  if i>=5 or name!='ExtraTrees' or not t.ref_no.eq(109).any():continue
  assert not c.ref_no.eq(109).any()
  idx=next(a for a in ordering(t,-1,2*i+1) if t.loc[a[0],'ref_no']==109)
  z=t.iloc[idx].copy()
  assert len(z)==20 and z.ref_no.eq(109).all()
  z['error']=z.target-z.mu
  b=z.cement+z.fly_ash+z.slag
  z['wb']=z.water/b;z['scm_pct']=100*(1-z.cement/b)
  z['anchor']=np.arange(20)<5
  w=5*tau/(5*tau+var);e=z.error.iloc[:5].mean();shift=w*e
  summary=dict(run=i,tau2=tau,sigma2=var,w5=w,mean_residual=e,shift=shift)
  local=pd.read_csv(O/f'local{i}.csv').query("model=='ExtraTrees' and ref_no==109 and draw==-1 and interval=='CQR' and calibration=='SourceBalanced'")
  for k,h in [(0,0),(5,shift)]:
   Q=record[f'{k}_CQR_SourceBalanced']
   z[f'lower{k}']=z.mu+h-record[f'{k}_lower']
   z[f'L{k}']=z.l90+h-Q;z[f'U{k}']=z.u90+h+Q
   v=z.iloc[5:];err=h-v.error
   pass_=v[f'lower{k}']>=45;good=v.target>=45
   l,u=v[f'L{k}'],v[f'U{k}']
   a=dict(rmse=np.mean(err**2)**.5,bias=err.mean(),coverage=((l<=v.target)&(u>=v.target)).mean(),width=(u-l).mean(),feasible=int(good.sum()),passed=int(pass_.sum()),false=int((pass_&~good).sum()))
   r=local[local.k.eq(5)&local.method.eq('EB_Shrinkage')].iloc[0]
   assert np.allclose([a['rmse']**2,a['coverage'],a['width'],tau,var],[r.mse if k else r.zero_mse,r.coverage if k else r.zero_coverage,r.width if k else r.zero_width,r.tau2,r.within])
   scr=pd.read_csv(O/f'screen{i}.csv').query("model=='ExtraTrees' and k==5 and strategy=='FarthestPoint' and interval=='absolute' and calibration=='SourceBalanced' and side=='one' and f_target==45")
   sr=scr[(scr.source_id==z.source_id.iloc[0])&(scr.method==('EB_Shrinkage' if k else 'ZeroShot'))].iloc[0]
   assert (sr.accepted,sr.false_pass,sr.feasible)==(a['passed'],a['false'],a['feasible'])
   summary[str(k)]=a
  print(summary)
  z['adjusted']=z.mu+shift
  z.loc[z.anchor,['adjusted','lower5','L5','U5']]=np.nan
  out=R/'results/table5_db109_worked_example.csv'
  z['order']=np.arange(1,21)
  z['tau2']=tau;z['sigma2']=var
  z['w5']=w
  z['local_shift']=shift
  z['anchor_mean']=e
  z['role']=np.where(z.anchor,'anchor','held out')
  z.to_csv(out,index=False)
  out.with_suffix('.json').write_text(json.dumps(summary,indent=2))
  z.iloc[:3][['density','crushing','absorption','cement','fly_ash','slag','water','sand','coarse','sp','rar','target']].to_csv(R/'deployment/example_anchors.csv',index=False)
  z.iloc[5:15][['density','crushing','absorption','cement','fly_ash','slag','water','sand','coarse','sp','rar']].to_csv(R/'deployment/example_new_mixes.csv',index=False)
for name,v in params.items():
 a=pd.DataFrame(v); assert len(a)==25 and np.isfinite(a.values).all()
 params[name]=dict(runs=v,mean=a.drop(columns='run').mean().to_dict())
(R/'deployment/calibration_params.json').write_text(json.dumps(params,indent=2,allow_nan=False))

