# 0027 statistical readout

**SOURCE.** Locked score replay gave no common passing salt for either primary target and no symbolic qualification. Primary X is exact exclusion among original cheap-open edges; O/R is optional versus required among original cheap-open edges lying in some exact optimum. C+T includes whole-graph controls. The gate is F|S = all blocks minus C+T+S, measured by paired within-graph AP over both-class graphs. Below, ranges are extrema across five separate salt analyses of repeated fits on the same pool, **not** simultaneous confidence intervals. MDE is the worst single-salt significance-only +80%-power sensitivity versus zero, not power to simultaneously satisfy the +.01 estimate hurdle.

| Pool | Target | Both-class graphs | F given S median Δ | Five-salt range | Separate 95% interval extrema | Worst MDE |
|---|---:|---:|---:|---:|---:|---:|
| ID, gate slice | X | 1,324 | +.00136 | +.00083 to +.00350 | −.00190 to +.00572 | .00463 |
| ID, gate slice | O/R | 785 | +.00006 | −.00047 to +.00032 | −.00177 to +.00134 | .00202 |
| Annulus | X | 2,170 | +.00079 | +.00043 to +.00094 | −.00002 to +.00157 | .00102 |
| Annulus | O/R | 609 | −.00001 | −.00036 to +.00006 | −.00105 to +.00114 | .00138 |
| Ripple (descriptive) | X | 911 | +.00275 | +.00196 to +.00360 | +.00054 to +.00610 | .00306 |
| Ripple (descriptive) | O/R | 605 | +.00245 | +.00235 to +.00300 | +.00118 to +.00454 | .00210 |
| Checkerboard (descriptive) | X | 485 | −.00049 | −.00385 to +.00098 | −.00982 to +.01061 | .01109 |
| Checkerboard (descriptive) | O/R | 302 | −.00237 | −.00406 to −.00181 | −.00657 to +.00039 | .00425 |
| Designated ID nonmetric (descriptive) | X | 85 | +.00148 | see full table | −.03374 to +.01925 | .03246 |
| Designated ID nonmetric (descriptive) | O/R | 27 | −.00232 | see full table | −.01693 to +.00914 | .01616 |

**INFERENCE.** On ID X there is room for .01 (.03029–.03256 under the CTS baseline), and no separate interval comes close to .01. On ID O/R (.00651–.00673 headroom), Annulus X (.00572–.00599), and Annulus O/R (.00722–.00758), a +.01 gain was mathematically impossible because AP is bounded by 1 and the new baseline already exceeded .99 in each salt. The observed small deltas and paired intervals still quantify narrower detectable changes; the impossible threshold is not evidence of zero signal. It is also insufficient evidence to generalize these findings past the declared learner, controls, cohorts or sizes. This experiment conditions on T in every arm and does not isolate the effect of adding T itself; 0025 used a different learner. Proof difficulty is secondary (median F|S −.00007 ID and −.00009 Annulus, with roughly .0055/.0032 baseline headroom); its control includes the label-blind graph cheap-closure rate, not general TSP hardness.

**SOURCE.** Null AP is much lower than real macro AP: median shuffled CT X .4173 ID/.3997 Annulus; median shuffled CT O/R .6114/.4452. Separately, on Annulus O/R, the paired pooled equal-instance-weight AP lift is +.00584 to +.00834 while graph-macro lift stays effectively zero. On checkerboard X, all-block minus CT is −.01048 median on graph-macro AP even though pooled arm medians are .87486 vs .85338. These are different estimands, not contradictory results. Pooled scores can change due to *between-instance* ordering with no change to how edges are ranked within any one graph. The representative-collapse arm gives no substantive incremental effect on the two gating pools: per-salt differences versus full are no more than .00051 in magnitude for both primary targets on both pools.

## Vertex-potential intervention

**SOURCE.** Recomputed CT and CTSF logits after an exact, label-preserving perturbation; scored both on the same original-eligible rows. The last column is the perturbation-induced change in **CTSF minus CT**, not the change in F|S. CT and CTSF columns are medians of each arm’s per-salt paired AP deltas; taking a difference of those medians need not equal the median paired contrast change.

