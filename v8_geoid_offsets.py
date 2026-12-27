"""v8: GEOID-Flood pre-event radiometry vs per-event gains (no labels used for the shift; stored cache_geoid/pre_shift_q75.json).
For scored events (>1000 flood px) of the test split (74) and held-out set (9): share with |VV q75 shift| > 3 dB, Spearman of |shift| with the
raw / matched pre-event gain over event-only (seed means), and the worst events of the matched model. Writes results_geoid/geoid_offsets_v8.json."""
import json
import numpy as np
from scipy import stats
GSEEDS = range(int(__import__('os').environ.get('GEOID_SEEDS', 5)))   # GEOID seeds 0-4; GEOID_SEEDS=3 reproduces v15

R = 'results_geoid'; iou = lambda c: c[0] / max(sum(c), 1)
SH = json.load(open('cache_geoid/pre_shift_q75.json'))
runs = {i: [json.load(open(f'{R}/geoid_moco_{i}_n212_s{s}.json')) for s in GSEEDS] for i in ('ev', 'evpre', 'evprem')}
PEK = {'test': 'per_event', 'heldout': 'per_event_heldout'}; out = {}
for split in ('test', 'heldout'):
    pe = {}
    for inp in runs:
        for r in runs[inp]:
            for e, d in r[PEK[split]].items():
                pe.setdefault(e, {}).setdefault(inp, []).append(iou(d['base']['flood'])); pe[e]['_tf'] = d['base']['flood'][0] + d['base']['flood'][2]
    ev = [e for e in pe if pe[e]['_tf'] > 1000 and all(len(pe[e].get(a, [])) == len(GSEEDS) for a in runs)]
    off = np.array([abs(SH[e][0]) for e in ev]); m = {a: np.array([np.mean(pe[e][a]) for e in ev]) for a in runs}
    o = dict(n=len(ev), share_gt3dB=float((off > 3).mean()), n_gt3dB=int((off > 3).sum()), median_abs_shift_vv=float(np.median(off)))
    for a in ('evpre', 'evprem'):
        d = m[a] - m['ev']; rho, p = stats.spearmanr(off, d)
        o[a] = dict(spearman_rho=float(rho), p=float(p), n_below_minus005=int((d < -0.05).sum()),
                    mean_gain_gt3dB=float(d[off > 3].mean()) if (off > 3).any() else None, mean_gain_le3dB=float(d[off <= 3].mean()))
    d = m['evprem'] - m['ev']; bad = np.argsort(d)[:5]
    o['worst5_matched'] = [dict(event=ev[i], d=float(d[i]), abs_vv_shift=float(off[i]), d_raw=float(m['evpre'][i] - m['ev'][i])) for i in bad]
    out[split] = o; print(split, json.dumps(o, indent=1))
json.dump(out, open(f'{R}/geoid_offsets_v8.json', 'w'), indent=1)
