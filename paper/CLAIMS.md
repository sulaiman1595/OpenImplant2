# Where every number of the manuscript comes from

Written with the draft of 2026-11-17. Rule: nothing is stated in `openimplant2.tex` without a row here. "Log" is a
file of this repository; SCORECARD.md and VALIDATION.md point on to the per-phase logs.

## Verification
| Statement in the paper | Source |
|---|---|
| lunasrim reproduces TRIM.exe on 8 cases, 27,262 of 27,262 lines | STATUS.md, "Run on the user's PC"; SOURCES.md [LUNA] |
| same ions one by one for all 46 inputs | STATUS.md, same section ("ion-by-ion check 46 / 46"); VALIDATION.md A |
| 47 cases, 1430 tests, none beyond 4 standard errors, 4 beyond 3 | STATUS.md, same section; validation/pc_run/gate1.log |
| 758 scalar comparisons, standard deviation of z 1.11 | printed by `paper/make_figures.py fig2` from validation/pc_run/gate1_json; figures/data/fig2a_z_histogram.csv |
| 58-77 times the reference on one thread, 520-804 times on 16 threads; ions per second of Fig. 2(b) | BENCHMARKS.md, table "User's PC (2026-11-14)" |
| 1.004 +- 0.003 collisions per atom; range within 1 % of the amorphous engine | PROVENANCE.md, Phase 3a; VALIDATION.md, Phase 3a |
| Debye amplitude 0.083 A at 300 K with 490 K; constant 12.06 in Posselt 2003 | openimplant/crystal.py (debye_amplitude); SOURCES.md |
| identical on 1, 4, 16 threads; default runs bit for bit; split dose = single implant | validation/phase9a/regress.out, recheck.log; crystal.implant_si docstring |
| 177 tests | validation/phase9a/pytest.log |
| error of a level depth 0.6-2.3 % at 102,400 ions | SCORECARD.md, header; VALIDATION.md, Phase 5az |

