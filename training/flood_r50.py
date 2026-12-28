"""Fair SSL test: U-Net with a ResNet50 encoder, fine-tuned end to end, three-class ImpactMesh.

Arms differ in the encoder initialisation and, by default, in the encoder learning rate (0.1 x decoder lr for
pretrained encoders, 1.0 x for random init; override with --enc_lr_mult, which adds the tag suffix _elr<mult>):
  rand     random init
  moco     SSL4EO-S12 Sentinel-1 MoCo        (torchgeo ResNet50_Weights.SENTINEL1_ALL_MOCO)
  softcon  SoftCon Sentinel-1                (torchgeo ResNet50_Weights.SENTINEL1_GRD_SOFTCON)
  decur    DeCUR Sentinel-1                  (torchgeo ResNet50_Weights.SENTINEL1_ALL_DECUR)
Input normalisation is the SSL4EO Sentinel-1 statistics for every arm (what the pretrained encoders saw),
Stacked input (--inp S21) tiles the first conv x0.5.

Same protocol as flood_im3.py: same 212 labelled chips per seed, 2400 steps, batch 8, D4 aug,
CE + per-class soft Dice, checkpoint on validation flood IoU.
Usage: python flood_r50.py --init moco --inp S2 --seed 0
--sup: also score the same model with the WorldCover veto at prediction time (flood logit -inf where WC == 80);
       base predictions are unchanged. --prem: pre-event steps shifted per event (im_preshift.py, cache_im/pre_shift_q75.json).
"""
import argparse
import json
import os
import time

import numpy as np
import torch
import torch.nn.functional as F
import segmentation_models_pytorch as smp

import flood
from flood import d4
from flood_im import StoreG, prepg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = f'{ROOT}/cache_im'
ap = argparse.ArgumentParser()
ap.add_argument('--init', required=True, choices=['rand', 'moco', 'softcon', 'decur'])
ap.add_argument('--inp', default='S2'); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--n', type=int, default=212)
ap.add_argument('--steps', type=int, default=2400); ap.add_argument('--lr', type=float, default=1e-3)
ap.add_argument('--wc', default='none', choices=['none', 'wc', 'rand'], help='WorldCover water channel (rand = wrong chip)')
ap.add_argument('--out', default=f'{ROOT}/results_r50'); ap.add_argument('--eval_every', type=int, default=200)
ap.add_argument('--enc_lr_mult', type=float, default=None, help='encoder lr multiplier (default 0.1 pretrained, 1.0 random)')
ap.add_argument('--sup', action='store_true'); ap.add_argument('--prem', action='store_true')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
tag = f'r50{a.init}{"" if a.wc == "none" else a.wc}_{a.inp}{"m" if a.prem else ""}_n{a.n}_s{a.seed}' + ('' if a.enc_lr_mult is None else f'_elr{a.enc_lr_mult:g}')
fn = f'{a.out}/{tag}.json'
if os.path.exists(fn):
    print('exists', fn); raise SystemExit
torch.set_num_threads(2)
DUTY_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'gpu_duty.txt')
def gpu_duty():   # target GPU busy fraction, editable live in gpu_duty.txt (default 0.65)
    try:
        return min(1.0, max(0.1, float(open(DUTY_FILE).read().strip())))
    except Exception:
        return 0.65
DUTY = gpu_duty(); _t_step = time.time()
dev = 'cuda'
flood.MEAN = torch.tensor([-12.59, -20.26]).view(1, 2, 1, 1)      # SSL4EO-S12 Sentinel-1 statistics
flood.STD = torch.tensor([5.26, 5.91]).view(1, 2, 1, 1)
steps_s = a.inp[1:]; cin = 2 * len(steps_s)
if a.prem:
    assert len(steps_s) == 2, 'matching is defined for one event and one pre-event step'
    _SH = json.load(open(f'{C}/pre_shift_q75.json'))


class StoreM(StoreG):
    """StoreG with the pre-event step shifted by its event's (VV, VH) q75 shift."""
    def __init__(s, X, steps, ids):
        super().__init__(X, steps); s.sh = np.array([_SH[i.split('_')[0]] for i in ids], np.float32)
    def __getitem__(s, idx):
        x = super().__getitem__(idx); x[:, 2:4] += s.sh[np.asarray(idx)][:, :, None, None]; return x


def mk(X, split):
    return StoreM(X, steps_s, json.load(open(f'{C}/{split}_ids.json'))) if a.prem else StoreG(X, steps_s)
WCX = int(a.wc != 'none')                                         # extra WorldCover channel


def cl(y):
    return np.where(y < 0, -1, np.clip(y, 0, 2)).astype(np.int8)


