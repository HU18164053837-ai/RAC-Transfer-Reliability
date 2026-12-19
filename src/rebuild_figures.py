from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np,pandas as pd
from PIL import Image
R=Path(__file__).resolve().parents[1]
import sys
D=R/('build/tables' if '--computed' in sys.argv else 'results')
F=R/'build/figures';F.mkdir(parents=True,exist_ok=True)
def get(n):return pd.read_csv(D/(n+'.csv'))
M=['ExtraTrees','GPR','LightGBM','MLP_Ensemble']
C=['#0072B2','#D55E00','#009E73','#CC79A7','#333333','#E69F00']
marks='os^DXv'
plt.rcParams.update({'font.family':'Arial','font.size':9.5,'axes.titlesize':10,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True,'axes.edgecolor':'#555555','xtick.labelsize':9,'ytick.labelsize':9,'pdf.fonttype':42,'lines.linewidth':1.55})
def dot(i):return dict(color=C[i],marker=marks[i],ms=4.6,mec='white',mew=.45)
def legend(fig,labels,y=.01,dash=False):
 hs=[Line2D([],[],**dict(dot(i),marker='' if dash and i==len(labels)-1 else ('o' if y==.068 else marks[i])),ls='--' if dash and i==len(labels)-1 else '-',markevery=None) for i in range(len(labels))]
 fig.legend(hs,labels,ncol=len(labels),loc='lower center',bbox_to_anchor=(.5,y),frameon=False,columnspacing=1.25,handletextpad=.45,handlelength=1.8)
def save(f,name,frames):
 f.canvas.draw()
 labels=[v.get_text() for v in f.findobj(mpl.text.Text) if v.get_visible() and v.get_text()]
 assert not any('_' in t for t in labels),labels
 (F/(name+'.labels.txt')).write_text(chr(10).join(labels),encoding='utf8')
 if not isinstance(frames,list):frames=[frames]
 pd.concat(frames,ignore_index=True).to_csv(F/(name+'.csv'),index=False)
 for e in ['png','pdf']:f.savefig(F/(name+'.'+e),dpi=600,facecolor='white')
 plt.close(f)
 if (R/'qa').exists():
  im=Image.open(F/(name+'.png'));im.thumbnail((840,920));im.save(R/'qa'/(name+'.png'))
def forest(ax,t,fields,labels,metric,scale,ref,xlab):
 for j,m in enumerate(M):
  a=t[t.model==m].set_index(fields[0]).loc[fields[1]]
  x=a[metric]*scale
  ax.errorbar(x,np.arange(len(x))+(j-1.5)*.193,xerr=[x-a[metric+'_low']*scale,a[metric+'_high']*scale-x],ls='none',capsize=1.8,elinewidth=1.1,**dict(dot(j),marker='o' if metric=='coverage_source' else marks[j]))
 ax.set_yticks(range(len(labels)),labels);ax.set_ylim(len(labels)-.45,-.55)
 ax.grid(axis='x',color='#eeeeee');ax.axvline(ref,ls=':',lw=1,color='.2');ax.set_xlabel(xlab)
 for y in np.arange(.5,len(labels)-1):ax.axhline(y,color='.88',lw=.6)
a=get('intervals').query('level==90 and model in @M')
methods=['Pooled','SourceBalanced','ResidualAdaptive','CQR_Pooled','CQR_SourceBalanced']
labels=['Pooled','Source-balanced','Adaptive','Pooled CQR','Balanced CQR']
f,(l,r)=plt.subplots(1,2,figsize=(9.2,4.65),gridspec_kw={'width_ratios':[1,1.22]})
f.subplots_adjust(left=.145,right=.98,bottom=.225,top=.91,wspace=.24)
forest(l,a,('method',methods),labels,'coverage_source',100,90,'Source-equal coverage (%)')
l.set_title('(a)  Coverage by calibration method',loc='left')
r.set_title('(b)  Width and interval score',loc='left')
for j,m in enumerate(M):
 for i,method in enumerate(methods):
  z=a[(a.model==m)&(a.method==method)].iloc[0]
  r.errorbar(z.width,z.score,xerr=[[z.width-z.width_low],[z.width_high-z.width]],yerr=[[z.score-z.score_low],[z.score_high-z.score]],color=C[j],marker=marks[i],ms=6,mec='white',mew=.65,lw=.8,alpha=.9)
