from base import *
from scipy.stats import rankdata
from scipy.sparse import csr_matrix
groups=sorted(d.group.unique())
B=np.random.default_rng(2026121699).multinomial(99,np.ones(99)/99,2000)
np.savetxt(O/'bootstrap.csv',B,delimiter=',',header=','.join(groups),comments='',fmt='%d')
def bands(values):
 return np.nanquantile(values,[.025,.975],method='nearest',axis=0) if np.any(~np.isnan(values)) else [np.nan,np.nan]
def report(rows,key,metrics):
 row=dict(key)
 for name,v in metrics.items():
  row[name]=v[0]
  row[name+'_low'],row[name+'_high']=bands(v[1:])
 rows.append(row)
def weights(ids):
 return np.vstack([np.ones(len(ids)),B[:,[groups.index(i) for i in ids]]])
def ratio(a,b):
 return np.divide(a,b,out=np.full_like(a,np.nan,dtype=float),where=b>0)
def setup(x):
 global W,source,counts,reduce,total
 source,idx=np.unique(x.source_id,return_inverse=True)
 W=weights(x.groupby('source_id').group.first())
 counts=np.bincount(idx)
 reduce=lambda v:np.bincount(idx,weights=v,minlength=len(source))
 total=W@counts
def avg(v):
 v=np.asarray(v)
 if np.isinf(v).any():return np.where(W@np.isinf(v)>0,np.inf,W@np.where(np.isfinite(v),v,0))
 return W@v
def screen(x,m):
 y=x.target.to_numpy()
 for threshold in range(30,56,5):
  feasible=y>=threshold
  for rule in ['mu']+[a+b for a in ['Pooled','SourceBalanced','CQR_Pooled','CQR_SourceBalanced'] for b in ['90L','90one','95one']]:
   accepted=x[rule].to_numpy()>=threshold
   metrics={}
   for name,den,num in [('false_pass',accepted,~feasible),('yield',feasible,accepted),('high_RCA',feasible&(x.rar.to_numpy()>=50),accepted)]:
    a,b=reduce(den&num),reduce(den)
    metrics[name]=ratio(W@a,W@b)
    metrics[name+'_source']=ratio(W@np.nan_to_num(ratio(a,b)),W@(b>0))
   report(screens,dict(model=m,threshold=threshold,rule=rule),metrics)
def calibration(x,m):
 y=x.target.to_numpy()
 err=x.mu.to_numpy()-y
 for level in [80,90,95]:
  for method in ['Pooled','SourceBalanced','ResidualAdaptive','CQR_Pooled','CQR_SourceBalanced']:
   low,high=[x[method+str(level)+k].to_numpy() for k in 'LU']
   hit=(low<=y)&(y<=high)
   width=high-low
   score=width+200/(100-level)*(np.maximum(low-y,0)+np.maximum(y-high,0))
   metrics={}
   for name,v in [('coverage',hit),('width',width),('score',score),('mae',abs(err)),('mse',err**2)]:
    a=reduce(v)
    metrics[name]=avg(a)/total
    metrics[name+'_source']=avg(a/counts)/W.sum(1)
   metrics['rmse']=np.sqrt(metrics.pop('mse'))
   report(intervals,dict(model=m,method=method,level=level,infinite=int(np.isinf(width).sum()),crossed=int((width<0).sum())),metrics)
   if method=='Pooled' and level==90:
    q=x.assign(error=err,square=err**2,hit=hit,delta=y-x.neighbor).groupby('source_id').agg(ref=('ref_no','min'),distance=('standard','mean'),coverage=('hit','mean'),bias=('error','mean'),mse=('square','mean'),discrepancy=('delta','mean'))
    q['variance']=q.mse-q.bias**2
    q['coherence']=q.bias**2/q.mse
    q.discrepancy=q.discrepancy.abs()
    q['quadrant']=np.where(q.distance>=q.distance.median(),'far','near')+np.where(q.discrepancy>=q.discrepancy.median(),'_high','_low')
    q['worst10']=q.coverage.rank(method='first')<=10
    shifts.append(q.assign(model=m).reset_index())
def masks(x,m):
 blocks=list(x.groupby('run').indices.items())
 for rule in ['Distance','ModelDispersion','CQR_Width','Joint','Random']:
  values=[]
  for run,i in blocks:
   c=cal[run,m]
   if rule=='Random':
    rng=np.random.default_rng([2026121650,run])
    a=rng.random((100,len(i)))
    b=rng.random((100,len(c)))
   else:a=x[rule].to_numpy()[i][None,:];b=c[rule].to_numpy()[None,:]
   values.append((i,a,b,np.argsort(np.argsort(a,kind='stable'),kind='stable')))
  for mode in ['quota','threshold']:
   for target in [1,.9,.8,.7,.5]:
    mask=np.ones((len(a),len(x)),bool)
    if target<1:
     for i,a,b,ranks in values:
      mask[:,i]=ranks<np.ceil(target*len(i)) if mode=='quota' else a<=np.quantile(b,target,axis=1,method='higher')[:,None]
    yield dict(model=m,rule=rule,mode=mode,target=target),mask
