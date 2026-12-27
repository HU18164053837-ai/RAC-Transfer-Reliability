from pathlib import Path
import numpy as np,pandas as pd,matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];O=R/'build/outputs'
d=pd.read_csv(O/'predictions.csv',usecols='model run role record_id group target mu'.split()).query("run<25 and role=='test' and model!='ExtraTrees_v1Anchor'")
B=pd.read_csv(O/'bootstrap.csv')
assert np.array_equal(B.values,np.random.default_rng(2026121699).multinomial(99,np.ones(99)/99,2000))
ref=pd.read_csv(R/'results/intervals.csv')
M=['ExtraTrees','GPR','LightGBM','MLP'];C=['#0072B2','#D55E00','#008866','#AC588E']
plt.rcParams.update({'font.family':'Arial','font.size':9,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
def save(fig,n):
 for ext in ['png','pdf']:fig.savefig(R/'figures'/(n+'.'+ext),dpi=600,bbox_inches='tight',pad_inches=.06)
if __name__=='__main__':
 fig,ax=plt.subplots(2,4,figsize=(10,5.1),sharey='row',layout='constrained')
 out=[]
 d.to_csv(R/'figures/figS2_model_diagnostics.csv',index=False)
 lim=[min(-5,np.floor(d.mu.min()/10)*10),np.ceil(d[['mu','target']].max().max()/10)*10]
 for i,m in enumerate(M):
  key=m if i<3 else 'MLP_Ensemble'
  x=d[d.model==key];assert len(x)==8680
  y=x.target;p=x.mu;e=p-y
  Z=pd.DataFrame(dict(n=1,y=y,sq=y*y,err=e**2,ab=e.abs())).groupby(x.group).sum().loc[B.columns]
  n,s,ss,se,ae=(np.vstack([np.ones(99),B.values])@Z.values).T
  row=dict(model=m)
  for k,v in dict(rmse=np.sqrt(se/n),mae=ae/n,r2=1-se/(ss-s*s/n)).items():
   row[k]=v[0];row[k+'_low'],row[k+'_high']=np.quantile(v[1:],[.025,.975],method='nearest')
  for k in list(row)[1:7]:assert abs(row[k]-ref[ref.model==key].iloc[0][k])<1e-6
  out.append(row)
  a,b=ax[:,i];a.set_title(m,weight='bold')
  for u,X,Y in [(a,y,p),(b,p,e)]:
   u.scatter(X,Y,s=3,alpha=.14,c=C[i],edgecolors='none',rasterized=True)
   u.set_xlim(lim);u.grid(alpha=.13)
  a.set_ylim(lim)
  for f in [1,.85,1.15]:a.plot(lim,np.array(lim)*f,color='.25',ls='-' if f==1 else '--',lw=.8)
  b.axhline(0,color='.2',lw=.8)
  a.text(.03,.97,"R²  %.3f\nRMSE  %.2f MPa\nMAE  %.2f MPa"%(row['r2'],row['rmse'],row['mae']),va='top',transform=a.transAxes,fontsize=8,bbox=dict(fc='white',ec='none',alpha=.84))
  a.set_xlabel('Measured (MPa)');b.set_xlabel('Predicted (MPa)')
 ax[0,0].set_ylabel('Predicted (MPa)');ax[1,0].set_ylabel('Predicted − measured (MPa)')
 z=pd.DataFrame(out);print(z.to_string(index=False));z.to_csv(R/'results/table2a_base_metrics.csv',index=False)
 save(fig,'figS2_model_diagnostics')
