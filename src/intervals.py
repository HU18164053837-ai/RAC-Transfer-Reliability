from base import *
def quant(v,s,p,balanced):
 order=np.argsort(v)
 if balanced:
  _,i,n=np.unique(s,return_inverse=True,return_counts=True)
  threshold=p*(len(n)+1)
  if threshold>len(n)+1e-10:return np.inf
  idx=np.searchsorted(np.cumsum(1/n[i[order]]),threshold-1e-10)
 else:idx=int(np.ceil(p*(len(s)+1)-1e-10))-1
 return np.asarray(v)[order[idx]] if idx<len(order) else np.inf
def calibrate(x):
 a=x.role.eq('cal').to_numpy()
 s=x.source_id.to_numpy()[a]
 y=x.target.to_numpy()[a]
 mu=x.mu.to_numpy()
 scale=x.scale.to_numpy()
 result={}
 for level in [80,90,95]:
  lo=x[f'l{level}'].to_numpy()
  hi=x[f'u{level}'].to_numpy()
  for method in ['Pooled','SourceBalanced','ResidualAdaptive','CQR_Pooled','CQR_SourceBalanced']:
   balanced=method in ['SourceBalanced','CQR_SourceBalanced','ResidualAdaptive']
   l,u=(lo,hi) if method.startswith('CQR') else (mu,mu)
   w=scale if method=='ResidualAdaptive' else np.ones(len(x))
   score=(l[a]-y)/w[a]
   Q=quant(np.maximum(score,(y-u[a])/w[a]),s,level/100,balanced)
   result[f'{method}{level}L']=l-Q*w
   result[f'{method}{level}U']=u+Q*w
   if level>=90:result[f'{method}{level}one']=l-quant(score,s,level/100,balanced)*w
 for name,v in [('Distance',x.distance),('ModelDispersion',x.disp),('CQR_Width',x.u90-x.l90)]:
  result[name]=np.asarray(v)
  result[name+'Rank']=np.searchsorted(np.sort(v[a]),v,side='right')/sum(a)
 result['Joint']=np.maximum(result['DistanceRank'],result['ModelDispersionRank'])
 return pd.concat([x.reset_index(drop=True),pd.DataFrame(result)],axis=1)
if __name__=='__main__':
 data=[]
 for run in range(27):
  t=pd.read_csv(O/f'run{run}.csv')
  for m,x in t.groupby('model'):
   v=calibrate(x)
   data.append(v[v.role=='test'])
 pd.concat(data).to_csv(O/'predictions.csv',index=False)
