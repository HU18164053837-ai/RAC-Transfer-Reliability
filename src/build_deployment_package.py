from pathlib import Path
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,json,warnings,joblib
from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import GroupKFold
R=Path(__file__).resolve().parents[1]
D=R/'deployment'
S=R/'src/train.py'
src=S.read_text(encoding='utf8')
exec(src[src.index('from sklearn.ensemble'):src.index('def train')])
F='density crushing absorption cement fly_ash slag water sand coarse sp rar'.split()
fit=pd.read_csv(R/'src/inputs/data/new_frozen.csv')
assert len(fit)==1736 and fit.group.nunique()==99
x=fit[F].to_numpy(float)
y=fit.target.to_numpy()
seed=2026121628
cv=list(GroupKFold(3).split(x,groups=fit.group))
import textwrap
exec(textwrap.dedent(src[src.index(' def mlp'):src.index(' out=[]')]))
log={}
for name,choices in models.items():
 fn=D/'models'/(name.lower()+'.joblib')
 with warnings.catch_warnings(record=True) as warn:
  warnings.simplefilter('always')
  scores=[float(np.mean((y-cross_val_predict(m,x,y,cv=cv))**2)) for m in choices] if len(choices)>1 else []
  best=int(np.argmin(scores)) if scores else 0
  model=choices[best].fit(x,y)
  extra=[]
  if name=='LightGBM':extra=[LGBMRegressor(**model.get_params()).set_params(objective='quantile',alpha=a).fit(x,y) for a in [.05,.95]]
  if name.startswith('MLP'):model=[model]+[mlp(model[-1].alpha,j).fit(x,y) for j in range(1,10)]
  if name=='GPR':del model[-1].L_
  n=sum(issubclass(w.category,ConvergenceWarning) for w in warn)
  log[name]=dict(cv_mse=scores,index=best,seed=seed,convergence=n)
  print(name,log[name],flush=True)
  if name.startswith('MLP'):assert not n
  joblib.dump(dict(features=F,model=model,quantiles=extra),fn,compress=('lzma',5) if name=='ExtraTrees' else 3)
(D/'fit.json').write_text(json.dumps(log,indent=2))