## Models (equations and parameters)
| Statement | Source in the code | Source in the literature (as recorded in SOURCES.md) |
|---|---|---|
| Eqs. 1-4, free flight, universal potential, MAGIC, energy transfer | kernels/trim_kernel.py: flight_path, magic; pair constant 4 m / (1 + m)^2 in lunasrim/trim_setup.py | lunasrim 1.0.0 (port of TRIM.exe) |
| stopping table on 1000 energies; straggling term | kernels/trim_kernel.py: eloss | lunasrim |
| Eq. 5, Debye amplitude | crystal.py: debye_amplitude | Hoessinger; Wittmann Table 3.1; Posselt 2003 |
| partner search 0.95 a, 0.10 a, p_max 2.35 A; previous partners excluded (this code's rule) | kernels/crystal_kernel.py; crystal.py: Setup (rules='once') | Hoessinger sect. 4.4.1.2; Hobler et al. 1991 |
| Eqs. 6-8, local / non-local stopping; no straggling in this mode | kernels/crystal_kernel.py (emode 1) | Hobler and Poetzl 1991; Hobler and Murthy 2000 |
| Table 1 | crystal.py: HOBLER_IMSIL | Hobler and Murthy 2000; Herzog et al. 1995; Bohmayr, Table 2.5 |
| Eq. 9 and the 0 / 1 / 0.8 E / (2 E_d) rule, E_d = 15 eV | crystal.py: Setup (damage_constants='mcimpl'); kernels/crystal_kernel.py | Hoessinger eqs. 3.143-3.147; Wittmann |
| Eqs. 10-11 and (f_rec, N_sat) | crystal.py: RECOMB_SI, implant_si | Wittmann eqs. 3.31-3.34, Table 3.4 |
| Eq. 12, rho_a = 2e22 cm^-3 | crystal.py: implant_si (PD = min(2 C / rho, 1)) | Hoessinger eq. 3.174; Hoessinger and Selberherr 1999 |
| 400 dose steps by default | crystal.py: implant_si | numerical parameter of this code |
| 2-D sum of point responses | mask2d.py | Hobler and Poetzl 1991 |
| jump-ahead of 2^32 draws per ion | rng.py | this code |

## Comparison with measurements
| Statement | Source |
|---|---|
| boron 1e13 on axis: default 11-22 % too shallow; channel stopping: all six curves within 10 %; 16 A oxide | SCORECARD.md, rows of Phases 5f, 5k; VALIDATION.md, Phase 5k |
| Hobler 1990: within 8 % at 45-150 keV, 12-14 % shallow at 17 keV, oxide assumed 20 A | SCORECARD.md, Phase 5o |
| Park 1991: all eight curves within 6 %; default fits one of eight; depths of Fig. 4 | SCORECARD.md, Phase 5af; VALIDATION.md line "srim fits one of eight"; validation/phase5af/compare_park.log (the depths at 1e17 recomputed by make_figures.py agree with it: 7258, 6621, 6269, 5904 A on axis) |
| Hobler 1995: within 8.5 % at 1e13 and 1e14; at 1e15-1e16 channelled part 2.4-3 times too small; no single strength fits this and Klein 1991 | SCORECARD.md, Phases 5bk, 5bl |
| Tian 1998: 2-5 % r.m.s.; kinetic model 7-13 % too shallow near axis | SCORECARD.md, Phases 5p, 5s, 5q |
| As 180 keV amorphous: range +4.9 %, straggling -4 % | SCORECARD.md, Phase 5aa |
| arsenic (Yang 1992): by the fixed rule 5 of 12 fitted, 1 undecided, 3 missed within 20 %, 3 missed; read by energy afterwards: off axis at 50 and 180 keV holds, on axis 9-20 % too shallow, nothing fits at 15 keV | CONTINUE_HISTORY.md, item 4 (Phase 5ba); VALIDATION.md, Phase 5ba |
| Klein 1990: 7 of 8 off-axis curves fitted, 1 undecided (10 A oxide inferred, divergence stated); 4 of 8 bare | SCORECARD.md, Phases 5aw, 5ax |
| phosphorus 25 keV (Herzog): 15 of 18 depth ratios fit, three misses of 10-13 %; default rule 15-27 % too shallow; 140 keV (Posselt 2003): all 12 levels within 10.3 % | SCORECARD.md, Phases 5r, 5u, 5w |
| BF2 35 keV (Gupta): 0 of 4 by the rule as fixed, two for lack of ions; addition with 1.6 million ions | SCORECARD.md, Phase 5ay |
| BF2 65 keV (Tian Fig. 7a): 3-10 % too deep | SCORECARD.md, Phase 5ar |
| lowest band of Fig. 7 = 16 ions per bin | printed by `paper/make_figures.py fig7` |
| mean of z -0.09; all 758 tests of kind 'scalar' | printed by `paper/make_figures.py fig2` |
| Cai <110>: 31-66 % | SCORECARD.md, boron table |
| 2-D: 1-2 nm in three cases, 7 nm with the thick oxide; reach 3-29 % shorter (100 A bins), 14 % shorter to 7 % longer (50 A bins); trends in sign | VALIDATION.md, Phase 6b, part E |
| rho_a = 2 N for P and As has no source and was selected on the data | PROVENANCE.md (presets); SOURCES.md |

## Figures
| Figure | Made from | Notes |
|---|---|---|
| 1 | drawn | schematic |
| 2 | validation/pc_run/gate1_json; BENCHMARKS.md | |
| 3 | data/cai1999 (SIMS); validation/phase5k/runs (51,200 ions, no damage, 16 A oxide) | shifted to the measured maximum |
| 4 | data/park1991; validation/phase5af/runs (102,400 ions, divergence 0) | absolute; simulation errors from the 20 stored groups of ions as disjoint subsets, largest 3.9 nm (figures/data/fig4_screen_oxide.csv) |
| 5 | data/hobler1995; validation/phase5bk/runs (`*_preset_damage`, 102,400 ions) | shifted to the measured maximum |
| 6 | data/tian1998; validation/phase5p/runs (64,000 ions; 50 dose steps; kinetic model 32 windows) | shifted to the measured maximum |
| 7 | validation/phase6b/runs (3.2 million ions, boron_imsil), openimplant/mask2d.py | |

## Not verified in this draft (marked TODO in the manuscript)
- Initials of some authors and one title in the reference list (only what the project's notes hold was written).
- Related work: no literature search was made.
- The classic works (universal potential, Lindhard-Scharff, Kinchin-Pease, binary collision approximation) were not
  read; they are named for the authors to add.
- The LaTeX file is compiled (openimplant2.pdf, 14 pages, Tectonic 0.17.0; see README.md): no error, no undefined
  reference; all pages looked at as small images, not read line by line in the PDF. The equations were also rendered in
  a browser from the same source (`openimplant2.html`): no rendering error, no LaTeX command left in the text. After the review corrections the
  page was rebuilt and looked at in a browser: 204 formulas, no rendering error, no command left, no broken
  cross-reference; title, abstract, Eqs. 6-8 and Table 2 seen on screenshots. Not looked at: every page in full, dark colours.
- Dissertation years were taken from the title pages on 2026-11-17: Hoessinger 2000, Wittmann 2007, Bohmayr 1996
  (the project's notes say 1995 for Bohmayr in several places).
