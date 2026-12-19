from evaluate import *
x=pd.concat([pd.read_csv(O/f'local{i}.csv') for i in range(27)])
x['domain']=np.select([x.run==25,x.run==26],['New_to_Old','Old_to_New'],'Main')
x['strategy']=np.select([x.k==0,x.draw<0],['ZeroShot','FarthestPoint'],'Random')
keys=['domain','model','strategy','k','method','interval','calibration']
rows=[]
ledger=[];paired=[]
for key,a in x.groupby(keys):
 q=a.groupby(['source_id','group'],as_index=False).agg(n=('n','mean'),ref=('ref_no','min'),mse=('mse','mean'),mae=('mae','mean'),coverage=('coverage','mean'),width=('width','mean'),score=('score','mean'),**{v:(v,'mean') for v in ['zero_mse','zero_width','zero_score','zero_coverage']})
 ids=dict(zip(keys,key))
 ledger.append(q.assign(**ids))
 if key[0]=='Main':w=weights(q.group)
 else:
  comp,ix=np.unique(q.group,return_inverse=True)
  w=np.vstack([np.ones(len(q)),np.random.default_rng(2026121699).multinomial(len(comp),np.ones(len(comp))/len(comp),2000)[:,ix]])
 def mean(v):
  v=np.asarray(v)
  return np.where(w@np.isinf(v)>0,np.inf,(w@(np.where(np.isfinite(v),v,0)*q.n.to_numpy()))/(w@q.n.to_numpy()))
 order=np.argsort(q.coverage.to_numpy())
 tail=np.ceil(w.sum(1)*.1)
 mass=np.minimum(w[:,order],np.maximum(0,tail[:,None]-w[:,order].cumsum(1)+w[:,order]))
 report(rows,dict(ids,sources=len(q),records=int(q.n.sum()),infinite_fraction=np.isinf(a.q).mean()),dict(rmse=np.sqrt(mean(q.mse)),mae=mean(q.mae),coverage=w@q.coverage.to_numpy()/w.sum(1),width=mean(q.width),score=mean(q.score),worst_decile=(mass@q.coverage.to_numpy()[order])/tail))

 if ids['k']:
  report(paired,dict(ids,sources=len(q),records=int(q.n.sum())),dict(delta_RMSE=np.sqrt(mean(q.mse))-np.sqrt(mean(q.zero_mse)),delta_width=mean(q.width-q.zero_width),delta_score=mean(q.score-q.zero_score),delta_coverage=w@(q.coverage-q.zero_coverage).to_numpy()/w.sum(1)))
r=pd.DataFrame(rows)
r[r.calibration=='SourceBalanced'].to_csv(T/'anchors.csv',index=False)
r[r.calibration=='Pooled'].to_csv(T/'anchors_pooled.csv',index=False)
pd.DataFrame(paired).to_csv(T/'anchors_paired_deltas.csv',index=False)
pd.concat(ledger).to_csv(T/'anchor_sources.csv',index=False)
del x
a=pd.concat([pd.read_csv(O/f'fixed{i}.csv') for i in range(27)])
a['domain']=np.select([a.run==25,a.run==26],['New_to_Old','Old_to_New'],'Main')
a['strategy']=np.select([a.k==0,a.draw<0],['ZeroShot','FarthestPoint'],'Random')
a['level']=.9*(1+1/np.where(a.calibration=='Pooled',a.N_cal,a.S_cal))
a.groupby(keys+['run','S_cal','N_cal','level'])[['q','q_one']].mean().to_csv(T/'anchor_fixed_diagnostics.csv')
a=pd.concat([pd.read_csv(O/f'screen{i}.csv') for i in range(25)])
rows=[]
cols='model strategy k method interval calibration side f_target'.split()
for key,v in a.groupby(cols):
 assert v.source_id.nunique()==59 and len(v)==295
 b=v.groupby(['source_id','group']).mean(numeric_only=True).reset_index()
 w=weights(b.group)
 def count(name):return w@b[name].to_numpy()
 report(rows,dict(zip(cols,key),sources=len(b),evaluation_k=0 if key[3]=='ZeroShot' else key[2]),dict(FalsePassRate=ratio(count('false_pass'),count('accepted')),ScreeningYield=ratio(count('hit'),count('feasible')),HighRCA_Yield=ratio(count('high_hit'),count('high_feasible')),n_accepted=count('accepted')))
pd.DataFrame(rows).to_csv(T/'screening_after_anchors.csv',index=False)
