from pathlib import Path
import numpy as np,pandas as pd,joblib
R=Path(__file__).resolve().parents[1]
d=pd.read_csv(R/'src/inputs/data/new_frozen.csv')
rows=[]
for name,file in zip(['ExtraTrees','GPR','LightGBM','MLP'],['extratrees','gpr','lightgbm','mlp_ensemble']):
 a=joblib.load(R/'deployment/models'/(file+'.joblib'))
 F=a['features']; m=a['model']
 X=d[F].to_numpy(float);y=d.target.values
 def pred(x):
  if isinstance(m,list):return np.mean([i.predict(x) for i in m],0)
  if name=='LightGBM':return m.booster_.predict(x,num_threads=1)
  return m.predict(x)
 rng=np.random.default_rng(2026121628)
 base=np.mean((y-pred(X))**2)**.5
 for j,f in enumerate(F):
  x=X.copy()
  vals=[]
  for r in range(10):
   x[:,j]=rng.permutation(X[:,j])
   vals.append(np.mean((y-pred(x))**2)**.5-base)
  for v in np.linspace(*np.percentile(X[:,j],[5,95]),17):
   x[:,j]=v
   rows.append([name,f,v,pred(x).mean(),np.mean(vals),*vals])
 print(name,flush=True)
b=pd.DataFrame(rows,columns=['model','feature','value','pdp','delta_rmse']+['repeat'+str(i+1) for i in range(10)])
b['normalized']=b.delta_rmse/b.groupby('model').delta_rmse.transform('sum')*17
b.to_csv(R/'figures/figS3_physical_interpretability.csv',index=False)
print(b.groupby(['model','feature']).pdp.agg(lambda a:a.iloc[-1]-a.iloc[0]).unstack().T)
