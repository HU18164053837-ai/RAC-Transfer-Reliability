from pathlib import Path
import numpy as np,pandas as pd,ast,inspect,sklearn
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern,WhiteKernel,ConstantKernel
R=Path(__file__).resolve().parents[1]
X=R;A=R/'src/inputs'
(R/'build').mkdir(exist_ok=True)
x=pd.read_csv(A/'data/new_frozen.csv')
v=x['cement fly_ash slag water sand coarse rar sp'.split()].to_numpy(float)
edges=set();p=list(range(len(x)))
def root(i):
 while i!=p[i]:i=p[i]
 return i
for idx in x.groupby('source_id').indices.values():
 for i in idx:p[root(i)]=root(idx[0])
for i in range(len(x)):
 for j in i+1+np.flatnonzero((np.abs(v[i+1:]-v[i])<=np.array([1]*7+[.1])+1e-8).all(1)):
  edges.add((x.record_id.iat[i],x.record_id.iat[j]))
  p[root(j)]=root(i)
e=pd.read_csv(A/'results/verified_recipe_edges.csv')
assert len(edges)==556 and set(zip(e.record_a,e.record_b))==edges
d=x.assign(component=[root(i) for i in range(len(p))])
assert len(d[['group','component']].drop_duplicates())==d.group.nunique()==d.component.nunique()==99
train=(X/'src/train.py').read_text(encoding='utf8')
for code in ['ET(200,min_samples_leaf=k','for k in [3,1]','ET(100,min_samples_leaf=10','[(15,15,.05,150),(31,8,.08,100)]','deterministic=True,force_col_wise=True','n_jobs=1','kernel=ConstantKernel()*Matern(nu=2.5)+WhiteKernel(),normalize_y=True','hidden_layer_sizes=(64,32)','max_iter=800,tol=1e-4','learning_rate_init=.01,early_stopping=False']:assert code in train,code
assert sklearn.__version__=='1.9.1'
g=GaussianProcessRegressor(kernel=ConstantKernel()*Matern(nu=2.5)+WhiteKernel(),normalize_y=True)
assert g.alpha==1e-10 and g.optimizer=='fmin_l_bfgs_b' and g.n_restarts_optimizer==0
assert np.allclose(g.kernel.theta,0) and np.allclose(np.exp(g.kernel.bounds),[1e-5,1e5])
s="""Near-recipe edges: 556/556 identical. Components: 99/99 identical. Absolute tolerances: cement, fly ash, slag, water, sand and coarse aggregate 1 kg/m³ each, RCA replacement 1 percentage point, superplasticizer 0.1 kg/m³, numerical slack 1e-8.
ExtraTrees: 200 trees, minimum leaf 3 (fixed reference) or 1. Residual scale: 100 trees, minimum leaf 10.
LightGBM: (num_leaves, min_child_samples, learning_rate, n_estimators) = (15, 15, 0.05, 150) or (31, 8, 0.08, 100). Deterministic column-wise, one thread.
GPR: standardized inputs, normalized targets, Constant × Matérn(5/2) + White. Start 1, bounds 1e-5 to 1e5 for each kernel parameter. alpha=1e-10, L-BFGS-B, no restarts.
MLP: 64/32, L2 0.001 or 1, learning rate 0.01, tolerance 1e-4, maximum 800 iterations, early stopping disabled, ten seeds."""
(R/'build/design_check.txt').write_text(s,encoding='utf8')
print(s)
