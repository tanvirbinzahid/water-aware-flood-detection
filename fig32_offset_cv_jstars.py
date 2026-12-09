"""Supplement figure: all 43 Kuro Siwo cross-validation events, flood-IoU change against event-only as a function of the
absolute VV dry-pixel offset between event and pre-event image, raw vs matched pre-event (arrows join the same event).
Offsets and stored Spearman rho: results_ks_cv/cv_summary.json (summ_cv.py); per-event changes: results_jstars/event_deltas.json
(tol_check.py). The script recomputes rho from the deltas and asserts it equals the stored value, then writes
results_jstars/offset_cv.json for the caption (make_v15_supp.py)."""
import json

import numpy as np
from scipy.stats import spearmanr

from figstyle_jstars import W1, plt, save, C
from armcolors import AC

cv = json.load(open('results_ks_cv/cv_summary.json'))
D = json.load(open('results_jstars/event_deltas.json'))['ks_cv']
ev = [e for e in D['evpre'] if e in cv['dry_offset']]
x = np.array([abs(cv['dry_offset'][e][0]) for e in ev])
raw = np.array([D['evpre'][e] for e in ev]); mat = np.array([D['evprem'][e] for e in ev])
r1, p1 = spearmanr(x, raw); r2, p2 = spearmanr(x, mat)
assert abs(r1 - cv['spearman_absVV_vs_evpre_gain']['rho']) < 1e-6 and abs(r2 - cv['spearman_absVV_vs_evprem_gain']['rho']) < 1e-6, (r1, r2)
n3 = int((x > 3).sum()); assert n3 == cv['events_offset_gt3dB']['n']

fig, ax = plt.subplots(figsize=(W1, 2.45))
for xi, a, b in zip(x, raw, mat):
    if abs(b - a) > 0.02:
        ax.annotate('', xy=(xi, b), xytext=(xi, a), arrowprops=dict(arrowstyle='->', color='#B0B0B0', lw=0.6, shrinkA=2, shrinkB=2), zorder=1)
ax.scatter(x, raw, s=14, facecolors='none', edgecolors=AC['pre'], lw=0.8, label=f'raw pre-event ($\\rho={r1:+.2f}$)', zorder=3)
ax.scatter(x, mat, s=12, color=AC['prem'], lw=0, label=f'matched ($\\rho={r2:+.2f}$)', zorder=3)
ax.axhline(0, color=C['ink'], lw=0.6); ax.axvline(3, color='#888888', lw=0.6, ls='--')
ax.text(3.08, ax.get_ylim()[1] - 0.01, '3 dB', fontsize=7, color='#555555', va='top')
ax.set_xlabel('|VV dry-pixel offset|, event vs pre-event (dB)')
ax.set_ylabel('flood-IoU change vs event-only')
ax.legend(loc='lower left', frameon=False, handletextpad=0.3)
save(fig, 'fig32_offset_cv')
json.dump(dict(n=len(ev), rho_raw=r1, p_raw=p1, rho_matched=r2, p_matched=p2, n_gt3=n3), open('results_jstars/offset_cv.json', 'w'), indent=1)
print(f'n={len(ev)} rho raw {r1:+.3f} (p={p1:.1e}), matched {r2:+.3f} (p={p2:.3f}), >3 dB: {n3}')
