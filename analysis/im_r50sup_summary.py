"""ImpactMesh-Flood, MoCo ResNet-50 U-Net: the arms missing from supplement Table S12 (pre-registered 2026-12-05 03:10).
New runs (results_r50sup, seeds 0-6): event-only (+ prediction-time WC suppression), pre-event (+ suppression), matched
pre-event (+ suppression). Same statistics as v9_im_r50.py (pooled mean+-SD over 7 seeds, paired seed t-test, event-macro with
event bootstrap, events improved = change >= 0, worst event; events with flood pixels). Suppression rows are against the same
model without suppression; matched pre-event is against the stored event-only runs (as the other rows of Table S12).
Also: reproducibility of the new base runs against the stored ones, and checks I-H1..I-H3. Writes results_summary/im_r50sup.json/.md."""
import json

import numpy as np
from scipy import stats

iou = lambda c: c[0] / max(sum(c), 1)
S7 = range(7)
ld = lambda d, t: [json.load(open(f'{d}/{t}_n212_s{s}.json')) for s in S7]
old = {'ev': ld('results_r50', 'r50moco_S2'), 'pre': ld('results_r50', 'r50moco_S21')}
new = {'evN': ld('results_r50sup', 'r50moco_S2'), 'preN': ld('results_r50sup', 'r50moco_S21'), 'prem': ld('results_r50sup', 'r50moco_S21m')}
ids = old['ev'][0]['test_ids']
for v in list(old.values()) + list(new.values()):
    for r in v:
        assert r['test_ids'] == ids
ev = np.array([i.split('_')[0] for i in ids]); ho = np.array(old['ev'][0]['holdout'], bool)
key = lambda run, sup: run['per_chip_sup' if sup else 'per_chip']
SH = json.load(open('cache_im/pre_shift_q75.json'))
rng = np.random.default_rng(0)


def scores(runs, sup, mask, evs):
    P = np.array([iou(np.sum([key(r, sup)[i]['flood'] for i in np.where(mask)[0]], 0)) for r in runs])
    M = np.array([[iou(np.sum([key(r, sup)[i]['flood'] for i in np.where(mask & (ev == e))[0]], 0)) for e in evs] for r in runs]).mean(0)
    return P, M


def row(A, B, mask):
    evs0 = sorted(set(ev[mask]))
    fl = {e: sum(old['ev'][0]['per_chip'][i]['flood'][0] + old['ev'][0]['per_chip'][i]['flood'][2] for i in np.where(mask & (ev == e))[0]) for e in evs0}
    evs = [e for e in evs0 if fl[e] > 0]
    Pa, Ma = scores(*A, mask, evs); Pb, Mb = scores(*B, mask, evs); d = Pa - Pb; de = Ma - Mb
    bs = [de[rng.integers(0, len(de), len(de))].mean() for _ in range(10000)]; w = int(np.argmin(de))
    return dict(pooled=[float(Pa.mean()), float(Pa.std(ddof=1))], macro=float(Ma.mean()), n_events=len(evs), d=float(d.mean()),
                p=float(stats.ttest_1samp(d, 0).pvalue), npos=int((d > 0).sum()), d_macro=float(de.mean()),
                ci=[float(x) for x in np.percentile(bs, [2.5, 97.5])], improved=int((de >= 0).sum()), worst=float(de[w]), worst_event=evs[w],
                worst_abs_vv_shift=abs(SH[evs[w]][0]), worse_001=int((de < -0.01).sum()), improved_001=int((de > 0.01).sum()), per_event=dict(zip(evs, de.tolist())))


ROWS = {'ev+sup': ((new['evN'], True), (new['evN'], False)),
        'pre+sup': ((new['preN'], True), (new['preN'], False)),
        'prem': ((new['prem'], False), (old['ev'], False)),
        'prem+sup': ((new['prem'], True), (new['prem'], False)),
        'pre_raw_stored': ((old['pre'], False), (old['ev'], False)),
        'prem_vs_preN': ((new['prem'], False), (new['preN'], False)),
        'prem_vs_pre_stored': ((new['prem'], False), (old['pre'], False)),
        'evN_vs_stored': ((new['evN'], False), (old['ev'], False)),
        'preN_vs_stored': ((new['preN'], False), (old['pre'], False))}
out = {sp: {k: row(A, B, m) for k, (A, B) in ROWS.items()} for sp, m in (('test', np.ones(len(ev), bool)), ('holdout', ho))}
rep = {k: [float(iou(np.sum([c['flood'] for c in a['per_chip']], 0)) - iou(np.sum([c['flood'] for c in b['per_chip']], 0))) for a, b in zip(new[kn], old[ko])]
       for k, kn, ko in (('ev', 'evN', 'ev'), ('pre', 'preN', 'pre'))}
t, h = out['test'], out['holdout']
raw_worst = t['pre_raw_stored']['worst_event']
out['reproducibility_pooled_new_minus_stored'] = rep
out['hypotheses'] = {
    'I-H1': dict(npos=t['ev+sup']['npos'], improved=t['ev+sup']['improved'], n=t['ev+sup']['n_events'], holds=t['ev+sup']['npos'] == 7 and t['ev+sup']['improved'] > t['ev+sup']['n_events'] / 2),
    'I-H2': dict(d=t['pre+sup']['d'], holds=t['pre+sup']['d'] >= 0),
    'I-H3': dict(prem_minus_preN=t['prem_vs_preN']['d'], prem_minus_pre_stored=t['prem_vs_pre_stored']['d'], raw_worst_event=raw_worst,
                 raw_worst_abs_vv_shift=abs(SH[raw_worst][0]), raw_worst_d=t['pre_raw_stored']['worst'],
                 matched_d_on_that_event=t['prem']['per_event'][raw_worst],
                 holds_pooled=t['prem_vs_preN']['d'] >= 0)}
json.dump(out, open('results_summary/im_r50sup.json', 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
L = []
for sp, res in (('test', t), ('holdout', h)):
    L.append(f'### {sp}')
    for k, r in res.items():
        L.append(f"{k}: pooled {r['pooled'][0]:.3f}+-{r['pooled'][1]:.3f} macro {r['macro']:.3f} | d {r['d']:+.3f} p={r['p']:.3f} {r['npos']}/7 | dmacro {r['d_macro']:+.3f} "
                 f"[{r['ci'][0]:+.3f},{r['ci'][1]:+.3f}] improved {r['improved']}/{r['n_events']} worst {r['worst']:+.3f} ({r['worst_event']}, |VV| {r['worst_abs_vv_shift']:.2f} dB) "
                 f"tol0.01 worse {r['worse_001']} improved {r['improved_001']}")
L += ['', 'reproducibility (new - stored pooled, per seed): ' + json.dumps({k: [round(x, 4) for x in v] for k, v in rep.items()}), json.dumps(out['hypotheses'], indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))]
open('results_summary/im_r50sup.md', 'w').write('\n'.join(L)); print('\n'.join(L))
