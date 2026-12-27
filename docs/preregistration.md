# Pre-registration record

These are the pre-registration entries from the author's experiment log, copied verbatim. Each entry was written before
the runs it describes. The log is a plain text file kept by the author. It is **not** an independent, time-stamped
registry, so the dates are the author's own record. Results were appended to the log after each run. Where a hypothesis
was not supported, the log and the paper report it as such (for example, "Pre-registered hypothesis ... NOT SUPPORTED"
for explicit differencing).

The only edit is removing one local folder path. Arm names: `ev` event image only, `ev+sup` suppression, `evwc`
WorldCover conditioning, `evrand` wrong-chip conditioning, `evpre` raw pre-event image, `evprem` matched pre-event image,
`evoracle` oracle (label-derived) permanent-water channel. G8, TGRS-review round, Phase C and similar labels are the
author's internal names for successive rounds of experiments.

---

```text
2026-11-07 (12:45) G8 PRE-REGISTRATION (written before any G8 training run; results will be reported whatever their sign).
  H1 radiometric mismatch causes the pre-event failures (KS events 562, 1111002).
     Arm evprem = event + first pre-event image shifted per event and band by q75(event) - q75(pre) over up to 200 chips
     (no labels). Statistic chosen on the 27 TRAINING events only (match_select.py: event_q75 mean error 0.59 dB vs none
     2.94, chip-median 3.31). Test-event diagnostic AFTER the choice (match_check.py): dry offset 562 +4.35->+0.41 dB,
     1111002 +7.04->+1.22 dB; flood darkening restored (-2.56->-6.51, -1.20->-7.02) and kept on large events.
     Design: MoCo R50, 212 labels, seeds 0-6, same protocol as evpre. Primary: flood IoU on events 562 and 1111002 (mean
     over seeds) vs evpre and vs event-only; event-level evprem - evpre over 10 events (bootstrap 95% CI, Wilcoxon).
     Secondary: pooled flood IoU (paired t over seeds); evprem vs evwc per event. H1 supported if both failing events
     reach at least their event-only IoU while the other events do not get worse.
  H2 the SSL gain is not an encoder-learning-rate artefact. ImpactMesh R50, event image (S2), 7 seeds: rand with encoder
     lr x0.1 and MoCo with encoder lr x1.0, next to the existing rand x1.0 and MoCo x0.1. Primary: MoCo - rand at equal lr
     (both settings), paired t over seeds, test and hold-out flood IoU; also best recipe of each init.
  H3 upper bounds and soft prior. (a) KS oracle channel (true permanent-water label as input), 7 seeds: what share of the
     oracle gain the WorldCover channel reaches. (b) KS event-only re-trained 7 seeds scoring hard/soft (beta 1,2,4)/oracle
     suppression on the same model (paired within model). (c) ImpactMesh eval-only on the 7 existing event-only U-Nets:
     hard/soft/oracle suppression (eval_soft_im.py).
  All G8 contrasts are secondary: outside the Holm family of 15, uncorrected p-values labelled as such.
```

---

