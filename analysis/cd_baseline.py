"""Classical (no learning) flood-mapping baselines on Kuro Siwo and GEOID-Flood (pre-registered 2026-12-05 03:10, docs/preregistration.md).

Methods, per band (VV primary, VH secondary), thresholds from Otsu (no labels):
  O    event-image Otsu: flood = event < t_event
  CD   log-ratio change detection: flood = (event - pre < t_lr) AND (event < t_event)      [dB difference = log ratio]
  CDm  CD with the pre image shifted by the per-event q75 shift used for matched stacking (pre_shift_q75.json)
Thresholds per chip ('chip') or per event ('event': Otsu over the valid pixels of up to 200 random chips of the event with
valid_frac >= 0.5, seed 0, as the matching estimator). Each with/without WorldCover suppression (WC == 80 -> no flood).
Invalid pixels (non-finite or <= -30 dB in a needed image) are excluded from thresholds and predicted no-flood; labels -1/3
are ignored. Chips with < 500 valid pixels get no threshold (no flood predicted).
Kuro Siwo: pre = first pre-event image (SL1), all chips of all 43 events (official test = TEST_ACTS subset).
GEOID-Flood: all chips of the test and heldout splits.
Writes results_summary/cd_counts.json {dataset: {event: {config: [tp, fp, fn]}}}."""
import json
import time

import numpy as np

NB = 256
METH, THR, BANDS = ('O', 'CD', 'CDm'), ('chip', 'event'), ('VV', 'VH')
CFG = [f'{m}_{t}_{b}{s}' for m in METH for t in THR for b in BANDS for s in ('', '_sup')]


def otsu(v):
    if v.size < 500:
        return -np.inf
    lo, hi = np.percentile(v, (0.5, 99.5))
    if not hi > lo:
        return -np.inf
    h, e = np.histogram(np.clip(v, lo, hi), NB, (lo, hi)); c = (e[:-1] + e[1:]) / 2; h = h.astype(np.float64)
    w0 = np.cumsum(h); w1 = w0[-1] - w0; m0 = np.cumsum(h * c); mt = m0[-1]
    ok = (w0 > 0) & (w1 > 0)
    sb = np.zeros_like(w0); sb[ok] = (mt * w0[ok] / w0[-1] - m0[ok]) ** 2 / (w0[ok] * w1[ok])
    return float(c[np.argmax(sb)])


def images(x, sh):
    """x (B, T, 2, H, W) float32 [event, pre, ...]; sh (B, 2) shift -> dict of (B, 2, H, W) arrays + validity."""
    e, p = x[:, 0], x[:, 1]
    ve = np.isfinite(e) & (e > -30 + 1e-3); vb = ve & np.isfinite(p) & (p > -30 + 1e-3)
    return dict(e=e, lr=e - p, lrm=e - (p + sh[:, :, None, None]), ve=ve, vb=vb)


def run(name, chunks, shift_of):
    """chunks: list of (X memmap, Y, W, event ids array, valid_frac array)."""
    t0 = time.time(); rng = np.random.RandomState(0)
    # ---- per-event thresholds
    evthr = {}
    allev = sorted(set().union(*[set(c[3].tolist()) for c in chunks]))
    for ev in allev:
        refs = [(k, i) for k, c in enumerate(chunks) for i in np.where((c[3] == ev) & (c[4] >= 0.5))[0]]
        if not refs:
            refs = [(k, i) for k, c in enumerate(chunks) for i in np.where(c[3] == ev)[0]]
        sel = [refs[j] for j in sorted(rng.permutation(len(refs))[:200])]
        x = np.stack([np.asarray(chunks[k][0][i, :2], np.float32) for k, i in sel])
        im = images(x, np.tile(np.array(shift_of(ev), np.float32), (len(x), 1)))
        evthr[ev] = {(q, b): otsu(im[q][:, b][im['ve' if q == 'e' else 'vb'][:, b]]) for q in ('e', 'lr', 'lrm') for b in range(2)}
    print(name, f'event thresholds: {len(evthr)} events, {time.time() - t0:.0f}s', flush=True)
    out = {}
    for X, Y, W, E, VF in chunks:
        for s in range(0, len(E), 128):
            sl = slice(s, min(s + 128, len(E)))
            x = np.asarray(X[sl, :2], np.float32); y = np.asarray(Y[sl]); wc = np.asarray(W[sl]) == 80; ev = E[sl]
            im = images(x, np.array([shift_of(e) for e in ev], np.float32))
            lab = (y != -1) & (y != 3); gt = (y == 2) & lab
            for j in range(len(ev)):
                o = out.setdefault(str(ev[j]), {c: [0, 0, 0] for c in CFG})
                for b, bn in enumerate(BANDS):
                    e_, ve, vb = im['e'][j, b], im['ve'][j, b], im['vb'][j, b]
                    for tn in THR:
                        if tn == 'chip':
                            te = otsu(e_[ve]); tl = otsu(im['lr'][j, b][vb]); tm = otsu(im['lrm'][j, b][vb])
                        else:
                            T = evthr[ev[j]]; te, tl, tm = T[('e', b)], T[('lr', b)], T[('lrm', b)]
                        dark = ve & (e_ < te)
                        P = {'O': dark, 'CD': dark & vb & (im['lr'][j, b] < tl), 'CDm': dark & vb & (im['lrm'][j, b] < tm)}
                        for m in METH:
                            for sfx, pr in (('', P[m]), ('_sup', P[m] & ~wc[j])):
                                q = pr & lab[j]; g = gt[j]; c = o[f'{m}_{tn}_{bn}{sfx}']
                                c[0] += int((q & g).sum()); c[1] += int((q & ~g).sum()); c[2] += int((~q & g).sum())
            if (s // 128) % 50 == 0:
                print(name, s, len(E), f'{time.time() - t0:.0f}s', flush=True)
    return out


if __name__ == '__main__':
    R = {}
    M = json.load(open('cache_ks/test_GRD/meta.json')); N = M['N']; S = M['samples']
    sh = json.load(open('cache_ks/test_GRD/pre_shift_q75.json'))
    ks = (np.memmap('cache_ks/test_GRD/X.f16', np.float16, 'r', shape=(N, 3, 2, 224, 224)),
          np.memmap('cache_ks/test_GRD/Y.i8', np.int8, 'r', shape=(N, 224, 224)),
          np.memmap('cache_ks/test_GRD/WC.u8', np.uint8, 'r', shape=(N, 224, 224)),
          np.array([s['actid'] for s in S]), np.array([s['valid_frac'] for s in S]))
    R['ks'] = run('ks', [ks], lambda e: sh[str(e)])
    json.dump(R, open('results_summary/cd_counts.json', 'w'))
    sg = json.load(open('cache_geoid/pre_shift_q75.json'))
    for split in ('test', 'heldout'):
        M = json.load(open(f'cache_geoid/{split}/meta.json')); N = M['N']; S = M['samples']
        g = (np.memmap(f'cache_geoid/{split}/X.f16', np.float16, 'r', shape=(N, 2, 2, 224, 224)),
             np.memmap(f'cache_geoid/{split}/Y.i8', np.int8, 'r', shape=(N, 224, 224)),
             np.memmap(f'cache_geoid/{split}/WC.u8', np.uint8, 'r', shape=(N, 224, 224)),
             np.array([s['event_id'] for s in S]), np.array([s['valid_frac'] for s in S]))
        R[f'geoid_{split}'] = run(f'geoid_{split}', [g], lambda e: sg[e])
        json.dump(R, open('results_summary/cd_counts.json', 'w'))
    print('done', {k: len(v) for k, v in R.items()})
