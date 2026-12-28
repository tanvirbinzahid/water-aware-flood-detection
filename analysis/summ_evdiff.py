"""evdiff analysis (pre-registered docs/preregistration.md 2026-12-01 22:10): explicit dB-difference stacking [event, event - raw pre-event]
vs raw stacking evpre and matched stacking evprem, Kuro Siwo official split, 212 labels, seeds 0-6 (paired). Reports pooled and
event-macro flood IoU, paired changes, events improved, per-event IoU on 562 and 1111002, and the same without those two events.
Writes results_summary/evdiff_summary.json / .md."""
import json

import numpy as np
from scipy import stats

iou = lambda c: c[0] / max(sum(c), 1)
L = lambda pat: [json.load(open(pat.format(s=s))) for s in range(7)]
A = {'ev': L('results_ks/ks_moco_ev_n212_s{s}.json'), 'evpre': L('results_ks/ks_moco_evpre_n212_s{s}.json'),
     'evdiff': L('results_ks_tgrs/ks_moco_evdiff_n212_s{s}.json'), 'evprem': L('results_ks_g8/ks_moco_evprem_n212_s{s}.json')}
EV = sorted(A['ev'][0]['per_event']); rng = np.random.default_rng(0); out = {}
md = ['| arm | subset | pooled IoU mean±SD (7 seeds) | Δ vs ev [p, n+] | event-macro | Δ macro vs ev [95% CI] | improved/n | worst event Δ | 562 | 1111002 |', '|---|---|---|---|---|---|---|---|---|---|']
for sub, evs in (('all 10', EV), ('excl. 562, 1111002', [e for e in EV if e not in ('562', '1111002')])):
    P = {k: np.array([iou(np.sum([r['per_event'][e]['base']['flood'] for e in evs], 0)) for r in v]) for k, v in A.items()}
    M = {k: np.array([np.mean([iou(r['per_event'][e]['base']['flood']) for r in v]) for e in evs]) for k, v in A.items()}
    for k in ('ev', 'evpre', 'evdiff', 'evprem'):
        row = dict(pooled=[float(P[k].mean()), float(P[k].std(ddof=1))], macro=float(M[k].mean()))
        if k != 'ev':
            d = P[k] - P['ev']; de = M[k] - M['ev']; bs = [de[rng.integers(0, len(de), len(de))].mean() for _ in range(10000)]
            row.update(d=float(d.mean()), p=float(stats.ttest_1samp(d, 0).pvalue), npos=int((d > 0).sum()), d_macro=float(de.mean()),
                       ci=[float(x) for x in np.percentile(bs, [2.5, 97.5])], improved=int((de >= 0).sum()), worst=float(de.min()))
        if sub == 'all 10':
            row['e562'] = float(np.mean([iou(r['per_event']['562']['base']['flood']) for r in A[k]]))
            row['e1111002'] = float(np.mean([iou(r['per_event']['1111002']['base']['flood']) for r in A[k]]))
        out[f'{k}|{sub}'] = row
        md.append(f"| {k} | {sub} | {row['pooled'][0]:.3f}±{row['pooled'][1]:.3f} | " + (f"{row['d']:+.3f} [p={row['p']:.3f}, {row['npos']}/7]" if k != 'ev' else '-')
                  + f" | {row['macro']:.3f} | " + (f"{row['d_macro']:+.3f} [{row['ci'][0]:+.3f},{row['ci'][1]:+.3f}]" if k != 'ev' else '-')
                  + f" | " + (f"{row['improved']}/{len(evs)}" if k != 'ev' else '-') + f" | " + (f"{row['worst']:+.3f}" if k != 'ev' else '-')
                  + f" | " + (f"{row['e562']:.3f} | {row['e1111002']:.3f}" if 'e562' in row else '- | -') + ' |')
# direct contrasts
for a, b in (('evdiff', 'evpre'), ('evdiff', 'evprem')):
    P = {k: np.array([iou(np.sum([r['per_event'][e]['base']['flood'] for e in EV], 0)) for r in v]) for k, v in A.items()}
    d = P[a] - P[b]; out[f'{a}-{b}'] = dict(d=float(d.mean()), p=float(stats.ttest_1samp(d, 0).pvalue), npos=int((d > 0).sum()))
    md.append(f"\n{a} - {b}: pooled {d.mean():+.3f} (p={out[f'{a}-{b}']['p']:.3f}, {int((d > 0).sum())}/7 seeds)")
open('results_summary/evdiff_summary.md', 'w').write('\n'.join(md)); json.dump(out, open('results_summary/evdiff_summary.json', 'w'), indent=1)
print('\n'.join(md))
