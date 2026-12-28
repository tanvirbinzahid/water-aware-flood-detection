"""Brightness test (docs/preregistration.md, 2026-12-27, part 3): add a constant dB offset to the pre-event image at test time and score the
raw event+pre-event models. No training. Arms: o-6 o-3 o0 o+3 o+6 matched. Per-event confusion counts, one JSON per seed.
Usage: python brightness_v10.py --set im|ks [--limit N]   -> results_v10/bright_{im|ks}_s{seed}.json"""
import argparse, json, os, time
import numpy as np
import torch

ap = argparse.ArgumentParser(); ap.add_argument('--set', required=True, choices=['im', 'ks']); ap.add_argument('--limit', type=int, default=0)
a = ap.parse_args(); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); dev = 'cuda'
OUT = f'{ROOT}/results_v10' + ('/smoke' if a.limit else ''); os.makedirs(OUT, exist_ok=True)
OFF = [-6.0, -3.0, 0.0, 3.0, 6.0]; ARMS = [f'o{o:+.0f}' if o else 'o0' for o in OFF] + ['matched']


def duty():
    try:
        return min(1.0, max(0.1, float(open(f'{ROOT}/gpu_duty.txt').read().strip())))
    except Exception:
        return 0.65


if a.set == 'im':
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'training'))
    import flood
    from flood import UNet
    from flood_im import prepg
    C = f'{ROOT}/cache_im'; st = json.load(open(f'{C}/stats.json'))
    flood.MEAN = torch.tensor(st['mean']).view(1, 2, 1, 1); flood.STD = torch.tensor(st['std']).view(1, 2, 1, 1)
    X = np.load(f'{C}/test_X.npy', mmap_mode='r'); Y = np.load(f'{C}/test_Y.npy', mmap_mode='r')
    te = np.where(np.load(f'{C}/test_ok.npy'))[0]; ids = json.load(open(f'{C}/test_ids.json')); ev = np.array([i.split('_')[0] for i in ids])
    SEEDS = range(10); EVT, PRE = 2, 1; BS = 16
    lab = lambda y: np.where(y < 0, -1, np.clip(y, 0, 2)).astype(np.int64)
    norm = lambda e, p: prepg(torch.cat([e, p], 1) if p is not None else e)[0]

    def build(s, pre):
        m = UNet(4 if pre else 2, ncls=3)
        m.load_state_dict(torch.load(f'{ROOT}/models_im/c3_{"S21" if pre else "S2"}_n212_s{s}.pt', map_location='cpu')); return m.to(dev).eval()
else:
    import segmentation_models_pytorch as smp
    C = f'{ROOT}/cache_ks/test_GRD'; M = json.load(open(f'{C}/meta.json')); N = M['N']
    X = np.memmap(f'{C}/X.f16', np.float16, 'r', shape=(N, 3, 2, 224, 224)); Y = np.memmap(f'{C}/Y.i8', np.int8, 'r', shape=(N, 224, 224))
    src = open(f'{ROOT}/training/flood_ks.py', encoding='utf8').read(); ns = {}; exec(src[src.index('TRAIN_ACTS'):src.index('ap = argparse')], ns)
    ev = np.array([str(s['actid']) for s in M['samples']]); te = np.where(np.isin(ev, [str(e) for e in ns['TEST_ACTS']]))[0]
    SEEDS = range(7); EVT, PRE = 0, 1; BS = 32
    MEAN = torch.tensor([-12.59, -20.26], device=dev).view(1, 2, 1, 1); STD = torch.tensor([5.26, 5.91], device=dev).view(1, 2, 1, 1)

    def lab(y):
        y = np.asarray(y).astype(np.int64); y[y == 3] = -1; return y
    norm = lambda e, p: torch.cat([(e - MEAN) / STD] + ([(p - MEAN) / STD] if p is not None else []), 1)

    def build(s, pre):
        m = smp.Unet('resnet50', encoder_weights=None, in_channels=4 if pre else 2, classes=3)
        m.load_state_dict(torch.load(f'{ROOT}/models_ks/ks_moco_{"evpre" if pre else "ev"}_n212_s{s}.pt', map_location='cpu')); return m.to(dev).eval()

SH = json.load(open(f'{C}/pre_shift_q75.json'))
if a.limit:
    te = np.sort(np.random.RandomState(0).permutation(te)[:a.limit]); SEEDS = [0]


def add(D, arm, p, y, eb):
    v = y >= 0
    for nm, pp, tt in (('flood', p == 2, y == 2), ('perm', p == 1, y == 1), ('water', p >= 1, y >= 1)):
        c = torch.stack([(pp & tt & v).flatten(1).sum(1), (pp & ~tt & v).flatten(1).sum(1), (~pp & tt & v).flatten(1).sum(1)], 1).cpu().numpy()
        for e in np.unique(eb):
            d = D.setdefault(str(e), {}).setdefault(arm, {}); d[nm] = (np.array(d.get(nm, [0, 0, 0])) + c[eb == e].sum(0)).tolist()


for s in SEEDS:
    fn = f'{OUT}/bright_{a.set}_s{s}.json'
    if os.path.exists(fn):
        print('exists', fn); continue
    t0 = time.time(); me, mp = build(s, False), build(s, True); D = {}
    for bi, i in enumerate(range(0, len(te), BS)):
        b = te[i:i + BS]; x = np.asarray(X[b][:, [EVT, PRE]], np.float32); y = torch.from_numpy(lab(Y[b])).to(dev); eb = ev[b]
        sh = torch.from_numpy(np.array([SH[str(e)] for e in eb], np.float32)).to(dev)[:, :, None, None]
        tb = time.time(); x = torch.from_numpy(x).to(dev); e_, p_ = x[:, 0], x[:, 1]
        with torch.no_grad(), torch.autocast('cuda', dtype=torch.float16):
            add(D, 'evonly', me(norm(e_, None)).float().argmax(1), y, eb)
            for nm, o in list(zip(ARMS, OFF)) + [('matched', sh)]:
                add(D, nm, mp(norm(e_, p_ + o)).float().argmax(1), y, eb)
        torch.cuda.synchronize(); busy = time.time() - tb; dc = duty()
        if dc < 1:
            time.sleep(busy * (1 - dc) / dc)
        if bi % 50 == 0:
            print(a.set, 'seed', s, 'chip', i, '/', len(te), f'{time.time() - t0:.0f}s', flush=True)
    json.dump(dict(set=a.set, seed=int(s), n_chips=int(len(te)), arms=['evonly'] + ARMS, per_event=D), open(fn, 'w'))
    tot = {k: np.sum([D[e][k]['flood'] for e in D], 0) for k in ['evonly'] + ARMS}
    print(a.set, 'seed', s, 'flood IoU', {k: round(float(c[0] / max(c.sum(), 1)), 4) for k, c in tot.items()}, f'{time.time() - t0:.0f}s', flush=True)
    del me, mp; torch.cuda.empty_cache()
