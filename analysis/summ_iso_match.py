"""Summarise isolated brightness matching on Kuro Siwo (results_summary/iso_match_ks.json from iso_match_ks.py).
Variants: o original per-event q75 shift; a per-chip q75 (all pixels); a2 per-chip q75 over pixels valid in both images;
n no shift. Seeds 0-6, saved evprem models, official 10 test events. With and without events 562, 1111002.
Writes results_summary/iso_match_ks.md."""
import json

import numpy as np
from scipy import stats

D = json.load(open('results_summary/iso_match_ks.json')); C = D['counts']; V = D['variants']
iou = lambda c: c[0] / max(sum(c), 1)
EV = sorted(C['o']['0']); rng = np.random.default_rng(0)
out = ['| variant | subset | pooled IoU mean±SD (7 seeds) | Δ vs original [paired p, n+] | event-macro | Δ macro vs original [95% CI over events] | improved vs original |', '|---|---|---|---|---|---|---|']
R = {}
for sub, evs in (('all 10 events', EV), ('excl. 562 & 1111002', [e for e in EV if e not in ('562', '1111002')])):
    base = None
    for vk in ('o', 'a', 'a2', 'n'):
        pooled = np.array([iou(np.sum([C[vk][str(s)][e]['flood'] for e in evs], 0)) for s in range(7)])
        macro = np.array([np.mean([iou(C[vk][str(s)][e]['flood']) for s in range(7)]) for e in evs])
        if vk == 'o':
            base = (pooled, macro)
            out.append(f"| {vk} {V[vk]} | {sub} | {pooled.mean():.3f}±{pooled.std(ddof=1):.3f} | - | {macro.mean():.3f} | - | - |")
        else:
            d = pooled - base[0]; de = macro - base[1]
            bs = [de[rng.integers(0, len(de), len(de))].mean() for _ in range(10000)]; ci = np.percentile(bs, [2.5, 97.5])
            p = stats.ttest_1samp(d, 0).pvalue if np.any(d) else float('nan')
            out.append(f"| {vk} {V[vk]} | {sub} | {pooled.mean():.3f}±{pooled.std(ddof=1):.3f} | {d.mean():+.3f} [p={p:.3f}, {int((d > 0).sum())}/7] | {macro.mean():.3f} | {de.mean():+.3f} [{ci[0]:+.3f},{ci[1]:+.3f}] | {int((de >= 0).sum())}/{len(evs)} |")
            R[f'{vk}|{sub}'] = dict(d=float(d.mean()), p=float(p), de=float(de.mean()), ci=[float(x) for x in ci])
out += ['', '| event | original | per-chip a | per-chip a2 | no shift |', '|---|---|---|---|---|']
for e in ('562', '1111002'):
    out.append(f"| {e} | " + ' | '.join(f"{np.mean([iou(C[vk][str(s)][e]['flood']) for s in range(7)]):.3f}" for vk in ('o', 'a', 'a2', 'n')) + ' |')
open('results_summary/iso_match_ks.md', 'w').write('\n'.join(out)); json.dump(R, open('results_summary/iso_match_summary.json', 'w'), indent=1)
print('\n'.join(out))
