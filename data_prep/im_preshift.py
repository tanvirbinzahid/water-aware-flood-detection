"""Per-event radiometric shift for flood_r50.py --prem (no labels used): for every ImpactMesh-Flood event (EMSR id; chips of
trainpool, val and test pooled), per band, shift = q75(event image, step 2) - q75(pre-event image, step 1) over finite pixels
of up to 200 random chips of the event (seed 0); mirrors geoid_preshift.py / ks_preshift.py.
Writes cache_im/pre_shift_q75.json {EMSR id: [VV, VH]}."""
import json

import numpy as np

C = 'cache_im'; D = {}
for sp in ('trainpool', 'val', 'test'):
    ids = json.load(open(f'{C}/{sp}_ids.json'))
    D[sp] = (np.array([i.split('_')[0] for i in ids]), np.load(f'{C}/{sp}_X.npy', mmap_mode='r'))
rng = np.random.RandomState(0); out = {}
for e in sorted(set().union(*[set(d[0].tolist()) for d in D.values()])):
    refs = [(sp, i) for sp, d in D.items() for i in np.where(d[0] == e)[0]]
    sel = [refs[j] for j in sorted(rng.permutation(len(refs))[:200])]
    x = np.stack([np.asarray(D[sp][1][i], np.float32) for sp, i in sel])        # (n, 4, 2, H, W)
    sh = []
    for b in range(2):
        E = x[:, 2, b].ravel(); P = x[:, 1, b].ravel()
        E = E[np.isfinite(E) & (E > -30)]; P = P[np.isfinite(P) & (P > -30)]
        sh.append(float(np.percentile(E, 75) - np.percentile(P, 75)) if len(E) and len(P) else 0.0)
    out[e] = sh
json.dump(out, open(f'{C}/pre_shift_q75.json', 'w'), indent=1)
a = np.array(list(out.values()))
print(len(out), 'events; |VV shift| median %.2f, >3 dB: %d' % (np.median(np.abs(a[:, 0])), int((np.abs(a[:, 0]) > 3).sum())))
