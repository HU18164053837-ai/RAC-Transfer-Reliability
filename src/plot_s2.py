"""Plot held-out events without changing any event or score."""
from pathlib import Path
import pandas as pd,numpy as np, matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1]
stem=R/'figures/figS2_model_diagnostics'
d=pd.read_csv(stem.with_suffix('.csv'))
scores=pd.read_csv((R/('tables' if (R/'tables').exists() else 'results'))/'table2a_base_metrics.csv').set_index('model')
plt.rcParams.update({'font.family':'Arial','font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(2,4,figsize=(10,5.2),sharex=True,sharey='row',layout='constrained')
stats=[]
for i,(m,col) in enumerate(zip(['ExtraTrees','GPR','LightGBM','MLP'],['#0072B2','#D55E00','#008866','#AC588E'])):
 x=d[d.model==('MLP_Ensemble' if m=='MLP' else m)]
 assert len(x)==8680
 y=x.target;p=x.mu;e=p-y
 a,b=ax[:,i];a.set_title(m,weight='bold')
 for u,X,Y,lo,hi in [(a,y,p,0,115),(b,p,e,-55,55)]:
  badx=~X.between(0,115);bady=~Y.between(lo,hi);n=int((badx|bady).sum())
  stats.append([m,'parity' if u==a else 'residual',n,badx.sum(),bady.sum(),(badx&bady).sum(),X.min(),X.max(),Y.min(),Y.max()])
  u.scatter(X,Y,s=3,alpha=.15,c=col,edgecolors='none')
  u.set_xlim(0,115);u.set_ylim(lo,hi);u.grid(alpha=.14);u.set_xticks(range(0,111,20));u.tick_params(labelbottom=True)
  if n:
   note=f'{n} clipped (>115 MPa)\nMax {Y.max():.2f} MPa' if u==a else f'{n} events clipped\nMax error +{Y.max():.2f} MPa'
   u.text(.97 if u==a else .03,.02 if u==a else .97,note,ha='right' if u==a else 'left',va='bottom' if u==a else 'top',transform=u.transAxes,fontsize=7.5,weight='bold',color='#603251')
 for h in [1,.85,1.15]:a.plot([0,115],[0,115*h],color='.25',ls='-' if h==1 else '--',lw=.8)
 b.axhline(0,color='.2',lw=.8)
 row=scores.loc[m]
 a.text(.03,.97,"R²  %.3f\nRMSE  %.2f MPa\nMAE  %.2f MPa"%(row.r2,row.rmse,row.mae),va='top',transform=a.transAxes,fontsize=8)
 a.set_xlabel('Measured (MPa)');b.set_xlabel('Predicted (MPa)')
ax[0,0].set_ylabel('Predicted (MPa)');ax[1,0].set_ylabel('Predicted − measured (MPa)')
s=pd.DataFrame(stats,columns='model panel clipped x_out y_out both xmin xmax ymin ymax'.split())
print(s.to_string(index=False))
if (R/'qa').exists():s.to_csv(R/'qa/figS2_clipping.csv',index=False)
for ext in ['png','pdf']:fig.savefig(stem.with_suffix('.'+ext),dpi=600,bbox_inches='tight',pad_inches=.06)

