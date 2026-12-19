from base import *
log=pd.concat([pd.read_csv(O/f'mlp{i}.csv') for i in range(27)])
assert log.convergence.sum()==0
log.to_csv(T/'mlp_warnings.csv',index=False)
p=pd.read_csv(O/'predictions.csv',low_memory=False)
rows=[]
for i,x in p.query('model=="LightGBM" and run<25').groupby('run'):
 cfg=pd.read_csv(O/f'config{i}.csv').query('family=="LightGBM"').chosen.iloc[0]
 for cal in ['Pooled','SourceBalanced']:
  for side in ['90L','90one']:
   lo=x.l90
   lower=x['CQR_'+cal+side]
   rows.append(dict(run=i,calibration=cal,side=side,min_child_samples=[15,8][cfg],n=len(x),unique_lo=lo.nunique(),min_lo=lo.min(),median_lo=lo.median(),p95_lo=lo.quantile(.95),max_lo=lo.max(),Q=(lo-lower).median(),max_lo_minus_Q=lower.max(),accepted45=(lower>=45).sum(),accepted55=(lower>=55).sum(),note='Ordered pre-calibration l90. Unsorted q05 unavailable. Leaf-size causality untested.'))
a=pd.DataFrame(rows)
a.to_csv(T/'lgbm_cqr_tail_check.csv',index=False)
print(a.groupby(['calibration','side']).agg({'max_lo':'max','max_lo_minus_Q':'max','accepted45':'sum','accepted55':'sum'}))


