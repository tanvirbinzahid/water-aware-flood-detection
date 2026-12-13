### test
ev+sup: pooled 0.540+-0.011 macro 0.376 | d +0.038 p=0.000 7/7 | dmacro +0.036 [+0.025,+0.048] improved 54/61 worst -0.007 (EMSR514, |VV| 0.12 dB) tol0.01 worse 0 improved 36
pre+sup: pooled 0.595+-0.013 macro 0.435 | d +0.020 p=0.000 7/7 | dmacro +0.025 [+0.017,+0.034] improved 52/61 worst -0.009 (EMSR475, |VV| 0.19 dB) tol0.01 worse 0 improved 30
prem: pooled 0.572+-0.021 macro 0.404 | d +0.070 p=0.000 7/7 | dmacro +0.064 [+0.042,+0.087] improved 48/61 worst -0.121 (EMSR757, |VV| 2.24 dB) tol0.01 worse 12 improved 43
prem+sup: pooled 0.596+-0.020 macro 0.433 | d +0.024 p=0.000 7/7 | dmacro +0.029 [+0.020,+0.039] improved 52/61 worst -0.005 (EMSR870, |VV| 0.14 dB) tol0.01 worse 0 improved 33
pre_raw_stored: pooled 0.574+-0.016 macro 0.410 | d +0.073 p=0.000 7/7 | dmacro +0.070 [+0.046,+0.093] improved 47/61 worst -0.163 (EMSR757, |VV| 2.24 dB) tol0.01 worse 11 improved 42
prem_vs_preN: pooled 0.572+-0.021 macro 0.404 | d -0.003 p=0.567 3/7 | dmacro -0.006 [-0.012,+0.000] improved 23/61 worst -0.061 (EMSR556, |VV| 0.41 dB) tol0.01 worse 26 improved 12
prem_vs_pre_stored: pooled 0.572+-0.021 macro 0.404 | d -0.003 p=0.567 3/7 | dmacro -0.006 [-0.012,+0.000] improved 23/61 worst -0.061 (EMSR556, |VV| 0.41 dB) tol0.01 worse 26 improved 12
evN_vs_stored: pooled 0.502+-0.008 macro 0.340 | d +0.000 p=nan 0/7 | dmacro +0.000 [+0.000,+0.000] improved 61/61 worst +0.000 (EMSR251, |VV| 1.14 dB) tol0.01 worse 0 improved 0
preN_vs_stored: pooled 0.574+-0.016 macro 0.410 | d +0.000 p=nan 0/7 | dmacro +0.000 [+0.000,+0.000] improved 61/61 worst +0.000 (EMSR251, |VV| 1.14 dB) tol0.01 worse 0 improved 0
### holdout
ev+sup: pooled 0.481+-0.029 macro 0.350 | d +0.065 p=0.000 7/7 | dmacro +0.046 [+0.025,+0.066] improved 11/11 worst +0.000 (EMSR757, |VV| 2.24 dB) tol0.01 worse 0 improved 8
pre+sup: pooled 0.568+-0.032 macro 0.387 | d +0.032 p=0.000 7/7 | dmacro +0.040 [+0.018,+0.066] improved 10/11 worst -0.001 (EMSR867, |VV| 1.02 dB) tol0.01 worse 0 improved 7
prem: pooled 0.524+-0.041 macro 0.340 | d +0.108 p=0.003 7/7 | dmacro +0.036 [-0.018,+0.088] improved 7/11 worst -0.121 (EMSR757, |VV| 2.24 dB) tol0.01 worse 4 improved 7
prem+sup: pooled 0.562+-0.039 macro 0.386 | d +0.038 p=0.000 7/7 | dmacro +0.046 [+0.021,+0.076] improved 10/11 worst -0.001 (EMSR867, |VV| 1.02 dB) tol0.01 worse 0 improved 7
pre_raw_stored: pooled 0.537+-0.030 macro 0.346 | d +0.120 p=0.001 7/7 | dmacro +0.042 [-0.022,+0.098] improved 7/11 worst -0.163 (EMSR757, |VV| 2.24 dB) tol0.01 worse 4 improved 7
prem_vs_preN: pooled 0.524+-0.041 macro 0.340 | d -0.012 p=0.041 1/7 | dmacro -0.006 [-0.026,+0.016] improved 6/11 worst -0.061 (EMSR556, |VV| 0.41 dB) tol0.01 worse 5 improved 4
prem_vs_pre_stored: pooled 0.524+-0.041 macro 0.340 | d -0.012 p=0.041 1/7 | dmacro -0.006 [-0.027,+0.015] improved 6/11 worst -0.061 (EMSR556, |VV| 0.41 dB) tol0.01 worse 5 improved 4
evN_vs_stored: pooled 0.417+-0.028 macro 0.305 | d +0.000 p=nan 0/7 | dmacro +0.000 [+0.000,+0.000] improved 11/11 worst +0.000 (EMSR251, |VV| 1.14 dB) tol0.01 worse 0 improved 0
preN_vs_stored: pooled 0.537+-0.030 macro 0.346 | d +0.000 p=nan 0/7 | dmacro +0.000 [+0.000,+0.000] improved 11/11 worst +0.000 (EMSR251, |VV| 1.14 dB) tol0.01 worse 0 improved 0

reproducibility (new - stored pooled, per seed): {"ev": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "pre": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]}
{
 "I-H1": {
  "npos": 7,
  "improved": 54,
  "n": 61,
  "holds": true
 },
 "I-H2": {
  "d": 0.020419312757558674,
  "holds": true
 },
 "I-H3": {
  "prem_minus_preN": -0.002781363766254644,
  "prem_minus_pre_stored": -0.002781363766254644,
  "raw_worst_event": "EMSR757",
  "raw_worst_abs_vv_shift": 2.2421875,
  "raw_worst_d": -0.1630275462450863,
  "matched_d_on_that_event": -0.12114560133975227,
  "holds_pooled": false
 }
}