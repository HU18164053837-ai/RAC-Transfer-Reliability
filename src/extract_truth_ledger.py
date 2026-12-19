from pathlib import Path
import pandas as pd, json,hashlib,csv,shutil
R=Path(__file__).resolve().parents[1]
R=R/'build'
T=D=R/'tables'
D.mkdir(exist_ok=True)
data={}; frames={}
for f in sorted(T.glob('*.csv')):
 if f.stem in ['priority','quadrants','bias_spearman','trajectory','pool_widths']:continue
 if f.stem in ['anchor_scal_diagnostics','rebound']:f=D/f.name

 with f.open(encoding='utf-8-sig') as h: rows=list(csv.DictReader(h))
 frames[f.stem]=pd.read_csv(f,low_memory=False)
 data[f.stem]=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),rows=rows)
assert len(data)==19
f=D/'pool_widths.csv'
with f.open(encoding='utf8') as h:data[f.stem]=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),rows=list(csv.DictReader(h)))
s=frames['shifts'].query("model!='ExtraTrees_v1Anchor'")
a=frames['anchor_sources'].query("domain=='Main' and ref in [36,82,109] and calibration=='SourceBalanced' and interval=='CQR' and strategy!='Random' and method!='RawMeanShift'").copy()
a['rmse']=a.mse**.5
panels=dict(quadrants=s.groupby(['model','quadrant']).size().reset_index(name='n'),bias_spearman=s.pivot(index='source_id',columns='model',values='bias').corr('spearman').reset_index(),priority=s[s.ref.isin([36,82,109])],trajectory=a,benchmark=frames['intervals'].query('level==90'),selection=frames['selection'].query("target==.8 and mode=='quota' and interval=='CQR_Pooled'"),scm=frames['materials'].query("rule=='Joint' and feature in ['scm','rar']"),screen=frames['screening_after_anchors'].query("strategy=='FarthestPoint' and calibration=='SourceBalanced' and side=='one' and interval=='absolute' and k==5"),paired=frames['anchors_paired_deltas'].query("domain=='Main' and strategy=='FarthestPoint' and method=='EB_Shrinkage' and calibration=='SourceBalanced' and interval=='CQR'"))
assert frames['mlp_warnings'].convergence.sum()==0 and len(frames['mlp_warnings'])==27
assert 12.277<panels['benchmark'].query("model=='MLP_Ensemble'").rmse.min()<12.278
md=['# Verified truth ledger','Raw strings preserve CSV precision. Each data file carries all reported bounds. Blank cells are undefined. Derived source diagnostics are descriptive.']
for f,v in data.items():md.append(f"- [{f}](data/{f}.csv) — {len(v['rows'])} rows, SHA-256 {v['sha256']}")
panels['eligibility_contrast']=frames['rebound']
for n,x in panels.items():
 md+=['## '+n,'| '+' | '.join(x.columns)+' |','|'+'---|'*len(x.columns)]+['|'+'|'.join(map(str,r))+'|' for r in x.values]
 if n in ['quadrants','bias_spearman','priority','trajectory']:x.to_csv(D/(n+'.csv'),index=False)
(R/'verified_truth_ledger.json').write_text(json.dumps(dict(raw=data,derived={n:json.loads(v.to_json(orient='records',double_precision=15)) for n,v in panels.items()}),ensure_ascii=False),encoding='utf8')
(R/'verified_truth_ledger.md').write_text('\n'.join(md),encoding='utf8')
for n in ['eligibility_contrast']:
 x=panels[n]
 print(x[[c for c in 'model ref k method f_target quadrant n distance discrepancy coherence bias coverage coverage_source rmse width score ScreeningYield FalsePassRate'.split() if c in x]+(list(x.columns[1:]) if n=='bias_spearman' else [])].round(4).to_string(index=False))



