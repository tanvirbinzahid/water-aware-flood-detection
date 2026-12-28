"""The fifteen main comparisons with Holm correction (Section III-E, supplement Table S26): paired t-test over seeds of the pooled
flood-water IoU, test events fixed. Reads the metrics of each run and writes results_ks/stats_v6c.json."""
import json

import numpy as np
from scipy import stats

J = lambda f: json.load(open(f))
ks = lambda i, k='test': {s: J(f'results_ks/ks_moco_{i}_n212_s{s}.json')[k]['flood'] for s in range(7)}
tm = lambda i, k='test': {s: J(f'results_tm/tm_tmbase_{i}_n212_s{s}.json')[k]['flood'] for s in range(7)}
im = lambda pat, n=7: {s: J(pat.format(s))['test_flood'] for s in range(n)}
unet = {k: im(f'results_{p}_n212_s{{}}.json', n) for k, p, n in (('ev', 'im3/c3_S2', 10), ('pre', 'im3/c3_S21', 10), ('wc', 'im3b/c3wc_S2', 7), ('rand', 'im3b/c3rand_S2', 7))}
unet['sup'] = dict(enumerate(J('results_im3/sup_means.json')['event-only']['sup']['test']['vals']))   # eval_sup_means.py
r50 = {k: im(f'results_r50/r50{p}_n212_s{{}}.json') for k, p in (('ev', 'moco_S2'), ('pre', 'moco_S21'), ('wc', 'mocowc_S2'), ('rand', 'mocorand_S2'), ('ri_ev', 'rand_S2'), ('ri_pre', 'rand_S21'))}

TESTS = {   # name: (design, reference)
    'IM  WC channel - event-only': (unet['wc'], unet['ev']),
    'IM  wrong-chip channel - event-only': (unet['rand'], unet['ev']),
    'IM  WC suppression - event-only': (unet['sup'], unet['ev']),
    'IM  pre-event stacked - event-only': (unet['pre'], unet['ev']),
    'KS  WC suppression - event-only': (ks('ev', 'test_sup'), ks('ev')),
    'KS  WC channel - event-only': (ks('evwc'), ks('ev')),
    'KS  wrong-chip WC channel - event-only': (ks('evrand'), ks('ev')),
    'KS  pre-event - event-only': (ks('evpre'), ks('ev')),
    'SSL MoCo - random init (event-only, IM)': (r50['ev'], r50['ri_ev']),
    'SSL MoCo - random init (stacked, IM)': (r50['pre'], r50['ri_pre']),
    'IM-R50 WC channel - event-only': (r50['wc'], r50['ev']),
    'IM-R50 wrong-chip channel - event-only': (r50['rand'], r50['ev']),
    'KS  pre+WC channel - pre-event': (ks('evprewc'), ks('evpre')),
    'KS-TM WC suppression - event-only': (tm('ev', 'test_sup'), tm('ev')),
    'KS-TM pre-event - event-only': (tm('evpre'), tm('ev')),
}
out = {}
for name, (a, b) in TESTS.items():
    d = np.array([a[s] - b[s] for s in sorted(set(a) & set(b))])   # shared seeds
    out[name] = dict(delta=float(d.mean()), n=len(d), pos=int((d > 0).sum()), p=float(stats.ttest_1samp(d, 0).pvalue))
prev = 0.0
for i, name in enumerate(sorted(out, key=lambda k: out[k]['p'])):   # Holm step-down
    prev = min(1.0, max(prev, (len(out) - i) * out[name]['p']))
    out[name]['p_holm'] = prev
json.dump(out, open('results_ks/stats_v6c.json', 'w'), indent=1)
for name, r in out.items():
    print(f"{name:42s} {r['delta']:+.4f}  {r['pos']}/{r['n']} seeds  p = {r['p']:.2g}  Holm p = {r['p_holm']:.2g}")
