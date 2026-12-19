from intervals import *
from scipy.spatial.distance import cdist
def groups(x):
 return list(x.groupby('source_id').indices.values())
def ordering(x,draw,seed):
 rng=np.random.default_rng([2026121670,seed,draw+1])
 X=x.filter(regex='^x[0-9]+$').to_numpy()
 for i in groups(x):
  if draw>=0:yield rng.permutation(i)
  else:
   D=cdist(X[i],X[i])
   order=[np.linalg.norm(X[i]-X[i].mean(0),axis=1).argmin()]
   while len(order)<min(5,len(i)):
    dist=D[order].min(0)
    dist[order]=-1
    order.append(dist.argmax())
   yield i[order+list(np.setdiff1d(np.arange(len(i)),order))]
def prior(x):
 e=x.target-x.mu
 a=e.groupby(x.source_id)
 n=a.size()
 within=a.var().mul(n-1).sum()/(len(x)-len(n))
 between=((a.mean()-e.mean())**2*n).sum()/(len(n)-1)
 return max(0,(between-within)*(len(n)-1)/(len(x)-sum(n*n)/len(x))),within
def simulate(x,orders,k,w,minimum):
 idx=[];shift=[]
 e=(x.target-x.mu).to_numpy()
 for i in orders:
  if len(i)<minimum:continue
  assert not set(i[:k])&set(i[k:])
  idx.extend(i[k:])
  shift.extend([e[i[:k]].mean()*w if k else 0.]*(len(i)-k))
 j=np.array(idx,dtype=int)
 return e[j]-shift,(x.l90-x.mu).to_numpy()[j],(x.u90-x.mu).to_numpy()[j],x.source_id.to_numpy()[j],j
def execute(run):
 rows=[]; screens=[];diag=[]
 for m,x in pd.read_csv(O/f'run{run}.csv').groupby('model'):
  if m.endswith('Anchor'):continue
  c,t=[x[x.role==a].reset_index(drop=True) for a in ['cal','test']]
  tau,var=prior(c)
  zero={}
  for draw in range(-1,20):
   co=list(ordering(c,draw,2*run))
   to=list(ordering(t,draw,2*run+1))
   for k in [0,1,2,3,5]:
    if k==0 and draw!=-1:continue
    for method,w in ([('RawMeanShift',1),('EB_Shrinkage',k*tau/(k*tau+var))] if k else [('ZeroShot',0)]):
     a,l,u,s,_=simulate(c,co,k,w,6 if k else 1)
     b,L,U,h,j=simulate(t,to,k,w,10)
     if not len(j):continue
     ix=np.r_[0,np.where(h[1:]!=h[:-1])[0]+1]
     n=np.diff(np.r_[ix,len(j)])
     y=t.target.to_numpy()[j]; mu=t.mu.to_numpy()[j]
     highrca=t.rar.to_numpy()[j]>=50
     labels=list(zip(h[ix],t.group.to_numpy()[j[ix]],t.ref_no.to_numpy()[j[ix]],n))
     bounds=[];keys=[]
     for kind in ['absolute','CQR']:
      lc,uc,lt,ut=(l,u,L,U) if kind=='CQR' else (0,0,np.zeros_like(b),np.zeros_like(b))
      for bal in [True,False]:
       cal='SourceBalanced' if bal else 'Pooled'
       q=quant(np.maximum(lc-a,a-uc),s,.9,bal)
       one=quant(lc-a,s,.9,bal)
       if not k:zero[kind,cal]=q,one
       diag.append((run,m,draw,k,method,kind,cal,len(np.unique(s)),len(s),q,one))
       vals=[]
       for arm,err,(Q,D) in [(method,b,(q,one)),('ZeroShot',y-mu,zero[kind,cal])]:
        low,high=lt-Q,ut+Q
        score=high-low+20*(np.maximum(low-err,0)+np.maximum(err-high,0))
        vals.extend([err**2,abs(err),(err>=low)&(err<=high),high-low,score])
        if run<25 and method=='EB_Shrinkage':
         for side,v in [('two',Q),('one',D)]:
          bounds.append(y-err+lt-v)
          keys.append((arm,kind,cal,side))
       means=np.add.reduceat(np.array(vals),ix,axis=1)/n
       rows.extend((run,m,draw,k,method,kind,*lab,tau,var,w,q,cal,*v) for lab,v in zip(labels,means.T))
     if bounds:
      for target in [35,45,55]:
       good=y>=target
       acc=np.array(bounds)>=target
       sums=np.add.reduceat(np.array([acc,acc&~good,acc&good,acc&good&highrca]),ix,axis=2)
       den=np.add.reduceat(np.array([good,good&highrca]),ix,axis=1)
       for key,mat in zip(keys,sums.transpose(1,2,0)):
        screens.extend((run,m,draw,k,*key,target,*lab[:2],*v,*z) for lab,v,z in zip(labels,mat,den.T))
 pd.DataFrame(rows,columns='run model draw k method interval source_id group ref_no n tau2 within weight q calibration mse mae coverage width score zero_mse zero_mae zero_coverage zero_width zero_score'.split()).to_csv(O/f'local{run}.csv',index=False)
 pd.DataFrame(diag,columns='run model draw k method interval calibration S_cal N_cal q q_one'.split()).to_csv(O/f'fixed{run}.csv',index=False)
 if screens:
  v=pd.DataFrame(screens,columns='run model draw k method interval calibration side f_target source_id group accepted false_pass hit high_hit feasible high_feasible'.split())
  v['strategy']=np.where(v.draw<0,'FarthestPoint','Random')
  v.drop(columns='draw').groupby('run model strategy k method interval calibration side f_target source_id group'.split()).mean().to_csv(O/f'screen{run}.csv')
if __name__=='__main__':
 for i in range(27):
  if i%4==int(sys.argv[1]) and not (O/f'done{i}.txt').exists():
   assert (O/f'mlp{i}.csv').exists()
   execute(i)
   (O/f'done{i}.txt').write_text('v2.1')
   print(i,flush=True)
