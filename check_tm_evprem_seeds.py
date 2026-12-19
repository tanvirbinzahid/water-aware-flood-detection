"""Paired per-seed check for the TerraMind matched pre-event runs on events 562, 1111002 and 205, plus chip shares."""
import collections
import json

R = 'results_tm'


def iou(c):
    return c[0] / max(sum(c), 1)


def pe(inp, s, e, key='base'):
    return iou(json.load(open(f'{R}/tm_tmbase_{inp}_n212_s{s}.json'))['per_event'][e][key]['flood'])


for e in ['562', '1111002', '205']:
    a = [pe('evprem', s, e) for s in range(7)]
    b = [pe('ev', s, e) for s in range(7)]
    c = [pe('evpre', s, e) for s in range(7)]
    print(e, 'evprem>ev in', sum(x > y for x, y in zip(a, b)), 'of 7 seeds | evprem>evpre in',
          sum(x > y for x, y in zip(a, c)), 'of 7 | ev', [round(x, 3) for x in b], '| evprem', [round(x, 3) for x in a])
S = json.load(open(f'{R}/tm_evprem_summary.json'))
m = S['per_event_mean']
print('205: ev %.3f evpre %.3f evprem %.3f' % (m['ev']['205'], m['evpre']['205'], m['evprem']['205']))
M = json.load(open('cache_ks/test_GRD/meta.json'))
cnt = collections.Counter(str(int(s['actid'])) for s in M['samples'])
tot = sum(cnt[e] for e in S['events'])
print({e: f'{cnt[e]} chips ({100 * cnt[e] / tot:.1f}% of test chips)' for e in ['562', '1111002', '205']})
