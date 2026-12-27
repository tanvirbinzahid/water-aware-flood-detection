"""v10 part 1: how much of a design's per-event loss is only the effect of training a second model?
Pairs of models with the same seed (same labelled chips). Loss = flood IoU of the design minus event-only, per event.
Kuro Siwo official (7 seeds): results_ks vs results_ks_g8 (event-only trained twice). GEOID-Flood (5 seeds): results_geoid vs
results_v10/geoid_rt when present. The wrong-chip models are a second control: trained separately, no usable map information.
-> results_v10/v10_retrain.json"""
import glob, json, os
import numpy as np
from scipy import stats
L = lambda f: json.load(open(f)); iou = lambda c: c[0] / max(sum(c), 1); O = {}
def M(files, arm='base', key='per_event'):
    r = [{e: v[arm]['flood'] for e, v in L(f)[key].items()} for f in files]; return r
def merge(l): o = {}; [o.update(x) for x in l]; return o
def rep(st, nm, A, B, K):
    d = np.array([[iou(a[k]) - iou(b[k]) for k in K] for a, b in zip(A, B)]); m = d.mean(0); t = stats.ttest_1samp(d, 0).pvalue if len(d) > 2 else np.ones(len(K))
    r = dict(seeds=len(d), events=len(K), pairs=int(d.size), p001=int((d < -.01).sum()), p005=int((d < -.05).sum()), worst=float(d.min()), medabs=float(np.median(abs(d))),
             ev_any=int((d.min(0) < -.01).sum()), m001=int((m < -.01).sum()), m005=int((m < -.05).sum()), mworst=float(m.min()), mworst_ev=K[int(m.argmin())], dmacro=float(m.mean()), allneg005=int(((d < 0).all(0) & (m < -.05)).sum()),
             signeg=int(((t < .05) & (m < 0)).sum()), sigpos=int(((t < .05) & (m > 0)).sum()))
    O.setdefault(st, {})[nm] = r
    print(f"{st:9s} {nm:26s} pairs {r['p001']:3d}/{r['pairs']} ({100*r['p001']/r['pairs']:.1f}%) <-.05 {r['p005']:3d} worst {r['worst']:+.3f} med|d| {r['medabs']:.3f} | seed means: <-.01 {r['m001']:2d}/{r['events']} <-.05 {r['m005']} worst {r['mworst']:+.3f} ({r['mworst_ev']}) all seeds neg & <-.05 {r['allneg005']} | t<.05 neg {r['signeg']} pos {r['sigpos']}")
S = range(7); f = lambda d, i: [f'{d}/ks_moco_{i}_n212_s{s}.json' for s in S]
E = M(f('results_ks', 'ev')); K = [k for k, c in E[0].items() if c[0] + c[2] > 1000]; RT = M(f('results_ks_g8', 'ev'))
rep('ks', 'event-only retrained', RT, E, K); rep('ks', 'event-only (vs retrained)', E, RT, K)
for nm, d, i, a in (('suppression', 'results_ks', 'ev', 'sup'), ('conditioning', 'results_ks', 'evwc', 'base'), ('wrong-chip', 'results_ks', 'evrand', 'base'), ('raw pre-event', 'results_ks', 'evpre', 'base'), ('matched pre-event', 'results_ks_g8', 'evprem', 'base')):
    rep('ks', nm, M(f(d, i), a), E, K); rep('ks', nm + ' (vs retrained)', M(f(d, i), a), RT, K) if nm != 'suppression' else rep('ks', nm + ' (on retrained)', M(f('results_ks_g8', 'ev'), 'sup'), RT, K)
cv = lambda i, a='base': [merge([M([f'results_ks_cv/ks_moco_{i}_n212_s{s}_cv{q}.json'], a)[0] for q in range(5)]) for s in range(3)]
E = cv('ev'); K = [k for k, c in E[0].items() if c[0] + c[2] > 1000]
for nm, i, a in (('suppression', 'ev', 'sup'), ('conditioning', 'evwc', 'base'), ('raw pre-event', 'evpre', 'base'), ('matched pre-event', 'evprem', 'base')): rep('kscv', nm, cv(i, a), E, K)
g = lambda i: [f'results_geoid/geoid_moco_{i}_n212_s{s}.json' for s in range(5)]
E = M(g('ev')); K = [k for k, c in E[0].items() if c[0] + c[2] > 1000]; rt = sorted(glob.glob('results_v10/geoid_rt/geoid_moco_ev_n212_s*.json'))
if len(rt) == 5: rep('geoid', 'event-only retrained', M(rt), E, K); rep('geoid', 'event-only (vs retrained)', E, M(rt), K)
for nm, i, a in (('suppression', 'ev', 'sup'), ('conditioning', 'evwc', 'base'), ('wrong-chip', 'evrand', 'base'), ('raw pre-event', 'evpre', 'base'), ('matched pre-event', 'evprem', 'base')):
    rep('geoid', nm, M(g(i), a), E, K)
    if len(rt) == 5 and a == 'base': rep('geoid', nm + ' (vs retrained)', M(g(i), a), M(rt), K)
# ImpactMesh ResNet-50 (deterministic runs, so no retraining control; wrong-chip only)
fl = lambda d, t: [f'{d}/{t}_n212_s{s}.json' for s in range(7)]; r0 = [L(x) for x in fl('results_r50sup', 'r50moco_S2')]; ev = [i.split('_')[0] for i in r0[0]['test_ids']]
def im(runs, key='per_chip'):
    o = []
    for r in runs:
        q = {}
        for e, c in zip(ev, r[key]): q[e] = (np.array(q.get(e, [0, 0, 0])) + c['flood']).tolist()
        o.append(q)
    return o
E = im(r0); K = [k for k, c in E[0].items() if c[0] + c[2] > 0]
rep('im', 'suppression', im(r0, 'per_chip_sup'), E, K)
import re
print(sorted({re.sub(r'_s\d+.*', '', os.path.basename(x)) for x in glob.glob('results_r50/*.json')}))
for nm, d, t in (('conditioning', 'results_r50', 'r50mocowc_S2'), ('wrong-chip', 'results_r50', 'r50mocorand_S2'), ('raw pre-event', 'results_r50', 'r50moco_S21'), ('matched pre-event', 'results_r50sup', 'r50moco_S21m')):
    rep('im', nm, im([L(x) for x in fl(d, t)]), E, K)
json.dump(O, open('results_v10/v10_retrain.json', 'w'), indent=1)
