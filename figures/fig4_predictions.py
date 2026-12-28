"""Fig. 4 of the paper: predictions of the designs on five Kuro Siwo test chips. Reads results_summary/viz_chips.npz (viz_predict.py, which also
holds the rules that pick the chips) and draws the figure at its printed size, so that all labels are 7 pt.
Usage: python fig4_predictions.py [chip size in inch, default 0.40]"""
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

from figstyle import FIG

c = float(sys.argv[1]) if len(sys.argv) > 1 else 0.40
FS, LEFT, TOP, BOT, GAP = 7, 0.80, 0.25, 0.17, 0.018   # inches
D = np.load('results_summary/viz_chips.npz')
LAB, LN = ListedColormap(['#f2f2f2', '#2166ac', '#e66101', '#bdbdbd']), BoundaryNorm([-.5, .5, 1.5, 2.5, 3.5], 4)
ROW = {'A': 'suppression\nhelps most', 'C': 'conditioning\nhelps most', 'D': 'radiometric\nmismatch', 'B': 'suppression\nhurts most', 'E': 'typical chip\n(median)'}
COLS = ['event\nVV', 'pre-event\nVV', 'WC\nwater', 'label', 'event\nonly', 'WC\nsuppr.', 'WC\ncond.', 'pre-event\n(raw)', 'pre-event\n(match.)']
n = len(D['rules'])
W, H = LEFT + 9 * c + 8 * GAP, TOP + n * c + (n - 1) * GAP + BOT
fig = plt.figure(figsize=(W, H))
for r in range(n):
    y = D['y'][r].astype(int)
    y[(y < 0) | (y > 3)] = 3
    P = [('sar', D['ev_vv'][r]), ('sar', D['pre_vv'][r]), ('wc', (D['wc'][r] == 80).astype(int)), ('lab', y)] + [('lab', D[k][r]) for k in ('p_ev', 'p_sup', 'p_wc', 'p_pre', 'p_prem')]
    y0 = H - TOP - (r + 1) * c - r * GAP
    for k, (kind, img) in enumerate(P):
        a = fig.add_axes([(LEFT + k * (c + GAP)) / W, y0 / H, c / W, c / H])
        a.set_xticks([]), a.set_yticks([]), a.grid(False)
        for s in a.spines.values():
            s.set_visible(True), s.set_linewidth(0.4), s.set_color('#999999')
        kw = dict(cmap='gray', vmin=-25, vmax=0) if kind == 'sar' else dict(cmap=ListedColormap(['#f2f2f2', '#0064c8']), vmin=0, vmax=1) if kind == 'wc' else dict(cmap=LAB, norm=LN)
        a.imshow(img, interpolation='nearest', **kw)
        if k >= 4:
            v = D['iou'][r, k - 4]
            a.text(0.04, 0.05, 'n/a' if not np.isfinite(v) else f'{v:.2f}', transform=a.transAxes, fontsize=FS, ha='left', va='bottom', bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.85))
        if r == 0:
            a.set_title(COLS[k], fontsize=FS, pad=2, linespacing=0.95)
    t = f"({chr(97 + r)}) {ROW[str(D['rules'][r])]}\nevent {int(D['event'][r])}"
    fig.text((LEFT - 0.04) / W, (y0 + c / 2) / H, t, fontsize=FS, ha='right', va='center', linespacing=0.95)
h = [Patch(color=k, label=l) for k, l in (('#f2f2f2', 'dry'), ('#2166ac', 'permanent water'), ('#e66101', 'flood'), ('#bdbdbd', 'unlabeled'), ('#0064c8', 'WorldCover water'))]
fig.legend(handles=h, loc='lower center', ncol=5, frameon=False, fontsize=FS, bbox_to_anchor=(0.55, -0.012), handlelength=1.0, columnspacing=1.0, handletextpad=0.4, borderpad=0)
fig.savefig(os.path.join(FIG, 'fig4_predictions.pdf'))
print('saved fig4_predictions.pdf', f'{W:.2f} x {H:.2f} inch')