def material(x,key,M):
 binder=x.cement+x.fly_ash+x.slag
 features=dict(w_b=x.water/binder,binder=binder,scm=(x.fly_ash+x.slag)/binder,agg=(x.sand+x.coarse)/binder,rar=x.rar,absorption=x.absorption,crushing=x.crushing,density=x.density)
 y=x.target.to_numpy()
 hit=(y>=x.CQR_Pooled90L.to_numpy())&(y<=x.CQR_Pooled90U.to_numpy())
 for label,binmask in zip(['0','1-49','50-99','100'],[x.rar==0,(x.rar>0)&(x.rar<50),(x.rar>=50)&(x.rar<100),x.rar==100]):
  a=reduce(binmask*M.mean(0))
  report(bins,dict(key,bin=label),dict(retention=ratio(W@a,W@reduce(binmask)),coverage=ratio(W@reduce(binmask*M.mean(0)*hit),W@a)))
 retention=np.array([reduce(a)/counts for a in M])
 rejected=retention<.5
 for name,v in features.items():
  mean=reduce(v)/counts
  out={}
  for label,mask in [('mostly_rejected',rejected),('retained',~rejected)]:
   r=mask.mean(0)
   out[label]=ratio(W@(r*mean),W@r)
  out['mean_n_mostly_rejected']=W@rejected.mean(0)
  rho=np.mean([np.corrcoef(rankdata(t),rankdata(mean))[0,1] for t in retention])
  if True:
   # Source means, sign positive when mostly rejected publications have larger values.
   diff=np.sign(mean[:,None]-mean)
   kernel=diff*((rejected.astype(float).T@(~rejected))/len(M))
   denom=rejected.astype(float).T@(~rejected)/len(M)
   out['cliff']=ratio(((W@kernel)*W).sum(1),((W@denom)*W).sum(1))
  report(audits,dict(key,feature=name,spearman=rho,n_sources=len(mean)),out)
def selective(x,m):
 y=x.target.to_numpy()
 err=x.mu.to_numpy()-y
 reps=x['repeat'].to_numpy()
 for key,M in masks(x,m):
  if key['target']==.8 and key['mode']=='quota':material(x,key,M)
  accepted=np.array([reduce(a) for a in M])
  absent=np.array([[sum(reduce(a&(reps==r))==0) for r in range(5)] for a in M])
  rate=M.mean(0)
  n=W@accepted.mean(0)
  retain=n/total
  sr=W@(accepted.mean(0)/counts)/W.sum(1)
  for method in ['CQR_Pooled','CQR_SourceBalanced']:
   miss=(y<x[method+'90L'].to_numpy())|(y>x[method+'90U'].to_numpy())
   hits=np.array([reduce(a&~miss) for a in M])
   cov=np.nan_to_num(ratio(hits,accepted))
   metrics=dict(retention=retain,rmse=np.sqrt(ratio(W@reduce(rate*err**2),n)),mae=ratio(W@reduce(rate*abs(err)),n),coverage=ratio(W@hits.mean(0),n),survivor=ratio(W@cov.mean(0),W@(accepted>0).mean(0)),zero=W@cov.mean(0)/W.sum(1),service=W@(hits.mean(0)/counts)/W.sum(1),absent=W@(accepted==0).mean(0))
   report(select,dict(key,interval=method,repeat_absent_mean=absent.mean(),repeat_min=absent.mean(0).min(),repeat_max=absent.mean(0).max()),metrics)
   for kind,bad in [('two',miss),('lower',y<x[method+'90one'].to_numpy())]:
    for unit,ret,den,div in [('sample',retain,total,1),('source',sr,W.sum(1),counts)]:
     slope=W@(reduce(rate*bad)/div)/den
     full=W@(reduce(bad)/div)/den
     cut=ratio(1-ret,full-slope)
     report(costs,dict(key,interval=method,miss=kind,unit=unit),dict(intercept=1-ret,slope=slope,full_slope=full,break_even=cut,**{f'cost_{k}':1-ret+k*slope for k in [1,2,3,5,8,10,15,20]}))
if __name__=='__main__':
 from intervals import calibrate
 cal={}
 for i in range(25):
  for m,x in pd.read_csv(O/f'run{i}.csv').groupby('model'):
   cal[i,m]=calibrate(x).query('role=="cal"')
 intervals=[];screens=[];select=[];bins=[];audits=[];costs=[];shifts=[]
 for m,x in pd.read_csv(O/'predictions.csv').query('run<25').groupby('model'):
  x=x.reset_index(drop=True)
  setup(x)
  calibration(x,m)
  if not m.endswith('Anchor'):
   screen(x,m)
   selective(x,m)
  print(m,flush=True)
  for n,v in [('intervals',intervals),('screening',screens),('selection',select),('replacement',bins),('materials',audits),('costs',costs)]:pd.DataFrame(v).to_csv(T/(n+'.csv'),index=False)
  pd.concat(shifts).to_csv(T/'shifts.csv',index=False)
