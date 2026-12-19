# Model results and detection limits

**SOURCE (frozen model evaluator).** Instance-equal weighted AP is primary; top-10% is the score-tie-fractional, within-instance cap. The previously selected fit and control arms are compared unchanged. Pool and stratum scores condition on available labels and the fixed row sample, not the full target population. Proof-difficulty is cheap-open vs cheap-closed on the **original** sample; it cannot discriminate within cheap-open alone. Exclusion is primary, all other measurements exploratory.

## Development-only selection

Development fit/validation graphs: 462 / 124.

### exclusion

Control / fit / overall selected: `controls_boost` / `full_boost` / `full_boost`; validation ΔAP 0.0047, paired percentile interval [0.0030, 0.0064].
Selection / final refit / validation rows: 36381 / 45531 / 11290.
Greedy forward trajectory: proximity → linf19 → rips.

| Validation arm | Groups | Sample edges | Positive | AP | Edge AP |
| --- | --- | --- | --- | --- | --- |
| controls_boost | 123 | 11290 | 5910 | 0.9686 | 0.9631 |
| controls_hier | 123 | 11290 | 5910 | 0.9641 | 0.9596 |
| controls_ridge | 123 | 11290 | 5910 | 0.9646 | 0.9595 |
| family_group_lasso | 123 | 11290 | 5910 | 0.9677 | 0.9627 |
| forward_ridge | 123 | 11290 | 5910 | 0.9700 | 0.9644 |
| full_boost | 123 | 11290 | 5910 | 0.9733 | 0.9659 |
| full_hier | 123 | 11290 | 5910 | 0.9692 | 0.9638 |
| full_ridge | 123 | 11290 | 5910 | 0.9699 | 0.9639 |

| Forward trial | Candidate fit block | AP before | AP with trial | Accepted |
| --- | --- | --- | --- | --- |
| 1 | proximity | 0.9633 | 0.9677 | yes |
| 1 | linf19 | 0.9633 | 0.9664 | no |
| 1 | hyperdelta | 0.9633 | 0.9660 | no |
| 1 | dual19 | 0.9633 | 0.9659 | no |
| 1 | torus19 | 0.9633 | 0.9656 | no |
| 1 | sphere19 | 0.9633 | 0.9656 | no |
| 1 | cylinder19 | 0.9633 | 0.9654 | no |
| 1 | morse19 | 0.9633 | 0.9653 | no |
| 1 | product19 | 0.9633 | 0.9652 | no |
| 1 | hyperbolic19 | 0.9633 | 0.9651 | no |
| 1 | l1_19 | 0.9633 | 0.9650 | no |
| 1 | mds19 | 0.9633 | 0.9648 | no |
| 1 | matroid19 | 0.9633 | 0.9648 | no |
| 1 | ultrametric | 0.9633 | 0.9648 | no |
| 1 | mst | 0.9633 | 0.9647 | no |
| 1 | kalmanson | 0.9633 | 0.9646 | no |
| 1 | pyramidal19 | 0.9633 | 0.9645 | no |
| 1 | rips | 0.9633 | 0.9645 | no |
| 1 | spectralgraph | 0.9633 | 0.9644 | no |
| 1 | landmark_rips19 | 0.9633 | 0.9644 | no |
| 1 | ratio19 | 0.9633 | 0.9644 | no |
| 1 | isomap19 | 0.9633 | 0.9641 | no |
| 1 | vanderveen19 | 0.9633 | 0.9640 | no |
| 1 | supnick | 0.9633 | 0.9639 | no |
| 1 | halin19 | 0.9633 | 0.9638 | no |
| 1 | demidenko | 0.9633 | 0.9636 | no |
| 1 | curvature | 0.9633 | 0.9636 | no |
| 1 | kernel19 | 0.9633 | 0.9634 | no |
| 1 | steiner19 | 0.9633 | 0.9634 | no |
| 1 | transport19 | 0.9633 | 0.9633 | no |
| 1 | line19 | 0.9633 | 0.9631 | no |
| 1 | random19 | 0.9633 | 0.9631 | no |
| 1 | additive_tree | 0.9633 | 0.9626 | no |
| 1 | mapper19 | 0.9633 | 0.9619 | no |
| 2 | linf19 | 0.9677 | 0.9685 | yes |
| 2 | kalmanson | 0.9677 | 0.9684 | no |
| 2 | sphere19 | 0.9677 | 0.9683 | no |
| 2 | supnick | 0.9677 | 0.9683 | no |
| 2 | ultrametric | 0.9677 | 0.9682 | no |
| 2 | demidenko | 0.9677 | 0.9680 | no |
| 2 | l1_19 | 0.9677 | 0.9680 | no |
| 2 | landmark_rips19 | 0.9677 | 0.9680 | no |
| 2 | halin19 | 0.9677 | 0.9679 | no |
| 2 | product19 | 0.9677 | 0.9679 | no |
| 2 | vanderveen19 | 0.9677 | 0.9678 | no |
| 2 | rips | 0.9677 | 0.9678 | no |
| 2 | dual19 | 0.9677 | 0.9678 | no |
| 2 | spectralgraph | 0.9677 | 0.9678 | no |
| 2 | curvature | 0.9677 | 0.9677 | no |
| 2 | ratio19 | 0.9677 | 0.9677 | no |
| 2 | pyramidal19 | 0.9677 | 0.9677 | no |
| 2 | transport19 | 0.9677 | 0.9676 | no |
| 2 | kernel19 | 0.9677 | 0.9676 | no |
| 2 | torus19 | 0.9677 | 0.9676 | no |
| 2 | steiner19 | 0.9677 | 0.9676 | no |
| 2 | random19 | 0.9677 | 0.9676 | no |
| 2 | matroid19 | 0.9677 | 0.9676 | no |
| 2 | mst | 0.9677 | 0.9676 | no |
| 2 | hyperdelta | 0.9677 | 0.9676 | no |
| 2 | hyperbolic19 | 0.9677 | 0.9675 | no |
| 2 | isomap19 | 0.9677 | 0.9675 | no |
| 2 | cylinder19 | 0.9677 | 0.9675 | no |
| 2 | additive_tree | 0.9677 | 0.9674 | no |
| 2 | line19 | 0.9677 | 0.9674 | no |
| 2 | mds19 | 0.9677 | 0.9673 | no |
| 2 | mapper19 | 0.9677 | 0.9673 | no |
| 2 | morse19 | 0.9677 | 0.9670 | no |
| 3 | rips | 0.9685 | 0.9692 | yes |
| 3 | kalmanson | 0.9685 | 0.9689 | no |
| 3 | pyramidal19 | 0.9685 | 0.9689 | no |
| 3 | torus19 | 0.9685 | 0.9688 | no |
| 3 | sphere19 | 0.9685 | 0.9687 | no |
| 3 | halin19 | 0.9685 | 0.9687 | no |
| 3 | cylinder19 | 0.9685 | 0.9687 | no |
| 3 | l1_19 | 0.9685 | 0.9687 | no |
| 3 | ratio19 | 0.9685 | 0.9687 | no |
| 3 | curvature | 0.9685 | 0.9687 | no |
| 3 | dual19 | 0.9685 | 0.9687 | no |
| 3 | spectralgraph | 0.9685 | 0.9687 | no |
| 3 | ultrametric | 0.9685 | 0.9687 | no |
| 3 | landmark_rips19 | 0.9685 | 0.9686 | no |
| 3 | matroid19 | 0.9685 | 0.9686 | no |
| 3 | hyperbolic19 | 0.9685 | 0.9686 | no |
| 3 | hyperdelta | 0.9685 | 0.9686 | no |
| 3 | vanderveen19 | 0.9685 | 0.9686 | no |
| 3 | mst | 0.9685 | 0.9685 | no |
| 3 | transport19 | 0.9685 | 0.9685 | no |
| 3 | steiner19 | 0.9685 | 0.9685 | no |
| 3 | kernel19 | 0.9685 | 0.9685 | no |
| 3 | product19 | 0.9685 | 0.9685 | no |
| 3 | random19 | 0.9685 | 0.9685 | no |
| 3 | supnick | 0.9685 | 0.9685 | no |
| 3 | demidenko | 0.9685 | 0.9685 | no |
| 3 | mds19 | 0.9685 | 0.9685 | no |
| 3 | line19 | 0.9685 | 0.9684 | no |
| 3 | isomap19 | 0.9685 | 0.9683 | no |
| 3 | additive_tree | 0.9685 | 0.9682 | no |
| 3 | morse19 | 0.9685 | 0.9681 | no |
| 3 | mapper19 | 0.9685 | 0.9674 | no |

### proof_difficulty

Control / fit / overall selected: `controls_boost` / `full_boost` / `full_boost`; validation ΔAP 0.0037, paired percentile interval [-0.0006, 0.0072].
Selection / final refit / validation rows: 44332 / 56215 / 161230.
Greedy forward trajectory: mds19 → morse19 → rips.

| Validation arm | Groups | Sample edges | Positive | AP | Edge AP |
| --- | --- | --- | --- | --- | --- |
| controls_boost | 124 | 161230 | 13057 | 0.9561 | 0.9534 |
| controls_hier | 124 | 161230 | 13057 | 0.9057 | 0.9035 |
| controls_ridge | 124 | 161230 | 13057 | 0.9237 | 0.9220 |
| family_group_lasso | 124 | 161230 | 13057 | 0.9191 | 0.9173 |
| forward_ridge | 124 | 161230 | 13057 | 0.9334 | 0.9314 |
| full_boost | 124 | 161230 | 13057 | 0.9598 | 0.9574 |
| full_hier | 124 | 161230 | 13057 | 0.8959 | 0.8944 |
| full_ridge | 124 | 161230 | 13057 | 0.9288 | 0.9266 |

| Forward trial | Candidate fit block | AP before | AP with trial | Accepted |
| --- | --- | --- | --- | --- |
| 1 | mds19 | 0.9185 | 0.9257 | yes |
| 1 | hyperdelta | 0.9185 | 0.9253 | no |
| 1 | additive_tree | 0.9185 | 0.9252 | no |
| 1 | sphere19 | 0.9185 | 0.9251 | no |
| 1 | linf19 | 0.9185 | 0.9250 | no |
| 1 | torus19 | 0.9185 | 0.9245 | no |
| 1 | cylinder19 | 0.9185 | 0.9245 | no |
| 1 | supnick | 0.9185 | 0.9241 | no |
| 1 | demidenko | 0.9185 | 0.9238 | no |
| 1 | hyperbolic19 | 0.9185 | 0.9232 | no |
| 1 | product19 | 0.9185 | 0.9229 | no |
| 1 | rips | 0.9185 | 0.9222 | no |
| 1 | l1_19 | 0.9185 | 0.9221 | no |
| 1 | vanderveen19 | 0.9185 | 0.9218 | no |
| 1 | spectralgraph | 0.9185 | 0.9212 | no |
| 1 | isomap19 | 0.9185 | 0.9211 | no |
| 1 | landmark_rips19 | 0.9185 | 0.9201 | no |
| 1 | matroid19 | 0.9185 | 0.9196 | no |
| 1 | ratio19 | 0.9185 | 0.9194 | no |
| 1 | random19 | 0.9185 | 0.9194 | no |
| 1 | morse19 | 0.9185 | 0.9193 | no |
| 1 | line19 | 0.9185 | 0.9189 | no |
| 1 | mapper19 | 0.9185 | 0.9189 | no |
| 1 | transport19 | 0.9185 | 0.9188 | no |
| 1 | kernel19 | 0.9185 | 0.9187 | no |
| 1 | halin19 | 0.9185 | 0.9184 | no |
| 1 | steiner19 | 0.9185 | 0.9182 | no |
| 1 | ultrametric | 0.9185 | 0.9179 | no |
| 1 | proximity | 0.9185 | 0.9176 | no |
| 1 | pyramidal19 | 0.9185 | 0.9166 | no |
| 1 | dual19 | 0.9185 | 0.9158 | no |
| 1 | curvature | 0.9185 | 0.9152 | no |
| 1 | mst | 0.9185 | 0.9147 | no |
| 1 | kalmanson | 0.9185 | 0.9120 | no |
| 2 | morse19 | 0.9257 | 0.9277 | yes |
| 2 | linf19 | 0.9257 | 0.9274 | no |
| 2 | ultrametric | 0.9257 | 0.9272 | no |
| 2 | additive_tree | 0.9257 | 0.9269 | no |
| 2 | hyperdelta | 0.9257 | 0.9269 | no |
| 2 | rips | 0.9257 | 0.9266 | no |
| 2 | steiner19 | 0.9257 | 0.9260 | no |
| 2 | halin19 | 0.9257 | 0.9260 | no |
| 2 | random19 | 0.9257 | 0.9256 | no |
| 2 | supnick | 0.9257 | 0.9256 | no |
| 2 | transport19 | 0.9257 | 0.9256 | no |
| 2 | torus19 | 0.9257 | 0.9256 | no |
| 2 | demidenko | 0.9257 | 0.9256 | no |
| 2 | sphere19 | 0.9257 | 0.9255 | no |
| 2 | cylinder19 | 0.9257 | 0.9254 | no |
| 2 | kernel19 | 0.9257 | 0.9252 | no |
| 2 | line19 | 0.9257 | 0.9250 | no |
| 2 | spectralgraph | 0.9257 | 0.9249 | no |
| 2 | ratio19 | 0.9257 | 0.9247 | no |
| 2 | isomap19 | 0.9257 | 0.9243 | no |
| 2 | mapper19 | 0.9257 | 0.9243 | no |
| 2 | hyperbolic19 | 0.9257 | 0.9243 | no |
| 2 | product19 | 0.9257 | 0.9240 | no |
| 2 | vanderveen19 | 0.9257 | 0.9238 | no |
| 2 | landmark_rips19 | 0.9257 | 0.9237 | no |
| 2 | pyramidal19 | 0.9257 | 0.9234 | no |
| 2 | l1_19 | 0.9257 | 0.9234 | no |
| 2 | mst | 0.9257 | 0.9233 | no |
| 2 | matroid19 | 0.9257 | 0.9229 | no |
| 2 | dual19 | 0.9257 | 0.9225 | no |
| 2 | proximity | 0.9257 | 0.9223 | no |
| 2 | kalmanson | 0.9257 | 0.9208 | no |
| 2 | curvature | 0.9257 | 0.9207 | no |
| 3 | rips | 0.9277 | 0.9295 | yes |
| 3 | linf19 | 0.9277 | 0.9287 | no |
| 3 | hyperdelta | 0.9277 | 0.9286 | no |
| 3 | ultrametric | 0.9277 | 0.9283 | no |
| 3 | transport19 | 0.9277 | 0.9281 | no |
| 3 | demidenko | 0.9277 | 0.9280 | no |
| 3 | steiner19 | 0.9277 | 0.9280 | no |
| 3 | random19 | 0.9277 | 0.9277 | no |
| 3 | torus19 | 0.9277 | 0.9276 | no |
| 3 | halin19 | 0.9277 | 0.9276 | no |
| 3 | sphere19 | 0.9277 | 0.9275 | no |
| 3 | additive_tree | 0.9277 | 0.9275 | no |
| 3 | cylinder19 | 0.9277 | 0.9273 | no |
| 3 | kernel19 | 0.9277 | 0.9273 | no |
| 3 | supnick | 0.9277 | 0.9272 | no |
| 3 | spectralgraph | 0.9277 | 0.9269 | no |
| 3 | line19 | 0.9277 | 0.9268 | no |
| 3 | vanderveen19 | 0.9277 | 0.9267 | no |
| 3 | isomap19 | 0.9277 | 0.9266 | no |
| 3 | mapper19 | 0.9277 | 0.9266 | no |
| 3 | pyramidal19 | 0.9277 | 0.9264 | no |
| 3 | product19 | 0.9277 | 0.9262 | no |
| 3 | hyperbolic19 | 0.9277 | 0.9261 | no |
| 3 | ratio19 | 0.9277 | 0.9260 | no |
| 3 | l1_19 | 0.9277 | 0.9259 | no |
| 3 | matroid19 | 0.9277 | 0.9257 | no |
| 3 | landmark_rips19 | 0.9277 | 0.9255 | no |
| 3 | mst | 0.9277 | 0.9253 | no |
| 3 | dual19 | 0.9277 | 0.9249 | no |
| 3 | kalmanson | 0.9277 | 0.9241 | no |
| 3 | curvature | 0.9277 | 0.9232 | no |
| 3 | proximity | 0.9277 | 0.9229 | no |