```text
2026-11-22 (19:30) TGRS-REVIEW ROUND, PRE-REGISTRATION (written before any run of this round; all results reported whatever their sign;
  all contrasts secondary, outside the Holm family of 15, uncorrected p labelled as such).
  Phase A (eval only, the 7 saved Kuro Siwo event-only MoCo R50 models, seeds 0-6, official 10 test events):
   A1 map-error sensitivity of WorldCover suppression: translate the map by 4/8/16/32/64 px (wrap-around, water fraction kept),
      erode / dilate by 1/2/4 px, drop 10/25/50% of water connected components (seeded). Expectation: gain falls with
      translation and approaches the wrong-chip level by 64 px; dilation hurts more than erosion (it vetoes real flood).
   A2 false-veto analysis: share of true flood pixels vetoed by WorldCover, per event, and its relation to the per-event gain;
      any-water IoU change split by event.
   A3 suppression with a pre-event-derived water mask (see B3) on the same models.
   A4 statistics: mean +- SD over seeds, two-level bootstrap (events and seeds resampled), event-macro IoU, share of events
      improved, worst-event change, for every primary arm.
   A5 brightness: per-event dry-pixel VV/VH offset vs (pre-event - event-only) IoU change, all 10 events (Spearman);
      percentile sensitivity of the training-event matching error (q50..q90).
  Phase B (GPU, MoCo R50 U-Net, Kuro Siwo, 5 seeds unless stated):
   B1 fixed-step label budget: 212 and 1000 labels at 4000 steps x batch 16 (= the full-data recipe), arms ev and evwc;
      full data gets seeds 3-4 added. H: if suppression's share of the channel gain still falls with labels at fixed
      steps, the trend is a label effect; if it flattens, it was training length.
   B2 translated-map channel (evwcshift): WorldCover rolled 32 px (320 m) in train and test. H: gain between wrong-chip
      (+0.009) and correct map (+0.102).
   B3 pre-event-derived water mask channel (evpm): mask = smoothed, radiometrically matched pre-event backscatter below a
      threshold; rule (band, kernel, threshold) chosen on training events only against their permanent-water labels.
      Separates "knowing where water was" from the rest of the pre-event image. H: below evprem; compared with evwc.
   B4 water-fraction-matched wrong-location map (evrandm): each chip gets the WorldCover map of the chip from a DIFFERENT
      event with the closest water fraction. H: gain near the wrong-chip control, well below evwc.
```

---

```text
2026-11-24 (00:00) PHASE C PRE-REGISTRATION (before any CV run). Event-grouped 5-fold CV over all 43 Kuro Siwo events
  (cv_folds.json; fold 2 = event 1111009 alone, 28% of chips, reported separately). flood_ks.py --fold k (additive; backup
  flood_ks_cv_backup.py). MoCo R50, 212 labels, 2400 steps, seeds 0-2, arms ev (+WC suppression), evwc, evpre, evprem.
  Primary: per-fold and fold-macro flood IoU gains vs ev; share of the 43 events improved per placement; worst event.
  H-C1: suppression improves (or leaves unchanged) a larger share of events than the channel, and both more than evpre.
  H-C2: the ranking evprem >= evwc > ev+sup > ev in event-macro IoU, seen on the official split, holds across folds.
  H-C3: evpre's failures concentrate on events with large dry-pixel offsets (Spearman over 43 events, brightness_tgrs method).
  2026-11-23 22:26 Windows-initiated reboot killed queue_tgrs during its last run (full evwc s4); relaunched 23:42.
```

---

```text
2026-11-25 (02:10) PHASE C2 PRE-REGISTRATION - GEOID-Flood v1.0 as a third three-class benchmark (before any GEOID run).
  Labels: CEMS flood polygons (manually checked) + permanent water from an AlphaEarth-embedding model (not WorldCover/JRC).
  Protocol identical to Kuro Siwo (flood_geoid.py mirrors flood_ks.py): MoCo R50 U-Net, 212 labels from the train split,
  2400 steps, seeds 0-2; arms ev (+WorldCover suppression), evwc, evpre, evprem (per-event q75 shift, label-free), evrand
  (wrong-chip map). Scored on the test split (event-level, AoI-disjoint) and separately on the temporally disjoint
  held-out set (Feb-Mar 2026 events). Primary: flood IoU change vs ev, pooled and event-macro, share of events improved.
  Predictions (from Kuro Siwo): (G1) suppression and channel both > ev, suppression helps the largest share of events;
  (G2) evrand ~ ev; (G3) evpre gives the largest pooled gain; matching (evprem) does not hurt it and helps events with
  large dry offsets; (G4) the same ordering holds on the held-out set. Any contrary result is reported as such.
```

---

```text
2026-11-25 (11:45) PRE-REGISTRATION evpremor (before any run), answering the v7 review ("pre-event carries more than
  where water was" was untested). Arm: matched pre-event image (evprem) + TRUE permanent-water label channel, Kuro Siwo,
  MoCo R50, 212 labels, seeds 0-4, flood_ks.py --inp evpremor (backup flood_ks_premor_backup.py). Compare with evoracle
  and evprem on the same seeds (paired over seeds; event-level bootstrap over the 10 test events).
  H: evpremor > evoracle (pre-event image adds beyond perfect permanent-water knowledge). If evpremor ~ evoracle, the
  claim is withdrawn. Secondary, uncorrected.
```