| Pool | Target | Median CT Δ | Median CTSF Δ | Median contrast change | Separate 95% interval extrema of change | Cheap-mask Jaccard |
|---|---|---:|---:|---:|---:|---:|
| ID, gate slice | X | +.00093 | +.00071 | −.00016 | −.00263 to +.00233 | .90152 |
| ID, gate slice | O/R | −.00091 | −.00021 | +.00076 | −.00089 to +.00219 | .90152 |
| Annulus | X | +.00123 | +.00034 | −.00094 | −.00209 to −.000018 | .92185 |
| Annulus | O/R | +.00062 | −.00027 | −.00092 | −.00306 to +.00062 | .92185 |
| Ripple | X | +.00568 | +.00090 | −.00444 | −.00922 to −.00156 | .85381 |
| Ripple | O/R | −.00137 | −.00121 | +.00009 | −.00103 to +.00140 | .85381 |
| Checkerboard | X | +.00293 | −.00292 | −.00448 | −.01578 to +.00517 | .88100 |
| Checkerboard | O/R | −.00094 | −.00249 | −.00158 | −.00468 to +.00303 | .88100 |

**INFERENCE.** Small signed relative erosion on Annulus X and clearer descriptive erosion on Ripple X largely come from improvement of CT on the shifted costs, not from a shared decline in full scores. The perturbation materially changes some eligibility masks (ID gate 2,243 entrances and 2,402 exits; Annulus 4,186/4,400; Ripple 1,845/2,024; checkerboard 778/614), but those changes do not select or remove any original AP rows. This is a sensitivity result for one objective-preserving perturbation; it is not evidence for or against a causal geometric mechanism.

## Model convergence

**SOURCE.** 300 optimizations completed under the frozen budget; 204 solver successes, 96 iteration caps, no fatal failures. All 75 refits selected the lowest candidate alpha (.001). Refits reported solver success in 15/15 CT, 11/15 CTS, 1/15 CTF, 0/15 CTSF and 0/15 duplicate-collapsed CTSF; the other 48 stopped at the fixed 120-iteration cap. The largest final gradient infinity norm was .000370183. The scores therefore compare the frozen **finite-optimization** procedure, not exact ridge optima or an expanded hyperparameter search. Before fresh data, the model SHA manifest bound all 15 salt-by-target JSONs. Across train phases 222–230 columns were exact aliases after train-only standardization, with at most three F-to-non-F aliases; exact matched groups and feature provenance remain inspectable.

## All arm APs, shuffled scores and contrast summaries

These are per-arm salt medians; use the companion family/size CSV for every salt and slice.

