"""v10, stored results only: (1) recompute Tables II-IV of the paper; (2) precision, recall and false alarms of every design,
pooled and for the events with at most 1,000 flood pixels; (3) retraining control on Kuro Siwo. -> results_v10/v10_stored.json"""
import glob, json
import numpy as np
L = lambda f: json.load(open(f)); iou = lambda c: c[0] / max(sum(c), 1); OUT = {}
def cnt(pe, arm='base', sel=None): return {e: np.array(v[arm]['flood']) for e, v in pe.items() if v.get(arm)}
def merge(ds):
    o = {}
    for d in ds: o.update(d)
    return o
def load(setn, inp, arm='base'):
    """list over seeds of {event: [tp, fp, fn]}"""
    if setn == 'ks':
        d = 'results_ks_g8' if inp in ('evprem', 'ev_rt', 'evoracle') else 'results_ks'; i = 'ev' if inp == 'ev_rt' else inp
        return [cnt(L(f'{d}/ks_moco_{i}_n212_s{s}.json')['per_event'], arm) for s in range(7)]
    if setn == 'kscv':
        return [merge([cnt(L(f'results_ks_cv/ks_moco_{inp}_n212_s{s}_cv{f}.json')['per_event'], arm) for f in range(5)]) for s in range(3)]
    k = 'per_event_heldout' if setn == 'geoid_ho' else 'per_event'
    r = [cnt(L(f'results_geoid/geoid_moco_{inp}_n212_s{s}.json')[k], arm) for s in range(5)]
    if setn == 'geoid_un':
        U = set(UN); r = [{e: c for e, c in d.items() if e in U} for d in r]
    return r
ED = L('results_summary/event_deltas.json'); UN = list(ED['geoid_unseen']['events']) if isinstance(ED.get('geoid_unseen'), dict) and 'events' in ED['geoid_unseen'] else None
if UN is None: UN = [e if isinstance(e, str) else e[0] for e in ED['geoid_unseen'][list(ED['geoid_unseen'])[0]]]
DES = [('event-only', 'ev', 'base'), ('suppression', 'ev', 'sup'), ('conditioning', 'evwc', 'base'), ('wrong-chip', 'evrand', 'base'), ('raw pre-event', 'evpre', 'base'),
       ('raw + suppression', 'evpre', 'sup'), ('matched pre-event', 'evprem', 'base'), ('matched + suppression', 'evprem', 'sup')]
for st in ('ks', 'kscv', 'geoid', 'geoid_un', 'geoid_ho'):
    print('\n', st); base = load(st, 'ev'); scored = [e for e, c in base[0].items() if c[0] + c[2] > 1000]; small = [e for e in base[0] if e not in scored]
    print('  events', len(base[0]), 'scored', len(scored), 'small', small, 'flood px small', [int(base[0][e][[0, 2]].sum()) for e in small]); OUT[st] = {}
    for nm, inp, arm in DES:
        try: d = load(st, inp, arm)
        except FileNotFoundError: continue
        if not d[0]: continue
        P = np.array([sum(x.values()) for x in d], float); po = P[:, 0] / P.sum(1); pr = P[:, 0] / (P[:, 0] + P[:, 1]); rc = P[:, 0] / (P[:, 0] + P[:, 2])
        I = np.array([[iou(x[e]) for e in scored] for x in d]); B0 = np.array([[iou(x[e]) for e in scored] for x in base]); dl = (I - B0).mean(0)
        fs = np.array([sum(x[e][1] for e in small) if small else 0 for x in d], float)
        mp = np.array([[x[e][0] / max(x[e][0] + x[e][1], 1) for e in scored] for x in d]).mean(); mr = np.array([[x[e][0] / max(x[e][0] + x[e][2], 1) for e in scored] for x in d]).mean()
        r = dict(pooled=po.mean(), sd=po.std(ddof=1), macro=I.mean(), dmacro=dl.mean(), R=int((dl >= 0).sum()), n=len(scored), worst=dl.min(), n001=int((dl < -.01).sum()), n005=int((dl < -.05).sum()),
                 prec=pr.mean(), rec=rc.mean(), prec_sd=pr.std(ddof=1), rec_sd=rc.std(ddof=1), mprec=mp, mrec=mr, FP=P[:, 1].mean(), TP=P[:, 0].mean(), FPsmall=fs.mean())
        if nm == 'event-only': b = r
        r['FPrel'] = r['FP'] / b['FP'] - 1; r['TPrel'] = r['TP'] / b['TP'] - 1; r['FPsmallrel'] = r['FPsmall'] / b['FPsmall'] - 1 if small and b['FPsmall'] else None
        OUT[st][nm] = {k: (float(v) if v is not None and not isinstance(v, int) else v) for k, v in r.items()}
        print(f"  {nm:22s} IoU {r['pooled']:.3f}±{r['sd']:.3f} macro {r['macro']:.3f} d {r['dmacro']:+.3f} R {r['R']}/{r['n']} worst {r['worst']:+.3f} <-.01 {r['n001']} <-.05 {r['n005']} | P {r['prec']:.3f} R {r['rec']:.3f} mP {mp:.3f} mR {mr:.3f} FP {100*r['FPrel']:+.0f}% TP {100*r['TPrel']:+.1f}% | small-event FP {r['FPsmall']/1e3:.1f}k {('%+.0f%%' % (100*r['FPsmallrel'])) if r['FPsmallrel'] is not None else ''}")

# ImpactMesh, MoCo ResNet-50 U-Net (supplement Table S12), pooled over all test chips, seven seeds
def imt(d, t, k='per_chip'): return np.array([np.array([c['flood'] for c in L(f'{d}/{t}_n212_s{s}.json')[k]]).sum(0) for s in range(7)], float)
OUT['im'] = {}
for nm, d, t, k in (('event-only', 'results_r50sup', 'r50moco_S2', 'per_chip'), ('suppression', 'results_r50sup', 'r50moco_S2', 'per_chip_sup'), ('conditioning', 'results_r50', 'r50mocowc_S2', 'per_chip'),
                    ('wrong-chip', 'results_r50', 'r50mocorand_S2', 'per_chip'), ('raw pre-event', 'results_r50sup', 'r50moco_S21', 'per_chip'), ('raw + suppression', 'results_r50sup', 'r50moco_S21', 'per_chip_sup'),
                    ('matched pre-event', 'results_r50sup', 'r50moco_S21m', 'per_chip'), ('matched + suppression', 'results_r50sup', 'r50moco_S21m', 'per_chip_sup')):
    P = imt(d, t, k); r = dict(pooled=float((P[:, 0] / P.sum(1)).mean()), prec=float((P[:, 0] / (P[:, 0] + P[:, 1])).mean()), rec=float((P[:, 0] / (P[:, 0] + P[:, 2])).mean()), FP=float(P[:, 1].mean()), TP=float(P[:, 0].mean()))
    if nm == 'event-only': b = r
    r['FPrel'] = r['FP'] / b['FP'] - 1; r['TPrel'] = r['TP'] / b['TP'] - 1; OUT['im'][nm] = r
    print('im', nm, {q: round(v, 3) for q, v in r.items()})
json.dump(OUT, open('results_v10/v10_stored.json', 'w'), indent=1)
