from compute_base_diagnostics import *
b=pd.read_csv(R/'figures/figS3_physical_interpretability.csv')
labels=dict(zip('density crushing absorption cement fly_ash slag water sand coarse sp rar'.split(),['RCA density','Crushing index','Water absorption','Cement','Fly ash','Slag','Water','Sand','Coarse aggregate','Superplasticizer','RCA replacement']))
fig=plt.figure(figsize=(10,6.6),layout='constrained')
gs=fig.add_gridspec(2,4,height_ratios=[1.75,1])
a=fig.add_subplot(gs[0,:])
scores=b.groupby(['feature','model']).normalized.mean().unstack()[M]*100
scores=scores.loc[scores.mean(axis=1).sort_values().index]
for j,m in enumerate(M):a.barh(np.arange(11)+(j-1.5)*.207,scores[m],height=.195,color=C[j],label=m)
a.set_yticks(range(11),[labels[f] for f in scores.index]);a.set_xlabel('Share of total permutation increase in RMSE (%)')
a.legend(frameon=False,loc='lower right');a.set_title('(a)  Permutation importance',loc='left',weight='bold')
axes=[]
for i,(f,l) in enumerate(zip(['water','cement','rar','absorption'],['Water (kg/m³)','Cement (kg/m³)','RCA replacement (%)','RCA absorption (%)'])):
 u=fig.add_subplot(gs[1,i],sharey=axes[0] if axes else None);axes.append(u)
 for j,m in enumerate(M):
  h=b[(b.feature==f)&(b.model==m)]
  u.plot(h.value,h.pdp,color=C[j],ls=['-','--','-.',':'][j],lw=1.8)
  print(f,m,int((np.diff(h.pdp)*(1 if i==1 else -1)<-1e-8).sum()))
 u.set_xlabel(l);u.grid(alpha=.18)
 if not i:u.set_ylabel('Mean prediction (MPa)');u.set_title('(b)  Partial dependence',loc='left',weight='bold')
 else:u.tick_params(labelleft=False)
save(fig,'figS3_physical_interpretability')