---

```text
2026-12-01 (22:10) J-STARS ROUND (author requests: IEEE Transactions LaTeX template,
  J-STARS revision brief, technical brief). PRE-REGISTRATION before any run/evaluation of this round:
  (1) GEOID unseen-event rescoring: restrict the stored GEOID test-split per-event counts to events NOT in the train split
      (expected 39 of 81 by the catalog), same >1000 flood-px threshold; no retraining. Reported whatever the result.
  (2) Isolated brightness matching, eval-only on the 7 saved Kuro Siwo evprem checkpoints (official split): (a) per-chip
      q75 shift from that chip only; (b) split-isolated event shift from test chips only (identical to the original for
      Kuro Siwo test events, whose chips are all test chips - verified in the analysis). Reported with and without events
      562 and 1111002. CV and GEOID models were not saved (no checkpoints), so (a)/(b) there need retraining: not run.
      Premise note: the q75 statistic was chosen on training events only (match_select.py); the 3 dB grouping is an
      analysis split only, not a method parameter; GEOID's shift does pool an event's chips across splits (label-free).
  (3) evdiff arm: [event, event - raw pre-event] in dB, Kuro Siwo, 212 labels, seeds 0-6. H: if explicit differencing
      removes drift, evdiff ~ evprem and does not fail on 562/1111002; if it fails like evpre, matching is needed.
  (4) Anomaly diagnosis (1111009 fold 2; GEOID EMSR273) from metadata and pixel statistics only; no causal claim beyond
      what the data show.
```

```
2026-12-05 (01:05) PRE-REGISTRATION - GEOID-Flood seeds 3-4 (written before any run; all results reported whatever their sign). Motivation: GEOID has 3 seeds vs 7 on Kuro Siwo; seed-level complementarity tests are not significant. Plan: queue_geoid_s34.sh = queue_geoid.sh with seeds 3 4 only, identical arms (ev [+sup, soft, oracle via --extra_sup], evwc, evpre, evprem, evrand), 212 labels, 2400 steps, same code; gpu_duty 1.0 (user: "use full GPU"; the duty cycle only inserts sleeps, it does not change training). Analysis: all GEOID numbers (Table IV, Figs. 6-7, text, abstract, tol_check) recomputed over seeds 0-4 by the same scripts (seed globs instead of range(3)). Decision rules unchanged: R = events with change >= 0; >1000 flood px; tolerance 0.01. Hypotheses re-tested on 5 seeds: G-H1 suppression improves most GEOID test events and worsens none by >0.01; G-H2 conditioning > suppression in pooled IoU; G-H3 suppression adds to pre-event (raw and matched) with event-level CI excluding 0; G-H4 wrong-chip conditioning ~ event-only; G-H5 matched does not repair GEOID failures. Reporting: if any 3-seed conclusion changes on 5 seeds, the paper states both. No other change to the paper in this round.
```

