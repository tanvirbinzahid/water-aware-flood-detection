"""Pre-registered analysis (docs/preregistration.md, 2026-12-19 01:38) of TerraMind-base + matched pre-event image (evprem) on the
Kuro Siwo official test split, paired with the stored TerraMind event-only (ev) and raw pre-event (evpre) runs, seeds 0-6.
  TM-H1: seed-mean flood IoU of evprem on events 562 and 1111002 vs TerraMind event-only (repaired) and evpre (improved).
  TM-H2: the other eight events, per-event change evprem - evpre >= -0.01 on at least 7 of 8 and mean change >= -0.01
         (bootstrap 95% CI over the 8 events).
  Secondary (uncorrected): pooled and event-macro flood IoU, paired t over seeds; events improved vs event-only (R/10),
         worst event; suppression on top of evprem.
Writes results_tm/tm_evprem_summary.json and prints a report. Usage: python summ_tm_evprem.py"""
import glob
import json

import numpy as np
from scipy import stats

R = 'results_tm'
FAIL = ['562', '1111002']
SEEDS = list(range(7))


def iou(c):
    c = np.asarray(c, float)
    return float(c[0] / max(c.sum(), 1))


def load(inp):
    runs = {}
    for s in SEEDS:
        f = f'{R}/tm_tmbase_{inp}_n212_s{s}.json'
        runs[s] = json.load(open(f))
    return runs


RUNS = {inp: load(inp) for inp in ('ev', 'evpre', 'evprem')}
EVENTS = sorted(RUNS['ev'][0]['per_event'], key=int)
for inp, runs in RUNS.items():
    for s, r in runs.items():
        assert r['n'] == 212 and r['steps'] == 2400 and r['seed'] == s and r['inp'] == inp, (inp, s)
        assert sorted(r['per_event'], key=int) == EVENTS, (inp, s)


def per_event(inp, key='base'):
    """[seed, event] flood IoU."""
    return np.array([[iou(RUNS[inp][s]['per_event'][e][key]['flood']) for e in EVENTS] for s in SEEDS])


def pooled(inp, key='base'):
    out = []
    for s in SEEDS:
        c = sum(np.asarray(RUNS[inp][s]['per_event'][e][key]['flood'], float) for e in EVENTS)
        out.append(iou(c))
    return np.array(out)


def boot_ci(x, B=10000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x)
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(B)]
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


A = {k: per_event(k.split('+sup')[0], key='sup' if k.endswith('+sup') else 'base')
     for k in ('ev', 'evpre', 'evprem', 'ev+sup', 'evpre+sup', 'evprem+sup')}
P = {k: pooled(k.split('+sup')[0], key='sup' if k.endswith('+sup') else 'base') for k in A}
# validation: per-seed pooled IoU equals each run's stored test score and the published TerraMind summary (results_tm)
for k in A:
    inp, key = k.split('+sup')[0], ('test_sup' if k.endswith('+sup') else 'test')
    for s in SEEDS:
        assert abs(P[k][s] - RUNS[inp][s][key]['flood']) < 1e-9, (k, s)
TMS = json.load(open(f'{R}/tm_summary.json'))
for k, name in (('ev', 'TerraMind event-only'), ('ev+sup', 'TerraMind + WC suppression'), ('evpre', 'TerraMind + pre-event'),
                ('evpre+sup', 'TerraMind + pre-event + WC sup')):
    assert np.allclose(P[k], TMS[name]['per_seed'], atol=1e-9), k
M = {k: A[k].mean(0) for k in A}                       # seed-mean per-event IoU
idx = {e: i for i, e in enumerate(EVENTS)}
out = dict(events=EVENTS, seeds=SEEDS)

# ---- TM-H1
h1 = {}
for e in FAIL:
    i = idx[e]
    h1[e] = dict(ev=float(M['ev'][i]), evpre=float(M['evpre'][i]), evprem=float(M['evprem'][i]),
                 evprem_per_seed=[float(v) for v in A['evprem'][:, i]],
                 reaches_event_only=bool(M['evprem'][i] >= M['ev'][i]), above_evpre=bool(M['evprem'][i] > M['evpre'][i]))
if all(h1[e]['reaches_event_only'] for e in FAIL):
    v1 = 'SUPPORTED'
