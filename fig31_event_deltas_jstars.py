"""Per-event flood-IoU change against the event-only model, one dot per event (mean over seeds), for the four ways of
adding water information. (a) Kuro Siwo 43-event cross-validation (3 seeds), (b) GEOID-Flood 74 test events (3 seeds).
Grey band: +-0.01; black tick: median; right: number of events better / worse by more than 0.01 (from tol_check.json).
Inputs: results_jstars/event_deltas.json and tol_check.json (both written by tol_check.py)."""
import json

import numpy as np

from figstyle_jstars import W2, plt, save, C
from armcolors import AC

D = json.load(open('results_jstars/event_deltas.json'))
T = json.load(open('results_jstars/tol_check.json'))
ARMS = [('ev+sup', 'WC suppression', AC['sup']), ('evwc', 'WC conditioning', AC['wc']),
        ('evpre', 'pre-event image', AC['pre']), ('evprem', 'matched pre-event', AC['prem'])]
PANELS = [('ks_cv', '(a) Kuro Siwo, 43 events (cross-validation)'), ('geoid_test', '(b) GEOID-Flood, 74 test events')]
rng = np.random.default_rng(0)
fig, axs = plt.subplots(1, 2, figsize=(W2, 2.05), sharey=True, gridspec_kw=dict(wspace=0.42))
for ax, (key, title) in zip(axs, PANELS):
    lo = min(min(D[key][a].values()) for a, _, _ in ARMS)
    hi = max(max(D[key][a].values()) for a, _, _ in ARMS)
    for i, (a, lab, col) in enumerate(ARMS):
        d = np.array(list(D[key][a].values()))
        y = i + rng.uniform(-0.22, 0.22, len(d))
        ax.scatter(d, y, s=7, color=col, alpha=0.75, linewidths=0, zorder=3)
        ax.plot([np.median(d)] * 2, [i - 0.32, i + 0.32], color=C['ink'], lw=1.1, zorder=4)
        c = T[key][a]['0.01']
        ax.text(1.06, i, f"{c['improved']} / {c['worse']}", transform=ax.get_yaxis_transform(), va='center', ha='center', fontsize=8)
    ax.text(1.06, -0.62, 'better / worse\nby $>$0.01', transform=ax.get_yaxis_transform(), va='bottom', ha='center', fontsize=7, color='#555555')
    ax.axvspan(-0.01, 0.01, color='#D9D9D9', zorder=1, lw=0)
    ax.axvline(0, color=C['ink'], lw=0.6, zorder=2)
    ax.set_xlim(lo - 0.02, hi + 0.02)
    ax.set_title(title, loc='left')
    ax.set_xlabel('flood-IoU change against event-only')
    ax.grid(axis='y', visible=False)
axs[0].set_yticks(range(len(ARMS)), [l for _, l, _ in ARMS])
axs[0].set_ylim(len(ARMS) - 0.5, -0.5)
save(fig, 'fig_event_deltas')