def build_model():
    m = smp.Unet('resnet50', encoder_weights=None, in_channels=cin + WCX, classes=3)
    if a.init != 'rand':
        from torchgeo.models import ResNet50_Weights
        w = {'moco': 'SENTINEL1_ALL_MOCO', 'softcon': 'SENTINEL1_GRD_SOFTCON', 'decur': 'SENTINEL1_ALL_DECUR'}[a.init]
        sd = ResNet50_Weights[w].get_state_dict(progress=False)
        sd = {k: v for k, v in sd.items() if not k.startswith('fc.')}
        if cin != 2:   # stacked input: tile the 2-band first conv over the images, scaled so activations keep their size
            k1 = sd['conv1.weight']
            sd['conv1.weight'] = torch.cat([k1] * (cin // 2), 1) / (cin // 2)
        if WCX:        # WorldCover channel starts with zero weights, so the pretrained SAR path is unchanged at step 0
            k1 = sd['conv1.weight']; sd['conv1.weight'] = torch.cat([k1, torch.zeros(k1.shape[0], 1, *k1.shape[2:])], 1)
        r = torch.nn.Module.load_state_dict(m.encoder, sd, strict=False)   # smp's override returns None
        loaded = len(set(m.encoder.state_dict()) & set(sd))
        print(f'loaded {w}: {loaded}/{len(m.encoder.state_dict())} encoder tensors; missing {len(r.missing_keys)}, unexpected {len(r.unexpected_keys)}', flush=True)
        assert len(r.missing_keys) == 0, r.missing_keys[:5]
    return m.to(dev)


Xp = np.load(f'{C}/trainpool_X.npy', mmap_mode='r'); Yp = cl(np.load(f'{C}/trainpool_Y.npy')); okp = np.load(f'{C}/trainpool_ok.npy')
rng = np.random.RandomState(1000 + a.seed); pool = np.where(okp)[0]; tr = np.sort(rng.permutation(pool)[:a.n])
Sva = mk(np.load(f'{C}/val_X.npy', mmap_mode='r'), 'val'); Yva = cl(np.load(f'{C}/val_Y.npy')); va = np.where(np.load(f'{C}/val_ok.npy'))[0]
Ste = mk(np.load(f'{C}/test_X.npy', mmap_mode='r'), 'test'); Yte = cl(np.load(f'{C}/test_Y.npy')); te = np.where(np.load(f'{C}/test_ok.npy'))[0]
te_ids = json.load(open(f'{C}/test_ids.json'))
if WCX:
    Wp = np.load(f'{C}/trainpool_WC.npy', mmap_mode='r'); Wv = np.load(f'{C}/val_WC.npy', mmap_mode='r')
if WCX or a.sup:
    Wt = np.load(f'{C}/test_WC.npy', mmap_mode='r')


def wmask(W, idx):
    idx = np.asarray(idx); src = idx if a.wc == 'wc' else np.roll(idx, max(1, len(idx) // 2))
    return (np.asarray(W[src]) == 80).astype(np.float32) * 2 - 1
ho = set(l.strip() for l in open(f'{ROOT}/dataset/ImpactMesh-Flood/split/impactmesh_flood_test_holdout.txt'))
torch.manual_seed(a.seed); np.random.seed(a.seed); brng = np.random.RandomState(3000 + a.seed)

model = build_model()
enc_p = list(model.encoder.parameters()); enc_ids = {id(p) for p in enc_p}
oth_p = [p for p in model.parameters() if id(p) not in enc_ids]
enc_lr = a.lr * (a.enc_lr_mult if a.enc_lr_mult is not None else (0.1 if a.init != 'rand' else 1.0))   # default: usual 10x smaller lr for pretrained
opt = torch.optim.AdamW([dict(params=oth_p, lr=a.lr), dict(params=enc_p, lr=enc_lr)], weight_decay=1e-4)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=[a.lr, enc_lr], total_steps=a.steps, pct_start=0.1)
scaler = torch.amp.GradScaler()


@torch.no_grad()
def pred(S, idx, bs=16, W=None, sup=False):
    model.eval(); P = []; Q = []
    for i in range(0, len(idx), bs):
        x = torch.from_numpy(S[idx[i:i + bs]]).to(dev); xn, _ = prepg(x)
        if WCX:
            xn = torch.cat([xn, torch.from_numpy(wmask(W, idx[i:i + bs])).to(dev)[:, None]], 1)
        with torch.autocast('cuda', dtype=torch.float16):
            lo = model(xn).float()
        P.append(lo.argmax(1).cpu().numpy().astype(np.uint8))
        if sup:            # prediction-time WorldCover veto on the same logits
            wc = torch.from_numpy(np.asarray(Wt[idx[i:i + bs]]) == 80).to(dev)
            lo[:, 2] = torch.where(wc, torch.full_like(lo[:, 2], -1e9), lo[:, 2]); Q.append(lo.argmax(1).cpu().numpy().astype(np.uint8))
    return (np.concatenate(P), np.concatenate(Q)) if sup else np.concatenate(P)


def counts(p, y):
    v = y != -1; o = {}
    for nm, pp, tt in (('flood', p == 2, y == 2), ('perm', p == 1, y == 1), ('water', p >= 1, y >= 1)):
        q = pp & v; t = tt & v; o[nm] = [int((q & t).sum()), int((q & ~t).sum()), int((~q & t).sum())]
    return o


def iou(c):
    c = np.array(c); return float(c[0] / max(c.sum(), 1))


Xl = torch.from_numpy(mk(Xp, 'trainpool')[tr]); Yl = torch.from_numpy(Yp[tr]); best, best_state, hist, t0 = -1, None, [], time.time()
Wl = torch.from_numpy(wmask(Wp, tr)) if WCX else None
for step in range(1, a.steps + 1):
    model.train(); b = torch.from_numpy(brng.randint(0, len(tr), 8))
    x, y = Xl[b].to(dev), Yl[b].to(dev); rk = int(brng.randint(4)); rf = bool(brng.randint(2))
    x, y = d4(x, y, rk, rf); xn, _ = prepg(x)
    if WCX:
        w = torch.rot90(Wl[b].to(dev)[:, None], rk, (-2, -1))
        xn = torch.cat([xn, w.flip(-1) if rf else w], 1)
    with torch.autocast('cuda', dtype=torch.float16):
        lo = model(xn)
    lo = lo.float(); yl = y.long(); loss = F.cross_entropy(lo, yl, ignore_index=-1); pr = lo.softmax(1); msk = (yl != -1).float()
    for k in (1, 2):
        tg = (yl == k).float(); loss = loss + 0.5 * (1 - (2 * (pr[:, k] * tg * msk).sum() + 1) / ((pr[:, k] * msk).sum() + (tg * msk).sum() + 1))
    opt.zero_grad(set_to_none=True); scaler.scale(loss).backward(); scaler.step(opt); scaler.update(); sched.step()
    torch.cuda.synchronize(); _busy = time.time() - _t_step          # duty-cycle limiter: GPU busy ~DUTY of the time
    if DUTY < 1: time.sleep(_busy * (1 - DUTY) / DUTY)
    if step % 100 == 0: DUTY = gpu_duty()
    _t_step = time.time()
    if step % a.eval_every == 0 or step == a.steps:
        pv = pred(Sva, va, W=Wv if WCX else None); cs = [counts(pv[j], Yva[i]) for j, i in enumerate(va)]; fl = iou(np.sum([c['flood'] for c in cs], 0))
        hist.append((step, float(loss), fl)); print(tag, step, f'loss {loss.item():.3f} val_flood_iou {fl:.4f} t {time.time()-t0:.0f}s', flush=True)
        if fl > best:
            best = fl; best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}

model.load_state_dict(best_state)
pt = pred(Ste, te, W=Wt if WCX else None, sup=a.sup)
if a.sup:
    pt, ps = pt; per_sup = [counts(ps[j], Yte[i]) for j, i in enumerate(te)]
per = [counts(pt[j], Yte[i]) for j, i in enumerate(te)]; hoj = [te_ids[i] in ho for i in te]
agg = lambda k, sel: iou(np.sum([per[j][k] for j in range(len(te)) if sel(j)], 0))
res = dict(tag=tag, init=a.init, wc=a.wc, inp=a.inp, n=a.n, seed=a.seed, val_flood_iou=float(best), hist=hist, secs=time.time() - t0,
           test_ids=[te_ids[i] for i in te], per_chip=per, holdout=hoj,
           **{f'test_{k}': agg(k, lambda j: True) for k in ('flood', 'perm', 'water')},
           **{f'holdout_{k}': agg(k, lambda j: hoj[j]) for k in ('flood', 'perm', 'water')},
           **{f'seen_{k}': agg(k, lambda j: not hoj[j]) for k in ('flood', 'perm', 'water')})
if a.sup:
    res.update(prem=a.prem, per_chip_sup=per_sup, test_flood_sup=iou(np.sum([c['flood'] for c in per_sup], 0)),
               holdout_flood_sup=iou(np.sum([per_sup[j]['flood'] for j in range(len(te)) if hoj[j]], 0)))
json.dump(res, open(fn, 'w'))
print(tag, 'val_flood', round(best, 4), {k: round(res[f'test_{k}'], 4) for k in ('flood', 'perm', 'water')},
      'holdout', {k: round(res[f'holdout_{k}'], 4) for k in ('flood', 'perm', 'water')}, f'{res["secs"]:.0f}s')
