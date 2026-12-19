from base import *
from sklearn.ensemble import ExtraTreesRegressor as ET
from sklearn.preprocessing import StandardScaler,RobustScaler
from sklearn.pipeline import make_pipeline
from sklearn.neural_network import MLPRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern,WhiteKernel,ConstantKernel
from sklearn.model_selection import cross_val_predict
from scipy.spatial.distance import cdist
from scipy.stats import norm
from lightgbm import LGBMRegressor
from concurrent.futures import ProcessPoolExecutor
import warnings,importlib.metadata as md
def train(job):
 run,(fit,cal,test),features=job
 path=O/f'run{run}.csv'
 if path.exists():return run
 seed=2026121601+run
 x=fit[features].to_numpy(float)
 y=fit.target.to_numpy()
 z=pd.concat([cal,test],ignore_index=True)
 u=z[features].to_numpy(float)
 cv=list(GroupKFold(3).split(x,groups=fit.group))
 for a,b in cv:assert set(fit.group.iloc[a]).isdisjoint(fit.group.iloc[b])
 for scaler,name in [(RobustScaler(),'distance'),(StandardScaler(),'standard')]:
  scaler.fit(x)
  D=cdist(scaler.transform(u),scaler.transform(x))
  z[name]=D.min(1)
 z['neighbor']=y[np.argsort(D)[:,:5]].mean(1)
 z['role']=np.where(np.arange(len(z))<len(cal),'cal','test')
 z['run']=run
 z['repeat']=run//5
 for j,v in enumerate(scaler.transform(u).T):z[f'x{j}']=v
 def mlp(alpha,j=0):
  return make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(64,32),alpha=alpha,random_state=seed+j,max_iter=800,tol=1e-4,learning_rate_init=.01,early_stopping=False))
 models={'ExtraTrees':[ET(200,min_samples_leaf=k,random_state=seed) for k in [3,1]],'LightGBM':[LGBMRegressor(num_leaves=l,min_child_samples=m,learning_rate=r,n_estimators=n,random_state=seed,n_jobs=1,verbosity=-1,deterministic=True,force_col_wise=True) for l,m,r,n in [(15,15,.05,150),(31,8,.08,100)]],'GPR':[make_pipeline(StandardScaler(),GaussianProcessRegressor(kernel=ConstantKernel()*Matern(nu=2.5)+WhiteKernel(),normalize_y=True))],'MLP_Ensemble':[mlp(a) for a in [.001,1.]]}
 out=[]
 logs=[]
 for name,choices in models.items():
  with warnings.catch_warnings(record=True) as warn:
   warnings.simplefilter('always')
   oof=[cross_val_predict(m,x,y,cv=cv) for m in choices] if len(choices)>1 else []
   scores=[np.mean((y-v)**2) for v in oof]
   best=int(np.argmin(scores)) if scores else 0
   for index in (range(2) if name=='ExtraTrees' else [best]):
    if name=='ExtraTrees' and index!=best and index!=0:continue
    m=choices[index].fit(x,y)
    model=name if index==best else 'ExtraTrees_v1Anchor'
    p=z.copy()
    mu=m.predict(u)
    if name=='GPR':mu,sd=m.predict(u,return_std=True)
    if name=='MLP_Ensemble':
     ensemble=np.array([mu]+[mlp(m[-1].alpha,j).fit(x,y).predict(u) for j in range(1,10)])
     mu,sd=ensemble.mean(0),ensemble.std(0)
    if name=='ExtraTrees':
     trees=np.array([t.predict(u) for t in m.estimators_])
     sd=trees.std(0)
    for level in [80,90,95]:
     q=(100-level)/200
     if name=='ExtraTrees':lo,hi=np.quantile(trees,[q,1-q],axis=0)
     elif name=='LightGBM':
      lo,hi=np.sort([LGBMRegressor(**m.get_params()).set_params(objective='quantile',alpha=a).fit(x,y).predict(u) for a in [q,1-q]],axis=0)
      if level==90:sd=hi-lo
     else:lo,hi=mu-norm.isf(q)*sd,mu+norm.isf(q)*sd
     p[f'l{level}'],p[f'u{level}']=lo,hi
    p['mu'],p['disp']=mu,sd
    p['scale']=np.maximum(.001,sd) if name in ['GPR','MLP_Ensemble'] else np.maximum(1,ET(100,min_samples_leaf=10,random_state=seed).fit(x,abs(y-oof[index])).predict(u))
    out.append(p.assign(model=model))
    if name=='ExtraTrees' and best==0:out.append(p.assign(model='ExtraTrees_v1Anchor'))
    logs.append([name,index,best,str(scores),str(m),len(warn)])

 from sklearn.exceptions import ConvergenceWarning
 pd.DataFrame(logs,columns=['family','fit_index','chosen','cv_mse','parameters','warnings']).to_csv(O/f'config{run}.csv',index=False)
 pd.concat(out).to_csv(path.with_suffix('.tmp'),index=False)
 pd.DataFrame([dict(run=run,alpha=m[-1].alpha,convergence=sum(issubclass(v.category,ConvergenceWarning) for v in warn),warnings=len(warn),messages=str([str(v.message) for v in warn]))]).to_csv(O/f'mlp{run}.csv',index=False)
 path.with_suffix('.tmp').replace(path)
 return run,len(warn)
if __name__=='__main__':
 for job in runs():
  if job[0]%4==int(sys.argv[1]):print(train(job),flush=True)
