"""ImpactMesh-Flood with the MoCo ResNet-50 U-Net (results_r50): pooled flood IoU mean+-SD over 7 seeds, event-macro, events improved, worst event,
for event-only (r50moco_S2), WC channel (r50mocowc), wrong-chip (r50mocorand), pre-event (r50moco_S21). Writes results_summary/im_r50_table.md/json."""
import json, numpy as np
from scipy import stats
iou=lambda c: c[0]/max(sum(c),1)
def load(tag): return [json.load(open(f'results_r50/{tag}_n212_s{s}.json')) for s in range(7)]
A={'ev':load('r50moco_S2'),'wc':load('r50mocowc_S2'.replace('_S2','')+'' ) if False else load('r50mocowc_S2'),'rand':load('r50mocorand_S2'),'pre':load('r50moco_S21')}
ids=A['ev'][0]['test_ids']; ev=np.array([i.split('_')[0] for i in ids]); ho=np.array(A['ev'][0]['holdout'],bool)
for k,v in A.items():
    for r in v: assert r['test_ids']==ids
rng=np.random.default_rng(0); out={}; md=[]
def stat(mask,name):
    evs=sorted(set(ev[mask])); res={}
    def pooled(r): return iou(np.sum([r['per_chip'][i]['flood'] for i in np.where(mask)[0]],0))
    def perev(r): return np.array([iou(np.sum([r['per_chip'][i]['flood'] for i in np.where(mask&(ev==e))[0]],0)) for e in evs])
    fl={e:sum(A['ev'][0]['per_chip'][i]['flood'][0]+A['ev'][0]['per_chip'][i]['flood'][2] for i in np.where(mask&(ev==e))[0]) for e in evs}
    keep=[j for j,e in enumerate(evs) if fl[e]>0]
    P={k:np.array([pooled(r) for r in v]) for k,v in A.items()}
    M={k:np.array([perev(r)[keep] for r in v]).mean(0) for k,v in A.items()}
    for k in A:
        row=dict(pooled=[float(P[k].mean()),float(P[k].std(ddof=1))],macro=float(M[k].mean()),n_events=len(keep))
        if k!='ev':
            d=P[k]-P['ev']; de=M[k]-M['ev']; bs=[de[rng.integers(0,len(de),len(de))].mean() for _ in range(10000)]
            row.update(d=float(d.mean()),p=float(stats.ttest_1samp(d,0).pvalue),npos=int((d>0).sum()),d_macro=float(de.mean()),ci=[float(x) for x in np.percentile(bs,[2.5,97.5])],improved=int((de>=0).sum()),worst=float(de.min()))
        res[k]=row
    out[name]=res
stat(np.ones(len(ev),bool),'test'); stat(ho,'holdout')
for n,res in out.items():
    md.append(f'### {n}: events scored {res["ev"]["n_events"]}')
    for k,r in res.items(): md.append(f'{k}: pooled {r["pooled"][0]:.3f}±{r["pooled"][1]:.3f} macro {r["macro"]:.3f}'+(f' | d {r["d"]:+.3f} p={r["p"]:.3f} {r["npos"]}/7 | dmacro {r["d_macro"]:+.3f} [{r["ci"][0]:+.3f},{r["ci"][1]:+.3f}] improved {r["improved"]}/{r["n_events"]} worst {r["worst"]:+.3f}' if k!='ev' else ''))
open('results_summary/im_r50_table.md','w').write('\n'.join(md)); json.dump(out,open('results_summary/im_r50_table.json','w'),indent=1); print('\n'.join(md))
