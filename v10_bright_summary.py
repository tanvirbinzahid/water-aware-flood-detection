"""Brightness test, summary (docs/preregistration.md, 2026-12-27, part 3). Reads results_v10/bright_{im,ks}_s*.json. -> results_v10/v10_bright.json"""
import glob, json
import numpy as np
from scipy import stats
L = lambda f: json.load(open(f)); iou = lambda c: c[0] / max(sum(c), 1); O = {}
ARMS = ['o-6', 'o-3', 'o0', 'o+3', 'o+6', 'matched']
for st, sh in (('im', 'cache_im/pre_shift_q75.json'), ('ks', 'cache_ks/test_GRD/pre_shift_q75.json')):
    F = sorted(glob.glob(f'results_v10/bright_{st}_s*.json')); 
    if not F: continue
    R = [L(f)['per_event'] for f in F]; SH = L(sh); K = [e for e, v in R[0].items() if v['evonly']['flood'][0] + v['evonly']['flood'][2] > 1000]
    I = {a: np.array([[iou(r[e][a]['flood']) for e in K] for r in R]) for a in ['evonly'] + ARMS}; s = np.array([SH[e][0] for e in K]); small = abs(s) <= 1; big = abs(s) > 3
    P = {a: np.array([iou(np.sum([r[e][a]['flood'] for e in r], 0)) for r in R]) for a in ['evonly'] + ARMS}; o = dict(seeds=len(F), events=len(K), small=int(small.sum()), big=[K[i] for i in np.where(big)[0]], arms={})
    print(st, 'seeds', len(F), 'events', len(K), 'small', o['small'], 'big', o['big'], 'evonly pooled %.3f macro %.3f' % (P['evonly'].mean(), I['evonly'].mean()))
    # check against the stored runs
    if st == 'im':
        for k, f in enumerate(F):
            for a, t in (('evonly', 'c3_S2'), ('o0', 'c3_S21')):
                q = L(f"results_im3/{t}_n212_s{L(f)['seed']}.json"); c = np.sum([x['flood'] for x in q['per_chip']], 0); assert abs(iou(c) - P[a][k]) < 2e-3, (f, a, iou(c), P[a][k])
        print('  check: event-only and unshifted runs equal the stored results')
    for a in ARMS:
        d = (I[a] - I['evonly']).mean(0); v = (I[a] - I['o0']).mean(0); r = dict(pooled=float(P[a].mean()), dmacro=float(d.mean()), dsmall=float(d[small].mean()), l001=int((d < -.01).sum()), l005=int((d < -.05).sum()), worst=float(d.min()), worst_ev=K[int(d.argmin())],
             l005small=int((d[small] < -.05).sum()), vs_raw_small=float(v[small].mean()), p_small=float(stats.wilcoxon(v[small]).pvalue) if a != 'o0' and np.any(v[small]) else None, neg_small=int((v[small] < 0).sum()), vs_raw_big={K[i]: [round(float(I['evonly'][:, i].mean()), 3), round(float(I['o0'][:, i].mean()), 3), round(float(I[a][:, i].mean()), 3)] for i in np.where(big)[0]})
        o['arms'][a] = r; print(f"  {a:8s} pooled {r['pooled']:.3f} dmacro {r['dmacro']:+.3f} | |shift|<=1: d {r['dsmall']:+.3f}, vs raw {r['vs_raw_small']:+.3f} ({r['neg_small']}/{o['small']} lower, p={r['p_small']}), <-.05 {r['l005small']} | all: <-.01 {r['l001']} <-.05 {r['l005']} worst {r['worst']:+.3f} {r['worst_ev']} | big {r['vs_raw_big'] if a in ('o0', 'matched') else ''}")
    O[st] = o
json.dump(O, open('results_v10/v10_bright.json', 'w'), indent=1)
