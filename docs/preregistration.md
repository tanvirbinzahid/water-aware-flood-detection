# Pre-registration record

These are the pre-registration entries from the authors' experiment log, copied verbatim. Each entry was written before
the runs it describes. The log is a plain text file kept by the authors. It is **not** an independent, time-stamped
registry, so the dates are the authors' own record. Results were appended to the log after each run. Where a hypothesis
was not supported, the log and the paper report it as such (for example, "Pre-registered hypothesis ... NOT SUPPORTED"
for explicit differencing).

The only edit is removing one local folder path. Arm names: `ev` event image only, `ev+sup` suppression, `evwc`
WorldCover conditioning, `evrand` wrong-chip conditioning, `evpre` raw pre-event image, `evprem` matched pre-event image,
`evoracle` oracle (label-derived) permanent-water channel. G8, TGRS-review round, Phase C and similar labels are the
authors' internal names for successive rounds of experiments.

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
