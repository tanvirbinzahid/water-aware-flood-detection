"""v8: overlap of ESA WorldCover class 80 with the GEOID-Flood permanent-water label (class 1), pixels with label != 3.
Writes results_geoid/wc_overlap.json. CPU only; chunked memmap reads."""
import json, numpy as np
C = './cache_geoid'; S = 224; out = {}
for split in ('train', 'test', 'heldout'):
    M = json.load(open(f'{C}/{split}/meta.json')); N = M['N']
    Y = np.memmap(f'{C}/{split}/Y.i8', np.int8, 'r', shape=(N, S, S))
    W = np.memmap(f'{C}/{split}/WC.u8', np.uint8, 'r', shape=(N, S, S))
    tp = fp = fn = 0; nowc = 0; lab_water = 0; valid = 0
    for i in range(0, N, 512):
        y = np.asarray(Y[i:i + 512]); w = np.asarray(W[i:i + 512]); v = (y != 3) & (y >= 0)
        a = (w == 80) & v; b = (y == 1) & v
        tp += int((a & b).sum()); fp += int((a & ~b).sum()); fn += int((~a & b).sum())
        lab_water += int(b.sum()); valid += int(v.sum()); nowc += int(((w == 0) & v).sum())
    out[split] = dict(iou=tp / (tp + fp + fn), precision=tp / (tp + fp), recall=tp / (tp + fn), n_chips=N,
                      label_water_frac=lab_water / valid, no_wc_coverage_frac=nowc / valid)
    print(split, out[split])
json.dump(out, open('./results_geoid/wc_overlap.json', 'w'), indent=1)