elif all(h1[e]['above_evpre'] for e in FAIL):
    v1 = 'PARTLY SUPPORTED'
else:
    v1 = 'NOT SUPPORTED'
out['TM_H1'] = dict(events=h1, verdict=v1)

# ---- TM-H2
others = [e for e in EVENTS if e not in FAIL]
d_oth = np.array([M['evprem'][idx[e]] - M['evpre'][idx[e]] for e in others])
n_ok = int((d_oth >= -0.01).sum())
v2 = 'SUPPORTED' if (n_ok >= 7 and d_oth.mean() >= -0.01) else 'NOT SUPPORTED'
out['TM_H2'] = dict(deltas={e: float(d) for e, d in zip(others, d_oth)}, n_not_worse_0p01=n_ok, n=len(others),
                    mean=float(d_oth.mean()), ci95=boot_ci(d_oth), verdict=v2)


# ---- secondary
def paired(a, b):
    d = a - b
    t = stats.ttest_rel(a, b)
    return dict(mean=float(d.mean()), sd=float(d.std(ddof=1)), seeds_positive=int((d > 0).sum()), t=float(t.statistic),
                p=float(t.pvalue))


sec = {}
for k in A:
    sec[k] = dict(pooled_mean=float(P[k].mean()), pooled_sd=float(P[k].std(ddof=1)), macro_mean=float(A[k].mean(1).mean()),
                  macro_sd=float(A[k].mean(1).std(ddof=1)))
    if k != 'ev':
        d = M[k] - M['ev']
        sec[k].update(improved_vs_ev=int((d >= 0).sum()), n_events=len(EVENTS), worst_vs_ev=float(d.min()),
                      worst_event=EVENTS[int(d.argmin())])
sec['contrasts'] = {
    'evprem - evpre (pooled)': paired(P['evprem'], P['evpre']),
    'evprem - evpre (macro)': paired(A['evprem'].mean(1), A['evpre'].mean(1)),
    'evprem - ev (pooled)': paired(P['evprem'], P['ev']),
    'evprem - ev (macro)': paired(A['evprem'].mean(1), A['ev'].mean(1)),
    'evprem+sup - evprem (pooled)': paired(P['evprem+sup'], P['evprem']),
}
d_all = M['evprem'] - M['evpre']
sec['evprem - evpre per event (10)'] = dict(mean=float(d_all.mean()), ci95=boot_ci(d_all),
                                             wilcoxon_p=float(stats.wilcoxon(d_all).pvalue))
out['secondary'] = sec
out['per_event_mean'] = {k: {e: float(M[k][idx[e]]) for e in EVENTS} for k in M}
json.dump(out, open(f'{R}/tm_evprem_summary.json', 'w'), indent=1)

print('TM-H1:', v1)
for e in FAIL:
    h = h1[e]
    print(f"  event {e}: ev {h['ev']:.3f}  evpre {h['evpre']:.3f}  evprem {h['evprem']:.3f}  per seed {[round(v, 3) for v in h['evprem_per_seed']]}")
print(f"TM-H2: {v2}  ({n_ok}/{len(others)} of the other events change >= -0.01; mean {d_oth.mean():+.4f} CI {out['TM_H2']['ci95']})")
for e, d in out['TM_H2']['deltas'].items():
    print(f'  {e:>8s} {d:+.4f}')
print('Secondary (uncorrected):')
for k in ('ev', 'evpre', 'evprem', 'ev+sup', 'evpre+sup', 'evprem+sup'):
    r = sec[k]
    extra = f"  improved vs ev {r['improved_vs_ev']}/10  worst {r['worst_vs_ev']:+.3f} ({r['worst_event']})" if k != 'ev' else ''
    print(f"  {k:11s} pooled {r['pooled_mean']:.3f} +- {r['pooled_sd']:.3f}  macro {r['macro_mean']:.3f}{extra}")
for k, c in sec['contrasts'].items():
    print(f"  {k:30s} {c['mean']:+.4f} (sd {c['sd']:.4f}, {c['seeds_positive']}/7 seeds > 0, p={c['p']:.3g})")
c = sec['evprem - evpre per event (10)']
print(f"  evprem - evpre per event (10): mean {c['mean']:+.4f} CI {c['ci95']} Wilcoxon p={c['wilcoxon_p']:.3g}")
