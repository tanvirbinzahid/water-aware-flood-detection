"""Per-event checks (2026-12-27). (1) Does the label-free q75 VV shift find the events that the dry-ground offset finds?
(2) Paired per-event comparison of suppression and conditioning. (3) Full-label check, per event. Writes results_summary/v9_checks.json."""
import json
import numpy as np
from scipy import stats

D = json.load(open('results_summary/event_deltas.json')); A = json.load(open('results_summary/anomaly_A.json'))['per_event']
Q = json.load(open('cache_ks/test_GRD/pre_shift_q75.json')); G = json.load(open('cache_geoid/pre_shift_q75.json')); out = {}
ks = D['ks_cv']; E = list(ks['evpre']); q = np.array([Q[e][0] for e in E]); CV = json.load(open('results_ks_cv/cv_summary.json'))['dry_offset']   # the dry-ground offset of the paper (summ_cv.py)
dry = np.array([CV[e][0] for e in E])
raw = np.array([ks['evpre'][e] for e in E]); mat = np.array([ks['evprem'][e] for e in E])
r = lambda a, b: [float(v) for v in stats.spearmanr(a, b)]
out['ks'] = dict(n=len(E), rho_absq_absdry=r(abs(q), abs(dry)), max_abs_diff=float(np.max(abs(q - dry))), median_abs_diff=float(np.median(abs(q - dry))),
                 rho_absq_rawgain=r(abs(q), raw), rho_absdry_rawgain=r(abs(dry), raw))
for t in (2.0, 2.5, 3.0, 3.5):
    a, b = abs(q) > t, abs(dry) > t
    out['ks'][f'gt{t}'] = dict(q75=[E[i] for i in np.where(a)[0]], dry=[E[i] for i in np.where(b)[0]], raw_mean_above=float(raw[a].mean()), raw_mean_below=float(raw[~a].mean()),
                              raw_worst_above=float(raw[a].min()), raw_worst_below=float(raw[~a].min()), mat_mean_above=float(mat[a].mean()), mat_worst_above=float(mat[a].min()), mat_worst_below=float(mat[~a].min()))
for sp in ('geoid_test', 'geoid_heldout'):
    d = D[sp]; e = list(d['evpre']); s = np.array([abs(G[x][0]) for x in e]); out[sp + '_shift'] = dict(n=len(e), gt3=[x for x, v in zip(e, s) if v > 3], raw_gt3=[d['evpre'][x] for x, v in zip(e, s) if v > 3], mat_gt3=[d['evprem'][x] for x, v in zip(e, s) if v > 3])
im = json.load(open('results_summary/im_r50sup.json')); print('im keys', list(im), {k: (list(v)[:8] if isinstance(v, dict) else type(v).__name__) for k, v in im.items()})
out['ks']['losses_gt005_raw'] = {e: dict(raw=float(x), q75=float(abs(a)), dry=float(abs(b))) for e, x, a, b in zip(E, raw, q, dry) if x < -.05}
out['ks']['gt3_raw'] = {e: float(x) for e, x, a in zip(E, raw, q) if abs(a) > 3}
json.dump(out, open('results_summary/v9_checks.json', 'w'), indent=1)
def pair(n, x, y):
    e = [k for k in x if k in y]; a = np.array([x[k] for k in e]); b = np.array([y[k] for k in e])
    for nm, f in (('improved', lambda v: v >= 0), ('loss>.01', lambda v: v < -.01), ('gain>.01', lambda v: v > .01)):
        p, m = int((f(a) & ~f(b)).sum()), int((~f(a) & f(b)).sum()); print(n, nm, len(e), 'sup', int(f(a).sum()), 'cond', int(f(b).sum()), 'disc', p, m, 'p %.3f' % (stats.binomtest(p, p + m).pvalue if p + m else 1))
    print(n, 'worst', a.min().round(3), b.min().round(3), 'mean', a.mean().round(3), b.mean().round(3), 'wilcoxon cond>sup p %.4g' % stats.wilcoxon(b, a).pvalue)
for sp in ('ks_cv', 'geoid_test', 'geoid_unseen'):
    pair(sp, D[sp]['ev+sup'], D[sp]['evwc'])
c = json.load(open('results_ks_conv/summary.json')); print(json.dumps(out, indent=1))