### optional_vs_required

Control / fit / overall selected: `controls_boost` / `forward_ridge` / `forward_ridge`; validation ΔAP 0.0497, paired percentile interval [0.0311, 0.0698].
Selection / final refit / validation rows: 20955 / 26219 / 5380.
Greedy forward trajectory: linf19 → rips → steiner19.

| Validation arm | Groups | Sample edges | Positive | AP | Edge AP |
| --- | --- | --- | --- | --- | --- |
| controls_boost | 121 | 5380 | 435 | 0.7145 | 0.7023 |
| controls_hier | 121 | 5380 | 435 | 0.6184 | 0.5888 |
| controls_ridge | 121 | 5380 | 435 | 0.6183 | 0.5779 |
| family_group_lasso | 121 | 5380 | 435 | 0.7569 | 0.7569 |
| forward_ridge | 121 | 5380 | 435 | 0.7643 | 0.7340 |
| full_boost | 121 | 5380 | 435 | 0.7481 | 0.8083 |
| full_hier | 121 | 5380 | 435 | 0.7524 | 0.7652 |
| full_ridge | 121 | 5380 | 435 | 0.7086 | 0.7540 |

| Forward trial | Candidate fit block | AP before | AP with trial | Accepted |
| --- | --- | --- | --- | --- |
| 1 | linf19 | 0.6187 | 0.6824 | yes |
| 1 | ultrametric | 0.6187 | 0.6822 | no |
| 1 | proximity | 0.6187 | 0.6804 | no |
| 1 | steiner19 | 0.6187 | 0.6770 | no |
| 1 | mds19 | 0.6187 | 0.6746 | no |
| 1 | isomap19 | 0.6187 | 0.6731 | no |
| 1 | product19 | 0.6187 | 0.6706 | no |
| 1 | ratio19 | 0.6187 | 0.6699 | no |
| 1 | mst | 0.6187 | 0.6697 | no |
| 1 | rips | 0.6187 | 0.6662 | no |
| 1 | torus19 | 0.6187 | 0.6659 | no |
| 1 | kalmanson | 0.6187 | 0.6641 | no |
| 1 | cylinder19 | 0.6187 | 0.6641 | no |
| 1 | matroid19 | 0.6187 | 0.6614 | no |
| 1 | dual19 | 0.6187 | 0.6588 | no |
| 1 | hyperbolic19 | 0.6187 | 0.6579 | no |
| 1 | hyperdelta | 0.6187 | 0.6508 | no |
| 1 | morse19 | 0.6187 | 0.6469 | no |
| 1 | vanderveen19 | 0.6187 | 0.6469 | no |
| 1 | l1_19 | 0.6187 | 0.6465 | no |
| 1 | sphere19 | 0.6187 | 0.6460 | no |
| 1 | demidenko | 0.6187 | 0.6432 | no |
| 1 | supnick | 0.6187 | 0.6410 | no |
| 1 | pyramidal19 | 0.6187 | 0.6409 | no |
| 1 | line19 | 0.6187 | 0.6320 | no |
| 1 | spectralgraph | 0.6187 | 0.6252 | no |
| 1 | kernel19 | 0.6187 | 0.6246 | no |
| 1 | transport19 | 0.6187 | 0.6229 | no |
| 1 | random19 | 0.6187 | 0.6191 | no |
| 1 | additive_tree | 0.6187 | 0.6184 | no |
| 1 | halin19 | 0.6187 | 0.6171 | no |
| 1 | curvature | 0.6187 | 0.6112 | no |
| 1 | landmark_rips19 | 0.6187 | 0.5981 | no |
| 1 | mapper19 | 0.6187 | 0.5703 | no |
| 2 | rips | 0.6824 | 0.7377 | yes |
| 2 | steiner19 | 0.6824 | 0.7321 | no |
| 2 | ratio19 | 0.6824 | 0.7296 | no |
| 2 | ultrametric | 0.6824 | 0.7181 | no |
| 2 | proximity | 0.6824 | 0.7070 | no |
| 2 | isomap19 | 0.6824 | 0.7049 | no |
| 2 | kalmanson | 0.6824 | 0.7046 | no |
| 2 | mst | 0.6824 | 0.7032 | no |
| 2 | matroid19 | 0.6824 | 0.7021 | no |
| 2 | spectralgraph | 0.6824 | 0.6950 | no |
| 2 | pyramidal19 | 0.6824 | 0.6944 | no |
| 2 | supnick | 0.6824 | 0.6907 | no |
| 2 | kernel19 | 0.6824 | 0.6907 | no |
| 2 | demidenko | 0.6824 | 0.6889 | no |
| 2 | vanderveen19 | 0.6824 | 0.6873 | no |
| 2 | mds19 | 0.6824 | 0.6856 | no |
| 2 | line19 | 0.6824 | 0.6849 | no |
| 2 | product19 | 0.6824 | 0.6841 | no |
| 2 | random19 | 0.6824 | 0.6827 | no |
| 2 | halin19 | 0.6824 | 0.6790 | no |
| 2 | dual19 | 0.6824 | 0.6777 | no |
| 2 | transport19 | 0.6824 | 0.6772 | no |
| 2 | torus19 | 0.6824 | 0.6747 | no |
| 2 | mapper19 | 0.6824 | 0.6739 | no |
| 2 | morse19 | 0.6824 | 0.6721 | no |
| 2 | cylinder19 | 0.6824 | 0.6718 | no |
| 2 | hyperbolic19 | 0.6824 | 0.6681 | no |
| 2 | additive_tree | 0.6824 | 0.6599 | no |
| 2 | hyperdelta | 0.6824 | 0.6592 | no |
| 2 | sphere19 | 0.6824 | 0.6591 | no |
| 2 | l1_19 | 0.6824 | 0.6552 | no |
| 2 | landmark_rips19 | 0.6824 | 0.6526 | no |
| 2 | curvature | 0.6824 | 0.6508 | no |
| 3 | steiner19 | 0.7377 | 0.7637 | yes |
| 3 | ratio19 | 0.7377 | 0.7598 | no |
| 3 | ultrametric | 0.7377 | 0.7537 | no |
| 3 | mst | 0.7377 | 0.7524 | no |
| 3 | matroid19 | 0.7377 | 0.7477 | no |
| 3 | vanderveen19 | 0.7377 | 0.7466 | no |
| 3 | kalmanson | 0.7377 | 0.7454 | no |
| 3 | kernel19 | 0.7377 | 0.7403 | no |
| 3 | line19 | 0.7377 | 0.7371 | no |
| 3 | product19 | 0.7377 | 0.7367 | no |
| 3 | transport19 | 0.7377 | 0.7364 | no |
| 3 | random19 | 0.7377 | 0.7363 | no |
| 3 | demidenko | 0.7377 | 0.7361 | no |
| 3 | isomap19 | 0.7377 | 0.7359 | no |
| 3 | halin19 | 0.7377 | 0.7356 | no |
| 3 | pyramidal19 | 0.7377 | 0.7342 | no |
| 3 | supnick | 0.7377 | 0.7310 | no |
| 3 | spectralgraph | 0.7377 | 0.7308 | no |
| 3 | morse19 | 0.7377 | 0.7264 | no |
| 3 | proximity | 0.7377 | 0.7261 | no |
| 3 | dual19 | 0.7377 | 0.7238 | no |
| 3 | curvature | 0.7377 | 0.7217 | no |
| 3 | landmark_rips19 | 0.7377 | 0.7203 | no |
| 3 | additive_tree | 0.7377 | 0.7203 | no |
| 3 | mds19 | 0.7377 | 0.7166 | no |
| 3 | cylinder19 | 0.7377 | 0.7121 | no |
| 3 | torus19 | 0.7377 | 0.7108 | no |
| 3 | hyperbolic19 | 0.7377 | 0.7107 | no |
| 3 | hyperdelta | 0.7377 | 0.7095 | no |
| 3 | l1_19 | 0.7377 | 0.7000 | no |
| 3 | sphere19 | 0.7377 | 0.6976 | no |
| 3 | mapper19 | 0.7377 | 0.6835 | no |

## id

Evaluator graph count: 147; sampled original edges: 188472.

### exclusion

