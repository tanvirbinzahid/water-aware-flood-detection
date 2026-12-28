| split | config | pooled | macro |
|---|---|---|---|
| ks_official | O_chip_VV | 0.091 | 0.158 |
| ks_official | O_chip_VV_sup | 0.091 | 0.163 |
| ks_official | O_event_VV | 0.195 | 0.339 |
| ks_official | O_event_VV_sup | 0.205 | 0.384 |
| ks_official | CD_chip_VV | 0.124 | 0.192 |
| ks_official | CD_chip_VV_sup | 0.123 | 0.196 |
| ks_official | CD_event_VV | 0.303 | 0.458 |
| ks_official | CD_event_VV_sup | 0.310 | 0.484 |
| ks_official | learned event-only | 0.444 | 0.490 |
| ks_all43 | O_chip_VV | 0.126 | 0.129 |
| ks_all43 | O_chip_VV_sup | 0.126 | 0.133 |
| ks_all43 | O_event_VV | 0.209 | 0.293 |
| ks_all43 | O_event_VV_sup | 0.217 | 0.340 |
| ks_all43 | CD_chip_VV | 0.173 | 0.166 |
| ks_all43 | CD_chip_VV_sup | 0.172 | 0.167 |
| ks_all43 | CD_event_VV | 0.298 | 0.390 |
| ks_all43 | CD_event_VV_sup | 0.300 | 0.406 |
| ks_all43 | learned event-only | None | 0.401 |
| geoid_test | O_chip_VV | 0.044 | 0.060 |
| geoid_test | O_chip_VV_sup | 0.048 | 0.067 |
| geoid_test | O_event_VV | 0.061 | 0.098 |
| geoid_test | O_event_VV_sup | 0.070 | 0.122 |
| geoid_test | CD_chip_VV | 0.054 | 0.068 |
| geoid_test | CD_chip_VV_sup | 0.057 | 0.074 |
| geoid_test | CD_event_VV | 0.078 | 0.114 |
| geoid_test | CD_event_VV_sup | 0.086 | 0.132 |
| geoid_test | learned event-only | 0.307 | 0.206 |
| geoid_heldout | O_chip_VV | 0.080 | 0.081 |
| geoid_heldout | O_chip_VV_sup | 0.082 | 0.085 |
| geoid_heldout | O_event_VV | 0.108 | 0.149 |
| geoid_heldout | O_event_VV_sup | 0.114 | 0.166 |
| geoid_heldout | CD_chip_VV | 0.097 | 0.093 |
| geoid_heldout | CD_chip_VV_sup | 0.099 | 0.095 |
| geoid_heldout | CD_event_VV | 0.137 | 0.171 |
| geoid_heldout | CD_event_VV_sup | 0.141 | 0.180 |
| geoid_heldout | learned event-only | 0.355 | 0.284 |
| geoid_unseen | O_chip_VV | 0.035 | 0.051 |
| geoid_unseen | O_chip_VV_sup | 0.037 | 0.054 |
| geoid_unseen | O_event_VV | 0.052 | 0.097 |
| geoid_unseen | O_event_VV_sup | 0.057 | 0.116 |
| geoid_unseen | CD_chip_VV | 0.043 | 0.059 |
| geoid_unseen | CD_chip_VV_sup | 0.044 | 0.061 |
| geoid_unseen | CD_event_VV | 0.065 | 0.113 |
| geoid_unseen | CD_event_VV_sup | 0.069 | 0.127 |
| geoid_unseen | learned event-only | 0.325 | 0.235 |

{
 "C-H1": {
  "ks_official": {
   "metric": "pooled",
   "best_classical": "CD_event_VH_sup",
   "value": 0.31607198957013244,
   "learned_ev": 0.44431951987376844,
   "holds": true
  },
  "ks_all43": {
   "metric": "macro",
   "best_classical": "CD_event_VV_sup",
   "value": 0.4060928034195042,
   "learned_ev": 0.4007187216613642,
   "holds": false
  },
  "geoid_test": {
   "metric": "pooled",
   "best_classical": "CD_event_VV_sup",
   "value": 0.0860692397966824,
   "learned_ev": 0.3073145166974379,
   "holds": true
  },
  "geoid_heldout": {
   "metric": "pooled",
   "best_classical": "CD_event_VV_sup",
   "value": 0.14100229184284643,
   "learned_ev": 0.354813998478102,
   "holds": true
  },
  "geoid_unseen": {
   "metric": "pooled",
   "best_classical": "CD_event_VV_sup",
   "value": 0.06944020467976837,
   "learned_ev": 0.3248683017401478,
   "holds": true
  }
 },
 "C-H2": {
  "ks_official": {
   "O": "O_event_VV",
   "O_val": 0.19477123669869773,
   "CD": "CD_event_VV",
   "CD_val": 0.30261861701607273,
   "holds": true
  },
  "ks_all43": {
   "O": "O_event_VV",
   "O_val": 0.20933341483864704,
   "CD": "CD_event_VV",
   "CD_val": 0.2976937211081983,
   "holds": true
  },
  "geoid_test": {
   "O": "O_event_VV",
   "O_val": 0.06083352647444128,
   "CD": "CD_event_VV",
   "CD_val": 0.0783546631115146,
   "holds": true
  },
  "geoid_heldout": {
   "O": "O_event_VV",
   "O_val": 0.10837505496950722,
   "CD": "CD_event_VV",
   "CD_val": 0.1369533536168519,
   "holds": true
  },
  "geoid_unseen": {
   "O": "O_event_VV",
   "O_val": 0.05162725357995059,
   "CD": "CD_event_VV",
   "CD_val": 0.06502516611687303,
   "holds": true
  }
 },
 "C-H3": {
  "ks_official": {
   "sup_gain_O": 0.01042577991954527,
   "sup_gain_CD": 0.007228077721018966,
   "holds": true
  },
  "ks_all43": {
   "sup_gain_O": 0.008019442643086905,
   "sup_gain_CD": 0.0021043383504594226,
   "holds": true
  },
  "geoid_test": {
   "sup_gain_O": 0.00944037764443445,
   "sup_gain_CD": 0.007714576685167812,
   "holds": true
  },
  "geoid_heldout": {
   "sup_gain_O": 0.005696349427197281,
   "sup_gain_CD": 0.004048938225994531,
   "holds": true
  },
  "geoid_unseen": {
   "sup_gain_O": 0.005119077116420699,
   "sup_gain_CD": 0.004415038562895338,
   "holds": true
  }
 },
 "CDm_equals_CD": {
  "ks_official": 0.0,
  "ks_all43": 0.0,
  "geoid_test": 0.0,
  "geoid_heldout": 0.0,
  "geoid_unseen": 0.0
 }
}