```text
## id: gate
excluded
   {'graphs': '2626', 'graphs_eligible': '2626', 'graphs_both': '1324', 'edges_positive': '10495', 'edges_negative': '34429'}
   CT: median graph AP +0.96393; pooled +0.97649; shuffled graph AP +0.41729
   CTF: median graph AP +0.96746; pooled +0.97819; shuffled graph AP +0.41754
   CTS: median graph AP +0.96803; pooled +0.97738; shuffled graph AP +0.41749
   CTSF: median graph AP +0.96956; pooled +0.97844; shuffled graph AP +0.41789
   CTSF_dup: median graph AP +0.96968; pooled +0.97856; shuffled graph AP +0.41779
   F|T: delta range +0.00237…+0.00505; median +0.00338; CI extrema [-0.00154, +0.00854]; max MDE +0.00611; median headroom fraction +0.09367; passing salts none
   S|T: delta range +0.00285…+0.00532; median +0.00419; CI extrema [-0.00032, +0.00922]; max MDE +0.00599; median headroom fraction +0.11408; passing salts none
   F|S: delta range +0.00083…+0.00350; median +0.00136; CI extrema [-0.00190, +0.00572]; max MDE +0.00463; median headroom fraction +0.04268; passing salts none
   S|F: delta range +0.00174…+0.00308; median +0.00257; CI extrema [-0.00161, +0.00577]; max MDE +0.00445; median headroom fraction +0.07773; passing salts none
   F+S|T: delta range +0.00421…+0.00769; median +0.00545; CI extrema [+0.00050, +0.01190]; max MDE +0.00659; median headroom fraction +0.15608; passing salts none
   F_replication|F: delta range -0.00038…+0.00050; median -0.00004; CI extrema [-0.00095, +0.00094]; max MDE +0.00124; median headroom fraction -0.00148; passing salts none
   Shift: median CT orig/shift +0.96393/+0.96465; CTSF +0.96956/+0.97057; paired lift change min/max -0.00073…+0.00025
optional
   {'graphs': '2626', 'graphs_eligible': '2626', 'graphs_both': '785', 'edges_positive': '9153', 'edges_negative': '25276'}
   CT: median graph AP +0.99304; pooled +0.97108; shuffled graph AP +0.61143
   CTF: median graph AP +0.99347; pooled +0.97535; shuffled graph AP +0.61176
   CTS: median graph AP +0.99341; pooled +0.97501; shuffled graph AP +0.61156
   CTSF: median graph AP +0.99355; pooled +0.97645; shuffled graph AP +0.61181
   CTSF_dup: median graph AP +0.99354; pooled +0.97647; shuffled graph AP +0.61185
   F|T: delta range +0.00036…+0.00068; median +0.00043; CI extrema [-0.00061, +0.00153]; max MDE +0.00134; median headroom fraction +0.06200; passing salts none
   S|T: delta range +0.00023…+0.00048; median +0.00042; CI extrema [-0.00076, +0.00139]; max MDE +0.00143; median headroom fraction +0.05881; passing salts none
   F|S: delta range -0.00047…+0.00032; median +0.00006; CI extrema [-0.00177, +0.00134]; max MDE +0.00202; median headroom fraction +0.00892; passing salts none
   S|F: delta range -0.00061…+0.00012; median +0.00006; CI extrema [-0.00204, +0.00100]; max MDE +0.00190; median headroom fraction +0.00920; passing salts none
   F+S|T: delta range -0.00024…+0.00074; median +0.00050; CI extrema [-0.00168, +0.00190]; max MDE +0.00235; median headroom fraction +0.07197; passing salts none
   F_replication|F: delta range -0.00001…+0.00022; median +0.00008; CI extrema [-0.00014, +0.00050]; max MDE +0.00036; median headroom fraction +0.01251; passing salts none
   Shift: median CT orig/shift +0.99304/+0.99208; CTSF +0.99355/+0.99335; paired lift change min/max +0.00021…+0.00097
difficulty
   {'graphs': '2626', 'graphs_eligible': '2626', 'graphs_both': '2623', 'edges_positive': '44924', 'edges_negative': '106231'}
   CT: median graph AP +0.99452; pooled +0.99488; shuffled graph AP +0.36371
   CTF: median graph AP +0.99420; pooled +0.99500; shuffled graph AP +0.36367
   CTS: median graph AP +0.99451; pooled +0.99528; shuffled graph AP +0.36388
   CTSF: median graph AP +0.99442; pooled +0.99532; shuffled graph AP +0.36382
   CTSF_dup: median graph AP +0.99445; pooled +0.99536; shuffled graph AP +0.36380
   F|T: delta range -0.00032…-0.00024; median -0.00031; CI extrema [-0.00050, -0.00007]; max MDE +0.00027; median headroom fraction -0.05651; passing salts none
   S|T: delta range -0.00012…-0.00001; median -0.00004; CI extrema [-0.00033, +0.00022]; max MDE +0.00033; median headroom fraction -0.00714; passing salts none
   F|S: delta range -0.00019…-0.00000; median -0.00007; CI extrema [-0.00031, +0.00011]; max MDE +0.00019; median headroom fraction -0.01202; passing salts none
   S|F: delta range +0.00002…+0.00023; median +0.00016; CI extrema [-0.00019, +0.00042]; max MDE +0.00031; median headroom fraction +0.02829; passing salts none
   F+S|T: delta range -0.00022…-0.00009; median -0.00013; CI extrema [-0.00044, +0.00015]; max MDE +0.00034; median headroom fraction -0.02338; passing salts none
   F_replication|F: delta range -0.00003…+0.00005; median +0.00003; CI extrema [-0.00007, +0.00012]; max MDE +0.00010; median headroom fraction +0.00571; passing salts none
## annulus: all
excluded
   {'graphs': '8400', 'graphs_eligible': '8400', 'graphs_both': '2170', 'edges_positive': '11893', 'edges_negative': '93793'}
   CT: median graph AP +0.99290; pooled +0.99265; shuffled graph AP +0.39968
   CTF: median graph AP +0.99483; pooled +0.99388; shuffled graph AP +0.39944
   CTS: median graph AP +0.99416; pooled +0.99328; shuffled graph AP +0.39975
   CTSF: median graph AP +0.99496; pooled +0.99425; shuffled graph AP +0.39945
   CTSF_dup: median graph AP +0.99494; pooled +0.99428; shuffled graph AP +0.39933
   F|T: delta range +0.00178…+0.00212; median +0.00192; CI extrema [+0.00090, +0.00326]; max MDE +0.00160; median headroom fraction +0.27026; passing salts none
   S|T: delta range +0.00112…+0.00133; median +0.00118; CI extrema [+0.00051, +0.00207]; max MDE +0.00108; median headroom fraction +0.16931; passing salts none
   F|S: delta range +0.00043…+0.00094; median +0.00079; CI extrema [-0.00002, +0.00157]; max MDE +0.00102; median headroom fraction +0.13810; passing salts none
   S|F: delta range -0.00024…+0.00025; median -0.00007; CI extrema [-0.00069, +0.00061]; max MDE +0.00086; median headroom fraction -0.01336; passing salts none
   F+S|T: delta range +0.00169…+0.00212; median +0.00200; CI extrema [+0.00089, +0.00320]; max MDE +0.00158; median headroom fraction +0.28644; passing salts none
   F_replication|F: delta range -0.00002…+0.00029; median +0.00003; CI extrema [-0.00009, +0.00076]; max MDE +0.00065; median headroom fraction +0.00514; passing salts none
   Shift: median CT orig/shift +0.99290/+0.99413; CTSF +0.99496/+0.99509; paired lift change min/max -0.00116…-0.00068
optional
   {'graphs': '8400', 'graphs_eligible': '8400', 'graphs_both': '609', 'edges_positive': '2772', 'edges_negative': '91021'}
   CT: median graph AP +0.99185; pooled +0.86573; shuffled graph AP +0.44521
   CTF: median graph AP +0.99319; pooled +0.88611; shuffled graph AP +0.44589
   CTS: median graph AP +0.99263; pooled +0.88457; shuffled graph AP +0.44614
   CTSF: median graph AP +0.99248; pooled +0.89176; shuffled graph AP +0.44628
   CTSF_dup: median graph AP +0.99251; pooled +0.89101; shuffled graph AP +0.44625
   F|T: delta range +0.00081…+0.00163; median +0.00099; CI extrema [-0.00029, +0.00332]; max MDE +0.00199; median headroom fraction +0.12699; passing salts none
   S|T: delta range +0.00044…+0.00098; median +0.00077; CI extrema [-0.00081, +0.00222]; max MDE +0.00196; median headroom fraction +0.09186; passing salts none
   F|S: delta range -0.00036…+0.00006; median -0.00001; CI extrema [-0.00105, +0.00114]; max MDE +0.00138; median headroom fraction -0.00124; passing salts none
   S|F: delta range -0.00080…-0.00032; median -0.00055; CI extrema [-0.00158, +0.00050]; max MDE +0.00132; median headroom fraction -0.07564; passing salts none
   F+S|T: delta range +0.00025…+0.00104; median +0.00057; CI extrema [-0.00118, +0.00308]; max MDE +0.00234; median headroom fraction +0.06946; passing salts none
   F_replication|F: delta range -0.00015…+0.00009; median -0.00008; CI extrema [-0.00057, +0.00048]; max MDE +0.00073; median headroom fraction -0.00998; passing salts none
   Shift: median CT orig/shift +0.99185/+0.99259; CTSF +0.99248/+0.99227; paired lift change min/max -0.00143…-0.00032
difficulty
   {'graphs': '8400', 'graphs_eligible': '8400', 'graphs_both': '8400', 'edges_positive': '105686', 'edges_negative': '377314'}
   CT: median graph AP +0.99679; pooled +0.99805; shuffled graph AP +0.29134
   CTF: median graph AP +0.99677; pooled +0.99802; shuffled graph AP +0.29138
   CTS: median graph AP +0.99678; pooled +0.99794; shuffled graph AP +0.29137
   CTSF: median graph AP +0.99667; pooled +0.99793; shuffled graph AP +0.29139
   CTSF_dup: median graph AP +0.99669; pooled +0.99794; shuffled graph AP +0.29139
   F|T: delta range -0.00009…-0.00002; median -0.00006; CI extrema [-0.00015, +0.00005]; max MDE +0.00011; median headroom fraction -0.01926; passing salts none
   S|T: delta range -0.00009…-0.00002; median -0.00008; CI extrema [-0.00018, +0.00006]; max MDE +0.00014; median headroom fraction -0.02648; passing salts none
   F|S: delta range -0.00014…-0.00002; median -0.00009; CI extrema [-0.00019, +0.00003]; max MDE +0.00008; median headroom fraction -0.02768; passing salts none
   S|F: delta range -0.00013…-0.00002; median -0.00009; CI extrema [-0.00022, +0.00005]; max MDE +0.00012; median headroom fraction -0.02650; passing salts none
   F+S|T: delta range -0.00020…-0.00011; median -0.00011; CI extrema [-0.00030, -0.00002]; max MDE +0.00015; median headroom fraction -0.03579; passing salts none
   F_replication|F: delta range -0.00002…+0.00010; median +0.00003; CI extrema [-0.00003, +0.00012]; max MDE +0.00003; median headroom fraction +0.00942; passing salts none
## ripple: all
excluded
   {'graphs': '1200', 'graphs_eligible': '1200', 'graphs_both': '911', 'edges_positive': '8113', 'edges_negative': '16508'}
   CT: median graph AP +0.96899; pooled +0.97770; shuffled graph AP +0.43993
   CTF: median graph AP +0.97182; pooled +0.98387; shuffled graph AP +0.43908
   CTS: median graph AP +0.96837; pooled +0.97796; shuffled graph AP +0.43894
   CTSF: median graph AP +0.97080; pooled +0.98278; shuffled graph AP +0.43900
   CTSF_dup: median graph AP +0.97087; pooled +0.98287; shuffled graph AP +0.43897
   F|T: delta range +0.00212…+0.00343; median +0.00248; CI extrema [-0.00113, +0.00632]; max MDE +0.00492; median headroom fraction +0.08122; passing salts none
   S|T: delta range -0.00132…-0.00018; median -0.00085; CI extrema [-0.00521, +0.00397]; max MDE +0.00525; median headroom fraction -0.02704; passing salts none
   F|S: delta range +0.00196…+0.00360; median +0.00275; CI extrema [+0.00054, +0.00610]; max MDE +0.00306; median headroom fraction +0.08603; passing salts none
   S|F: delta range -0.00155…+0.00026; median -0.00149; CI extrema [-0.00556, +0.00324]; max MDE +0.00476; median headroom fraction -0.05270; passing salts none
   F+S|T: delta range +0.00064…+0.00269; median +0.00191; CI extrema [-0.00290, +0.00702]; max MDE +0.00555; median headroom fraction +0.06132; passing salts none
   F_replication|F: delta range -0.00015…+0.00022; median -0.00007; CI extrema [-0.00055, +0.00060]; max MDE +0.00068; median headroom fraction -0.00255; passing salts none
   Shift: median CT orig/shift +0.96899/+0.97457; CTSF +0.97080/+0.97216; paired lift change min/max -0.00584…-0.00382
optional
   {'graphs': '1200', 'graphs_eligible': '1200', 'graphs_both': '605', 'edges_positive': '5592', 'edges_negative': '10916'}
   CT: median graph AP +0.99128; pooled +0.96393; shuffled graph AP +0.58780
   CTF: median graph AP +0.99330; pooled +0.97047; shuffled graph AP +0.58833
   CTS: median graph AP +0.99028; pooled +0.96301; shuffled graph AP +0.58775
   CTSF: median graph AP +0.99275; pooled +0.96872; shuffled graph AP +0.58786
   CTSF_dup: median graph AP +0.99293; pooled +0.96943; shuffled graph AP +0.58772
   F|T: delta range +0.00171…+0.00222; median +0.00194; CI extrema [+0.00030, +0.00387]; max MDE +0.00217; median headroom fraction +0.22428; passing salts none
   S|T: delta range -0.00143…-0.00066; median -0.00106; CI extrema [-0.00258, +0.00040]; max MDE +0.00163; median headroom fraction -0.12149; passing salts none
   F|S: delta range +0.00235…+0.00300; median +0.00245; CI extrema [+0.00118, +0.00454]; max MDE +0.00210; median headroom fraction +0.25149; passing salts none
   S|F: delta range -0.00074…-0.00014; median -0.00043; CI extrema [-0.00188, +0.00068]; max MDE +0.00144; median headroom fraction -0.06330; passing salts none
   F+S|T: delta range +0.00126…+0.00168; median +0.00151; CI extrema [+0.00003, +0.00319]; max MDE +0.00213; median headroom fraction +0.17196; passing salts none
   F_replication|F: delta range -0.00000…+0.00021; median +0.00008; CI extrema [-0.00020, +0.00043]; max MDE +0.00032; median headroom fraction +0.01036; passing salts none
   Shift: median CT orig/shift +0.99128/+0.98998; CTSF +0.99275/+0.99166; paired lift change min/max -0.00004…+0.00047
difficulty
   {'graphs': '1200', 'graphs_eligible': '1200', 'graphs_both': '1199', 'edges_positive': '24621', 'edges_negative': '44379'}
   CT: median graph AP +0.98628; pooled +0.97437; shuffled graph AP +0.42171
   CTF: median graph AP +0.98678; pooled +0.97760; shuffled graph AP +0.42177
   CTS: median graph AP +0.98413; pooled +0.97645; shuffled graph AP +0.42190
   CTSF: median graph AP +0.98461; pooled +0.97812; shuffled graph AP +0.42187
   CTSF_dup: median graph AP +0.98484; pooled +0.97825; shuffled graph AP +0.42188
   F|T: delta range +0.00037…+0.00053; median +0.00051; CI extrema [+0.00007, +0.00089]; max MDE +0.00045; median headroom fraction +0.03739; passing salts none
   S|T: delta range -0.00228…-0.00202; median -0.00216; CI extrema [-0.00283, -0.00153]; max MDE +0.00074; median headroom fraction -0.15660; passing salts none
   F|S: delta range +0.00016…+0.00090; median +0.00048; CI extrema [-0.00004, +0.00113]; max MDE +0.00031; median headroom fraction +0.03019; passing salts none
   S|F: delta range -0.00251…-0.00175; median -0.00211; CI extrema [-0.00294, -0.00140]; max MDE +0.00061; median headroom fraction -0.16299; passing salts none
   F+S|T: delta range -0.00199…-0.00138; median -0.00158; CI extrema [-0.00257, -0.00086]; max MDE +0.00077; median headroom fraction -0.11727; passing salts none
   F_replication|F: delta range -0.00009…+0.00061; median +0.00007; CI extrema [-0.00017, +0.00069]; max MDE +0.00014; median headroom fraction +0.00454; passing salts none
## checkerboard: all
excluded
   {'graphs': '600', 'graphs_eligible': '600', 'graphs_both': '485', 'edges_positive': '2850', 'edges_negative': '8069'}
   CT: median graph AP +0.92732; pooled +0.85338; shuffled graph AP +0.37854
   CTF: median graph AP +0.92191; pooled +0.85724; shuffled graph AP +0.37870
   CTS: median graph AP +0.91731; pooled +0.86957; shuffled graph AP +0.37734
   CTSF: median graph AP +0.91584; pooled +0.87486; shuffled graph AP +0.37770
   CTSF_dup: median graph AP +0.91654; pooled +0.87871; shuffled graph AP +0.37783
   F|T: delta range -0.00878…-0.00301; median -0.00664; CI extrema [-0.01907, +0.00634]; max MDE +0.01426; median headroom fraction -0.08877; passing salts none
   S|T: delta range -0.01407…-0.00721; median -0.01042; CI extrema [-0.02525, +0.00155]; max MDE +0.01616; median headroom fraction -0.14142; passing salts none
   F|S: delta range -0.00385…+0.00098; median -0.00049; CI extrema [-0.00982, +0.01061]; max MDE +0.01109; median headroom fraction -0.00589; passing salts none
   S|F: delta range -0.00760…-0.00178; median -0.00690; CI extrema [-0.01437, +0.00404]; max MDE +0.01085; median headroom fraction -0.08787; passing salts none
   F+S|T: delta range -0.01622…-0.00623; median -0.01048; CI extrema [-0.02878, +0.00413]; max MDE +0.01632; median headroom fraction -0.14225; passing salts none
   F_replication|F: delta range -0.00131…+0.00105; median -0.00004; CI extrema [-0.00284, +0.00305]; max MDE +0.00341; median headroom fraction -0.00054; passing salts none
   Shift: median CT orig/shift +0.92732/+0.93025; CTSF +0.91584/+0.91211; paired lift change min/max -0.00838…-0.00247
optional
   {'graphs': '600', 'graphs_eligible': '600', 'graphs_both': '302', 'edges_positive': '2713', 'edges_negative': '5356'}
   CT: median graph AP +0.97653; pooled +0.48657; shuffled graph AP +0.60207
   CTF: median graph AP +0.97226; pooled +0.44387; shuffled graph AP +0.60305
   CTS: median graph AP +0.97374; pooled +0.43630; shuffled graph AP +0.60173
   CTSF: median graph AP +0.97113; pooled +0.44073; shuffled graph AP +0.60266
   CTSF_dup: median graph AP +0.97187; pooled +0.44049; shuffled graph AP +0.60259
   F|T: delta range -0.00477…-0.00393; median -0.00396; CI extrema [-0.00790, -0.00035]; max MDE +0.00538; median headroom fraction -0.16761; passing salts none
   S|T: delta range -0.00328…-0.00218; median -0.00277; CI extrema [-0.00656, +0.00062]; max MDE +0.00450; median headroom fraction -0.11453; passing salts none
   F|S: delta range -0.00406…-0.00181; median -0.00237; CI extrema [-0.00657, +0.00039]; max MDE +0.00425; median headroom fraction -0.09252; passing salts none
   S|F: delta range -0.00189…-0.00006; median -0.00113; CI extrema [-0.00436, +0.00203]; max MDE +0.00346; median headroom fraction -0.04065; passing salts none
   F+S|T: delta range -0.00665…-0.00455; median -0.00509; CI extrema [-0.01081, -0.00113]; max MDE +0.00575; median headroom fraction -0.21453; passing salts none
   F_replication|F: delta range +0.00004…+0.00074; median +0.00026; CI extrema [-0.00038, +0.00206]; max MDE +0.00127; median headroom fraction +0.00916; passing salts none
   Shift: median CT orig/shift +0.97653/+0.97558; CTSF +0.97113/+0.96932; paired lift change min/max -0.00212…+0.00040
difficulty
   {'graphs': '600', 'graphs_eligible': '600', 'graphs_both': '600', 'edges_positive': '10919', 'edges_negative': '23581'}
   CT: median graph AP +0.99251; pooled +0.92616; shuffled graph AP +0.38211
   CTF: median graph AP +0.99247; pooled +0.82329; shuffled graph AP +0.38249
   CTS: median graph AP +0.99287; pooled +0.89746; shuffled graph AP +0.38252
   CTSF: median graph AP +0.99205; pooled +0.86045; shuffled graph AP +0.38257
   CTSF_dup: median graph AP +0.99258; pooled +0.85554; shuffled graph AP +0.38256
   F|T: delta range -0.00013…+0.00015; median -0.00003; CI extrema [-0.00065, +0.00060]; max MDE +0.00079; median headroom fraction -0.00305; passing salts none
   S|T: delta range +0.00020…+0.00098; median +0.00050; CI extrema [-0.00044, +0.00164]; max MDE +0.00111; median headroom fraction +0.06759; passing salts none
   F|S: delta range -0.00094…-0.00039; median -0.00079; CI extrema [-0.00136, -0.00004]; max MDE +0.00054; median headroom fraction -0.11502; passing salts none
   S|F: delta range -0.00068…+0.00024; median -0.00007; CI extrema [-0.00120, +0.00074]; max MDE +0.00087; median headroom fraction -0.01000; passing salts none
   F+S|T: delta range -0.00075…+0.00020; median +0.00008; CI extrema [-0.00146, +0.00089]; max MDE +0.00114; median headroom fraction +0.01074; passing salts none
   F_replication|F: delta range +0.00018…+0.00052; median +0.00035; CI extrema [+0.00004, +0.00070]; max MDE +0.00023; median headroom fraction +0.04738; passing salts none
```
