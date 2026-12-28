"""Were the pre-event and event images of GEOID-Flood taken from the same Sentinel-1 relative orbit? (2026-12-25)
The file names carry the acquisition times. A repeat pass comes back after a multiple of 6 days (two satellites; 12 days for one)
at almost the same clock time, so a tile counts as "different orbit" if the gap is not a multiple of 6 days or the clock times
differ by LIM seconds or more. Test-split tiles of the 74 scored events; gains from results_summary/event_deltas.json.
Writes results_summary/geoid_orbit_check.json."""
import datetime as dt
import json
import os
import re

import pandas as pd
from scipy import stats

R = 'dataset/geoid_flood/v1.0/geoid-flood'
D = json.load(open('results_summary/event_deltas.json'))['geoid_test']
c = pd.read_parquet(f'{R}/tile_catalog.parquet', columns=['event_id', 'tile_id', 'bbox_id', 'split', 'is_valid'])
c = c[c.is_valid & (c.split == 'test') & c.event_id.isin(D['evpre'])]
rows = []
for d, g in c.groupby(c.event_id + '-' + c.tile_id.astype(str)):
    fs = os.listdir(f'{R}/{d}/s1grd'); t = {}
    for f in fs:
        m = re.match(r'(.+)_s1grd_(pre|post)_(\d{8}T\d{6})', f)
        if m:
            t.setdefault(m[1], {})[m[2]] = dt.datetime.strptime(m[3], '%Y%m%dT%H%M%S')
    for k in g.event_id + '-' + g.tile_id.astype(str) + '-' + g.bbox_id.astype(str):
        v = t.get(k, {})
        if len(v) == 2:
            sec = lambda x: x.hour * 3600 + x.minute * 60 + x.second
            rows.append((k.split('-')[0], str(v['pre']), str(v['post']), (v['post'].date() - v['pre'].date()).days, sec(v['post']) - sec(v['pre'])))
df = pd.DataFrame(rows, columns=['event', 'pre', 'post', 'gap', 'dsec']); out = dict(n_tiles=len(df), n_events=int(df.event.nunique()), limits={})
for lim in (30, 60, 120):
    df['diff'] = ~((df.gap % 6 == 0) & (df.dsec.abs() < lim)); sh = df.groupby('event')['diff'].mean(); o = out['limits'][lim] = dict(tile_share_different=float(df['diff'].mean()))
    for a in ('evpre', 'evprem'):
        r = stats.spearmanr(sh, pd.Series(D[a])[sh.index]); o[a] = dict(rho=float(r.statistic), p=float(r.pvalue))
out['EMSR273'] = sorted({(r.pre, r.post, r.gap, r.dsec) for r in df[df.event == 'EMSR273'].itertuples()})
json.dump(out, open('results_summary/geoid_orbit_check.json', 'w'), indent=1); print(json.dumps(out, indent=1))