```
2026-12-05 (03:10) PRE-REGISTRATION - (A) classical change-detection baseline (CPU, no training); (B) ImpactMesh MoCo ResNet-50 missing arms (GPU).
Written before any code change or run. Results go to v17 whatever they show.
(A) Script cd_baseline.py, no learning, no labels used to set thresholds. Datasets/splits: Kuro Siwo official test (10 events) and all 43 events (CV pool); GEOID-Flood test (74 scored events), held-out (9) and strictly unseen test events (36). Band VV (VH reported as secondary). Pre-event image: Kuro Siwo first pre-event (SL1), GEOID pre image. Invalid pixels (non-finite or <= -30 dB) excluded from thresholds and predicted no-flood; label 3 ignored.
 Methods: O = event-image Otsu (dark = water -> flood); CD = log-ratio change detection: flood = (event - pre [dB] below the Otsu threshold of the log-ratio) AND (event below the Otsu threshold of the event image); CDm = CD with the pre image shifted by the per-event q75 shift already used for matched stacking (pre_shift_q75.json). Thresholds per chip and, separately, per event (Otsu over pixels of up to 200 random valid chips of the event, seed 0, as the matching estimator). Each with and without WorldCover suppression (WC==80 -> no flood). Metric: pooled flood IoU, event-macro IoU (events >1000 flood px on GEOID, >0 on Kuro Siwo as tol_check).
 C-H1: every classical configuration scores below the learned event-only model in pooled flood IoU on every split.
 C-H2: CD beats O (temporal context helps classical mapping too) in pooled flood IoU on every split, for the better of per-chip/per-event thresholds.
 C-H3: WorldCover suppression raises O clearly more than CD (change detection already discards water present before the event, so the map adds less once temporal context is used).
(B) flood_r50.py gains --sup (also scores the same model with the WC veto at prediction time; base predictions unchanged) and --prem (pre-event image shifted per event by q75 shift, im_preshift.py, mirroring geoid_preshift.py; event = EMSR id). New outputs in results_r50sup/, originals untouched. Arms x seeds 0-6: moco S2 --sup (event-only + suppression), moco S21 --sup (pre-event + suppression), moco S21 --prem --sup (matched + suppression). 21 runs, gpu_duty 1.0, run_low.py.
 I-H1: suppression raises pooled flood IoU of the event-only model on all 7 seeds and improves most test events (scratch U-Net: +0.051).
 I-H2: suppression on top of the pre-event model adds >= 0 pooled (no strong prior: GEOID yes, Kuro Siwo no).
 I-H3: matched pre-event pooled >= raw pre-event pooled; the raw worst event (-0.163) is repaired only if its |VV shift| > 3 dB.
 Reproducibility check: new event-only/pre-event base runs vs stored results_r50 runs (same seeds/chips); GPU nondeterminism may differ - report the difference. Suppression and +sup deltas use the same model without suppression; matched vs event-only uses the stored event-only runs (as Kuro Siwo official rows).
```

```text
2026-12-19 (01:38) PRE-REGISTRATION - TerraMind-base + matched pre-event (TGRS round). Written before any code change or run; results go to
  the TGRS version whatever they show.
  Motivation: brightness matching (evprem) was designed after studying Kuro Siwo test events 562 and 1111002 and has only been
  tested with the MoCo ResNet-50 U-Net. TerraMind-base fails on the same two events with the raw pre-event image (seed-mean
  flood IoU over seeds 0-6: 562 ev 0.684 -> evpre 0.334; 1111002 ev 0.478 -> evpre 0.335). Its evpre arm runs both
  acquisitions through one shared encoder and concatenates the features (TerraTorch TemporalWrapper, pooling='concat';
  checked in the installed terratorch/models/utils.py), so this tests matching on a second network and fusion design.
  Design: flood_tm.py gains --inp evprem = event + first pre-event image shifted per event and band by the existing
  cache_ks/test_GRD/pre_shift_q75.json (no labels; the same file as the ResNet-50 evprem arm), fed through the same temporal
  TerraMind model as evpre. Everything else as the stored tm_tmbase_ev/evpre runs: official split, 212 labels, seeds 0-6
  (same chips and batch order per seed), 2400 steps, batch 8, lr 1e-3 (encoder x0.1), CE + soft Dice, checkpoint on
  validation flood IoU; WorldCover suppression counts saved as for ev/evpre. CPU threads 4 instead of 2 (user allowance;
  speed only). Queue: queue_tm_evprem.sh via run_low.py, gpu_duty.txt unchanged.
  TM-H1 (primary): matching repairs TerraMind's failures. Supported if the seed-mean flood IoU of evprem reaches at least the
     TerraMind event-only IoU on BOTH events 562 (0.684) and 1111002 (0.478); partly supported if both rise above TerraMind
     evpre (0.334, 0.335) but at least one stays below event-only; not supported otherwise. Prediction: partly supported
     (as with the ResNet-50: 562 repaired, 1111002 slightly below event-only).
  TM-H2 (primary): the other eight test events do not get worse: per-event change evprem - evpre (seed mean) >= -0.01 on at
     least 7 of the 8, and their mean change >= -0.01 (bootstrap 95% CI over the 8 events reported).
  Secondary (uncorrected, reported whatever the sign): pooled and event-macro flood IoU of evprem vs evpre and vs ev (paired t
     over the 7 seeds; prediction: pooled within +-0.02 of evpre, event-macro higher than evpre); events improved vs TerraMind
     event-only (R/10) and worst event; suppression on top of evprem (no prediction).
  Reporting: a new supplement table appended last (no existing number moves) and one sentence in main Sec. V. If TM-H1 is not
     supported, the main text narrows the matching claim to the ResNet-50 U-Net.
```

