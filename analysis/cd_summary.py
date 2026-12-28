"""Summary of cd_baseline.py (pre-registered 2026-12-05 03:10): pooled and event-macro flood IoU of every classical configuration
per split, next to the learned event-only model and the best learned design (same event populations as the learned summaries:
pooled over all events of the split, macro over events with > 1000 flood pixels on GEOID-Flood and > 0 on Kuro Siwo), and the
pre-registered checks C-H1..C-H3. Writes results_summary/cd_summary.json and .md."""
import json

import numpy as np

C = json.load(open('results_summary/cd_counts.json'))
iou = lambda c: c[0] / max(c[0] + c[1] + c[2], 1)
TEST_ACTS = ['321', '561', '445', '562', '411', '1111002', '277', '1111007', '205', '1111013']
U = json.load(open('results_summary/geoid_unseen.json')); G = json.load(open('results_geoid/geoid_summary.json'))
st = json.load(open('results_ks/stats_tgrs.json')); cv = json.load(open('results_ks_cv/cv_summary.json'))
SPLITS = {'ks_official': ('ks', TEST_ACTS, 0), 'ks_all43': ('ks', sorted(C['ks']), 0),
          'geoid_test': ('geoid_test', sorted(C['geoid_test']), 1000), 'geoid_heldout': ('geoid_heldout', sorted(C['geoid_heldout']), 1000),
          'geoid_unseen': ('geoid_test', U['unseen_events'], 1000)}
LEARN = {'ks_official': dict(ev=(st['ev']['pooled_flood_recomputed']['mean'], st['ev']['macro_flood']['mean'])),
         'ks_all43': dict(ev=(None, cv['event_macro']['ev'])),
         'geoid_test': dict(ev=(G['test']['ev']['pooled'], G['test']['ev']['macro'])),
         'geoid_heldout': dict(ev=(G['heldout']['ev']['pooled'], G['heldout']['ev']['macro'])),
         'geoid_unseen': dict(ev=(U['unseen']['ev']['pooled'], U['unseen']['ev']['macro']))}
cfgs = list(next(iter(C['ks'].values())))
out = {}
for sp, (ds, evs, minf) in SPLITS.items():
    D = C[ds]; evs = [e for e in evs if e in D]
    tf = {e: D[e][cfgs[0]][0] + D[e][cfgs[0]][2] for e in evs}
    big = [e for e in evs if tf[e] > minf]
    r = {c: dict(pooled=iou(np.sum([D[e][c] for e in evs], 0)), macro=float(np.mean([iou(D[e][c]) for e in big]))) for c in cfgs}
    out[sp] = dict(n_events=len(evs), n_macro=len(big), cfg=r, learned_ev=LEARN[sp]['ev'])
# ---- pre-registered checks (VV primary; key = metric used where pooled is unavailable)
def best(sp, m, band='VV', sup=''):
    r = out[sp]['cfg']; k = max((f'{m}_{t}_{band}{sup}' for t in ('chip', 'event')), key=lambda c: r[c]['pooled']); return k, r[k]
H = {}
for sp in out:
    met = 'macro' if out[sp]['learned_ev'][0] is None else 'pooled'; lev = out[sp]['learned_ev'][0 if met == 'pooled' else 1]
    allc = out[sp]['cfg']; top = max(allc, key=lambda c: allc[c][met])
    H.setdefault('C-H1', {})[sp] = dict(metric=met, best_classical=top, value=allc[top][met], learned_ev=lev, holds=allc[top][met] < lev)
    o, cd = best(sp, 'O'), best(sp, 'CD')
    H.setdefault('C-H2', {})[sp] = dict(O=o[0], O_val=o[1]['pooled'], CD=cd[0], CD_val=cd[1]['pooled'], holds=cd[1]['pooled'] > o[1]['pooled'])
    gO = best(sp, 'O', sup='_sup')[1]['pooled'] - best(sp, 'O')[1]['pooled']; gC = best(sp, 'CD', sup='_sup')[1]['pooled'] - best(sp, 'CD')[1]['pooled']
    H.setdefault('C-H3', {})[sp] = dict(sup_gain_O=gO, sup_gain_CD=gC, holds=gO > gC)
    H.setdefault('CDm_equals_CD', {})[sp] = max(abs(allc[c]['pooled'] - allc[c.replace('CDm', 'CD')]['pooled']) for c in allc if c.startswith('CDm'))
out['hypotheses'] = H
json.dump(out, open('results_summary/cd_summary.json', 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
L = ['| split | config | pooled | macro |', '|---|---|---|---|']
for sp in SPLITS:
    for c in cfgs:
        if c.endswith(('VV', 'VV_sup')) and not c.startswith('CDm'):
            L.append(f"| {sp} | {c} | {out[sp]['cfg'][c]['pooled']:.3f} | {out[sp]['cfg'][c]['macro']:.3f} |")
    L.append(f"| {sp} | learned event-only | {out[sp]['learned_ev'][0] if out[sp]['learned_ev'][0] is None else round(out[sp]['learned_ev'][0], 3)} | {out[sp]['learned_ev'][1]:.3f} |")
L += ['', json.dumps(H, indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))]
open('results_summary/cd_summary.md', 'w').write('\n'.join(L)); print('\n'.join(L))