r.set(xlabel='Mean full width (MPa)',ylabel='Event-weighted interval score (MPa)');r.grid(color='.93')
legend(f,M[:3]+['MLP'],.068)
f.legend([Line2D([],[],color='.25',ls='',marker=marks[i],ms=5) for i in range(5)],labels,ncol=5,loc='lower center',bbox_to_anchor=(.5,.004),frameon=False,handlelength=1,columnspacing=1.2)
save(f,'fig1_interval_cost',a)
a=get('materials').query("rule=='Joint' and target==.8 and feature in ['scm','rar','binder','w_b','absorption']")
b=get('shifts').query('model in @M')
f=plt.figure(figsize=(8.5,8.65))
ax=f.add_axes([.205,.702,.755,.25])
forest(ax,a,('feature',['scm','rar','binder','w_b','absorption']),['SCM fraction','RCA replacement','Binder','Water / binder','Absorption'],'cliff',1,0,'Cliff’s δ  (mostly rejected versus retained)')
f.text(.025,.97,'(a)  Material composition at the 80% joint quota',weight='bold',fontsize=11)
legend(f,M[:3]+['MLP'],.595)
f.text(.025,.57,'(b)  Publication shifts and residual interval coverage',weight='bold',fontsize=11)
gs=f.add_gridspec(2,2,left=.093,right=.90,bottom=.08,top=.524,hspace=.30,wspace=.14)
for j,m in enumerate(M):
 ax=f.add_subplot(gs[j//2,j%2]);v=b[b.model==m]
 ax.set(xlim=(0,9.5),ylim=(-1,45),xticks=[0,2,4,6,8],yticks=[0,10,20,30,40])
 ax.set_title(m.split('_')[0],pad=3)
 ax.tick_params(labelleft=j%2==0,labelbottom=j>=2)
 ax.axvline(v.distance.median(),color='.43',ls=':',lw=.9);ax.axhline(v.discrepancy.median(),color='.43',ls=':',lw=.9)
 sc=ax.scatter(v.distance,v.discrepancy,c=100*v.coverage,cmap='viridis',vmin=0,vmax=100,s=16,edgecolors='white',linewidth=.3)
 for ref,pos in [(109,(.25,29)),(82,(2.15,34)),(36,(5.1,24))]:
  z=v[v.ref==ref].iloc[0]
  ax.annotate('DB'+str(ref),(z.distance,z.discrepancy),xytext=pos,fontsize=8.4,arrowprops=dict(arrowstyle='-',lw=.75,color='.2'),bbox=dict(fc='white',ec='none',pad=.35))
f.text(.019,.3,'Absolute mean 5-NN discrepancy (MPa)',rotation=90,ha='center',va='center')
f.text(.5,.025,'Mean standardized 1-NN distance',ha='center')
f.colorbar(sc,cax=f.add_axes([.925,.113,.014,.36]),ticks=[0,25,50,75,100]);f.text(.93,.49,'Hit (%)',ha='center',fontsize=8)
save(f,'fig2_scm_and_shift',[a,b])
rules=['Distance','ModelDispersion','CQR_Width','Joint','Random']
labs=['Distance','Dispersion','CQR width','Joint','Random']
def grid(n,height,ys,xlab,bottom=.2):
 f,A=plt.subplots(n,4,figsize=(10.1,height),sharey='row',sharex=True,squeeze=False)
 f.subplots_adjust(left=.078,right=.985,bottom=bottom,top=1-.32/height,wspace=.12,hspace=.20)
 for j,m in enumerate(M):
  A[0,j].set_title(m.split('_')[0])
  for i in range(n):
   ax=A[i,j];ax.grid(axis='y',color='.90',lw=.7)
   if j==0:ax.set_ylabel(ys[i])
 f.text(.53,.54/height,xlab,ha='center')
 return f,A
for screen in [True,False]:
 if screen:
  order=['mu','Pooled90L','SourceBalanced90L','CQR_Pooled90L','CQR_SourceBalanced90L']
  a=get('screening').query('threshold in [35,45,55] and rule in @order')
  ys=['False-pass rate (%)','Feasible yield (%)'];xx='threshold';yy=['false_pass','yield'];xl='Target strength (MPa)'
 else:
  order=rules;a=get('selection').query("mode=='quota' and interval=='CQR_Pooled'").copy();a['achieved_pct']=100*a.retention
  ys=['RMSE (MPa)','Source service (%)'];xx='achieved_pct';yy=['rmse','service'];xl='Sample retention (%)'
 f,A=grid(2,4.85,ys,xl,.215)
 for j,m in enumerate(M):
  for h,rule in enumerate(order):
   v=a[(a.model==m)&(a.rule==rule)].sort_values(xx)
   for i,k in enumerate(yy):
    ax=A[i,j];ax.plot(v[xx],v[k]*(1 if k=='rmse' else 100),**dot(h),ls=['-','--','-.','-',':'][h])
    ax.set_xticks([35,45,55] if screen else [50,60,70,80,90,100])
    ax.set_xlim((32,58) if screen else (47,103))
    if k!='rmse':ax.set_ylim(-2,46 if i==0 else 100)
 legend(f,['Point','Pooled','Source-balanced','Pooled CQR','Balanced CQR'] if screen else labs)
 save(f,'fig3_screening' if screen else 'figS1_selection',a)
a=get('costs').query("mode=='quota' and target==.8 and interval=='CQR_Pooled' and unit=='sample' and miss=='two'")
f,A=grid(1,3.05,['Cost (test units)'],'Miss penalty ratio, λ',.34)
x=np.arange(1,21)
for j,m in enumerate(M):
 for i,r in enumerate(rules):
  z=a[(a.model==m)&(a.rule==r)].iloc[0]
  A[0,j].plot(x,z.intercept+z.slope*x,markevery=(i,5),**dot(i))
 A[0,j].plot(x,z.full_slope*x,ls='--',color=C[5],lw=1.8)
 A[0,j].set(xticks=[1,5,10,15,20],ylim=(0,2.65))
legend(f,labs+['Full retention'],dash=True)
save(f,'fig4_cost_frontier',a)
a=get('anchors_paired_deltas').query("domain=='Main' and method=='EB_Shrinkage' and calibration=='SourceBalanced' and strategy=='FarthestPoint'")
b=get('screening_after_anchors').query("strategy=='FarthestPoint' and calibration=='SourceBalanced' and f_target==45 and side=='one' and interval=='absolute'")
f,A=grid(3,6.9,['Δ width (MPa)','Δ RMSE (MPa)','Feasible yield (%)'],'Local trials per publication',.155)
for j,m in enumerate(M):
 for i,k in enumerate(['delta_width','delta_RMSE']):
  ax=A[i,j];ax.axhline(0,ls=':',color='.35',lw=1)
  for h,kind in enumerate(['CQR','absolute'] if i==0 else ['CQR']):
   z=a[(a.model==m)&(a.interval==kind)].sort_values('k')
   ax.errorbar(z.k+(h-.5)*.12 if not i else z.k,z[k],yerr=[z[k]-z[k+'_low'],z[k+'_high']-z[k]],capsize=2,elinewidth=.95,**dot(h if not i else 4))
  ax.set_ylim(-18 if i==0 else -5.2,.4)
 ax=A[2,j]
 for h,arm in enumerate(['ZeroShot','EB_Shrinkage']):
  z=b[(b.model==m)&(b.method==arm)].sort_values('k')
  ax.plot(z.k,100*z.ScreeningYield,**dot(3 if not h else 2),ls='-' if h else '--')
  if h:
   for v in z.itertuples():ax.text(v.k,100*v.ScreeningYield+3.65,f'{100*v.FalsePassRate:.1f}%',ha='center',fontsize=8,color='#004f3b')
 ax.set(xticks=[1,2,3,5],xlim=(.35,5.65),ylim=(0,42))
f.legend([Line2D([],[],**dot(i),ls='--' if i==3 else '-') for i in [0,1,4,3,2]],['CQR width','Residual width','RMSE','Matched zero-shot','EB residual'],ncol=5,loc='lower center',frameon=False,bbox_to_anchor=(.5,.01))
save(f,'fig5_local_recalibration',[a,b])




