from base import *
def read(n):return pd.read_csv(T/(n+'.csv'))
a=read('anchors_paired_deltas')
s=read('screening_after_anchors')
z=read('materials')
assert len(a)==768 and len(s)==1536 and len(z)==160
assert a.query("domain=='Main'").sources.eq(59).all()
assert z[['cliff','cliff_low','cliff_high','spearman']].notna().all().all()
assert read('anchor_fixed_diagnostics').query('k>0').groupby('run').S_cal.nunique().eq(1).all()
k=['model','strategy','k','interval','calibration']
den=s.pivot(index=k+['side','f_target'],columns='method',values='ScreeningYield').reset_index()
sel="strategy=='FarthestPoint' and interval=='CQR' and k!=2"
v=a.query("domain=='Main' and method=='EB_Shrinkage'").merge(den.query("side=='two' and f_target==45"),on=k).query(sel)
lines=[]
def show(x):
 t=x.round(4).to_string(index=False)
 lines.append('\n~~~\n'+t+'\n~~~\n')
 print(t)
for c in ['SourceBalanced','Pooled']:
 lines.append('### '+c+'，最后两列为 45 MPa 可行配方保留率')
 show(v.query('calibration==@c')['model k delta_width delta_score delta_RMSE delta_coverage ZeroShot EB_Shrinkage'.split()])
print(read('rebound').to_string(index=False))