Symbolic-screen hard-cohort target. Selected control / fit: `controls_boost` / `full_boost`. Fit ΔAP: 0.0077; paired percentile 95%: [0.0060, 0.0098]; 199 bootstrap draws (29 strata, 24 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 144 | 13550 | 6720 | 0.9576 | 0.9560 | 0.4787 | 0.9331 | 0.2307 |
| controls_hier | 144 | 13550 | 6720 | 0.9520 | 0.9496 | 0.4787 | 0.9386 | 0.2316 |
| controls_ridge | 144 | 13550 | 6720 | 0.9545 | 0.9518 | 0.4787 | 0.9389 | 0.2324 |
| family_group_lasso | 144 | 13550 | 6720 | 0.9578 | 0.9553 | 0.4787 | 0.9406 | 0.2327 |
| forward_ridge | 144 | 13550 | 6720 | 0.9632 | 0.9590 | 0.4787 | 0.9431 | 0.2337 |
| full_boost | 144 | 13550 | 6720 | 0.9653 | 0.9629 | 0.4787 | 0.9534 | 0.2362 |
| full_hier | 144 | 13550 | 6720 | 0.9599 | 0.9577 | 0.4787 | 0.9447 | 0.2336 |
| full_ridge | 144 | 13550 | 6720 | 0.9633 | 0.9593 | 0.4787 | 0.9406 | 0.2326 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 144 | 13550 | 6720 | 0.9576 | 0.9653 | 0.0077 | 0.9331/0.2307 | 0.9534/0.2362 |
| by_family/clustered | 28 | 2691 | 1375 | 0.9734 | 0.9764 | 0.0030 | 0.9764/0.2315 | 0.9732/0.2306 |
| by_family/drill | 30 | 2507 | 1068 | 0.9441 | 0.9628 | 0.0188 | 0.9241/0.2424 | 0.9585/0.2521 |
| by_family/road | 29 | 2771 | 1251 | 0.8867 | 0.9038 | 0.0170 | 0.8538/0.2679 | 0.8815/0.2771 |
| by_family/torus | 28 | 2497 | 1219 | 0.9649 | 0.9661 | 0.0012 | 0.9617/0.2223 | 0.9782/0.2263 |
| by_family/uniform | 29 | 3084 | 1807 | 0.9773 | 0.9789 | 0.0016 | 0.9520/0.1898 | 0.9770/0.1950 |
| by_n/100 | 5 | 329 | 154 | 0.9548 | 0.9497 | -0.0050 | 0.9444/0.2477 | 0.9778/0.2545 |
| by_n/150 | 5 | 106 | 80 | 0.9906 | 0.9945 | 0.0038 | 1.0000/0.2016 | 1.0000/0.2016 |
| by_n/200 | 4 | 75 | 53 | 0.9875 | 0.9855 | -0.0020 | 1.0000/0.1894 | 1.0000/0.1894 |
| by_n/250 | 2 | 29 | 21 | 1.0000 | 1.0000 | -0.0000 | 1.0000/0.1938 | 1.0000/0.1938 |
| by_n/300 | 3 | 10 | 6 | 1.0000 | 1.0000 | 0.0000 | 0.6667/0.3750 | 0.6667/0.3750 |
| by_n/50 | 120 | 12563 | 6179 | 0.9482 | 0.9576 | 0.0094 | 0.9334/0.2316 | 0.9553/0.2378 |
| by_n/75 | 5 | 438 | 227 | 0.9515 | 0.9550 | 0.0035 | 0.9270/0.2108 | 0.9528/0.2129 |
| by_cell/clustered/100 | 1 | 49 | 13 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/clustered/150 | 1 | 30 | 25 | 0.9935 | 0.9985 | 0.0050 | —/— | —/— |
| by_cell/clustered/250 | 1 | 6 | 5 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/clustered/50 | 24 | 2532 | 1309 | 0.9659 | 0.9689 | 0.0031 | —/— | —/— |
| by_cell/clustered/75 | 1 | 74 | 23 | 0.9965 | 0.9475 | -0.0491 | —/— | —/— |
| by_cell/drill/100 | 1 | 83 | 46 | 0.9768 | 0.9199 | -0.0569 | —/— | —/— |
| by_cell/drill/150 | 1 | 18 | 12 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/200 | 1 | 46 | 32 | 0.9938 | 0.9971 | 0.0032 | —/— | —/— |
| by_cell/drill/250 | 1 | 23 | 16 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/300 | 1 | 4 | 2 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/50 | 24 | 2251 | 924 | 0.8964 | 0.9402 | 0.0438 | —/— | —/— |
| by_cell/drill/75 | 1 | 82 | 36 | 0.8950 | 0.9232 | 0.0282 | —/— | —/— |
| by_cell/road/100 | 1 | 53 | 19 | 0.9383 | 0.8896 | -0.0486 | —/— | —/— |
| by_cell/road/150 | 1 | 11 | 5 | 0.9111 | 0.9111 | 0.0000 | —/— | —/— |
| by_cell/road/200 | 1 | 11 | 6 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/road/300 | 1 | 1 | 0 | — | — | — | —/— | —/— |
| by_cell/road/50 | 24 | 2583 | 1155 | 0.8982 | 0.9095 | 0.0113 | —/— | —/— |
| by_cell/road/75 | 1 | 112 | 66 | 0.9570 | 0.9659 | 0.0089 | —/— | —/— |
| by_cell/torus/100 | 1 | 60 | 29 | 0.9151 | 0.9507 | 0.0356 | —/— | —/— |
| by_cell/torus/150 | 1 | 8 | 5 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/torus/200 | 1 | 8 | 8 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/torus/50 | 24 | 2319 | 1113 | 0.9481 | 0.9508 | 0.0027 | —/— | —/— |
| by_cell/torus/75 | 1 | 102 | 64 | 0.9777 | 0.9741 | -0.0036 | —/— | —/— |
| by_cell/uniform/100 | 1 | 84 | 47 | 0.9467 | 0.9489 | 0.0022 | —/— | —/— |
| by_cell/uniform/150 | 1 | 39 | 33 | 0.9975 | 0.9975 | 0.0000 | —/— | —/— |
| by_cell/uniform/200 | 1 | 10 | 7 | 0.9821 | 0.9683 | -0.0139 | —/— | —/— |
| by_cell/uniform/300 | 1 | 5 | 4 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/uniform/50 | 24 | 2878 | 1678 | 0.9711 | 0.9742 | 0.0030 | —/— | —/— |
| by_cell/uniform/75 | 1 | 68 | 38 | 0.9372 | 0.9487 | 0.0115 | —/— | —/— |

Negative controls: changed_score_labels: 6262.0000; control_shuffled: 0.5764; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.5813; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.5058.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 144 sampled groups with eligible rows; observed graph-paired n: 142. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0094 | 126 |
| 0.0800 | 0.0188 | 502 |
| 0.1600 | 0.0376 | 2008 |

Observed diagnostic paired SD: 0.0306; macro-AP Δ 0.0111; implied MDE 0.0072. This is retrospective and not another significance test.

### proof_difficulty

Secondary full-edge target; does not trigger symbolic screen. Selected control / fit: `controls_boost` / `full_boost`. Fit ΔAP: 0.0067; paired percentile 95%: [0.0035, 0.0098]; 199 bootstrap draws (32 strata, 27 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 147 | 188472 | 15263 | 0.9583 | 0.9568 | 0.0818 | 0.7580 | 0.9608 |
| controls_hier | 147 | 188472 | 15263 | 0.9056 | 0.9030 | 0.0818 | 0.7240 | 0.9207 |
| controls_ridge | 147 | 188472 | 15263 | 0.9225 | 0.9205 | 0.0818 | 0.7432 | 0.9438 |
| family_group_lasso | 147 | 188472 | 15263 | 0.9177 | 0.9165 | 0.0818 | 0.7280 | 0.9268 |
| forward_ridge | 147 | 188472 | 15263 | 0.9325 | 0.9314 | 0.0818 | 0.7466 | 0.9483 |
| full_boost | 147 | 188472 | 15263 | 0.9650 | 0.9634 | 0.0818 | 0.7585 | 0.9614 |
| full_hier | 147 | 188472 | 15263 | 0.8932 | 0.8919 | 0.0818 | 0.7012 | 0.8938 |
| full_ridge | 147 | 188472 | 15263 | 0.9389 | 0.9383 | 0.0818 | 0.7434 | 0.9445 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 147 | 188472 | 15263 | 0.9583 | 0.9650 | 0.0067 | 0.7580/0.9608 | 0.7585/0.9614 |
| by_family/clustered | 29 | 37080 | 2926 | 0.9499 | 0.9531 | 0.0031 | 0.7495/0.9658 | 0.7492/0.9650 |
| by_family/drill | 30 | 38616 | 2649 | 0.9904 | 0.9913 | 0.0009 | 0.6936/0.9968 | 0.6940/0.9977 |
| by_family/road | 30 | 38616 | 3568 | 0.9443 | 0.9609 | 0.0166 | 0.8059/0.9307 | 0.8058/0.9307 |
| by_family/torus | 29 | 37080 | 2783 | 0.9616 | 0.9648 | 0.0032 | 0.7311/0.9821 | 0.7327/0.9836 |
| by_family/uniform | 29 | 37080 | 3337 | 0.9560 | 0.9585 | 0.0026 | 0.8104/0.9281 | 0.8117/0.9296 |
| by_n/100 | 5 | 7680 | 329 | 0.9230 | 0.9759 | 0.0529 | 0.4260/0.9976 | 0.4273/1.0000 |
| by_n/150 | 5 | 7680 | 491 | 0.9604 | 0.9803 | 0.0199 | 0.6364/0.9980 | 0.6299/0.9882 |
| by_n/200 | 4 | 6144 | 359 | 0.9271 | 0.9350 | 0.0079 | 0.5747/0.9919 | 0.5745/0.9918 |
| by_n/250 | 3 | 4608 | 367 | 0.8842 | 0.8849 | 0.0007 | 0.6688/0.9088 | 0.6688/0.9088 |
| by_n/300 | 5 | 7680 | 611 | 0.8195 | 0.8272 | 0.0077 | 0.6786/0.9235 | 0.6792/0.9241 |
| by_n/50 | 120 | 147000 | 12668 | 0.9649 | 0.9719 | 0.0070 | 0.7966/0.9582 | 0.7973/0.9589 |
| by_n/75 | 5 | 7680 | 438 | 0.9651 | 0.9674 | 0.0022 | 0.5636/0.9909 | 0.5688/1.0000 |
| by_cell/clustered/100 | 1 | 1536 | 49 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/clustered/150 | 1 | 1536 | 102 | 0.9761 | 0.9515 | -0.0246 | —/— | —/— |
| by_cell/clustered/250 | 1 | 1536 | 102 | 0.9981 | 0.9984 | 0.0002 | —/— | —/— |
| by_cell/clustered/300 | 1 | 1536 | 67 | 0.9786 | 0.9717 | -0.0069 | —/— | —/— |
| by_cell/clustered/50 | 24 | 29400 | 2532 | 0.9645 | 0.9677 | 0.0032 | —/— | —/— |
| by_cell/clustered/75 | 1 | 1536 | 74 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/100 | 1 | 1536 | 83 | 0.9723 | 0.9951 | 0.0227 | —/— | —/— |
| by_cell/drill/150 | 1 | 1536 | 77 | 0.9896 | 0.9988 | 0.0092 | —/— | —/— |
| by_cell/drill/200 | 1 | 1536 | 46 | 0.9966 | 0.9945 | -0.0020 | —/— | —/— |
| by_cell/drill/250 | 1 | 1536 | 53 | 0.9798 | 1.0000 | 0.0202 | —/— | —/— |
| by_cell/drill/300 | 1 | 1536 | 57 | 0.9781 | 0.9960 | 0.0179 | —/— | —/— |
| by_cell/drill/50 | 24 | 29400 | 2251 | 0.9939 | 0.9941 | 0.0002 | —/— | —/— |
| by_cell/drill/75 | 1 | 1536 | 82 | 0.9335 | 0.9938 | 0.0603 | —/— | —/— |
| by_cell/road/100 | 1 | 1536 | 53 | 0.9975 | 0.9984 | 0.0008 | —/— | —/— |
| by_cell/road/150 | 1 | 1536 | 110 | 0.9905 | 0.9974 | 0.0069 | —/— | —/— |
| by_cell/road/200 | 1 | 1536 | 155 | 0.9974 | 0.9973 | -0.0001 | —/— | —/— |
| by_cell/road/250 | 1 | 1536 | 212 | 0.9907 | 0.9955 | 0.0047 | —/— | —/— |
| by_cell/road/300 | 1 | 1536 | 238 | 0.9981 | 0.9982 | 0.0000 | —/— | —/— |
| by_cell/road/50 | 24 | 29400 | 2688 | 0.9535 | 0.9676 | 0.0141 | —/— | —/— |
| by_cell/road/75 | 1 | 1536 | 112 | 0.9788 | 0.9985 | 0.0197 | —/— | —/— |
| by_cell/torus/100 | 1 | 1536 | 60 | 0.9956 | 0.9800 | -0.0156 | —/— | —/— |
| by_cell/torus/150 | 1 | 1536 | 84 | 0.9212 | 1.0000 | 0.0788 | —/— | —/— |
| by_cell/torus/200 | 1 | 1536 | 66 | 0.9839 | 0.9967 | 0.0128 | —/— | —/— |
| by_cell/torus/300 | 1 | 1536 | 152 | 0.9974 | 0.9975 | 0.0001 | —/— | —/— |
| by_cell/torus/50 | 24 | 29400 | 2319 | 0.9731 | 0.9728 | -0.0003 | —/— | —/— |
| by_cell/torus/75 | 1 | 1536 | 102 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/uniform/100 | 1 | 1536 | 84 | 0.9785 | 0.9855 | 0.0071 | —/— | —/— |
| by_cell/uniform/150 | 1 | 1536 | 118 | 0.9888 | 0.9912 | 0.0024 | —/— | —/— |
| by_cell/uniform/200 | 1 | 1536 | 92 | 0.9927 | 0.9921 | -0.0007 | —/— | —/— |
| by_cell/uniform/300 | 1 | 1536 | 97 | 0.9822 | 0.9916 | 0.0094 | —/— | —/— |
| by_cell/uniform/50 | 24 | 29400 | 2878 | 0.9541 | 0.9612 | 0.0071 | —/— | —/— |
| by_cell/uniform/75 | 1 | 1536 | 68 | 0.9936 | 0.9982 | 0.0046 | —/— | —/— |

Negative controls: changed_score_labels: 27814.0000; control_shuffled: 0.0909; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.0900; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.0825.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 147 sampled groups with eligible rows; observed graph-paired n: 147. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0092 | 126 |
| 0.0800 | 0.0185 | 502 |
| 0.1600 | 0.0370 | 2008 |

Observed diagnostic paired SD: 0.0093; macro-AP Δ 0.0020; implied MDE 0.0021. This is retrospective and not another significance test.

### optional_vs_required

Symbolic-screen hard-cohort target. Selected control / fit: `controls_boost` / `forward_ridge`. Fit ΔAP: 0.0285; paired percentile 95%: [-0.0027, 0.0572]; 199 bootstrap draws (28 strata, 23 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 143 | 6830 | 754 | 0.7405 | 0.7529 | 0.1016 | 0.3439 | 0.4687 |
| controls_hier | 143 | 6830 | 754 | 0.6693 | 0.6798 | 0.1016 | 0.3414 | 0.4633 |
| controls_ridge | 143 | 6830 | 754 | 0.6594 | 0.6769 | 0.1016 | 0.3390 | 0.4670 |
| family_group_lasso | 143 | 6830 | 754 | 0.8083 | 0.7984 | 0.1016 | 0.3412 | 0.4679 |
| forward_ridge | 143 | 6830 | 754 | 0.7689 | 0.7591 | 0.1016 | 0.3503 | 0.4803 |
| full_boost | 143 | 6830 | 754 | 0.8555 | 0.8482 | 0.1016 | 0.3585 | 0.5025 |
| full_hier | 143 | 6830 | 754 | 0.8229 | 0.8120 | 0.1016 | 0.3445 | 0.4726 |
| full_ridge | 143 | 6830 | 754 | 0.8186 | 0.8068 | 0.1016 | 0.3457 | 0.4739 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 143 | 6830 | 754 | 0.7405 | 0.7689 | 0.0285 | 0.3439/0.4687 | 0.3503/0.4803 |
| by_family/clustered | 28 | 1316 | 53 | 0.2320 | 0.2527 | 0.0207 | 0.1488/0.4777 | 0.1786/0.5737 |
| by_family/drill | 30 | 1439 | 248 | 0.7897 | 0.7720 | -0.0177 | 0.6941/0.5535 | 0.6811/0.5375 |
| by_family/road | 29 | 1520 | 441 | 0.8564 | 0.8718 | 0.0154 | 0.7997/0.3786 | 0.8218/0.3992 |
| by_family/torus | 27 | 1278 | 12 | 0.0538 | 0.1618 | 0.1081 | 0.0370/0.5000 | 0.0309/0.4167 |
| by_family/uniform | 29 | 1277 | 0 | — | — | — | 0.0000/— | 0.0000/— |
| by_n/100 | 5 | 175 | 10 | 0.6474 | 0.4685 | -0.1789 | 0.2000/0.4000 | 0.2000/0.4000 |
| by_n/150 | 5 | 26 | 5 | 0.6930 | 0.9087 | 0.2157 | 0.4000/0.6250 | 0.4000/0.6250 |
| by_n/200 | 3 | 22 | 6 | 0.9041 | 1.0000 | 0.0959 | 0.5000/0.6000 | 0.5000/0.6000 |
| by_n/250 | 2 | 8 | 0 | — | — | — | 0.0000/— | 0.0000/— |
| by_n/300 | 3 | 4 | 0 | — | — | — | 0.0000/— | 0.0000/— |
| by_n/50 | 120 | 6384 | 709 | 0.7407 | 0.7445 | 0.0037 | 0.3534/0.4570 | 0.3597/0.4677 |
| by_n/75 | 5 | 211 | 24 | 0.6547 | 0.7241 | 0.0694 | 0.4533/0.5087 | 0.4867/0.5563 |
| by_cell/clustered/100 | 1 | 36 | 0 | — | — | — | —/— | —/— |
| by_cell/clustered/150 | 1 | 5 | 0 | — | — | — | —/— | —/— |
| by_cell/clustered/250 | 1 | 1 | 0 | — | — | — | —/— | —/— |
| by_cell/clustered/50 | 24 | 1223 | 46 | 0.2649 | 0.2241 | -0.0408 | —/— | —/— |
| by_cell/clustered/75 | 1 | 51 | 7 | 0.7268 | 0.8339 | 0.1071 | —/— | —/— |
| by_cell/drill/100 | 1 | 37 | 0 | — | — | — | —/— | —/— |
| by_cell/drill/150 | 1 | 6 | 1 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/200 | 1 | 14 | 1 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/250 | 1 | 7 | 0 | — | — | — | —/— | —/— |
| by_cell/drill/300 | 1 | 2 | 0 | — | — | — | —/— | —/— |
| by_cell/drill/50 | 24 | 1327 | 240 | 0.8126 | 0.8032 | -0.0094 | —/— | —/— |
| by_cell/drill/75 | 1 | 46 | 6 | 0.6747 | 0.6533 | -0.0214 | —/— | —/— |
| by_cell/road/100 | 1 | 34 | 10 | 0.7905 | 0.8063 | 0.0158 | —/— | —/— |
| by_cell/road/150 | 1 | 6 | 4 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/road/200 | 1 | 5 | 5 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/road/300 | 1 | 1 | 0 | — | — | — | —/— | —/— |
| by_cell/road/50 | 24 | 1428 | 411 | 0.8255 | 0.8254 | -0.0001 | —/— | —/— |
| by_cell/road/75 | 1 | 46 | 11 | 0.8808 | 0.8700 | -0.0108 | —/— | —/— |
| by_cell/torus/100 | 1 | 31 | 0 | — | — | — | —/— | —/— |
| by_cell/torus/150 | 1 | 3 | 0 | — | — | — | —/— | —/— |
| by_cell/torus/50 | 24 | 1206 | 12 | 0.1821 | 0.1820 | -0.0000 | —/— | —/— |
| by_cell/torus/75 | 1 | 38 | 0 | — | — | — | —/— | —/— |
| by_cell/uniform/100 | 1 | 37 | 0 | — | — | — | —/— | —/— |
| by_cell/uniform/150 | 1 | 6 | 0 | — | — | — | —/— | —/— |
| by_cell/uniform/200 | 1 | 3 | 0 | — | — | — | —/— | —/— |
| by_cell/uniform/300 | 1 | 1 | 0 | — | — | — | —/— | —/— |
| by_cell/uniform/50 | 24 | 1200 | 0 | — | — | — | —/— | —/— |
| by_cell/uniform/75 | 1 | 30 | 0 | — | — | — | —/— | —/— |

Negative controls: changed_score_labels: 1064.0000; control_shuffled: 0.2581; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.3541; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.1892.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 143 sampled groups with eligible rows; observed graph-paired n: 61. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0143 | 126 |
| 0.0800 | 0.0287 | 502 |
| 0.1600 | 0.0574 | 2008 |

Observed diagnostic paired SD: 0.0882; macro-AP Δ 0.0227; implied MDE 0.0316. This is retrospective and not another significance test.

### Fit blocks and dimensions (descriptive, not selection)

| Target | Arm | Graphs | Rows | Positive | AP | ΔAP vs sweep control |
| --- | --- | --- | --- | --- | --- | --- |
| exclusion | controls | 144 | 13550 | 6720 | 0.9545 | 0.0000 |
| exclusion | family/additive_tree | 144 | 13550 | 6720 | 0.9550 | 0.0005 |
| exclusion | family/curvature | 144 | 13550 | 6720 | 0.9550 | 0.0005 |
| exclusion | family/cylinder19 | 144 | 13550 | 6720 | 0.9579 | 0.0034 |
| exclusion | family/demidenko | 144 | 13550 | 6720 | 0.9545 | -0.0000 |
| exclusion | family/dual19 | 144 | 13550 | 6720 | 0.9598 | 0.0053 |
| exclusion | family/halin19 | 144 | 13550 | 6720 | 0.9549 | 0.0004 |
| exclusion | family/hyperbolic19 | 144 | 13550 | 6720 | 0.9579 | 0.0034 |
| exclusion | family/hyperdelta | 144 | 13550 | 6720 | 0.9592 | 0.0047 |
| exclusion | family/isomap19 | 144 | 13550 | 6720 | 0.9547 | 0.0002 |
| exclusion | family/kalmanson | 144 | 13550 | 6720 | 0.9566 | 0.0021 |
| exclusion | family/kernel19 | 144 | 13550 | 6720 | 0.9543 | -0.0002 |
| exclusion | family/l1_19 | 144 | 13550 | 6720 | 0.9558 | 0.0013 |
| exclusion | family/landmark_rips19 | 144 | 13550 | 6720 | 0.9545 | 0.0001 |
| exclusion | family/line19 | 144 | 13550 | 6720 | 0.9539 | -0.0005 |
| exclusion | family/linf19 | 144 | 13550 | 6720 | 0.9575 | 0.0030 |
| exclusion | family/mapper19 | 144 | 13550 | 6720 | 0.9555 | 0.0010 |
| exclusion | family/matroid19 | 144 | 13550 | 6720 | 0.9560 | 0.0015 |
| exclusion | family/mds19 | 144 | 13550 | 6720 | 0.9576 | 0.0031 |
| exclusion | family/morse19 | 144 | 13550 | 6720 | 0.9552 | 0.0007 |
| exclusion | family/mst | 144 | 13550 | 6720 | 0.9558 | 0.0013 |
| exclusion | family/product19 | 144 | 13550 | 6720 | 0.9570 | 0.0025 |
| exclusion | family/proximity | 144 | 13550 | 6720 | 0.9605 | 0.0060 |
| exclusion | family/pyramidal19 | 144 | 13550 | 6720 | 0.9554 | 0.0009 |
| exclusion | family/random19 | 144 | 13550 | 6720 | 0.9545 | -0.0000 |
| exclusion | family/ratio19 | 144 | 13550 | 6720 | 0.9534 | -0.0011 |
| exclusion | family/rips | 144 | 13550 | 6720 | 0.9562 | 0.0017 |
| exclusion | family/spectralgraph | 144 | 13550 | 6720 | 0.9548 | 0.0004 |
| exclusion | family/sphere19 | 144 | 13550 | 6720 | 0.9594 | 0.0049 |
| exclusion | family/steiner19 | 144 | 13550 | 6720 | 0.9549 | 0.0004 |
| exclusion | family/supnick | 144 | 13550 | 6720 | 0.9546 | 0.0001 |
| exclusion | family/torus19 | 144 | 13550 | 6720 | 0.9577 | 0.0032 |
| exclusion | family/transport19 | 144 | 13550 | 6720 | 0.9546 | 0.0001 |
| exclusion | family/ultrametric | 144 | 13550 | 6720 | 0.9571 | 0.0026 |
| exclusion | family/vanderveen19 | 144 | 13550 | 6720 | 0.9550 | 0.0005 |
| exclusion | dimension/1 | 144 | 13550 | 6720 | 0.9549 | 0.0004 |
| exclusion | dimension/2 | 144 | 13550 | 6720 | 0.9552 | 0.0007 |
| exclusion | dimension/3 | 144 | 13550 | 6720 | 0.9553 | 0.0009 |
| exclusion | dimension/4 | 144 | 13550 | 6720 | 0.9606 | 0.0061 |
| exclusion | dimension/5 | 144 | 13550 | 6720 | 0.9607 | 0.0062 |
| exclusion | dimension/6 | 144 | 13550 | 6720 | 0.9604 | 0.0059 |
| exclusion | dimension/7 | 144 | 13550 | 6720 | 0.9603 | 0.0058 |
| exclusion | dimension/8 | 144 | 13550 | 6720 | 0.9610 | 0.0065 |
| exclusion | dimension/9 | 144 | 13550 | 6720 | 0.9610 | 0.0065 |
| exclusion | dimension/10 | 144 | 13550 | 6720 | 0.9609 | 0.0065 |
| exclusion | dimension/11 | 144 | 13550 | 6720 | 0.9609 | 0.0064 |
| exclusion | dimension/12 | 144 | 13550 | 6720 | 0.9609 | 0.0064 |
| exclusion | dimension/13 | 144 | 13550 | 6720 | 0.9609 | 0.0064 |
| exclusion | dimension/14 | 144 | 13550 | 6720 | 0.9608 | 0.0064 |
| exclusion | dimension/15 | 144 | 13550 | 6720 | 0.9609 | 0.0064 |
| exclusion | dimension/16 | 144 | 13550 | 6720 | 0.9609 | 0.0064 |
| proof_difficulty | controls | 147 | 188472 | 15263 | 0.9221 | 0.0000 |
| proof_difficulty | family/additive_tree | 147 | 188472 | 15263 | 0.9294 | 0.0073 |
| proof_difficulty | family/curvature | 147 | 188472 | 15263 | 0.9214 | -0.0007 |
| proof_difficulty | family/cylinder19 | 147 | 188472 | 15263 | 0.9277 | 0.0057 |
| proof_difficulty | family/demidenko | 147 | 188472 | 15263 | 0.9269 | 0.0048 |
| proof_difficulty | family/dual19 | 147 | 188472 | 15263 | 0.9238 | 0.0017 |
| proof_difficulty | family/halin19 | 147 | 188472 | 15263 | 0.9215 | -0.0006 |
| proof_difficulty | family/hyperbolic19 | 147 | 188472 | 15263 | 0.9285 | 0.0065 |
| proof_difficulty | family/hyperdelta | 147 | 188472 | 15263 | 0.9270 | 0.0049 |
| proof_difficulty | family/isomap19 | 147 | 188472 | 15263 | 0.9314 | 0.0093 |
| proof_difficulty | family/kalmanson | 147 | 188472 | 15263 | 0.9199 | -0.0022 |
| proof_difficulty | family/kernel19 | 147 | 188472 | 15263 | 0.9232 | 0.0011 |
| proof_difficulty | family/l1_19 | 147 | 188472 | 15263 | 0.9287 | 0.0066 |
| proof_difficulty | family/landmark_rips19 | 147 | 188472 | 15263 | 0.9278 | 0.0058 |
| proof_difficulty | family/line19 | 147 | 188472 | 15263 | 0.9215 | -0.0005 |
| proof_difficulty | family/linf19 | 147 | 188472 | 15263 | 0.9279 | 0.0058 |
| proof_difficulty | family/mapper19 | 147 | 188472 | 15263 | 0.9258 | 0.0037 |
| proof_difficulty | family/matroid19 | 147 | 188472 | 15263 | 0.9261 | 0.0040 |
| proof_difficulty | family/mds19 | 147 | 188472 | 15263 | 0.9286 | 0.0065 |
| proof_difficulty | family/morse19 | 147 | 188472 | 15263 | 0.9263 | 0.0042 |
| proof_difficulty | family/mst | 147 | 188472 | 15263 | 0.9219 | -0.0002 |
| proof_difficulty | family/product19 | 147 | 188472 | 15263 | 0.9279 | 0.0058 |
| proof_difficulty | family/proximity | 147 | 188472 | 15263 | 0.9213 | -0.0008 |
| proof_difficulty | family/pyramidal19 | 147 | 188472 | 15263 | 0.9236 | 0.0015 |
| proof_difficulty | family/random19 | 147 | 188472 | 15263 | 0.9221 | 0.0000 |
| proof_difficulty | family/ratio19 | 147 | 188472 | 15263 | 0.9273 | 0.0052 |
| proof_difficulty | family/rips | 147 | 188472 | 15263 | 0.9282 | 0.0061 |
| proof_difficulty | family/spectralgraph | 147 | 188472 | 15263 | 0.9273 | 0.0052 |
| proof_difficulty | family/sphere19 | 147 | 188472 | 15263 | 0.9295 | 0.0074 |
| proof_difficulty | family/steiner19 | 147 | 188472 | 15263 | 0.9220 | -0.0001 |
| proof_difficulty | family/supnick | 147 | 188472 | 15263 | 0.9287 | 0.0066 |
| proof_difficulty | family/torus19 | 147 | 188472 | 15263 | 0.9281 | 0.0060 |
| proof_difficulty | family/transport19 | 147 | 188472 | 15263 | 0.9242 | 0.0021 |
| proof_difficulty | family/ultrametric | 147 | 188472 | 15263 | 0.9253 | 0.0032 |
| proof_difficulty | family/vanderveen19 | 147 | 188472 | 15263 | 0.9279 | 0.0058 |
| proof_difficulty | dimension/1 | 147 | 188472 | 15263 | 0.9297 | 0.0076 |
| proof_difficulty | dimension/2 | 147 | 188472 | 15263 | 0.9296 | 0.0075 |
| proof_difficulty | dimension/3 | 147 | 188472 | 15263 | 0.9296 | 0.0075 |
| proof_difficulty | dimension/4 | 147 | 188472 | 15263 | 0.9304 | 0.0083 |
| proof_difficulty | dimension/5 | 147 | 188472 | 15263 | 0.9303 | 0.0082 |
| proof_difficulty | dimension/6 | 147 | 188472 | 15263 | 0.9301 | 0.0080 |
| proof_difficulty | dimension/7 | 147 | 188472 | 15263 | 0.9300 | 0.0079 |
| proof_difficulty | dimension/8 | 147 | 188472 | 15263 | 0.9297 | 0.0076 |
| proof_difficulty | dimension/9 | 147 | 188472 | 15263 | 0.9296 | 0.0075 |
| proof_difficulty | dimension/10 | 147 | 188472 | 15263 | 0.9295 | 0.0074 |
| proof_difficulty | dimension/11 | 147 | 188472 | 15263 | 0.9293 | 0.0072 |
| proof_difficulty | dimension/12 | 147 | 188472 | 15263 | 0.9294 | 0.0073 |
| proof_difficulty | dimension/13 | 147 | 188472 | 15263 | 0.9293 | 0.0072 |
| proof_difficulty | dimension/14 | 147 | 188472 | 15263 | 0.9292 | 0.0072 |
| proof_difficulty | dimension/15 | 147 | 188472 | 15263 | 0.9292 | 0.0071 |
| proof_difficulty | dimension/16 | 147 | 188472 | 15263 | 0.9287 | 0.0066 |
| optional_vs_required | controls | 143 | 6830 | 754 | 0.6602 | 0.0000 |
| optional_vs_required | family/additive_tree | 143 | 6830 | 754 | 0.6919 | 0.0318 |
| optional_vs_required | family/curvature | 143 | 6830 | 754 | 0.6837 | 0.0235 |
| optional_vs_required | family/cylinder19 | 143 | 6830 | 754 | 0.7469 | 0.0867 |
| optional_vs_required | family/demidenko | 143 | 6830 | 754 | 0.6869 | 0.0268 |
| optional_vs_required | family/dual19 | 143 | 6830 | 754 | 0.7544 | 0.0942 |
| optional_vs_required | family/halin19 | 143 | 6830 | 754 | 0.6621 | 0.0019 |
| optional_vs_required | family/hyperbolic19 | 143 | 6830 | 754 | 0.7519 | 0.0917 |
| optional_vs_required | family/hyperdelta | 143 | 6830 | 754 | 0.7457 | 0.0856 |
| optional_vs_required | family/isomap19 | 143 | 6830 | 754 | 0.7095 | 0.0494 |
| optional_vs_required | family/kalmanson | 143 | 6830 | 754 | 0.7043 | 0.0442 |
| optional_vs_required | family/kernel19 | 143 | 6830 | 754 | 0.6610 | 0.0009 |
| optional_vs_required | family/l1_19 | 143 | 6830 | 754 | 0.7170 | 0.0569 |
| optional_vs_required | family/landmark_rips19 | 143 | 6830 | 754 | 0.6857 | 0.0255 |
| optional_vs_required | family/line19 | 143 | 6830 | 754 | 0.6607 | 0.0005 |
| optional_vs_required | family/linf19 | 143 | 6830 | 754 | 0.7137 | 0.0535 |
| optional_vs_required | family/mapper19 | 143 | 6830 | 754 | 0.6600 | -0.0002 |
| optional_vs_required | family/matroid19 | 143 | 6830 | 754 | 0.7075 | 0.0473 |
| optional_vs_required | family/mds19 | 143 | 6830 | 754 | 0.7529 | 0.0927 |
| optional_vs_required | family/morse19 | 143 | 6830 | 754 | 0.6836 | 0.0234 |
| optional_vs_required | family/mst | 143 | 6830 | 754 | 0.7329 | 0.0727 |
| optional_vs_required | family/product19 | 143 | 6830 | 754 | 0.7284 | 0.0682 |
| optional_vs_required | family/proximity | 143 | 6830 | 754 | 0.7704 | 0.1102 |
| optional_vs_required | family/pyramidal19 | 143 | 6830 | 754 | 0.6951 | 0.0349 |
| optional_vs_required | family/random19 | 143 | 6830 | 754 | 0.6621 | 0.0019 |
| optional_vs_required | family/ratio19 | 143 | 6830 | 754 | 0.7015 | 0.0413 |
| optional_vs_required | family/rips | 143 | 6830 | 754 | 0.7126 | 0.0525 |
| optional_vs_required | family/spectralgraph | 143 | 6830 | 754 | 0.6948 | 0.0347 |
| optional_vs_required | family/sphere19 | 143 | 6830 | 754 | 0.7652 | 0.1051 |
| optional_vs_required | family/steiner19 | 143 | 6830 | 754 | 0.7089 | 0.0487 |
| optional_vs_required | family/supnick | 143 | 6830 | 754 | 0.6924 | 0.0322 |
| optional_vs_required | family/torus19 | 143 | 6830 | 754 | 0.7418 | 0.0817 |
| optional_vs_required | family/transport19 | 143 | 6830 | 754 | 0.6765 | 0.0164 |
| optional_vs_required | family/ultrametric | 143 | 6830 | 754 | 0.7215 | 0.0613 |
| optional_vs_required | family/vanderveen19 | 143 | 6830 | 754 | 0.6918 | 0.0316 |
| optional_vs_required | dimension/1 | 143 | 6830 | 754 | 0.7057 | 0.0455 |
| optional_vs_required | dimension/2 | 143 | 6830 | 754 | 0.7256 | 0.0654 |
| optional_vs_required | dimension/3 | 143 | 6830 | 754 | 0.7222 | 0.0620 |
| optional_vs_required | dimension/4 | 143 | 6830 | 754 | 0.7914 | 0.1312 |
| optional_vs_required | dimension/5 | 143 | 6830 | 754 | 0.7913 | 0.1311 |
| optional_vs_required | dimension/6 | 143 | 6830 | 754 | 0.7892 | 0.1291 |
| optional_vs_required | dimension/7 | 143 | 6830 | 754 | 0.7894 | 0.1293 |
| optional_vs_required | dimension/8 | 143 | 6830 | 754 | 0.7971 | 0.1370 |
| optional_vs_required | dimension/9 | 143 | 6830 | 754 | 0.7977 | 0.1375 |
| optional_vs_required | dimension/10 | 143 | 6830 | 754 | 0.7972 | 0.1370 |
| optional_vs_required | dimension/11 | 143 | 6830 | 754 | 0.7941 | 0.1339 |
| optional_vs_required | dimension/12 | 143 | 6830 | 754 | 0.7938 | 0.1336 |
| optional_vs_required | dimension/13 | 143 | 6830 | 754 | 0.7934 | 0.1333 |
| optional_vs_required | dimension/14 | 143 | 6830 | 754 | 0.7939 | 0.1337 |
| optional_vs_required | dimension/15 | 143 | 6830 | 754 | 0.7939 | 0.1337 |
| optional_vs_required | dimension/16 | 143 | 6830 | 754 | 0.7932 | 0.1330 |

## size

Evaluator graph count: 39; sampled original edges: 59904.

### exclusion

Symbolic-screen hard-cohort target. Selected control / fit: `controls_boost` / `full_boost`. Fit ΔAP: 0.0000; paired percentile 95%: [-0.0000, 0.0000]; 199 bootstrap draws (7 strata, 1 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |
| controls_hier | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |
| controls_ridge | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |
| family_group_lasso | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |
| forward_ridge | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |
| full_boost | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |
| full_hier | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |
| full_ridge | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.8981 | 0.9444 | 0.5422 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 18 | 51 | 47 | 1.0000 | 1.0000 | 0.0000 | 0.9444/0.5422 | 0.9444/0.5422 |
| by_family/clustered | 4 | 8 | 7 | 1.0000 | 1.0000 | 0.0000 | 1.0000/0.7083 | 1.0000/0.7083 |
| by_family/drill | 7 | 28 | 26 | 1.0000 | 1.0000 | 0.0000 | 1.0000/0.4071 | 1.0000/0.4071 |
| by_family/road | 6 | 13 | 12 | 1.0000 | 1.0000 | 0.0000 | 0.8333/0.6067 | 0.8333/0.6067 |
| by_family/torus | 1 | 2 | 2 | 1.0000 | 1.0000 | 0.0000 | 1.0000/0.5000 | 1.0000/0.5000 |
| by_n/350 | 11 | 32 | 30 | 1.0000 | 1.0000 | 0.0000 | 1.0000/0.4348 | 1.0000/0.4348 |
| by_n/400 | 7 | 19 | 17 | 1.0000 | 1.0000 | 0.0000 | 0.8571/0.7389 | 0.8571/0.7389 |
| by_cell/clustered/350 | 2 | 6 | 5 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/clustered/400 | 2 | 2 | 2 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/350 | 4 | 13 | 12 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/drill/400 | 3 | 15 | 14 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/road/350 | 4 | 11 | 11 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/road/400 | 2 | 2 | 1 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |
| by_cell/torus/350 | 1 | 2 | 2 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |

Negative controls: changed_score_labels: 6.0000; control_shuffled: 0.9643; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.9552; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.9459.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 18 sampled groups with eligible rows; observed graph-paired n: 3. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0647 | 126 |
| 0.0800 | 0.1293 | 502 |
| 0.1600 | 0.2587 | 2008 |

Observed diagnostic paired SD: 0.0000; macro-AP Δ 0.0000; implied MDE 0.0000. This is retrospective and not another significance test.

### proof_difficulty

Secondary full-edge target; does not trigger symbolic screen. Selected control / fit: `controls_boost` / `full_boost`. Fit ΔAP: 0.0041; paired percentile 95%: [-0.0090, 0.0183]; 199 bootstrap draws (10 strata, 0 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 39 | 59904 | 4237 | 0.8814 | 0.8814 | 0.0707 | 0.6141 | 0.9270 |
| controls_hier | 39 | 59904 | 4237 | 0.9054 | 0.9054 | 0.0707 | 0.6432 | 0.9547 |
| controls_ridge | 39 | 59904 | 4237 | 0.7947 | 0.7947 | 0.0707 | 0.6479 | 0.9608 |
| family_group_lasso | 39 | 59904 | 4237 | 0.8721 | 0.8721 | 0.0707 | 0.6450 | 0.9571 |
| forward_ridge | 39 | 59904 | 4237 | 0.8495 | 0.8495 | 0.0707 | 0.6495 | 0.9628 |
| full_boost | 39 | 59904 | 4237 | 0.8854 | 0.8854 | 0.0707 | 0.6348 | 0.9464 |
| full_hier | 39 | 59904 | 4237 | 0.8948 | 0.8948 | 0.0707 | 0.6409 | 0.9528 |
| full_ridge | 39 | 59904 | 4237 | 0.8641 | 0.8641 | 0.0707 | 0.6470 | 0.9605 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 39 | 59904 | 4237 | 0.8814 | 0.8854 | 0.0041 | 0.6141/0.9270 | 0.6348/0.9464 |
| by_family/clustered | 9 | 13824 | 1429 | 0.8916 | 0.8558 | -0.0358 | 0.7439/0.7927 | 0.7814/0.8233 |
| by_family/drill | 9 | 13824 | 444 | 0.9613 | 0.9835 | 0.0222 | 0.3203/1.0000 | 0.3203/1.0000 |
| by_family/road | 8 | 12288 | 911 | 0.8566 | 0.9009 | 0.0443 | 0.6380/0.8979 | 0.6903/0.9511 |
| by_family/torus | 8 | 12288 | 735 | 0.9697 | 0.9549 | -0.0148 | 0.5966/1.0000 | 0.5966/1.0000 |
| by_family/uniform | 5 | 7680 | 718 | 0.9720 | 0.9714 | -0.0006 | 0.8987/0.9674 | 0.9092/0.9779 |
| by_n/350 | 20 | 30720 | 2220 | 0.8703 | 0.8687 | -0.0015 | 0.6114/0.9178 | 0.6252/0.9296 |
| by_n/400 | 19 | 29184 | 2017 | 0.8952 | 0.9079 | 0.0128 | 0.6169/0.9367 | 0.6449/0.9640 |
| by_cell/clustered/350 | 5 | 7680 | 891 | 0.8752 | 0.8251 | -0.0502 | —/— | —/— |
| by_cell/clustered/400 | 4 | 6144 | 538 | 0.9260 | 0.9168 | -0.0092 | —/— | —/— |
| by_cell/drill/350 | 4 | 6144 | 190 | 0.9793 | 0.9960 | 0.0166 | —/— | —/— |
| by_cell/drill/400 | 5 | 7680 | 254 | 0.9498 | 0.9727 | 0.0229 | —/— | —/— |
| by_cell/road/350 | 5 | 7680 | 467 | 0.8553 | 0.9055 | 0.0502 | —/— | —/— |
| by_cell/road/400 | 3 | 4608 | 444 | 0.8698 | 0.9728 | 0.1030 | —/— | —/— |
| by_cell/torus/350 | 3 | 4608 | 232 | 0.9697 | 0.9713 | 0.0016 | —/— | —/— |
| by_cell/torus/400 | 5 | 7680 | 503 | 0.9748 | 0.9652 | -0.0096 | —/— | —/— |
| by_cell/uniform/350 | 3 | 4608 | 440 | 0.9676 | 0.9645 | -0.0032 | —/— | —/— |
| by_cell/uniform/400 | 2 | 3072 | 278 | 0.9815 | 0.9892 | 0.0077 | —/— | —/— |

Negative controls: changed_score_labels: 7608.0000; control_shuffled: 0.0830; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.0807; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.0739.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 39 sampled groups with eligible rows; observed graph-paired n: 39. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0179 | 126 |
| 0.0800 | 0.0359 | 502 |
| 0.1600 | 0.0717 | 2008 |

Observed diagnostic paired SD: 0.0363; macro-AP Δ 0.0142; implied MDE 0.0163. This is retrospective and not another significance test.

### optional_vs_required

Symbolic-screen hard-cohort target. Selected control / fit: `controls_boost` / `forward_ridge`. Fit ΔAP: 0.0000; paired percentile 95%: [0.0000, 0.0000]; 199 bootstrap draws (4 strata, 4 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |
| controls_hier | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |
| controls_ridge | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |
| family_group_lasso | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |
| forward_ridge | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |
| full_boost | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |
| full_hier | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |
| full_ridge | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.2500 | 0.2500 | 1.0000 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 4 | 4 | 1 | 1.0000 | 1.0000 | 0.0000 | 0.2500/1.0000 | 0.2500/1.0000 |
| by_family/clustered | 1 | 1 | 0 | — | — | — | 0.0000/— | 0.0000/— |
| by_family/drill | 2 | 2 | 0 | — | — | — | 0.0000/— | 0.0000/— |
| by_family/road | 1 | 1 | 1 | 1.0000 | 1.0000 | 0.0000 | 1.0000/1.0000 | 1.0000/1.0000 |
| by_n/350 | 2 | 2 | 0 | — | — | — | 0.0000/— | 0.0000/— |
| by_n/400 | 2 | 2 | 1 | 1.0000 | 1.0000 | 0.0000 | 0.5000/1.0000 | 0.5000/1.0000 |
| by_cell/clustered/350 | 1 | 1 | 0 | — | — | — | —/— | —/— |
| by_cell/drill/350 | 1 | 1 | 0 | — | — | — | —/— | —/— |
| by_cell/drill/400 | 1 | 1 | 0 | — | — | — | —/— | —/— |
| by_cell/road/400 | 1 | 1 | 1 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |

Negative controls: changed_score_labels: 0.0000; control_shuffled: 1.0000; direct_leaked_answer_ap: 1.0000; full_shuffled: 1.0000; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 1.0000.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 4 sampled groups with eligible rows; observed graph-paired n: 0. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | — | 126 |
| 0.0800 | — | 502 |
| 0.1600 | — | 2008 |

No observed paired per-graph AP SD was supplied. The interval, not this sensitivity table, is the actual uncertainty report.

### Fit blocks and dimensions (descriptive, not selection)

| Target | Arm | Graphs | Rows | Positive | AP | ΔAP vs sweep control |
| --- | --- | --- | --- | --- | --- | --- |
| exclusion | controls | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/additive_tree | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/curvature | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/cylinder19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/demidenko | 18 | 51 | 47 | 1.0000 | -0.0000 |
| exclusion | family/dual19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/halin19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/hyperbolic19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/hyperdelta | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/isomap19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/kalmanson | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/kernel19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/l1_19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/landmark_rips19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/line19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/linf19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/mapper19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/matroid19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/mds19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/morse19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/mst | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/product19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/proximity | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/pyramidal19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/random19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/ratio19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/rips | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/spectralgraph | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/sphere19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/steiner19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/supnick | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/torus19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/transport19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/ultrametric | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | family/vanderveen19 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/1 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/2 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/3 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/4 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/5 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/6 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/7 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/8 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/9 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/10 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/11 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/12 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/13 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/14 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/15 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| exclusion | dimension/16 | 18 | 51 | 47 | 1.0000 | 0.0000 |
| proof_difficulty | controls | 39 | 59904 | 4237 | 0.7966 | 0.0000 |
| proof_difficulty | family/additive_tree | 39 | 59904 | 4237 | 0.8290 | 0.0324 |
| proof_difficulty | family/curvature | 39 | 59904 | 4237 | 0.8365 | 0.0399 |
| proof_difficulty | family/cylinder19 | 39 | 59904 | 4237 | 0.8406 | 0.0440 |
| proof_difficulty | family/demidenko | 39 | 59904 | 4237 | 0.8215 | 0.0249 |
| proof_difficulty | family/dual19 | 39 | 59904 | 4237 | 0.7958 | -0.0008 |
| proof_difficulty | family/halin19 | 39 | 59904 | 4237 | 0.8076 | 0.0110 |
| proof_difficulty | family/hyperbolic19 | 39 | 59904 | 4237 | 0.8359 | 0.0393 |
| proof_difficulty | family/hyperdelta | 39 | 59904 | 4237 | 0.8289 | 0.0323 |
| proof_difficulty | family/isomap19 | 39 | 59904 | 4237 | 0.8376 | 0.0410 |
| proof_difficulty | family/kalmanson | 39 | 59904 | 4237 | 0.8064 | 0.0098 |
| proof_difficulty | family/kernel19 | 39 | 59904 | 4237 | 0.7993 | 0.0027 |
| proof_difficulty | family/l1_19 | 39 | 59904 | 4237 | 0.8440 | 0.0474 |
| proof_difficulty | family/landmark_rips19 | 39 | 59904 | 4237 | 0.8186 | 0.0220 |
| proof_difficulty | family/line19 | 39 | 59904 | 4237 | 0.8058 | 0.0092 |
| proof_difficulty | family/linf19 | 39 | 59904 | 4237 | 0.8263 | 0.0297 |
| proof_difficulty | family/mapper19 | 39 | 59904 | 4237 | 0.8294 | 0.0328 |
| proof_difficulty | family/matroid19 | 39 | 59904 | 4237 | 0.8252 | 0.0286 |
| proof_difficulty | family/mds19 | 39 | 59904 | 4237 | 0.8430 | 0.0464 |
| proof_difficulty | family/morse19 | 39 | 59904 | 4237 | 0.8060 | 0.0094 |
| proof_difficulty | family/mst | 39 | 59904 | 4237 | 0.8200 | 0.0234 |
| proof_difficulty | family/product19 | 39 | 59904 | 4237 | 0.8425 | 0.0459 |
| proof_difficulty | family/proximity | 39 | 59904 | 4237 | 0.8174 | 0.0208 |
| proof_difficulty | family/pyramidal19 | 39 | 59904 | 4237 | 0.8282 | 0.0316 |
| proof_difficulty | family/random19 | 39 | 59904 | 4237 | 0.8067 | 0.0101 |
| proof_difficulty | family/ratio19 | 39 | 59904 | 4237 | 0.8320 | 0.0354 |
| proof_difficulty | family/rips | 39 | 59904 | 4237 | 0.8643 | 0.0677 |
| proof_difficulty | family/spectralgraph | 39 | 59904 | 4237 | 0.8226 | 0.0260 |
| proof_difficulty | family/sphere19 | 39 | 59904 | 4237 | 0.8336 | 0.0370 |
| proof_difficulty | family/steiner19 | 39 | 59904 | 4237 | 0.7953 | -0.0013 |
| proof_difficulty | family/supnick | 39 | 59904 | 4237 | 0.8251 | 0.0284 |
| proof_difficulty | family/torus19 | 39 | 59904 | 4237 | 0.8413 | 0.0447 |
| proof_difficulty | family/transport19 | 39 | 59904 | 4237 | 0.8022 | 0.0056 |
| proof_difficulty | family/ultrametric | 39 | 59904 | 4237 | 0.8126 | 0.0159 |
| proof_difficulty | family/vanderveen19 | 39 | 59904 | 4237 | 0.8315 | 0.0349 |
| proof_difficulty | dimension/1 | 39 | 59904 | 4237 | 0.8425 | 0.0459 |
| proof_difficulty | dimension/2 | 39 | 59904 | 4237 | 0.8465 | 0.0499 |
| proof_difficulty | dimension/3 | 39 | 59904 | 4237 | 0.8534 | 0.0568 |
| proof_difficulty | dimension/4 | 39 | 59904 | 4237 | 0.8598 | 0.0632 |
| proof_difficulty | dimension/5 | 39 | 59904 | 4237 | 0.8602 | 0.0636 |
| proof_difficulty | dimension/6 | 39 | 59904 | 4237 | 0.8616 | 0.0650 |
| proof_difficulty | dimension/7 | 39 | 59904 | 4237 | 0.8640 | 0.0674 |
| proof_difficulty | dimension/8 | 39 | 59904 | 4237 | 0.8587 | 0.0621 |
| proof_difficulty | dimension/9 | 39 | 59904 | 4237 | 0.8583 | 0.0617 |
| proof_difficulty | dimension/10 | 39 | 59904 | 4237 | 0.8593 | 0.0627 |
| proof_difficulty | dimension/11 | 39 | 59904 | 4237 | 0.8599 | 0.0633 |
| proof_difficulty | dimension/12 | 39 | 59904 | 4237 | 0.8601 | 0.0635 |
| proof_difficulty | dimension/13 | 39 | 59904 | 4237 | 0.8598 | 0.0632 |
| proof_difficulty | dimension/14 | 39 | 59904 | 4237 | 0.8562 | 0.0596 |
| proof_difficulty | dimension/15 | 39 | 59904 | 4237 | 0.8561 | 0.0594 |
| proof_difficulty | dimension/16 | 39 | 59904 | 4237 | 0.8498 | 0.0532 |
| optional_vs_required | controls | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/additive_tree | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/curvature | 4 | 4 | 1 | 0.5000 | -0.5000 |
| optional_vs_required | family/cylinder19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/demidenko | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/dual19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/halin19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/hyperbolic19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/hyperdelta | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/isomap19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/kalmanson | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/kernel19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/l1_19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/landmark_rips19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/line19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/linf19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/mapper19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/matroid19 | 4 | 4 | 1 | 0.5000 | -0.5000 |
| optional_vs_required | family/mds19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/morse19 | 4 | 4 | 1 | 0.5000 | -0.5000 |
| optional_vs_required | family/mst | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/product19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/proximity | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/pyramidal19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/random19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/ratio19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/rips | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/spectralgraph | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/sphere19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/steiner19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/supnick | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/torus19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/transport19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/ultrametric | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | family/vanderveen19 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/1 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/2 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/3 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/4 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/5 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/6 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/7 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/8 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/9 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/10 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/11 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/12 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/13 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/14 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/15 | 4 | 4 | 1 | 1.0000 | 0.0000 |
| optional_vs_required | dimension/16 | 4 | 4 | 1 | 1.0000 | 0.0000 |

## family

Evaluator graph count: 60; sampled original edges: 82830.

### exclusion

Symbolic-screen hard-cohort target. Selected control / fit: `controls_boost` / `full_boost`. Fit ΔAP: -0.0063; paired percentile 95%: [-0.0131, -0.0022]; 199 bootstrap draws (7 strata, 0 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 59 | 4357 | 2030 | 0.9590 | 0.9402 | 0.4733 | 0.9635 | 0.2416 |
| controls_hier | 59 | 4357 | 2030 | 0.9510 | 0.9316 | 0.4733 | 0.9482 | 0.2378 |
| controls_ridge | 59 | 4357 | 2030 | 0.9474 | 0.9297 | 0.4733 | 0.9507 | 0.2387 |
| family_group_lasso | 59 | 4357 | 2030 | 0.9493 | 0.9308 | 0.4733 | 0.9471 | 0.2376 |
| forward_ridge | 59 | 4357 | 2030 | 0.9539 | 0.9340 | 0.4733 | 0.9500 | 0.2379 |
| full_boost | 59 | 4357 | 2030 | 0.9528 | 0.9354 | 0.4733 | 0.9442 | 0.2367 |
| full_hier | 59 | 4357 | 2030 | 0.9508 | 0.9329 | 0.4733 | 0.9513 | 0.2381 |
| full_ridge | 59 | 4357 | 2030 | 0.9476 | 0.9278 | 0.4733 | 0.9592 | 0.2406 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 59 | 4357 | 2030 | 0.9590 | 0.9528 | -0.0063 | 0.9635/0.2416 | 0.9442/0.2367 |
| by_family/spokes | 59 | 4357 | 2030 | 0.9590 | 0.9528 | -0.0063 | 0.9635/0.2416 | 0.9442/0.2367 |
| by_n/100 | 5 | 301 | 160 | 0.9683 | 0.9751 | 0.0069 | 1.0000/0.2129 | 1.0000/0.2129 |
| by_n/150 | 5 | 217 | 109 | 0.9821 | 0.9795 | -0.0025 | 0.9500/0.2434 | 0.9500/0.2434 |
| by_n/200 | 5 | 165 | 105 | 0.9987 | 0.9994 | 0.0007 | 1.0000/0.1941 | 1.0000/0.1941 |
| by_n/250 | 4 | 71 | 25 | 0.9940 | 0.9978 | 0.0038 | 1.0000/0.3521 | 1.0000/0.3521 |
| by_n/300 | 5 | 85 | 47 | 0.9917 | 0.9848 | -0.0069 | 1.0000/0.2519 | 0.9000/0.2269 |
| by_n/50 | 30 | 3161 | 1454 | 0.9205 | 0.9160 | -0.0044 | 0.9490/0.2339 | 0.9236/0.2270 |
| by_n/75 | 5 | 357 | 130 | 0.9459 | 0.9507 | 0.0048 | 0.9250/0.2629 | 0.9500/0.2720 |
| by_cell/spokes/100 | 5 | 301 | 160 | 0.9683 | 0.9751 | 0.0069 | —/— | —/— |
| by_cell/spokes/150 | 5 | 217 | 109 | 0.9821 | 0.9795 | -0.0025 | —/— | —/— |
| by_cell/spokes/200 | 5 | 165 | 105 | 0.9987 | 0.9994 | 0.0007 | —/— | —/— |
| by_cell/spokes/250 | 4 | 71 | 25 | 0.9940 | 0.9978 | 0.0038 | —/— | —/— |
| by_cell/spokes/300 | 5 | 85 | 47 | 0.9917 | 0.9848 | -0.0069 | —/— | —/— |
| by_cell/spokes/50 | 30 | 3161 | 1454 | 0.9205 | 0.9160 | -0.0044 | —/— | —/— |
| by_cell/spokes/75 | 5 | 357 | 130 | 0.9459 | 0.9507 | 0.0048 | —/— | —/— |

Negative controls: changed_score_labels: 2024.0000; control_shuffled: 0.5541; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.5730; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.4975.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 59 sampled groups with eligible rows; observed graph-paired n: 59. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0146 | 126 |
| 0.0800 | 0.0292 | 502 |
| 0.1600 | 0.0583 | 2008 |

Observed diagnostic paired SD: 0.0268; macro-AP Δ -0.0067; implied MDE 0.0098. This is retrospective and not another significance test.

### proof_difficulty

Secondary full-edge target; does not trigger symbolic screen. Selected control / fit: `controls_boost` / `full_boost`. Fit ΔAP: 0.0060; paired percentile 95%: [-0.0019, 0.0176]; 199 bootstrap draws (7 strata, 0 singleton strata). Frozen threshold met: False.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 60 | 82830 | 5072 | 0.9444 | 0.9374 | 0.0638 | 0.5961 | 0.9736 |
| controls_hier | 60 | 82830 | 5072 | 0.9133 | 0.9068 | 0.0638 | 0.5770 | 0.9519 |
| controls_ridge | 60 | 82830 | 5072 | 0.9187 | 0.9123 | 0.0638 | 0.5915 | 0.9691 |
| family_group_lasso | 60 | 82830 | 5072 | 0.8966 | 0.8893 | 0.0638 | 0.5855 | 0.9629 |
| forward_ridge | 60 | 82830 | 5072 | 0.9214 | 0.9155 | 0.0638 | 0.5891 | 0.9671 |
| full_boost | 60 | 82830 | 5072 | 0.9504 | 0.9441 | 0.0638 | 0.5962 | 0.9737 |
| full_hier | 60 | 82830 | 5072 | 0.8636 | 0.8574 | 0.0638 | 0.5540 | 0.9263 |
| full_ridge | 60 | 82830 | 5072 | 0.8935 | 0.8866 | 0.0638 | 0.5861 | 0.9638 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 60 | 82830 | 5072 | 0.9444 | 0.9504 | 0.0060 | 0.5961/0.9736 | 0.5962/0.9737 |
| by_family/spokes | 60 | 82830 | 5072 | 0.9444 | 0.9504 | 0.0060 | 0.5961/0.9736 | 0.5962/0.9737 |
| by_n/100 | 5 | 7680 | 434 | 0.9231 | 0.9023 | -0.0208 | 0.5117/0.9585 | 0.5130/0.9596 |
| by_n/150 | 5 | 7680 | 266 | 0.9480 | 0.9098 | -0.0382 | 0.3455/1.0000 | 0.3455/1.0000 |
| by_n/200 | 5 | 7680 | 218 | 0.9172 | 0.9533 | 0.0360 | 0.2831/1.0000 | 0.2831/1.0000 |
| by_n/250 | 5 | 7680 | 458 | 0.5768 | 0.6205 | 0.0436 | 0.3883/0.8984 | 0.3883/0.8984 |
| by_n/300 | 5 | 7680 | 168 | 0.9085 | 0.9174 | 0.0089 | 0.2182/1.0000 | 0.2182/1.0000 |
| by_n/50 | 30 | 36750 | 3171 | 0.9837 | 0.9848 | 0.0011 | 0.8238/0.9710 | 0.8238/0.9710 |
| by_n/75 | 5 | 7680 | 357 | 1.0000 | 1.0000 | 0.0000 | 0.4636/1.0000 | 0.4636/1.0000 |
| by_cell/spokes/100 | 5 | 7680 | 434 | 0.9231 | 0.9023 | -0.0208 | —/— | —/— |
| by_cell/spokes/150 | 5 | 7680 | 266 | 0.9480 | 0.9098 | -0.0382 | —/— | —/— |
| by_cell/spokes/200 | 5 | 7680 | 218 | 0.9172 | 0.9533 | 0.0360 | —/— | —/— |
| by_cell/spokes/250 | 5 | 7680 | 458 | 0.5768 | 0.6205 | 0.0436 | —/— | —/— |
| by_cell/spokes/300 | 5 | 7680 | 168 | 0.9085 | 0.9174 | 0.0089 | —/— | —/— |
| by_cell/spokes/50 | 30 | 36750 | 3171 | 0.9837 | 0.9848 | 0.0011 | —/— | —/— |
| by_cell/spokes/75 | 5 | 7680 | 357 | 1.0000 | 1.0000 | 0.0000 | —/— | —/— |

Negative controls: changed_score_labels: 9292.0000; control_shuffled: 0.0771; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.0836; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.0656.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 60 sampled groups with eligible rows; observed graph-paired n: 60. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0145 | 126 |
| 0.0800 | 0.0289 | 502 |
| 0.1600 | 0.0578 | 2008 |

Observed diagnostic paired SD: 0.0130; macro-AP Δ 0.0041; implied MDE 0.0047. This is retrospective and not another significance test.

### optional_vs_required

Symbolic-screen hard-cohort target. Selected control / fit: `controls_boost` / `forward_ridge`. Fit ΔAP: 0.1293; paired percentile 95%: [0.0536, 0.1894]; 199 bootstrap draws (7 strata, 0 singleton strata). Frozen threshold met: True.

| Arm | Graphs | Sample edges | Positive | Instance-equal AP | Edge-equal AP | Prevalence | Top-10% Precision | Top-10% Recall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| controls_boost | 59 | 2327 | 383 | 0.3321 | 0.3284 | 0.1313 | 0.3987 | 0.4229 |
| controls_hier | 59 | 2327 | 383 | 0.5891 | 0.6266 | 0.1313 | 0.4549 | 0.4717 |
| controls_ridge | 59 | 2327 | 383 | 0.5891 | 0.6393 | 0.1313 | 0.4767 | 0.4965 |
| family_group_lasso | 59 | 2327 | 383 | 0.5716 | 0.6666 | 0.1313 | 0.5008 | 0.5418 |
| forward_ridge | 59 | 2327 | 383 | 0.4614 | 0.5690 | 0.1313 | 0.4712 | 0.4731 |
| full_boost | 59 | 2327 | 383 | 0.4347 | 0.5763 | 0.1313 | 0.5195 | 0.5857 |
| full_hier | 59 | 2327 | 383 | 0.4703 | 0.6006 | 0.1313 | 0.5093 | 0.5531 |
| full_ridge | 59 | 2327 | 383 | 0.6457 | 0.7268 | 0.1313 | 0.4994 | 0.5260 |

| Stratum | Graphs | Sample edges | Positive | Control AP | Fit AP | ΔAP | Control P/R | Fit P/R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all | 59 | 2327 | 383 | 0.3321 | 0.4614 | 0.1293 | 0.3987/0.4229 | 0.4712/0.4731 |
| by_family/spokes | 59 | 2327 | 383 | 0.3321 | 0.4614 | 0.1293 | 0.3987/0.4229 | 0.4712/0.4731 |
| by_n/100 | 5 | 141 | 15 | 0.6292 | 0.6210 | -0.0083 | 0.5233/0.6667 | 0.4267/0.5333 |
| by_n/150 | 5 | 108 | 1 | 0.0631 | 0.0400 | -0.0231 | 0.0000/0.0000 | 0.0000/0.0000 |
| by_n/200 | 5 | 60 | 2 | 0.8586 | 0.8130 | -0.0456 | 0.3000/1.0000 | 0.2000/0.5000 |
| by_n/250 | 4 | 46 | 0 | — | — | — | 0.0000/— | 0.0000/— |
| by_n/300 | 5 | 38 | 4 | 0.8265 | 0.9183 | 0.0918 | 0.4000/0.6667 | 0.4000/0.6667 |
| by_n/50 | 30 | 1707 | 349 | 0.6341 | 0.7896 | 0.1554 | 0.5468/0.3262 | 0.7278/0.4649 |
| by_n/75 | 5 | 227 | 12 | 0.8416 | 0.7519 | -0.0896 | 0.2000/0.5000 | 0.1667/0.4167 |
| by_cell/spokes/100 | 5 | 141 | 15 | 0.6292 | 0.6210 | -0.0083 | —/— | —/— |
| by_cell/spokes/150 | 5 | 108 | 1 | 0.0631 | 0.0400 | -0.0231 | —/— | —/— |
| by_cell/spokes/200 | 5 | 60 | 2 | 0.8586 | 0.8130 | -0.0456 | —/— | —/— |
| by_cell/spokes/250 | 4 | 46 | 0 | — | — | — | —/— | —/— |
| by_cell/spokes/300 | 5 | 38 | 4 | 0.8265 | 0.9183 | 0.0918 | —/— | —/— |
| by_cell/spokes/50 | 30 | 1707 | 349 | 0.6341 | 0.7896 | 0.1554 | —/— | —/— |
| by_cell/spokes/75 | 5 | 227 | 12 | 0.8416 | 0.7519 | -0.0896 | —/— | —/— |

Negative controls: changed_score_labels: 560.0000; control_shuffled: 0.1223; direct_leaked_answer_ap: 1.0000; full_shuffled: 0.1165; warning: Artificial leak and permutation controls only; no outcome fields in real arms.; within_group_shuffled_label_sentinel_ap: 0.1779.

**INFERENCE (planning sensitivity, not an achieved-power claim).** Model reports 59 sampled groups with eligible rows; observed graph-paired n: 37. For independent paired per-graph AP differences, the normal 80% MDE is 2.8σ/√N. It is a surrogate, not the pooled-weighted AP bootstrap above. Holdout class absence and timeouts can worsen it.

| Paired SD σ | MDE at this N | N needed for +.01 |
| --- | --- | --- |
| 0.0400 | 0.0184 | 126 |
| 0.0800 | 0.0368 | 502 |
| 0.1600 | 0.0737 | 2008 |

Observed diagnostic paired SD: 0.2187; macro-AP Δ 0.0512; implied MDE 0.1007. This is retrospective and not another significance test.

### Fit blocks and dimensions (descriptive, not selection)

| Target | Arm | Graphs | Rows | Positive | AP | ΔAP vs sweep control |
| --- | --- | --- | --- | --- | --- | --- |
| exclusion | controls | 59 | 4357 | 2030 | 0.9477 | 0.0000 |
| exclusion | family/additive_tree | 59 | 4357 | 2030 | 0.9498 | 0.0021 |
| exclusion | family/curvature | 59 | 4357 | 2030 | 0.9497 | 0.0020 |
| exclusion | family/cylinder19 | 59 | 4357 | 2030 | 0.9514 | 0.0037 |
| exclusion | family/demidenko | 59 | 4357 | 2030 | 0.9474 | -0.0003 |
| exclusion | family/dual19 | 59 | 4357 | 2030 | 0.9483 | 0.0006 |
| exclusion | family/halin19 | 59 | 4357 | 2030 | 0.9481 | 0.0005 |
| exclusion | family/hyperbolic19 | 59 | 4357 | 2030 | 0.9513 | 0.0036 |
| exclusion | family/hyperdelta | 59 | 4357 | 2030 | 0.9506 | 0.0029 |
| exclusion | family/isomap19 | 59 | 4357 | 2030 | 0.9452 | -0.0024 |
| exclusion | family/kalmanson | 59 | 4357 | 2030 | 0.9484 | 0.0007 |
| exclusion | family/kernel19 | 59 | 4357 | 2030 | 0.9450 | -0.0026 |
| exclusion | family/l1_19 | 59 | 4357 | 2030 | 0.9445 | -0.0031 |
| exclusion | family/landmark_rips19 | 59 | 4357 | 2030 | 0.9573 | 0.0096 |
| exclusion | family/line19 | 59 | 4357 | 2030 | 0.9502 | 0.0025 |
| exclusion | family/linf19 | 59 | 4357 | 2030 | 0.9435 | -0.0042 |
| exclusion | family/mapper19 | 59 | 4357 | 2030 | 0.9478 | 0.0001 |
| exclusion | family/matroid19 | 59 | 4357 | 2030 | 0.9450 | -0.0027 |
| exclusion | family/mds19 | 59 | 4357 | 2030 | 0.9476 | -0.0001 |
| exclusion | family/morse19 | 59 | 4357 | 2030 | 0.9471 | -0.0006 |
| exclusion | family/mst | 59 | 4357 | 2030 | 0.9525 | 0.0049 |
| exclusion | family/product19 | 59 | 4357 | 2030 | 0.9521 | 0.0044 |
| exclusion | family/proximity | 59 | 4357 | 2030 | 0.9559 | 0.0083 |
| exclusion | family/pyramidal19 | 59 | 4357 | 2030 | 0.9450 | -0.0027 |
| exclusion | family/random19 | 59 | 4357 | 2030 | 0.9459 | -0.0018 |
| exclusion | family/ratio19 | 59 | 4357 | 2030 | 0.9474 | -0.0003 |
| exclusion | family/rips | 59 | 4357 | 2030 | 0.9479 | 0.0003 |
| exclusion | family/spectralgraph | 59 | 4357 | 2030 | 0.9451 | -0.0026 |
| exclusion | family/sphere19 | 59 | 4357 | 2030 | 0.9423 | -0.0053 |
| exclusion | family/steiner19 | 59 | 4357 | 2030 | 0.9467 | -0.0009 |
| exclusion | family/supnick | 59 | 4357 | 2030 | 0.9466 | -0.0011 |
| exclusion | family/torus19 | 59 | 4357 | 2030 | 0.9508 | 0.0032 |
| exclusion | family/transport19 | 59 | 4357 | 2030 | 0.9457 | -0.0019 |
| exclusion | family/ultrametric | 59 | 4357 | 2030 | 0.9506 | 0.0029 |
| exclusion | family/vanderveen19 | 59 | 4357 | 2030 | 0.9447 | -0.0029 |
| exclusion | dimension/1 | 59 | 4357 | 2030 | 0.9436 | -0.0041 |
| exclusion | dimension/2 | 59 | 4357 | 2030 | 0.9432 | -0.0044 |
| exclusion | dimension/3 | 59 | 4357 | 2030 | 0.9429 | -0.0047 |
| exclusion | dimension/4 | 59 | 4357 | 2030 | 0.9559 | 0.0083 |
| exclusion | dimension/5 | 59 | 4357 | 2030 | 0.9531 | 0.0054 |
| exclusion | dimension/6 | 59 | 4357 | 2030 | 0.9516 | 0.0040 |
| exclusion | dimension/7 | 59 | 4357 | 2030 | 0.9494 | 0.0017 |
| exclusion | dimension/8 | 59 | 4357 | 2030 | 0.9489 | 0.0013 |
| exclusion | dimension/9 | 59 | 4357 | 2030 | 0.9494 | 0.0017 |
| exclusion | dimension/10 | 59 | 4357 | 2030 | 0.9491 | 0.0015 |
| exclusion | dimension/11 | 59 | 4357 | 2030 | 0.9491 | 0.0014 |
| exclusion | dimension/12 | 59 | 4357 | 2030 | 0.9491 | 0.0014 |
| exclusion | dimension/13 | 59 | 4357 | 2030 | 0.9490 | 0.0014 |
| exclusion | dimension/14 | 59 | 4357 | 2030 | 0.9485 | 0.0008 |
| exclusion | dimension/15 | 59 | 4357 | 2030 | 0.9486 | 0.0009 |
| exclusion | dimension/16 | 59 | 4357 | 2030 | 0.9485 | 0.0008 |
| proof_difficulty | controls | 60 | 82830 | 5072 | 0.9192 | 0.0000 |
| proof_difficulty | family/additive_tree | 60 | 82830 | 5072 | 0.9054 | -0.0138 |
| proof_difficulty | family/curvature | 60 | 82830 | 5072 | 0.8813 | -0.0379 |
| proof_difficulty | family/cylinder19 | 60 | 82830 | 5072 | 0.9117 | -0.0075 |
| proof_difficulty | family/demidenko | 60 | 82830 | 5072 | 0.9231 | 0.0039 |
| proof_difficulty | family/dual19 | 60 | 82830 | 5072 | 0.9186 | -0.0006 |
| proof_difficulty | family/halin19 | 60 | 82830 | 5072 | 0.9197 | 0.0005 |
| proof_difficulty | family/hyperbolic19 | 60 | 82830 | 5072 | 0.9048 | -0.0144 |
| proof_difficulty | family/hyperdelta | 60 | 82830 | 5072 | 0.9116 | -0.0076 |
| proof_difficulty | family/isomap19 | 60 | 82830 | 5072 | 0.9159 | -0.0033 |
| proof_difficulty | family/kalmanson | 60 | 82830 | 5072 | 0.9193 | 0.0001 |
| proof_difficulty | family/kernel19 | 60 | 82830 | 5072 | 0.9204 | 0.0012 |
| proof_difficulty | family/l1_19 | 60 | 82830 | 5072 | 0.9099 | -0.0093 |
| proof_difficulty | family/landmark_rips19 | 60 | 82830 | 5072 | 0.9110 | -0.0082 |
| proof_difficulty | family/line19 | 60 | 82830 | 5072 | 0.9130 | -0.0062 |
| proof_difficulty | family/linf19 | 60 | 82830 | 5072 | 0.9148 | -0.0044 |
| proof_difficulty | family/mapper19 | 60 | 82830 | 5072 | 0.8191 | -0.1001 |
| proof_difficulty | family/matroid19 | 60 | 82830 | 5072 | 0.9190 | -0.0002 |
| proof_difficulty | family/mds19 | 60 | 82830 | 5072 | 0.9060 | -0.0132 |
| proof_difficulty | family/morse19 | 60 | 82830 | 5072 | 0.9178 | -0.0014 |
| proof_difficulty | family/mst | 60 | 82830 | 5072 | 0.9068 | -0.0125 |
| proof_difficulty | family/product19 | 60 | 82830 | 5072 | 0.9087 | -0.0105 |
| proof_difficulty | family/proximity | 60 | 82830 | 5072 | 0.9146 | -0.0046 |
| proof_difficulty | family/pyramidal19 | 60 | 82830 | 5072 | 0.9144 | -0.0048 |
| proof_difficulty | family/random19 | 60 | 82830 | 5072 | 0.9216 | 0.0023 |
| proof_difficulty | family/ratio19 | 60 | 82830 | 5072 | 0.9143 | -0.0049 |
| proof_difficulty | family/rips | 60 | 82830 | 5072 | 0.9238 | 0.0046 |
| proof_difficulty | family/spectralgraph | 60 | 82830 | 5072 | 0.9187 | -0.0005 |
| proof_difficulty | family/sphere19 | 60 | 82830 | 5072 | 0.9016 | -0.0176 |
| proof_difficulty | family/steiner19 | 60 | 82830 | 5072 | 0.9198 | 0.0006 |
| proof_difficulty | family/supnick | 60 | 82830 | 5072 | 0.9225 | 0.0032 |
| proof_difficulty | family/torus19 | 60 | 82830 | 5072 | 0.9174 | -0.0019 |
| proof_difficulty | family/transport19 | 60 | 82830 | 5072 | 0.9168 | -0.0024 |
| proof_difficulty | family/ultrametric | 60 | 82830 | 5072 | 0.9193 | 0.0001 |
| proof_difficulty | family/vanderveen19 | 60 | 82830 | 5072 | 0.9221 | 0.0029 |
| proof_difficulty | dimension/1 | 60 | 82830 | 5072 | 0.9161 | -0.0031 |
| proof_difficulty | dimension/2 | 60 | 82830 | 5072 | 0.9152 | -0.0040 |
| proof_difficulty | dimension/3 | 60 | 82830 | 5072 | 0.9137 | -0.0055 |
| proof_difficulty | dimension/4 | 60 | 82830 | 5072 | 0.9107 | -0.0085 |
| proof_difficulty | dimension/5 | 60 | 82830 | 5072 | 0.9063 | -0.0129 |
| proof_difficulty | dimension/6 | 60 | 82830 | 5072 | 0.9030 | -0.0162 |
| proof_difficulty | dimension/7 | 60 | 82830 | 5072 | 0.9003 | -0.0189 |
| proof_difficulty | dimension/8 | 60 | 82830 | 5072 | 0.8957 | -0.0235 |
| proof_difficulty | dimension/9 | 60 | 82830 | 5072 | 0.8952 | -0.0240 |
| proof_difficulty | dimension/10 | 60 | 82830 | 5072 | 0.8941 | -0.0251 |
| proof_difficulty | dimension/11 | 60 | 82830 | 5072 | 0.8943 | -0.0249 |
| proof_difficulty | dimension/12 | 60 | 82830 | 5072 | 0.8943 | -0.0249 |
| proof_difficulty | dimension/13 | 60 | 82830 | 5072 | 0.8942 | -0.0250 |
| proof_difficulty | dimension/14 | 60 | 82830 | 5072 | 0.8944 | -0.0248 |
| proof_difficulty | dimension/15 | 60 | 82830 | 5072 | 0.8940 | -0.0252 |
| proof_difficulty | dimension/16 | 60 | 82830 | 5072 | 0.8950 | -0.0242 |
| optional_vs_required | controls | 59 | 2327 | 383 | 0.5891 | 0.0000 |
| optional_vs_required | family/additive_tree | 59 | 2327 | 383 | 0.5806 | -0.0085 |
| optional_vs_required | family/curvature | 59 | 2327 | 383 | 0.5592 | -0.0299 |
| optional_vs_required | family/cylinder19 | 59 | 2327 | 383 | 0.6375 | 0.0485 |
| optional_vs_required | family/demidenko | 59 | 2327 | 383 | 0.5100 | -0.0791 |
| optional_vs_required | family/dual19 | 59 | 2327 | 383 | 0.5989 | 0.0099 |
| optional_vs_required | family/halin19 | 59 | 2327 | 383 | 0.5499 | -0.0392 |
| optional_vs_required | family/hyperbolic19 | 59 | 2327 | 383 | 0.6333 | 0.0443 |
| optional_vs_required | family/hyperdelta | 59 | 2327 | 383 | 0.5553 | -0.0338 |
| optional_vs_required | family/isomap19 | 59 | 2327 | 383 | 0.5474 | -0.0417 |
| optional_vs_required | family/kalmanson | 59 | 2327 | 383 | 0.4182 | -0.1709 |
| optional_vs_required | family/kernel19 | 59 | 2327 | 383 | 0.5747 | -0.0143 |
| optional_vs_required | family/l1_19 | 59 | 2327 | 383 | 0.5944 | 0.0053 |
| optional_vs_required | family/landmark_rips19 | 59 | 2327 | 383 | 0.6711 | 0.0820 |
| optional_vs_required | family/line19 | 59 | 2327 | 383 | 0.6280 | 0.0390 |
| optional_vs_required | family/linf19 | 59 | 2327 | 383 | 0.4938 | -0.0953 |
| optional_vs_required | family/mapper19 | 59 | 2327 | 383 | 0.5726 | -0.0165 |
| optional_vs_required | family/matroid19 | 59 | 2327 | 383 | 0.4201 | -0.1690 |
| optional_vs_required | family/mds19 | 59 | 2327 | 383 | 0.6443 | 0.0552 |
| optional_vs_required | family/morse19 | 59 | 2327 | 383 | 0.4899 | -0.0992 |
| optional_vs_required | family/mst | 59 | 2327 | 383 | 0.6705 | 0.0815 |
| optional_vs_required | family/product19 | 59 | 2327 | 383 | 0.6439 | 0.0548 |
| optional_vs_required | family/proximity | 59 | 2327 | 383 | 0.6254 | 0.0363 |
| optional_vs_required | family/pyramidal19 | 59 | 2327 | 383 | 0.4174 | -0.1717 |
| optional_vs_required | family/random19 | 59 | 2327 | 383 | 0.5743 | -0.0147 |
| optional_vs_required | family/ratio19 | 59 | 2327 | 383 | 0.5500 | -0.0391 |
| optional_vs_required | family/rips | 59 | 2327 | 383 | 0.5136 | -0.0754 |
| optional_vs_required | family/spectralgraph | 59 | 2327 | 383 | 0.3370 | -0.2521 |
| optional_vs_required | family/sphere19 | 59 | 2327 | 383 | 0.6045 | 0.0154 |
| optional_vs_required | family/steiner19 | 59 | 2327 | 383 | 0.6029 | 0.0139 |
| optional_vs_required | family/supnick | 59 | 2327 | 383 | 0.5130 | -0.0761 |
| optional_vs_required | family/torus19 | 59 | 2327 | 383 | 0.6181 | 0.0290 |
| optional_vs_required | family/transport19 | 59 | 2327 | 383 | 0.6088 | 0.0197 |
| optional_vs_required | family/ultrametric | 59 | 2327 | 383 | 0.6230 | 0.0339 |
| optional_vs_required | family/vanderveen19 | 59 | 2327 | 383 | 0.4906 | -0.0985 |
| optional_vs_required | dimension/1 | 59 | 2327 | 383 | 0.4006 | -0.1884 |
| optional_vs_required | dimension/2 | 59 | 2327 | 383 | 0.4449 | -0.1442 |
| optional_vs_required | dimension/3 | 59 | 2327 | 383 | 0.4518 | -0.1373 |
| optional_vs_required | dimension/4 | 59 | 2327 | 383 | 0.6187 | 0.0297 |
| optional_vs_required | dimension/5 | 59 | 2327 | 383 | 0.6225 | 0.0334 |
| optional_vs_required | dimension/6 | 59 | 2327 | 383 | 0.6212 | 0.0321 |
| optional_vs_required | dimension/7 | 59 | 2327 | 383 | 0.6100 | 0.0209 |
| optional_vs_required | dimension/8 | 59 | 2327 | 383 | 0.6452 | 0.0562 |
| optional_vs_required | dimension/9 | 59 | 2327 | 383 | 0.6446 | 0.0555 |
| optional_vs_required | dimension/10 | 59 | 2327 | 383 | 0.6366 | 0.0476 |
| optional_vs_required | dimension/11 | 59 | 2327 | 383 | 0.6292 | 0.0402 |
| optional_vs_required | dimension/12 | 59 | 2327 | 383 | 0.6356 | 0.0466 |
| optional_vs_required | dimension/13 | 59 | 2327 | 383 | 0.6333 | 0.0442 |
| optional_vs_required | dimension/14 | 59 | 2327 | 383 | 0.6292 | 0.0401 |
| optional_vs_required | dimension/15 | 59 | 2327 | 383 | 0.6259 | 0.0368 |
| optional_vs_required | dimension/16 | 59 | 2327 | 383 | 0.6073 | 0.0183 |

### Frozen symbolic-tier screen

Threshold met in family/optional_vs_required. This is the frozen exploratory symbolic-tier screen, not cross-pool replication or an integration decision.

**Prospective reference:** frozen pools are 150 / 60 / 60; +.01 requires 502 eligible graphs at paired SD .08, even without a multiple-comparison correction. No positive or negative inference generalizes to unresolved labels, unseen families beyond those sampled, or multiplicity-unadjusted exploratory arms.
