"""G9 summary: converged full-label Kuro Siwo runs (results_ks_conv) on the 10 official test events.
Pooled flood-water IoU (mean +- SD over seeds), event-macro IoU, and per event against event-only: events improved
(seed-mean change >= 0), worst event, events more than 0.01 worse. Suppression = WorldCover suppression scored on the
event-only runs. Compares with the 212-label runs (results_ks, results_ks_g8) and the 4,000-step full-label runs
(results_ks_full). Writes results_ks_conv/summary.json and a LaTeX table body to results_ks_conv/table_conv.tex."""
import glob
import json
import os
import statistics as st

os.chdir('.')
ARMS = [('event-only', 'ev', 'base'), ('+ WC suppression', 'ev', 'sup'), ('+ WC conditioning', 'evwc', 'base'),
        ('+ pre-event image', 'evpre', 'base'), ('+ matched pre-event', 'evprem', 'base')]


def iou(c):
    tp, fp, fn = c
    return tp / max(tp + fp + fn, 1)


def load(inp):
    out = {}
    for f in sorted(glob.glob(f'results_ks_conv/ks_moco_{inp}_nall_s*.json')):
        d = json.load(open(f))
        out[d['seed']] = d
    return out


R = {inp: load(inp) for inp in ('ev', 'evwc', 'evpre', 'evprem')}
seeds = sorted(set.intersection(*[set(v) for v in R.values()])) if all(R.values()) else []
print('complete seeds:', seeds, '| runs per design:', {k: len(v) for k, v in R.items()})
if not seeds:
    raise SystemExit('no complete seed yet')


def per_event(inp, kind, s):
    return {e: iou(v[kind]['flood']) for e, v in R[inp][s]['per_event'].items()}


summary, rows = {}, []
base = {s: per_event('ev', 'base', s) for s in seeds}
events = sorted(base[seeds[0]])
for name, inp, kind in ARMS:
    pooled = [R[inp][s]['test' if kind == 'base' else 'test_sup']['flood'] for s in seeds]
    pe = {s: per_event(inp, kind, s) for s in seeds}
    macro = st.mean(st.mean(pe[s][e] for e in events) for s in seeds)
    d = {e: st.mean(pe[s][e] - base[s][e] for s in seeds) for e in events}
    rec = {'pooled_mean': st.mean(pooled), 'pooled_sd': st.stdev(pooled) if len(pooled) > 1 else 0.0, 'macro': macro,
           'improved': sum(v >= 0 for v in d.values()), 'worse_001': sum(v < -0.01 for v in d.values()),
           'worst': min(d.values()), 'per_event_change': d, 'n_seeds': len(seeds)}
    summary[name] = rec
    if name == 'event-only':
        rows.append(f"{name} & {rec['pooled_mean']:.3f} $\\pm$ {rec['pooled_sd']:.3f} & {macro:.3f} & -- & -- & --\\\\")
    else:
        rows.append(f"{name} & {rec['pooled_mean']:.3f} $\\pm$ {rec['pooled_sd']:.3f} & {macro:.3f} & "
                    f"{rec['improved']}/{len(events)} & ${rec['worst']:+.3f}$ & {rec['worse_001']}\\\\")
    print(f"{name:22s} pooled {rec['pooled_mean']:.3f} +- {rec['pooled_sd']:.3f}  macro {macro:.3f}  improved "
          f"{rec['improved']}/{len(events)}  worst {rec['worst']:+.3f}  worse>0.01 {rec['worse_001']}")
json.dump(summary, open('results_ks_conv/summary.json', 'w'), indent=1)
open('results_ks_conv/table_conv.tex', 'w').write('\n'.join(rows) + '\n')
print('wrote results_ks_conv/summary.json and table_conv.tex')
