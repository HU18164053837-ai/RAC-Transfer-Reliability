"""Run trusted local reference artifacts. All strengths are in MPa."""
import os
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
from pathlib import Path
import argparse,json,joblib
import pandas as pd,numpy as np
from scipy.linalg import cholesky
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--model',required=True,choices=['ExtraTrees','GPR','LightGBM','MLP'])
 p.add_argument('--mixes',required=True);p.add_argument('--anchors')
 p.add_argument('--target',type=float,default=45);p.add_argument('--out',default='predictions.csv')
 a=p.parse_args()
 if not np.isfinite(a.target):p.error('target must be finite')
 f='mlp_ensemble' if a.model=='MLP' else a.model.lower()
 obj=joblib.load(D/'models'/(f+'.joblib'))
 m=obj['model']
 q=json.loads((D/'calibration_params.json').read_text())[a.model]['mean']
 def matrix(d):
  X=d[obj['features']].to_numpy(float)
  if not len(X) or not np.isfinite(X).all() or (X<0).any() or (d.rar>100).any():p.error('Invalid mix inputs')
  return X
 def predict(x):
  if a.model=='ExtraTrees':
   y=m.predict(x);l,u=np.quantile([t.predict(x) for t in m.estimators_],[.05,.95],axis=0)
  elif a.model=='LightGBM':
   y=m.booster_.predict(x,num_threads=1);l,u=np.sort([t.booster_.predict(x,num_threads=1) for t in obj['quantiles']],axis=0)
  else:
   if a.model=='GPR':
    g=m[-1]
    if not hasattr(g,'L_'):
     K=g.kernel_(g.X_train_);K.flat[::len(K)+1]+=g.alpha
     g.L_=cholesky(K,lower=True)
    y,s=m.predict(x,return_std=True)
   else:
    v=np.array([t.predict(x) for t in m]);y,s=v.mean(0),v.std(0)
   l,u=y-1.6448536269514722*s,y+1.6448536269514722*s
  return y,l,u
 df=pd.read_csv(a.mixes);y,l,u=predict(matrix(df))
 out=pd.DataFrame({'row':np.arange(len(y))+1,'target_MPa':a.target})
 def add(k,b,prefix):
  out[prefix+'point']=y+b
  for kind,L,U in [('absolute',y,y),('CQR',l,u)]:
   for cal in ['Pooled','SourceBalanced']:
    r=q[f'{k}_{kind}_{cal}'];key=prefix+kind+'_'+cal
    out[key+'_L90']=L+b-r;out[key+'_U90']=U+b+r
    if kind=='CQR':out[key+'_empty']=L-r>U+r
  bound=y+b-q[f'{k}_lower']
  out[prefix+'lower90']=bound;out[prefix+'pass']=bound>=a.target
 add(0,0,'zero_')
 if a.anchors:
  z=pd.read_csv(a.anchors);k=len(z)
  if k not in [1,2,3,5] or not np.isfinite(z.target).all():p.error('Provide 1, 2, 3 or 5 measured trials with target in MPa')
  w=k*q['tau2']/(k*q['tau2']+q['sigma2'])
  b=w*(z.target.to_numpy()-predict(matrix(z))[0]).mean()
  out['weight']=w;out['shift']=b;add(k,b,'EB_')
 assert np.isfinite(out.select_dtypes('number')).all().all()
 out.to_csv(a.out,index=False)
if __name__=='__main__':main()
