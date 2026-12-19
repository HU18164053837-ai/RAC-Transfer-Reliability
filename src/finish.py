from evaluate import *
from PIL import Image
p=pd.read_csv(O/'predictions.csv',low_memory=False).query('run<25 and model=="ExtraTrees"')
a=p[p.CQR_Pooled80L>p.CQR_Pooled80U]
a[['run','record_id','source_id','CQR_Pooled80L','CQR_Pooled80U','target']].to_csv(T/'empty_sets.csv',index=False)
l=p.CQR_Pooled80L.to_numpy()
u=p.CQR_Pooled80U.to_numpy()
y=p.target.to_numpy()
setup(p)
from evaluate import W, reduce, total, counts
rows=[]
for name,v in [('empty_set_width',np.maximum(u-l,0)),('midpoint_score',np.maximum(u-l,0)+10*np.maximum(abs(y-(l+u)/2)-np.maximum(u-l,0)/2,0))]:
 report(rows,dict(metric=name),dict(sample=W@reduce(v)/total,source=W@(reduce(v)/counts)/W.sum(1)))
pd.DataFrame(rows).to_csv(T/'crossing_sensitivity.csv',index=False)