---

```text
## 2026-12-20 G9 (registered before any run): converged full-label check on Kuro Siwo
Reason: TGRS review point "does the accuracy-vs-reliability trade-off persist in converged, full-data models?" (the
4,000-step full-label runs of supplement Table S2 see each chip about 1.3 times and omit matched stacking and the
per-event analysis). Approved by the author (about 2.5 days of GPU time).
- Runs: flood_ks.py, all 48,617 training chips (--n 0), batch 16, 45,600 steps (~15 epochs), validation every 3,000
  steps on the fixed 800 validation chips, seeds 0-2; designs ev (also scores WorldCover suppression), evwc, evpre,
  evprem -> results_ks_conv/, queue_conv.sh (BELOW_NORMAL via run_low.py, gpu_duty 0.65). Summary: summ_conv.py.
- Reported irrespective of outcome, on the 10 official test events: pooled flood-water IoU (mean +- SD over 3 seeds),
  event-macro IoU, events improved against event-only (seed-mean change >= 0), worst event, events > 0.01 worse.
- Expectations (from the 212-label and 4,000-step results): (C1) pooled order matched >= raw pre-event > conditioning >
  suppression > event-only; (C2) suppression improves >= 9/10 events with no event worse than -0.01; (C3) raw pre-event
  stays below event-only on events 562 and 1111002, and matching lifts both; (C4) conditioning gains >= +0.08 pooled.
  Three seeds give direction, not tests; no Holm family is added.
```

---

```text
# Plan for the three v10 checks (written 2026-12-27, before any of the runs below)

All three are secondary: outside the fifteen Holm-corrected comparisons, reported whatever their sign.

## 1. Retraining control
Question: how much of a design's per-event loss against event-only is only the effect of training a second model?
- Kuro Siwo official split, seeds 0-6: already stored. results_ks (first event-only runs) against results_ks_g8 (same code,
  seeds, chips, steps, batch; runs differ through nondeterministic GPU kernels). Computed before this plan was written: 40 of
  70 seed-event pairs lose more than 0.01 (conditioning: 11 of 70, suppression: 0 of 70).
- GEOID-Flood, seeds 0-4: NEW runs, flood_geoid.py --inp ev, same seeds and chips, to results_v10/geoid_rt.
- Measures: seed-event pairs and seed-mean events losing more than 0.01 and 0.05; worst change; median absolute change.
Reading fixed in advance: if retraining alone loses as often as or more often than conditioning, the paper may not present
single-model losses of conditioning as evidence that conditioning is less reliable than suppression.

## 2. Precision, recall and false alarms
All designs, from stored confusion counts (no training). Also flood false alarms on events with at most 1,000 flood pixels,
which the event scores leave out.

## 3. Brightness test
Question: does a brightness difference between the two dates by itself cause the losses of raw pre-event stacking?
- Models: raw event+pre-event models. ImpactMesh c3_S21 (10 seeds, saved), Kuro Siwo ks_moco_evpre (seed 0 saved, seeds 1-6
  retrained with saved weights). Reference: event-only model of the same seed (c3_S2; models_ks/ks_moco_ev via maperr.json).
- Test-time only: add o = -6, -3, 0, +3, +6 dB to both bands of the pre-event image. Extra arm 'matched': add the label-free
  per-event shift (event minus pre-event 75th percentile) to the pre-event image, i.e. remove the existing difference.
- Prediction A (cause added): in events with a small natural VV difference (|shift| <= 1 dB), the change against event-only falls
  as |o| grows. Prediction B (cause removed): in events above 3 dB, 'matched' raises the IoU of the same raw model.
- Outcome: per-event flood IoU (events with > 1,000 flood pixels), mean over seeds; sign test / Wilcoxon over events, uncorrected.
- Matched models are not tested: their input is unchanged by any constant offset, because the shift is recomputed.
```
