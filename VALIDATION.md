# VALIDATION - Phase 1 (fast SRIM-equivalent engine)

> HOW TO READ THIS FILE (added 2026-11-17)
> This is a LOG in the order of time: the oldest phase is at the top, the newest at the end. Nothing is rewritten;
> a statement that turned out wrong is corrected in a later block ("AFTER REVIEW", "CORRECTION") and stays visible.
> So for any phase read to the END of its section. For the result in one page read SCORECARD.md; for where the
> work stands read CONTINUE.md. Every phase from 5a on has its criteria in validation/phaseXX/METRIC.md.
> Sections, in the order they stand in the file (94; a phase can have several):
> - A. Ion-by-ion equivalence (sequential mode)
> - B. Statistical equivalence (parallel mode, one random stream per ion)
> - C. Determinism
> - D. Unit tests
> - Where this falls short of the Phase 1 prompt - stated plainly
> - Phase 2 (TCAD outputs, amorphous)
> - Phase 3a (perfect silicon crystal, no damage accumulation)
> - Phase 3b / 4a (oxide on the crystal, dose-dependent damage)
> - Phase 4b (recoil cascades in the crystal)
> - Phase 4c (kinetic accumulative damage model, Tian et al. 1998)
> - run on the user's PC (2026-11-14)
> - Errors added to the crystal gates (rule R7), 2026-11-14 (PC)
> - Phase 5a (SIMS comparison), steps 1-3 (2026-11-14, in progress)
> - Phase 5a result (2026-11-14): comparison with the SIMS curves, Gate 5a PASSED
> - Phase 5b (why implant_kadm profiles were too shallow at high dose), 2026-11-14
> - Phase 5c (amorphisation measured as in Tian et al., against RBS), 2026-11-14
> - Phase 5d (what could explain the too-thick arsenic amorphous layer), 2026-11-15
> - Phase 5e (UT-MARLOWE's 1997 statistical damage model as an option), 2026-11-15
> - Phase 5f (channel stopping against the Cai et al. boron SIMS curves), 2026-11-15
> - Phase 5g step 1 (electron density of crystalline silicon), 2026-11-15
> - Phase 5g step 2 (local electron-density stopping against the Cai boron SIMS), 2026-11-15
> - Phase 5h (why the printed charge-state formulas give too little boron stopping), 2026-11-15
> - Phase 5i (screen-oxide trends against Park et al., IEDM 1991), Gate 5i PASSED, 2026-11-15
> - Phase 5j (SRIM textbook heavy-ion recipe for boron; fitted screening length read), 2026-11-16
> - Phase 5k (Hobler-Murthy channel stopping against the Cai boron SIMS), 2026-11-16
> - Phase 5l (diagnosis of the <110> case), 2026-11-16
> - Phase 5m (phosphorus with the IMSIL set against the Cai phosphorus SIMS), 2026-11-16
> - Phase 5n (phosphorus 25 keV against the Herzog et al. SIMS), 2026-11-16
> - Phase 5o (independent boron check: Hobler et al., ESSDERC 90, <100> channeling), 2026-11-16
> - Phase 5p (dose-dependent comparisons re-run with the boron preset), 2026-11-16
> - Phase 5q (why KADM is too shallow for boron at high dose), 2026-11-16
> - Phase 5r (phosphorus dose dependence against Herzog et al.; IMSIL damage numbers), 2026-11-15
> - Phase 5s (dose-step convergence of the earlier implant_si results), 2026-11-15
> - default number of dose steps raised from 50 to 400 (the user's decision, 2026-11-15)
> - Phase 5t (the Phase 5e test of damage_model='tian1997' with 400 dose steps), 2026-11-15
> - Phase 5u (defects as added random interstitials; phosphorus dose dependence), 2026-11-15
> - Phase 5v (the added-interstitial mode on the Tian 1998 SIMS curves), 2026-11-15
> - Phase 5w (phosphorus 140 keV against Posselt et al. 2003), 2026-11-15
> - Phase 5x (arsenic and 5 keV boron against Cai et al., Figs. 4-6), 2026-11-15
> - Phase 5y (amorphous-layer thickness of the dose model against stated values), 2026-11-15
> - Phase 5z (arsenic amorphous-layer thickness against Tian's measured points), 2026-11-15
> - Phase 5aa (arsenic into amorphous Si, and arsenic 5 keV, against Cai et al. Figs. 7, 8), 2026-11-15
> - implant_si(amorphous_density=...): the amorphisation criterion as its own input, 2026-11-15
> - Phase 5ab (the boron sets of Hobler and Poetzl, IEDM 1991), 2026-11-15
> - Phase 5ac (boron along <111>: Hobler et al. ESSDERC 90, Fig. 5), 2026-11-15
> - Phase 5ad (boron 150 keV near <111>: tilt series of Hobler et al. ESSDERC 90, Fig. 4), 2026-11-16
> - Phase 5ae (boron 80 keV on axis at 2e15 and 5e15: Tian 1998, Fig. 10(b)), 2026-11-16
> - Phase 5af (boron 80 keV through screen oxides, magnitudes: Park et al. IEDM 1991, Figs. 2, 3), 2026-11-16
> - Phase 5ag (boron 35 keV: bare, through 40 nm oxide, preamorphised; Park et al. 1991, Figs. 6, 8), 2026-11-16
> - Phase 5ah - phosphorus 25 keV into (110) wafers off the [110] axis: Herzog et al. 1995, panels b, e, f (2026-11-16)
> - Phase 5ai - Herzog et al. 1995: wafer rotation of the 7 deg panel; SIMS scale against the stated dose (2026-11-16)
> - Phase 5aj - boron 35 keV and arsenic 50 keV along [001], HF-cleaned surface: Posselt et al., FZR-448 (2005) (2026-1...
> - Phase 5ak - implant sequences in the crystal: B 35 keV then As 50 keV, As then B, along [001] (Posselt et al., FZR-...
> - Phase 5al - the arsenic stopping-table readings against Posselt's low-dose on-axis arsenic curves (2026-11-16)
> - Phase 5am - arsenic stopping candidates WITH the dose model against Cai's arsenic curves, absolute levels (2026-11-16)
> - Phase 5an - presets 'phosphorus_imsil' and 'arsenic_weak' (the user's decision, 2026-11-16)
> - Phase 5ao - arsenic channel stopping: figure readings, then the set found printed (2026-11-16)
> - Phase 5ap - the SIMS profiles of Bohmayr's dissertation: stated oxide, tilt and twist (2026-11-16)
> - Phase 5aq - range against tilt angle: SIMS tables of Claudio's thesis against the amorphous engine (2026-11-16)
> - Phase 5ar - BF2 in the crystal engine, model A "boron with BF2 damage numbers" (2026-11-16)
> - Phase 5as - BF2 amorphous-layer thickness against Tian's measured points (2026-11-16)
> - Phase 5at - junction depth against tilt angle, 0-60 deg (Claudio 2004) (2026-11-16)
> - Phase 5au - amorphous layers from deposited energy (CED criterion of Bohmayr's chapter 5), opt-in (2026-11-16)
> - Phase 5av - diagnosis: boron 10 keV at 15-30 deg tilt too shallow in the crystal (2026-11-16)
> - Phase 5aw - boron at tilt 0, 4, 9 deg with stated rotation (Klein, Park, Tasch 1990) (2026-11-16)
> - Phase 5ax - the Klein boron curves with the stated divergence and an inferred 10 A oxide (2026-11-16)
> - Phase 5ay - BF2 35 keV dose series at 0 / 0 and 8 / 30 (Gupta et al. 1992, Fig. 3a) (2026-11-16)
> - Phase 5az - why small and large runs differ; screening of earlier verdicts (2026-11-16)
> - Phase 5ba - arsenic 15 / 50 / 180 keV, 1e14, against tilt and rotation (Yang et al. 1992, Fig. 1) (2026-11-16)
> - Phase 5bb - boron from BF2 at 1e13: concentration at a fixed depth against tilt and rotation (Gupta et al. 1992, Fi...
> - Close of the validation phase (2026-11-16)
> - Phase 5bd - boron 15 keV on axis, dose series 1e13 to 8e15 (Klein, Park, Tasch 1991, Fig. 3a) (2026-11-16; after th...
> - Correction (2026-11-16): the package's own error estimates WERE examined earlier
> - Phase 5be - a cone model for the beam divergence (opt-in) and what it changes (2026-11-16)
> - Phase 5bf - command line: random seed and implant sequences (2026-11-16)
> - Phase 5bg - the damage profile of the dose model against RBS amorphisation profiles (Tian et al. 1998) (2026-11-16)
> - Phase 5bh - wafer orientations other than (100) (opt-in) (2026-11-16)
> - Phase 5bi - Phases 5ac and 5ah again with the real wafer option (2026-11-16)
> - Phase 5bj - boron along <110> (Cai et al., Fig. 2) on a real (110) wafer (2026-11-16)
> - Phase 5bk - boron 20 keV on real (110) and (100) wafers: Hobler et al. 1995, Figs. 3-7 (2026-11-16)
> - Phase 5bl - boron at high dose on axis: one de-channeling strength for Klein 1991 and Hobler 1995? (2026-11-16)
> - Phase 5bm - arsenic on axis, dose series (Yang 1996, Fig. 7): not digitisable (2026-11-16)
> - Phase 5bn - BF2 amorphous-layer thickness at 5, 10, 20 keV (Tian 2004, Table 2) (2026-11-16)
> - Phase 6a - trajectory splitting ("rare event" approach; branch phase6a-splitting, 2026-11-17)
> - Phase 6b - two-dimensional profile at a mask edge on a flat wafer (branch phase6b-mask-edge, 2026-11-17)
> - Phase 7 - a local page in the browser (branch phase7-browser-page, 2026-11-17)
> - Phase 7b - the mask-edge map from the command line and in the page (2026-11-17, branch phase7b-mask-edge-cli)
> - Phase 7c - amorphous (SRIM-type) implants from the command line and in the page (2026-11-17, branch phase7c-amorpho...
> - Phase 7d - progress of a run shown in the page (2026-11-17, branch phase7d-progress)
> - Phase 7e - a TRIM.IN file run from the page (2026-11-17, branch phase7e-trimin-page)
> - Phase 8a - packaging, part 1: install script, pip package, small zip (2026-11-17, branch phase8a-packaging)
> - Phase 8b - packaging, part 2: the portable folder (2026-11-17, branch phase8b-portable)
> - Phase 9a - adaptive trajectory splitting: Schmidt's criterion on depth slabs (2026-11-17, branch phase9a-adaptive-s...
> - Correction to Phase 8a (2026-11-17): the lunasrim / PyPI difference was not new


Reference = lunasrim 1.0.0, untouched (third_party/), itself byte-identical to TRIM.exe
(SRIM-2013) on 8 cases (Phase 0). All logs and per-test numbers are in validation/phase1/.

## A. Ion-by-ion equivalence (sequential mode)
With the random numbers used exactly as TRIM uses them, the fast kernel must give the same
ions one after another. Script: validation/phase1/sequential_check_v2.py.

| Set | Inputs | Result |
|---|---|---|
| lunasrim's own test inputs (types 1, 2, 3; gases, 8-element targets, plot windows, 0-85 deg, 100 eV - 200 MeV) | 46 | 41 identical as shipped; the other 5 switch on EXYZ.txt output, which makes TRIM draw extra random numbers. That output option is not ported; with it off in both engines all 5 are identical. |
| Cached TRIM.exe cases (B, P, As into Si and SiO2, 5-1000 keV) | 8 | 8 identical (see sequential_8.log, sequential_P100.log), up to 3000 ions each |

"Identical" = same fate (stopped / backscattered / transmitted) for every ion and final
positions equal to better than 1e-3 relative (1e-6 for all but 3 long-range inputs, where
float64-vs-x87 rounding grows along paths of up to 0.5 mm). Depth tallies agree to 1e-4 or
better except SiSiO2Si (1.1e-2, 16 vs 18 sputtered atoms in 150 ions): recoil energies are
float32 in TRIM and float64 here, so single low-energy recoils can end differently.

## B. Statistical equivalence (parallel mode, one random stream per ion)
Script: validation/phase1/gate1.py; tests in openimplant/validation/compare.py.
47 cases; reference 478,848 ions (1.09 core-hours), fast engine 4,788,480 ions (227 s).

- Ions B, P, As, Sb, In, Ge, Si, H, He, Ar, Xe; 0.5 keV - 2 MeV; targets Si, Ge, SiO2, Si3N4,
  W, SiO2/Si, W/SiO2/Si; 0, 7 and 45 degrees; 29 quick (Kinchin-Pease), 12 full-cascade,
  6 monolayer cases.
- Per case: 20+ scalars (range and its moments, lateral, radial, vacancies, displacements,
  replacements, interstitials, sputtering yield and energy per element, backscattered and
  transmitted fraction and energy, the four energy-loss totals, energy to recoils), every
  depth profile (ionization, phonons, energy to recoils, vacancies, replacements, ion and
  recoil ranges; permutation chi-square), Kolmogorov-Smirnov tests on final ion x, y, z.

| Criterion | Result |
|---|---|
| tests run | 1430 |
| beyond 4 sigma | 0 |
| beyond 3 sigma | 4 (3.9 expected by chance; probability of 4 or more = 0.54) |
| profiles with p < 0.001 | 0 |
| all 1430 p-values against a uniform distribution (KS) | p = 0.066, median p = 0.48 |

Three of the four 3-sigma results were in one case (KP_P300_Si: ionization by ions and by
recoils and energy to recoils, which are one correlated quantity), the fourth in KP_Sb100_Si.
Both were repeated with new independent samples (recheck_*.log): no deviation. Because a
second, smaller check again leaned the same way for the P range (streams_check.log,
z = -2.1), it was settled with 2.4 million ions per sample (bias_probe.log):
sequential 3859.94 +- 0.68 and 3859.96 +- 0.66 A, per-ion streams 3859.53 +- 0.67 and
3859.59 +- 0.59 A. Difference 0.4 +- 0.9 A: chance, not a bias.

## C. Determinism
validation/phase1/determinism.py: 4 cases (quick, full cascade, monolayer, 3-layer full
cascade) give bit-identical arrays (sha256) on 1, 4 and 16 threads. Result depends on
(seed, chunk size), never on thread count.

## D. Unit tests
openimplant/tests: 51 passed (random sequence identical to the reference generator,
jump-ahead equals stepping, all 46 inputs ion by ion, thread independence, first ion of
parallel mode = TRIM's first ion, types 4-8 refused).

## Where this falls short of the Phase 1 prompt - stated plainly
1. The matrix is a designed subset (47 cases), not every combination of 11 ions x energies
   x 6 targets x 3 types x 3 angles. Limit: the reference is slow and this machine has 2 cores.
2. Ten full-cascade references have fewer than the 2,000 ions asked for (192 - 1,280), so
   their tests are less sensitive. They are backed by A (identical ions) rather than by B.
3. TRIM types 4-8 (TRIM.DAT input) are not ported; the engine refuses them.
4. EXYZ.txt and COLLISON.txt outputs and the 2-D lateral arrays (LATERAL.txt per depth) are
   not produced by the fast engine. TRIM-format text files are not written; output is
   summary.json / profiles.csv / ions.csv with a standard error on every number.
5. In parallel mode the "stale first-recoil energy" of TRIM (see PROVENANCE.md) is reset
   every 64 ions. No effect was detectable in B.
6. Nothing was run on the Ryzen 7 7700; see BENCHMARKS.md.

# VALIDATION - Phase 2 (TCAD outputs, amorphous)
Script validation/phase2/gate2.py, log gate2.log: 18 checks, all passed.

| Check | Result |
|---|---|
| Adding per-ion beam direction to the kernel left Phase 1 unchanged | same sha256 as Phase 1 for all 4 determinism cases on 1/4/16 threads; 56 unit tests pass |
| Integral of concentration = dose x stopped fraction | exact for As 50 keV / SiO2 / Si 7 deg, B 10 keV, P 100 keV 45 deg (losses: 0 %, 2.65 +- 0.08 % and 1.54 +- 0.06 % backscattered) |
| Pearson curve returns the four moments it is built from | yes for the three TRIM profiles (all Pearson type I, bounded), for a synthetic type IV and for the Gaussian limit |
| Twist (35 deg, 30 deg tilt) | depth distribution and all 21 depth tallies statistically unchanged; lateral distribution equals the untwisted one rotated by 35 deg (KS p = 0.83 / 0.011 / 0.47) |
| Divergence 0 | bit-identical to no divergence |
| BF2 65 keV | B 14.60 keV, F 25.20 keV each; F dose = 2 x B dose; B from BF2 = B implanted at 14.60 keV (Rp 598.1 +- 2.2 vs 596.0 +- 1.5 A) |
| Sequence of two implants | equals the sum of the two steps exactly |
| TCAD moments | equal the Phase 1 engine range and straggling for the same run |

Not validated because there is nothing to validate against yet: absolute agreement with
measured (SIMS) profiles. In real crystalline silicon these amorphous-target profiles lack
the channeling tail and all dose dependence; that is Phases 3 and 4.
A finding worth knowing: TRIM's amorphous profiles are not Pearson IV. Their kurtosis
(2.5-3.2) is below the type IV region, so they are type I (bounded) curves.

# VALIDATION - Phase 3a (perfect silicon crystal, no damage accumulation)
Script validation/phase3/gate3.py, log gate3.log. All checks passed; 60 unit tests pass.

| Check | Result |
|---|---|
| Thermal vibration amplitude (Debye) | 0.0650 / 0.0836 / 0.0905 A for 645 / 490 / 450 K at 300 K; Wittmann Table 3.1: 0.065 / 0.083 / 0.090 |
| Energy balance per ion | nuclear + electronic + residual + carried out = 15000.000000 eV of 15000 |
| Every atom met once (lattice randomised with 1 A displacements) | close collisions per unit path / (N pi p^2) = 1.004 +- 0.003; atoms per unit path = 1.0014 of N pi pmax^2 |
| Randomised lattice against the Phase 1 amorphous engine | mean depth B 15 keV -0.5 +- 0.7 %, P 30 keV -1.1 +- 0.7 %, As 50 keV -1.1 +- 0.6 % |
| [100] axial channeling, B 15 keV, 300 K | on axis: close collisions 0.34 of random, mean depth 1384 A; half-dip near 2 deg; 7-15 deg: 1.10-1.13 of random, depth 571-586 A (amorphous engine: 569 A at 23 deg) |
| <110> channel | close collisions 0.10 of random, mean path 2098 A (vs 1384 A along [100]) |
| Temperature | on-axis depth 1676 / 1384 / 971 A at 77 / 300 / 900 K |
| Threads | identical arrays on 1 and 2 threads |

What this does NOT show
- Agreement with measured profiles. With SRIM's stopping applied uniformly, channeled ions
  lose as much energy as in a random direction: B 80 keV on axis ends at 5600 A, while the
  SIMS curve of Tian 1998 Fig. 10(b) (1e13 cm^-2) ends near 7000-7500 A as read by eye from
  the figure. Channeling tails are therefore too shallow by roughly 20-25 % for that case.
- The Hobler local / non-local model that would fix this is coded but UNVERIFIED: its four
  possible readings give 5700, 6800, 8100 and 17800 A for the same case, and its random
  stopping comes out 1.15-1.6 times SRIM's. Not usable until the original paper is read.
- The partner-search thresholds of Hoessinger 4.4.1.2, as I could extract them, lose 62 % of
  the close collisions in this implementation (ratio 0.38), so a simpler rule is used that
  passes the "every atom once" test. Either my reading of the page is incomplete or MCIMPL
  applies them differently.
- Only (100) silicon, bare surface. No native or screen oxide on the crystal, no Ge, no other
  wafer orientations, no damage (every ion sees a perfect crystal, so no dose dependence).

# VALIDATION - Phase 3b / 4a (oxide on the crystal, dose-dependent damage)
Script validation/phase4/gate4.py, log gate4.log. All checks passed; 63 unit tests pass.
The Phase 3a gate was rerun after the kernel changes: same numbers, same hash.

| Check | Result |
|---|---|
| No oxide, no damage | identical, ion for ion, to the Phase 3a engine |
| Vanishing dose (1e8 cm^-2) | same depth distribution as without damage (KS p = 0.87) |
| All partners placed at random (fully damaged) | mean depth 392.8 vs 398.7 A in the amorphous engine (-1.5 %) |
| As 50 keV, 7/30 deg, dose series | 99.9 % depth 2259 A at 1e12 -> 986 A at 2e15 cm^-2; amorphous layer: none at 1e13, 360 A at 5e13, 480 A at 1e14, 640 A at 5e14, 760 A at 2e15 |
| Number of dose steps 25 / 50 / 100 | same amorphous layer (640 A), 99 % depth 789 / 786 / 791 A |
| Oxide, B 15 keV on axis | mean depth below the oxide 1380 / 1069 / 742 / 502 / 247 A for 0 / 15 / 50 / 200 / 600 A of oxide; every ion accounted for |

Against the numbers stated in Tian et al. 1998 (their text, not their figures)
| Quantity | Tian 1998 | this model |
|---|---|---|
| As 50 keV, 5e14 cm^-2: amorphous layer | 600 A (UT-Marlowe), 650 A (differential reflectometry) | 640 A |
| As: threshold dose for amorphisation | about 1e14 cm^-2 | between 1e13 and 5e13 (too early) |
| P 80 keV: threshold dose | about 3e14 cm^-2 | between 1e14 and 3e14 |
| B: amorphisation | at about 7e15 cm^-2 (medium beam current) | never: damage saturates at 0.4 of the threshold |
Depth grid is 40 A (As, B) or 80 A (P) per bin, so layer thicknesses carry that resolution.

What this is and is not
- It is the statistical damage model of the TU Wien simulator (Kinchin-Pease defects,
  recombination factor, saturation, random placement of partners in damaged crystal), with
  the published parameters for B, P, As in silicon. It is NOT the kinetic model of Tian et al.:
  no defect diffusion, clustering, amorphous pockets, implant windows.
- Its parameters were calibrated in a simulator with a different electronic stopping model,
  and the two theses give different values (f_rec 0.125/1.0/2.0 vs 0.139/1.0/2.1, and a
  saturation term four times stronger in the older one). The later set (Wittmann) is used.
- One-dimensional damage (depth only); each simulated ion stands for dose / n_ions real ions.
- Oxide: ions scattered back from the crystal into the oxide are counted as backscattered
  and not followed further; damage in the oxide is ignored.
- Still only B, P, As (others need f_rec and N_sat from the user), (100) silicon, and the
  channel-stopping deficiency of Phase 3a remains.

# VALIDATION - Phase 4b (recoil cascades in the crystal)
Script validation/phase4/gate_cascades.py, log gate_cascades.log. All checks passed; 64 unit
tests pass; the Phase 3a gate still gives the same numbers and hash with cascades off.

| Check | Result |
|---|---|
| Ion trajectories with and without cascades | identical arrays (the recoils are followed after the ion, so they use later random numbers) |
| Energy balance, B 15 keV / As 50 keV | 15000.0000 of 15000 eV; 50000.0000 of 50000 eV |
| Vacancies = interstitials + recoils that left the crystal | exact (B: 185.7 = 185.5 + 0.2 per ion; As: 915.9 = 914.0 + 1.9) |
| Randomised lattice: vacancies per ion against the Kinchin-Pease estimate for the same ions | B 15 keV 168.8 vs 161.9 (1.04); P 30 keV 466.4 vs 468.3 (1.00); As 50 keV 859.2 vs 880.3 (0.98) |
| Same, against TRIM's own full cascades (Phase 1 engine, Ed 15 eV) | 0.74-0.75: TRIM counts 224.5 / 627.8 / 1161.1 |
| Channeling | boron 15 keV makes 83 vacancies on axis, 186 at 10 deg tilt; vacancies lie deeper on axis (mean 947 vs 387 A) |
| Threads | identical on 1 and 2 threads |
A first version failed the energy balance by 0.8 eV in 15000: when several simultaneous
collisions together asked for more energy than the projectile had, the recoils kept their
full shares. All transfers of such a step are now scaled down together.

What is sourced and what is a choice
- A lattice atom receiving more than 15 eV is displaced, leaves a vacancy and is followed;
  it becomes an interstitial where it stops (Hoessinger eqs. 3.152-3.153, 3.162; 15 eV:
  Wittmann, Tian et al. Table I).
- Choices of this code, not from a source: no binding energy is subtracted from the recoil;
  particles stop at 15 eV; a silicon recoil that stops where it has just displaced an atom
  takes that site (TRIM's replacement rule); atoms leaving the surface need no surface
  binding energy, so the count of atoms leaving is not a sputtering yield.
- The 25 % gap to TRIM's full-cascade count is not resolved. TRIM stops recoils at 1 eV,
  subtracts a 3 eV binding energy and has the bookkeeping behaviours listed in PROVENANCE.md;
  this engine agrees with the Kinchin-Pease estimate instead. Which is closer to reality is
  not something these tests can say.
- Each ion still sees a perfect lattice (or, in implant_si, the statistical damage level):
  defects of earlier ions are not yet individual objects. That is the Tian model, next.

# VALIDATION - Phase 4c (kinetic accumulative damage model, Tian et al. 1998)
Scripts validation/phase4/gate_kadm.py (log gate_kadm.log), kadm_boron_sensitivity.log.
All gate checks passed; 65 unit tests pass; Phase 3a and 4b gates unchanged with the model off.

Defect engine on its own
| Check | Result |
|---|---|
| Diffusivities at 300 K from eqs. (1)-(2) | D_V 2.5e-11, D_I 5.3e-13 cm^2/s; paper: about 2e-11 and 5.5e-13 |
| Time between cascades, eq. (3), 10a x 10a, 1e-3 A/cm^2 | 0.54 ms (paper footnote: 0.5 ms, but it says 1 A/cm^2, which eq. (3) turns into 0.5 us) |
| Random walk | <r^2> after 2 ms = 3053 +- 141 A^2, d^2 nu t = 3048 A^2 |
| Reactions | I+V -> 0; I+I -> I2; V+I2 -> mobile I; no reaction at 9 A; recombination across the periodic boundary |

In the implant
| Check | Result |
|---|---|
| Defects added = defects left + 2 x recombinations + lost at surface and back | exact (308233 = 128052 + 128390 + 2 x 25805 + 181 + 0) |
| Threads | identical on 1 and 2 |
| One ion per window | same depth distribution as the perfect crystal (KS p = 0.32, 8000 ions) |
| Window 10a vs 20a; flux 1e-3 vs 1e-5 A/cm^2 (As 5e14) | amorphous layer 570 A in all three |

Against Tian et al. 1998 (numbers stated in the text; layers = depth range >= 50 % amorphous cells,
not the paper's extrapolation method)
| Quantity | Tian 1998 | this model |
|---|---|---|
| As 50 keV 5e14: amorphous layer | 600 A (UT-Marlowe), 650 A (reflectometry) | 0-570 A |
| As: start of amorphisation | about 1e14 | buried layer at 3e13, surface layer 420 A at 5e13 |
| P 80 keV: start of amorphisation | about 3e14 | buried layer at 1e14 |
| B 15 keV: amorphisation | about 7e15 (medium current) | already at 1e15 (0-600 A) |
Pattern: the layer thickness at high dose is right; the onset comes a factor 3 (As, P) to 7 or
more (B) too early in dose. Boron was tested further: lower flux and 5a cells reduce the
surviving defects (75 -> 33 pairs per ion) but a buried region still passes 50 % at 1e15.
Each B ion leaves about 75 vacancy-interstitial pairs that survive the 0.5 ms between cascades.

Likely causes, none confirmed:
- this engine makes about 25 % fewer displacements than TRIM but has no binding energy and
  stops particles at 15 eV; UT-Marlowe's own cascade numbers are not known;
- how Pa acts is not stated in the paper; the rule used here is my construction;
- the size of the amorphisation cells is not given (2a used; 5a tested);
- the paper treats the quench phase only "approximately" and does not say how;
- the dechanneling and cascades use SRIM stopping, not UT-Marlowe's.
What would settle it: UT-Marlowe damage profiles (Tian Figs. 1-11) compared point by point,
which needs the figures digitised, or the KADM details from the UT thesis cited as [30].

# VALIDATION - run on the user's PC (2026-11-14)

Machine: AMD Ryzen 7 7700 (8 cores / 16 threads), 32 GB, Windows 11. Python 3.13 venv
(`.venv`) with numpy 2.5.3, numba 0.68.1, scipy 1.18.1, pytest 9.2.0, lunasrim 1.0.0.
lunasrim was installed from a copy of third_party/LunaSRIM-main, because the PyPI wheel
differs from the frozen copy in three web files (lunasrim/web/static/app.js, index.html,
style.css; no physics file). Installed package and frozen copy both match all 32 hashes of
third_party/lunasrim-1.0.0.files.sha256. Everything below: validation/pc_run/ (run_all.sh
runs all of it; timings.txt).

| Check | Result on the PC | Same as cloud? |
|---|---|---|
| openimplant pytest | 65 passed (57 s) | yes |
| lunasrim test suite | 117 passed, 8 skipped (58 s) | 125 passed on cloud; skips: 7 need fastapi (web server, not installed), 1 = native x87 math not active (see below) |
| Phase 0 re-run: lunasrim run here on the 8 TRIM.IN, compared with TRIM.exe | 27,262 / 27,262 lines identical (phase0_rerun.py) | yes |
| Phase 1 ion by ion (sequential_check_v2, 46 cases) | all 46: same fate and positions within 1e-3 (43 of 46 with every ion within 1e-6); maxrel and tallies identical to the cloud digits | yes (the cloud log phase1/sequential_46.log was written by the older sequential_check.py, before EXYZ was switched off) |
| Gate 1 (47 cases, 1430 tests) | 0 beyond 4 sigma, 4 beyond 3 sigma, 0 profiles p < 0.001 | every printed number identical apart from speed |
| Determinism 1/4/16 threads | identical on this PC | the hashes differ from the cloud hashes (below) |
| Gate 2 | PASSED | identical log |
| Gate 3a, 3b/4a, 4b, 4c | all PASSED | numbers differ statistically (below) |

lunasrim x87 math: `vbmath.NATIVE` is False on this AMD processor. lunasrim then uses its
pure-Python fallback, as its documentation describes (validation.md of lunasrim: native
routines are used only where they reproduce the Intel values). The 46 lunasrim reference
cases still pass and the 8 TRIM.exe cases are still line-identical.

Machine dependence of the fast engines (new finding): with the same seeds, the PC does not
give bit-identical results to the cloud machine (Intel, Linux).
- Amorphous engine: determinism hashes differ, but every number printed by Gate 1, Gate 2
  and the ion-by-ion check is identical to the digits shown; the differences are in the last
  bits (likely the math library: glibc on Linux, the Microsoft runtime on Windows; not
  investigated further).
- Crystal engine: channeled trajectories amplify last-bit differences, so the crystal gates
  give different, statistically equivalent numbers. validation/pc_run/seed_spread.py ran the
  six quantities that moved most over 10 seeds; cloud and PC values agree within the
  seed-to-seed spread (|z| = 0.26, 0.41, 0.53, 0.59, 1.01, 2.09). Seed spread
  (1 sd) of quantities the gate logs print without an error (rule R7): KADM As 50 keV 99 %
  depth 367 A at 1e13 and 286 A at 3e13 cm^-2; implant_si As 1e12 99.9 % depth 150 A.
- Consequence for rule R6 ("off must reproduce previous results bit for bit"): bit-for-bit
  comparisons are valid only on the same machine. The PC hashes in
  validation/pc_run/determinism.log and the PC gate logs are the baseline for future
  changes made on this PC.

## Errors added to the crystal gates (rule R7), 2026-11-14 (PC)

gate3.py, gate4.py and gate_kadm.py printed depth percentiles, means, straggling, KADM
amorphous depths, defect counts and recombined fractions without an error. They now print
`value +- 1-sigma error`, and every depth percentile is followed by `[k]`, the number of ions
beyond it (`[k FEW]` when k < 5: the error is then unreliable). The errors are computed after
the simulation from the same arrays; the gates' random numbers, values and PASS conditions
are unchanged (checked number by number against the earlier PC logs; the only difference is
one more digit on the recombined fraction). Helpers: openimplant/validation/compare.py.

| Quantity | Error method | Groups |
|---|---|---|
| mean depth, straggling | delete-one-group jackknife (as tcad._jackknife) | 20 interleaved ion groups (perfect crystal, statistical dose model: ions independent given the damage) |
| depth percentiles | order statistics: the number of values below the true q-quantile is Binomial(n, q), so ranks n q -+ sqrt(n q (1-q)) bracket it; error = half that interval | all ions |
| KADM I, V per ion, recombined fraction | delete-one-group jackknife | KADM windows (independent; ions in one window share damage) |
| KADM amorphous depth | jackknife over windows of the 50 % crossing interpolated between bin centres, combined with the rounding of the printed bin-edge value, variance binw^2/12; 0 when there is no surface layer | KADM windows |
| peak damage (gate4) | none: one damage profile per run | stated in the gate output |

Checked against 10 independent seeds on the PC (ratio = mean error inside a run / seed sd;
the sd from 10 seeds is itself uncertain by about +-24 %):
- validation/pc_run/error_check.log (jackknife for everything): median 0.94, range 0.37-1.67
  over 23 quantities.
- validation/pc_run/error_check_orderstat.log (order statistics for percentiles, as the gates
  now use): median 0.99, range 0.45-1.54. The order-statistic error tracks the seeds better
  than the jackknife for the 99.9 % depths.
- Low outlier, both methods: KADM As 3e13 99 % depth (ratio 0.45). The run has only 288 ions,
  so the 99 % depth is about the 3rd deepest ion; the gate marks it FEW.
- validation/pc_run/error_check_amorph.log: the binned amorphous depth's jackknife is mostly 0
  (leaving one window out rarely moves it a bin). The interpolated crossing's jackknife matches
  its own seed sd (8 / 7, 33 / 22, 17 / 12, 13 / 14 A); adding the bin rounding gives
  12 / 37 / 24 / 15 A against the binned seed sd 15.5 / 29 / 29 / 19 A (ratios 0.77, 1.28,
  0.83, 0.81).

What the errors show:
- Gate 3a, B 80 keV on axis, 99.9 % depths: [4 FEW] ions beyond them. The Hobler comparison
  with the Tian SIMS end of profile rests on 4 ions per row; the 50 % and 90 % depths are
  well determined (+-9 to 84 A).
- Gate 4c, As 1e13 and 3e13, 99 % depth (1097 +- 137, 1334 +- 129 A): 1 and 3 ions beyond
  them. The tail shapes at these doses are not resolved by 96 or 288 ions.
- Gate 3b/4a, As 99.9 % depths: 7 ions beyond them; errors 27-311 A.
- Gate 4c amorphous depths: +-10 to 56 A. The As 5e14 layer is 600 +- 10 A (Tian: 600 A
  simulated, 650 A measured).
Logs: validation/pc_run/errors/ (gate3.log, gate4.log, gate_kadm.log, pytest.log: 65 passed).

# VALIDATION - Phase 5a (SIMS comparison), steps 1-3 (2026-11-14, in progress)

Step 1, inventory: refs/TIAN1998_FIGURES.md (Figs. 1-11, conditions as printed).
Step 2, digitisation (validation/phase5a/digitise.py; overlays in validation/phase5a/overlays):
| Figure | Curves | Depth check residual (% of range) | Concentration check residual (factor) | Points |
|---|---|---|---|---|
| 1(a) As 50 keV 1e14 | peak (shared), 1/0, 7/30 | 0.116 | 1.013 | 7, 27, 16 |
| 2(a) As 50 keV 7/30 | 5e14 (to 0.125 um), 1e14 | 0.043 | 1.022 | 15, 40 |
| 4(a) P 80 keV 5e14 | peak (unattributed), 0/0, 7/30 | 0.279 | 1.026 | 7, 30, 23 |
| 5(a) P 50 keV 2e15 | peak (unattributed), 0/0, 7/30 | 0.315 | 1.036 | 3, 24, 10 |
| 9(a) B 8e15 1/0 | 15, 35, 80 keV | 0.249 | 1.048 | 15, 17, 20 |
| 10(a) B 15 keV 7/30 | 5e14, 2e15, 8e15 (to 0.125 um) | 0.036 | 1.031 | 10, 16, 12 |
| 10(b) B 80 keV 0/0 | 1e13; high-dose upper, lower (dose not attributable) | 0.141 | 1.046 | 29, 25, 18 |
All pass the gate criterion (<= 1 % of the range, <= 5 %). Measured curves are dashed and the
UT-MARLOWE curves are axis-aligned histograms: runs longer than 10 px along rows or columns are
removed unless they touch no perpendicular line (a flat dash); the remaining fragments are
assigned to curves by guide polylines and checked on the overlays. Point errors: calibration
residual and half the dash thickness (2.5 px), in quadrature.
Step 3 (part): concentration profiles with errors and tail counts for the three crystal entry
points (unit test openimplant/tests/test_phase3.py::test_concentration_groups); Hoessinger table
option and its refusal test. With default options all earlier gates give the same output on this
PC (validation/phase5a/regress/).
Step 5: validation/phase5a/METRIC.md, committed before any comparison.

## Phase 5a result (2026-11-14): comparison with the SIMS curves, Gate 5a PASSED
Scripts: validation/phase5a/compare.py (METRIC.md as committed in 211657d, unchanged), gate5a.py.
Logs: compare_decision.log, compare_veto.log, compare_consistency.log, gate5a.log. 282 runs
(cached runs are not in git: validation/phase5a/runs/, regenerated by compare.py from fixed seeds).
Quantity: depth (A) at which a profile falls to C_max x 10^(-k/2) on its falling edge; z = (sim -
data) / combined error; every level has >= 20 simulated ions beyond it (fewest: 22).

Decision curve, Fig. 10(b) B 80 keV on axis, 1e13 cm^-2, perfect crystal, 200,000 ions per run:
| Candidate | k=1 (data 6660 +- 43) | k=2 (7098 +- 32) | k=3 (7356 +- 31) | chi2 nominal | chi2 div 0.5 / div 1.0 / tilt 0.5 |
|---|---|---|---|---|---|
| srim (default) | 5420 +- 3 (-19 %) | 5523 +- 3 (-22 %) | 5590 +- 2 (-24 %) | 6401 | 6647 / 6949 / 6646 |
| hobler a, eV | 5520 +- 4 | 5626 +- 3 | 5690 +- 2 | 5628 | 6411 / 7336 / 6939 |
| hobler a, keV | 6594 +- 5 (-1 %) | 6759 +- 6 (-5 %) | 6851 +- 5 (-7 %) | 365 | 928 / 2029 / 1634 |
| hobler f, eV | 7617 +- 14 (+14 %) | 7940 +- 17 (+12 %) | 8154 +- 33 (+11 %) | 1292 | 544 / 194 / 367 |
| hobler f, keV | 14876 +- 515 | 16734 +- 15 | 17766 +- 17 | 160119 | 21178 / 1074 / 10275 |
The statistical dose model at 1e13 gives the same depths as the perfect crystal (within 50 A).

DECISION (METRIC section 6): no candidate has all |z| < 3 (best: a,keV with |z| up to 16), and the
best candidate changes with the sensitivity row (a,keV nominal; f,eV with 0.5-1 deg divergence or
0.5 deg tilt). The data do not decide Q1-Q2. No preset was created; all defaults are unchanged.

What the comparison does establish:
- The default SRIM stopping ends the on-axis B 80 keV profile 19-24 % too shallow (z = -29 to
  -56), in every sensitivity row. Channel stopping below that of SRIM is needed; this is no longer
  a by-eye statement resting on 4 ions.
- "f, keV" (about twice too deep) and "a, eV" (indistinguishable from srim) are excluded as
  readings of the tables for boron. The data lie between "a, keV" and "f, eV".
- The measured edge is far more gradual than any simulated one: one decade over 700 A (SIMS)
  against 170-540 A. Broadening that the paper does not state (beam divergence, SIMS depth
  resolution, wafer miscut) dominates the misfit; this is why no choice is justified.
- Off-axis boron (Fig. 10a, B 15 keV 7/30, statistical dose model): srim is within 3 sigma at the
  first level for all three doses (1035 / 1040 / 1019 A against 1022 / 992 / 1015 A); both
  surviving Hobler readings are 7-9 % too shallow (z -3 to -9). Their random stopping
  (k_corr k_L sqrt(E), 18-25 % above SRIM for B, Gate 3) spoils the random part: by METRIC rule 3
  either would have been vetoed. The Hobler model as tabulated cannot replace SRIM stopping
  outright with these parameters as we read them.
- Arsenic 50 keV (Figs. 1a, 2a): every candidate is too shallow below about 1 % of the peak, also at
  7/30 (level k=4: 955 vs 1136 A; k=6: 1414 vs 2105 A for srim, 1e14). The As channeling tail is too
  short in this engine at any tilt; no stopping variant repairs it.
- Q3 (Wittmann or Hoessinger table for P, As): not decided; the sign of the difference between the
  tables changes from row to row and curve to curve.
- KADM against SIMS (new): implant_kadm profiles are much too shallow at high dose, off-axis and
  near-axis alike, while the statistical dose model fits boron: first-level depth B 15 keV 7/30
  8e15: KADM 687 +- 7 A, statistical model 1019 +- 6 A, SIMS 1015 +- 14 A; B 35 keV 8e15 1/0:
  1706 / 2141 / 2151 A; B 80 keV 8e15: 3325 / 3781 / 3946 A; As 50 keV 5e14: 441 / 610 / 653 A.
  At 5e14 (B 15 keV) KADM agrees (1012 +- 35 A). A profile shallower than the random one cannot
  come from dechanneling alone. Candidate cause, not verified: in this implementation
  interstitials are added as scattering atoms while vacancies remain lattice atoms (STATUS, known
  approximations), so the target density seen by later ions grows with dose.

Deviations from the prompt / METRIC, stated:
- Q4 not a variant (METRIC section 4). Fig. 5(a) excluded: its SIMS peak lies under the simulated
  histogram and was not digitised, so levels relative to C_max cannot be formed.
- C_max of Fig. 10(b) 1e13 is 10^17.40 (largest digitised point), not the 17.32 estimated in the
  METRIC table; the rule ("largest digitised point") was applied as written.
- KADM with 16 windows has too few ions for the deep levels at 1e14 (levels dropped, as METRIC 2c
  requires); KADM statements above use the levels that survive.
- NOT done: step 7 of the prompt as written (amorphisation against the RBS curves and thickness
  points): the RBS panels and Figs. 3, 6, 11 are not digitised. BF2 figures not used.

# VALIDATION - Phase 5b (why implant_kadm profiles were too shallow at high dose), 2026-11-14

Scripts and logs: validation/phase5b/ (diagnose.py, diagnose_before.log, diagnose_amsi.log,
kadm_vs_sims.py, kadm_vs_sims.log, gate_kadm_default.log, determinism.log).

Diagnosis (diagnose_before.log, model as first coded): interstitials are offered to the ions as
extra collision partners on top of the complete lattice, also inside amorphous cells, where nothing
recombines and their number grows without limit.
| Implant 7/30 | Dose | max interstitial conc. / atom density | collisions with defect atoms | mean depth (A) |
|---|---|---|---|---|
| B 15 keV | 5e14 | 0.11 | 2.8 % | 596 +- 7 |
| B 15 keV | 2e15 | 0.56 | 13.4 % | 539 +- 5 |
| B 15 keV | 8e15 | 1.84 | 37.3 % | 410 +- 2 |
| As 50 keV | 1e14 | 0.29 | 7.5 % | 354 +- 8 |
| As 50 keV | 5e14 | 0.95 | 22.2 % | 285 +- 2 |
The target seen by the ions became up to 1.8 times denser than silicon.

Source for the correction: Tian et al. 1998 sect. II-E, third dechanneling rule: "if an amorphous
region is encountered, the projectile is assumed to travel in amorphous silicon until it is out of
this region". New option implant_kadm(amorphous_is_si=True), OFF by default: interstitials lying in
an amorphous cell are not offered as partners (the cell's randomised lattice atoms are the amorphous
silicon). With it: defect-atom collisions 0.1-0.7 %, mean depth 612 / 608 / 603 A (B) and 397 / 390 A (As).

Checks (Gate 5b):
- Option off = previous results: gate_kadm and the determinism hashes are identical to the PC
  baselines (validation/pc_run) apart from run times; pytest 68 passed (new test
  test_kadm_amorphous_is_si).
- Against the SIMS curves, Phase 5a metric unchanged, default srim stopping (kadm_vs_sims.log, 32
  windows): of 24 levels available for both versions, |z| is smaller with the option in 21;
  median |z| 11.1 -> 3.9; median depth error -17 % -> -7 %. Examples (first level, A):
  B 15 keV 8e15 7/30: 687 -> 1019 +- 5 (SIMS 1015 +- 14); B 35 keV 8e15 1/0: 1706 -> 2049 (2151);
  B 80 keV 8e15 1/0: 3325 -> 3678 (3946); As 50 keV 5e14: 441 -> 606 (653).
- NOT repaired by the option:
  - near-axis boron at 8e15 below about 10 % of the peak is still 8-15 % too shallow (levels 3-5 of
    Fig. 9a), where the statistical dose model is within errors;
  - the amorphisation onset is unchanged and still too early: As amorphous at 5e13 (Tian about 1e14),
    P at 2e14 (about 3e14), B at 1e15 (about 7e15). The idea that the same defect explains the early
    onset is refuted;
  - the amorphous layer is now thicker than Tian's: As 50 keV 5e14: 750 +- 10 A (as first coded 600 +- 10;
    Tian 600 A simulated, 650 A measured). The earlier agreement at 5e14 came from two errors
    compensating (ions stopping too shallow, damage retained too readily).
  - the stored interstitial / vacancy counts inside amorphous cells still grow beyond the atom density
    (3.7 N at B 8e15); they no longer act on the ions, but per_cm3(6/7) is not a physical concentration
    there.
- Not done in this phase: digitising Tian's RBS panels and thickness figures (planned step 4).

# VALIDATION - Phase 5c (amorphisation measured as in Tian et al., against RBS), 2026-11-14

Data: RBS falling edges of Tian Fig. 2(b) (As 50 keV, 7/30, 1e14 and 5e14), digitised with
validation/phase5a/digitise.py (new: tick-based calibration for an axis that ends above its last
label; fragment size limit because the simulated curves are slanted solid lines there). Calibration
checks: depth 0.10 % of range, amorphisation 0.25 percentage points. Caveat: a dash lying on the
solid line cannot be told from it (they coincide within the line width there). The other RBS panels
(Figs. 1b, 4b, 9b) and the thickness figures (3, 6, 11) are configured but NOT digitised.
Script: validation/phase5c/rbs_compare.py, log rbs_compare.log (32 windows, 20 A bins).

Measure: Tian normalises the simulated interstitial profile to "the amorphous concentration" (value
not stated: both 10 % and 5 % of the atom density are reported) and takes the thickness where the
line through the steepest part of the edge reaches 100 %. Here: least-squares line through the edge
between 85 % and 25 % (this code's reading), the same for data and simulation.

| As 50 keV 7/30 | RBS | KADM as first coded: I/0.10N, I/0.05N, cells | KADM amorphous_is_si: I/0.10N, I/0.05N, cells |
|---|---|---|---|
| 2e13 | - | none (max 67 %), 262 +- 27, none | none (max 64 %), 245 +- 31, none |
| 5e13 | - | 341 +- 11, 448 +- 14, 134 +- 41 | 351 +- 10, 449 +- 21, 246 +- 18 |
| 1e14 | 338 +- 12 A | 432 +- 17, 504 +- 17, 330 +- 10 | 491 +- 17, 569 +- 18, 413 +- 12 |
| 2e14 | - | 483 +- 14, 536 +- 26, 428 +- 6 | 594 +- 12, 653 +- 16, 513 +- 7 |
| 5e14 | 562 +- 12 A | 536 +- 16, 589 +- 19, 469 +- 5 | 701 +- 11, 743 +- 46, 640 +- 4 |

What this shows:
- By Tian's own measure the RBS data have an amorphous layer of 338 A already at 1e14 and 562 A at
  5e14 (his text: 600 A simulated, 650 A by reflectometry at 5e14). The "threshold about 1e14" of the
  text is therefore a dose at which a layer of about 340 A exists, not the first appearance of
  amorphous material. Earlier statements here that KADM amorphises "3-7x too early" compared this
  code's first amorphous cells with that sentence: for arsenic the like-for-like gap is about a
  factor 2 in dose (KADM reaches 340-350 A at 5e13, RBS at 1e14).
- With the transport corrected (amorphous_is_si) the layer is too thick at both doses by every
  measure: +45 % / +25 % (I/0.10N), +22 % / +14 % (cells). As first coded, 5e14 agreed (536 vs 562)
  and 1e14 was +28 %: the too-shallow ion profiles hid part of the excess. Damage is retained too
  readily in this implementation; that is now the isolated defect of the damage model for arsenic.
- The result depends on the measure by 60-100 A (cells against normalised interstitials, 10 %
  against 5 %); the paper does not fix the normalisation.
- Only arsenic at two doses is compared; P and B are not (RBS panels not digitised).

# VALIDATION - Phase 5d (what could explain the too-thick arsenic amorphous layer), 2026-11-15

Scripts: validation/phase5d/retention_scan.py, normalisation_scan.py (+ logs). As 50 keV 7/30,
amorphous_is_si=True, 16 windows. Diagnosis only: nothing fitted, no default changed.

1. One setting changed at a time (thickness by I/0.10N; RBS 338 +- 12 A at 1e14, 562 +- 12 A at 5e14):
| Setting | 1e14 | 5e14 |
|---|---|---|
| baseline (Tian Table I) | 482 +- 15 | 689 +- 11 |
| Pa 0.26 / Pa 0 | 450 +- 15 / 383 +- 18 | 669 +- 15 / 638 +- 8 |
| r_c 0.20 a / 0.30 a | 456 +- 28 / 486 +- 32 | 705 +- 16 / 710 +- 17 |
| amorphisation cell 3a / 4a | 482 +- 12 / 481 +- 16 | 705 +- 7 / 715 +- 13 |
| flux 1e-5 / 1e-1 A/cm^2 | 498 +- 14 / 493 +- 18 | 703 +- 13 / 713 +- 9 |
| window 20a | 468 +- 17 | 706 +- 13 |
| 350 K | 508 +- 21 | 703 +- 7 |
Only Pa moves the layer, and not enough at 5e14 (638 A with Pa = 0). Collision radius, cell size,
flux (four decades), window size and temperature have no effect beyond the errors. The kinetic
choices of this implementation are therefore NOT the cause of the excess at 5e14.

2. The normalisation Tian does not state ("the amorphous concentration" = f x atom density):
| f | 0.05 | 0.10 | 0.20 | 0.30 | 0.50 | 1.00 |
|---|---|---|---|---|---|---|
| 1e14 (RBS 338) | 583 +- 27 | 482 +- 15 | 399 +- 14 | 322 +- 13 (z -0.9) | none | none |
| 5e14 (RBS 562) | 768 +- 13 | 689 +- 11 | 625 +- 15 | 592 +- 8 (z +2.1) | 531 +- 10 | 449 +- 4 |
The thickness moves by 250-300 A over the plausible range of f, more than the whole discrepancy.
With f near 0.3 both doses agree with RBS within about 2 sigma. This is NOT adopted (it would be a
calibration on two points), but it means: the Phase 5c statement "damage is retained too readily"
is not established. The data cannot separate an excess of damage from the unstated normalisation.
What stands: this code's own cell-fraction measure gives 409 +- 11 and 630 +- 11 A (z +4.4, +4.0).

# VALIDATION - Phase 5e (UT-MARLOWE's 1997 statistical damage model as an option), 2026-11-15

Code: implant_si(damage_model='tian1997', amorphous_at=...), OFF by default (crystal.py, block
"Statistical damage model of UT-MARLOWE 4.0"; source notes refs/TIAN1997_SISPAD_NOTES.md).
Default path: gate4 and the determinism hashes identical to validation/pc_run apart from run times;
pytest 69 passed (new: test_tian1997_damage_model, including the closed form of eq. 2).
Script and log: validation/phase5e/tian1997_vs_data.py, tian1997_vs_data.log. Nothing fitted.

(a) SIMS, Phase 5a metric unchanged, default srim stopping, 64,000 ions, 39 levels compared with both
dose models:
| | mcimpl (default) | tian1997, amorphous_at 0.90 / 0.95 / 0.99 |
|---|---|---|
| median abs(z) | 3.4 | 6.6 / 10.4 / 6.0 |
| levels within 3 sigma | 19 | 10 / 11 / 14 |
- Off-axis boron (B 15 keV 7/30, 5e14-8e15): both models within 3 sigma.
- Off-axis arsenic tails (50 keV 1e14): mcimpl too shallow (level 6: 1414 vs 2105 A), tian1997 too
  deep or right depending on amorphous_at (2294 / 2344 / 2096 A): the data are bracketed.
- Near-axis implants at high dose are far too deep with tian1997: As 50 keV 1e14 1/0 level 3:
  2887 vs 1271 A; P 80 keV 5e14 0/0 level 2: 4284 vs 2323 A; B 15 keV 8e15 1/0 level 2: 1869 vs 1347 A.
  Channeling survives the damage: below amorphisation the encounter probability is at most 0.1.
(b) As 50 keV 7/30 amorphous layer by Tian's measure (100 N/N_alpha, edge 85-25 % extrapolated),
scatter of 5 seeds: 1e14: 197 +- 6 A (RBS 338 +- 12); 5e14: 475 +- 10 A (RBS 562 +- 12); too thin at
both doses (KADM with amorphous_is_si: too thick). amorphous_at hardly changes this measure. At 5e13
the edge fit returns a negative thickness (the profile barely reaches 85 %): no layer.

Reading of the result:
- As mapped onto this code, the 1997 model does NOT improve on the default dose model; it is not
  adopted and stays off.
- The likely reason is the mapping, not shown to be the model: the paper's "defect encountering"
  puts an interstitial (dumbbell) in the ion's way, an extra scatterer inside the channel; this code
  instead randomises the position of the lattice partner with the same probability, which
  dechannels much less. gamma = 0.1 and f_rec were fitted with UT-MARLOWE's mechanism and transport
  (CALIBRATION, R5). Coding the encounter as an added atom needs a kernel change (not done).
- Also not coded: the paper's rule for large single-collision energies (B 80 keV rows marked *).

# VALIDATION - Phase 5f (channel stopping against the Cai et al. boron SIMS curves), 2026-11-15

Data: Cai et al., arXiv physics/9901056, Figs. 1-3, boron 1e13 cm^-2 at 15 / 35 / 80 keV, read from the
vector paths of the PDF (validation/phase5f/extract_cai.py; log-axis check 0.002 decades; point error =
half the line width: 8-14 A, 0.005-0.007 decades). Metric validation/phase5f/METRIC.md, committed
(86e6b28) before any comparison and unchanged. Script compare_cai.py, log compare_cai.log; 120 runs of
102,400 ions, implant_si(oxide 16 A, no damage, 300 K). Depth (A) where the profile falls to
C_max x 10^(-k/2); in brackets the difference from SIMS. "Fits" = every level within 10 %.

On axis, <100> 0/0 (DECISION), nominal row:
| | 15 keV: k = 1, 2, 3 | 35 keV: k = 1, 2, 3 | 80 keV: k = 1, 2 |
|---|---|---|---|
| SIMS | 2260, 2689, 2882 | 3949, 4280, 4533 | 6648, 7082 |
| srim (default) | -11 %, -19 %, -22 % | -11 %, -16 %, -19 % | -19 %, -22 % |
| hobler a, keV | -12 %, -14 %, -14 % | -2 %, -4 %, -6 % (fits) | -4 %, -6 % (fits) |
| hobler f, eV | -11 %, +4 %, +12 % | +15 %, +18 %, +18 % | +11 %, +10 % |
Off axis, 7/30 (VETO), nominal row:
| | 15 keV: k = 1-4 | 35 keV: k = 1-3 | 80 keV: k = 1-3 |
|---|---|---|---|
| SIMS | 1014, 1315, 1666, 2120 | 2066, 2456, 2991 | 3572, 4034, 4723 |
| srim (default) | +4 %, 0 %, -4 %, -11 % | -2 %, -4 %, -8 % (fits) | +2 %, -1 %, -7 % (fits) |
| hobler a, keV | -6 %, -9 %, -9 %, -14 % | -13 %, -15 %, -16 % | -9 %, -10 %, -13 % |
| hobler f, eV | -6 %, -7 %, -1 %, -5 % (fits) | -13 %, -13 %, -15 % | -8 %, -9 %, -12 % |
("a, eV" behaves like srim on axis and fails everywhere; "f, keV" is far too deep on axis.)

DECISION (METRIC section 4): no candidate fits all six curves; none is chosen; defaults unchanged.
The sensitivity rows (divergence 0.5 / 1.0 deg, tilt 0.5 deg) do not change this for any candidate.

What is established, now at three energies:
- Default SRIM stopping: right off axis (within 9 % except the deepest 15 keV level) and 11-22 % too
  shallow on axis at 15, 35 and 80 keV. The deficit grows towards the end of the profile.
- The Hobler model as tabulated cannot repair it: every reading that lengthens the channeled range
  makes the off-axis profiles 6-16 % too shallow, because its random stopping k_corr k_L sqrt(E) is
  18-25 % above SRIM's for boron (Gate 3). "a, keV" fits on axis at 35 and 80 keV but not at 15 keV.
- What the data ask for is SRIM's stopping for random motion together with less stopping in the
  channel: an impact-parameter (or electron-density) dependence normalised to the SRIM value. That is
  the construction of Crystal-TRIM (C_lambda = 1 with the ZBL stopping, C_el for the impact-parameter
  dependence; Posselt 2003) and of the Cai model; both formulas are in sources not yet read.
- Cross-check of the data: for B 80 keV on axis the Cai curve gives 6648 and 7082 A at levels 1 and 2,
  the Tian Fig. 10(b) curve 6660 and 7098 A (Phase 5a): 0.2 % apart, although one was read from vector
  paths and the other digitised from a scan. Both papers credit the same group for the SIMS data, so
  this checks the digitisation, not the measurement.
Reported only, <110> (beam along [110] of a (100) crystal, an emulation): srim -11 to -25 %; both
Hobler readings +24 to +83 % (far too deep). Either the emulation or the impact-parameter model fails
for this wide channel; not investigated.

# VALIDATION - Phase 5g step 1 (electron density of crystalline silicon), 2026-11-15

Purpose: the one missing ingredient of the local electron-density stopping model (Klein 1990, Cai 1999).
Sources say how it is built, not its numbers: Hartree-Fock-Slater free atoms (Herman and Skillman) on
the lattice sites, spherical inside a muffin-tin sphere, the rest spread uniformly between the spheres
(Ziegler, Handbook of Stopping Cross-Sections ..., and the SRIM textbook; silicon is not among the
elements for which the Moruzzi-Janak-Williams densities were used). So it is computed here and
checked against every published number that depends on it.

Solver (validation/phase5g/atom.py): self-consistent spherical atom, grid r = s^2, second-order finite
differences, analytic inner boundary. Validation against NIST, Atomic Reference Data for Electronic
Structure Calculations, silicon, LDA (VWN): E_tot -288.198815 (NIST -288.198397) at 16,000 points,
error falling by 4 per grid doubling (-7.1e-3, -1.8e-3, -4.2e-4 Ha); eigenvalues within 1.6e-4 Ha
(1s) and 3e-6 Ha (3s, 3p). Exact hydrogen-like test used to find and remove a boundary error.

Silicon density (validation/phase5g/silicon_density.py, log silicon_density.log; data/silicon_density):
| Atom model | Construction | I atom (eV) | electrons outside the sphere | background (e/A^3) | I solid (eV) |
|---|---|---|---|---|---|
| HFS, Latter tail | truncated atom | 112.0 | 1.931 | 0.1462 | 123.0 |
| HFS, Latter tail | superposition of neighbour tails | 112.0 | 1.577 | 0.1193 | 124.8 |
| HFS, no Latter | truncated / superposition | 114.4 | 1.853 / 1.528 | 0.1403 / 0.1157 | 123.4 / 125.1 |
| LDA (VWN) | truncated / superposition | 107.1 | 2.093 / 1.703 | 0.1584 / 0.1289 | 118.7 / 120.4 |
| published | | 111.4 (Ziegler Table 1) | 0.798 (Cai) | 0.119 (Cai) | 123.5 (Ziegler Table 1) |
Muffin-tin radius = half the nearest-neighbour distance, 1.1758 A (touching spheres); 40 neighbour
shells. I = mean ionisation potential in the local plasma approximation, lambda = 1.

Result: the Hartree-Fock-Slater atom with the Latter tail, with neighbour tails superposed, gives an
interstitial density of 0.1193 e/A^3: the value printed by Cai et al. (0.119) to three digits. Its
isolated-atom I is 112.0 eV against the handbook's 111.4 (0.5 %), and the solid I values bracket the
handbook's 123.5 (123.0 truncated, 124.8 superposed). This construction is adopted for the stopping
model: data/silicon_density/si_hfs_latter_superposition.csv.
Not reproduced: Cai's "0.798 electrons" outside the muffin-tin; here 1.577, almost exactly twice
(0.789 x 2). With 1.577 electrons the interstitial density is the published 0.119 e/A^3; with 0.798 it
would be 0.060. The printed density is therefore taken as the reliable number; the factor of two in
the electron count is unexplained (MISSING.md).

# VALIDATION - Phase 5g step 2 (local electron-density stopping against the Cai boron SIMS), 2026-11-15

Option stopping='density' (crystal.py, crystal_kernel.py; OFF by default). Metric
validation/phase5g/METRIC.md, committed (92f0878) before the comparison and unchanged: the Phase 5f
metric (data/cai1999, boron 1e13, 15 / 35 / 80 keV; DECISION = <100> on axis, VETO = 7/30; "fits" =
every level within 10 %). Script compare_density.py, log compare_density.log (+ json); 66 runs of 51,200
ions, implant_si(oxide 16 A, no damage, 300 K). Errors: 20 batches.

Mean / worst depth error over all levels (full table per level in the log):
| Candidate | on axis 15/35/80 keV fits | 7/30 fits | on axis mean, worst | off axis mean, worst |
|---|---|---|---|---|
| srim (default) | n n n | n Y Y | -16.8 %, -22.2 % | -3.1 %, -10.6 % |
| cai_G, mean r_s0 1.109 A, squared | n n n | n n n | +52.0 %, +67.2 % | +43.6 %, +65.7 % |
| cai_G, mean, linear | n n n | n n n | -45.1 %, -49.3 % | -31.2 %, -39.5 % |
| cai_G, local, squared | n n n | n n n | +52.3 %, +80.6 % | +21.1 %, +28.2 % |
| cai_G, local, linear | n n n | n n n | -41.0 %, -43.6 % | -35.8 %, -41.2 % |
| klein_F, mean, squared | n n n | n n n | +52.8 %, +65.6 % | +46.7 %, +70.5 % |
| klein_F, mean, linear | n n n | n n n | -45.9 %, -50.3 % | -29.9 %, -38.7 % |
| klein_F, local, squared | n n n | n n n | +53.2 %, +82.7 % | +30.6 %, +45.7 % |
| klein_F, local, linear | n n n | n n n | -41.5 %, -44.6 % | -32.6 %, -40.0 % |
| cai_G, srim-normalised (this code) | n n n | n Y Y | -11.3 %, -15.5 % | -2.9 %, -11.8 % |
| klein_F, srim-normalised (this code) | n n n | n Y Y | -14.9 %, -19.8 % | -3.1 %, -11.7 % |

DECISION (METRIC): no candidate fits all six curves; none is chosen; defaults unchanged. Sensitivity
rows were not needed (the rule runs them only for candidates that fit in the nominal row).

What is established:
- The eight printed combinations fail on and off axis alike, as random_stopping.log predicted: with
  the bracket squared (Cai) the boron stopping is about half of SRIM's and every profile is 15-80 %
  too deep; with the bracket linear (Klein eq. 2 as printed) it is about 1.7x SRIM's and every profile
  is 17-50 % too shallow. The error is in the effective charge of slow boron, not in the channel.
  (Phase 5h: Cai's own simulated curves are also 11-17 % too deep at 7/30, and our run of the same
  recipe is deeper than Cai's own by 28 % off axis: the replication is not exact either.)
- The SRIM-normalised variants keep the off-axis fits of the default (they have SRIM's random
  stopping by construction) and move the on-axis profiles deeper: cai_G by 4-7 points (15 keV level 2:
  -19.0 -> -14.4 %; 80 keV level 2: -22.2 -> -15.5 %), klein_F by 0-2 points. Not enough: the
  data need 11-22 %. The channel-centre stopping of these variants is 0.88 / 0.94 of SRIM's; the SIMS
  data ask for a much stronger reduction in the channel than the local proton stopping of this
  density gives when the charge state does not depend on position.
Default path unchanged: pytest 70 passed (validation/phase5g/pytest.log); determinism, gate3 and gate4
re-run (regress_*.log) are byte-identical to validation/pc_run/determinism.log and
validation/pc_run/errors/gate3.log, gate4.log.

# VALIDATION - Phase 5h (why the printed charge-state formulas give too little boron stopping), 2026-11-15

A diagnosis, no new model option and no kernel change. Scripts and logs in validation/phase5h.

1. The code does what the equations say (gamma_parts.py, log). Cai eqs. 3-11 by hand and by script
   for B 15 keV, r_s0 = 1.109 A: v = 0.234 au, v_F = 0.916, V_rel = 0.717, y_r = 0.245, q = 0.153,
   Lambda = 0.286 bohr, gamma = 0.264, (Z1 gamma)^2 = 1.74. SRIM-2013 (lunasrim) implies
   gamma^2 = S_B / (25 S_H) at equal velocity: gamma = 0.39-0.42 at 5-300 keV.
2. The SRIM textbook (pp. 3-28 to 3-34, read on the page images) has the same Brandt-Kitagawa
   formulas, with c = (V0/VF)^2 / 2 (0.596 for this v_F; Cai uses 0.5) and the empirical q of Eq. 3-41.
   With these, gamma = 0.25-0.36: no better. The book says why: SRIM's heavy-ion stopping comes from
   numerically fitted q AND Lambda (over 10,000 measurements; Lambda in four line segments with a
   per-ion amplitude factor); only the q fit is printed; the theory deviates for q < 0.5; the check
   of Fig. 3-21 covers ions from Ne to U (boron, Z = 5, is outside it). To give SRIM's gamma, Lambda
   would have to be 1.5-1.6x the Brandt-Kitagawa value at 5-80 keV (1.3x at 300 keV).
   So the printed formulas are not expected to give SRIM's boron stopping; it is not a coding error.
3. Cai et al.'s own simulated curves (thin lines of Figs. 1-3, read from the PDF vector paths like
   the SIMS in Phase 5f; data/cai1999/figN_sim_EkeV.csv; extract_cai_sim.py, cai_sim_levels.log),
   depth at the Phase 5f levels against SIMS:

| | 15 keV | 35 keV | 80 keV |
|---|---|---|---|
| on axis <100> | +8, +2, 0 % | +14, +8, +4 % | +4, 0 % |
| 7/30 | +13, +12, +14, +11 % | +11, +13, +7 % | +17, +15, +11 % |
| <110> (reported only) | -11, -8, +5 % | -4, +7, +10 % | -14, -6 % |

   Cai's model (UT-MARLOWE) is right on axis but 11-17 % too deep off axis: its random stopping is
   below SRIM's too. By the Phase 5f/5g rule (every level within 10 %) the published curves would not
   be chosen either.
4. Our run of the same recipe (cai_G, mean, squared) against Cai's own curves: +44 % on axis, +28 %
   off axis (mean depth); our stopping is lower than theirs. Not explained.
5. The electron count is not the reason (electron_count.py, log; a diagnostic, not an option). Cai's
   "0.798 electrons outside the muffin-tin" read as (B) a uniform background 0.060 e/A^3 or (C) a
   shell out to 0.35 a, with the sphere density raised to keep 14 electrons:

| density | random / SRIM, 15 / 35 / 80 keV | <100> axis / random |
|---|---|---|
| A this code (1.577 e outside, 0.1193 e/A^3) | 0.47 / 0.44 / 0.53 | 0.88 |
| B 0.798 e uniform | 0.41 / 0.39 / 0.46 | 0.79 |
| C 0.798 e in shells | 0.37 / 0.35 / 0.41 | 0.94 |

   Both readings lower the random stopping further. Reading B gives more channel contrast (0.79).

Conclusion: the effective charge of slow boron cannot be taken from any printed formula we hold;
SRIM's value is a fit whose screening-length part is not printed. A sourced option that has SRIM's
random stopping exists already (density_charge='srim'); what is missing is a sourced, stronger
channel contrast (or the Cai / UT-MARLOWE details that explain point 4).

# VALIDATION - Phase 5i (screen-oxide trends against Park et al., IEDM 1991), Gate 5i PASSED, 2026-11-15

Default code, no change. Metric validation/phase5i/METRIC.md, committed (c06e59e) before any run.
Script screen_oxide.py, log screen_oxide.log (+ json). B 1e14 cm^-2, implant_si defaults (damage on),
102,400 ions per case; depth D (A, from the top surface) where the concentration falls below 1e17 and
3e16 cm^-3; jackknife errors (20 groups). C = confirmed (> 2 sigma), T = tied, V = violated.

Nominal row, D at 1e17 cm^-3 (A):
| | bare | 10 nm | 20 nm | 40 nm |
|---|---|---|---|---|
| 80 keV 0/0 | 5618 +- 6 | 5485 +- 5 | 5421 +- 11 | 5272 +- 10 |
| 80 keV 7/30 | 4604 +- 21 | 4720 +- 32 | 4825 +- 34 | 4893 +- 23 |
| 35 keV 0/0 | 3693 +- 5 | | | 3109 +- 21 |
| 35 keV 7/30 | 2831 +- 12 | | | 3059 +- 20 |
35 keV into amorphous silicon (TRIM engine): 2465 +- 7.

| Test (paper's statement) | 1e17 | 3e16 |
|---|---|---|
| T1 80 keV 0/0: thicker oxide shallower | PASS (C C C) | PASS (C T C) |
| T2 80 keV 7/30: thicker oxide deeper (the "paradox") | PASS (C C T) | PASS (C C T) |
| T3 35 keV: 40 nm oxide removes the angle dependence | PASS (+49 A vs +862 A bare) | PASS (+79 vs +572) |
| T4 80 keV: 40 nm oxide does not remove it | PASS (+379 A vs +1014 A bare) | PASS (+269 vs +706) |
| T5 35 keV: residual channeling vs amorphous Si | PASS (+594 A) | PASS (+802 A) |

GATE 5i: PASSED. Sensitivity rows: native oxide 16 A on bare silicon - all pass; divergence 0.5 deg -
all pass except T4 at 3e16 (+199 A, needed 221 A).
Caveat: at 3e16 the bare 0/0 runs (35 and 80 keV) have only 6-14 ions beyond the level, fewer than
the 20 the metric assumed; their errors there are unreliable. The 1e17 level, where every run has
>= 37 ions beyond, passes on its own.
What this shows: the oxide hand-off and the crystal engine reproduce the qualitative screen-oxide
physics reported with UT-MARLOWE and SIMS: oxide scattering takes ions out of the <100> channel at
normal incidence and into it at 7/30; 40 nm randomises 35 keV boron but not 80 keV; randomised boron
still channels. Magnitudes are not tested (figures not digitised). By eye only, not a measurement:
the paper's 80 keV 0/0 bare profile reaches 1e17 near 0.75 um; ours at 0.56 um, the on-axis deficit
already known from Phases 5a and 5f.

# VALIDATION - Phase 5j (SRIM textbook heavy-ion recipe for boron; fitted screening length read), 2026-11-16

A diagnosis, no code change. Scripts and logs in validation/phase5j. Corrects Phase 5h, point 2:
the fitted screening length IS given, as curves (SRIM textbook Figs. 3-24 and 3-25), not as numbers.

1. Fig. 3-24 (scan, PDF page 123) read by pixel analysis (read_fig324.py): plot frame from the drawn
   lines, checked on the minor ticks (every 0.1, within 0.001). The first straight piece, read where
   no data symbols touch it (q = 0.03-0.08, 44 columns, rms 0.0004): Lambda Z1^(1/3) = 0.836 - 0.868 q
   for nitrogen (factor 1.04 printed); extended, it meets the separately fitted kink at q = 0.648,
   0.276. Generic curve (divided by 1.04): 0.803 - 0.830 q for q < 0.648. Brandt-Kitagawa Eq. 3-31
   gives 0.49 at q = 0.15; the fitted curve 0.68: about 1.4x, as Phase 5h said would be needed.
   The unit of Lambda is not printed; Bohr radii are taken (as in Eq. 3-31). The agreement at
   200-300 keV below supports that choice; it is not an independent check.
2. Fig. 3-25 (read_fig325.py): value axis from the right-frame ticks (every 0.25, one not drawn) and
   labels; Z axis from the ticks every 10. Check: nitrogen reads 1.039 (printed 1.04). Boron: 1.005.
3. The book's recipe (pp. 3-28 to 3-38; book_recipe.py) against SRIM-2013 (lunasrim), boron in Si,
   VF = 0.974 V0 (SRIM's value), f_B = 1.005, crossover to slow-ion scaling at V1 = VF / Z1^(2/3)
   (summary on p. 3-38, step 4: 30.3 keV for B-11) with S ~ V^0.75 below it:
| E (keV) | 5 | 15 | 30 | 35 | 50 | 80 | 100 | 150 | 200 | 300 |
|---|---|---|---|---|---|---|---|---|---|---|
| gamma (book) | 0.361 | 0.361 | 0.361 | 0.362 | 0.365 | 0.371 | 0.375 | 0.385 | 0.395 | 0.414 |
| S book / S SRIM-2013 | 1.05 | 0.91 | 0.77 | 0.75 | 0.75 | 0.80 | 0.85 | 0.95 | 1.00 | 1.02 |
   The book reproduces SRIM-2013 at 200-300 keV but is 20-25 % low at 30-80 keV. That is not a
   reading error: the two are different algorithms at these energies. SRIM-2013 (lunasrim
   stopping.py lines 121-134) takes heavy ions from scaled helium stopping and, below 2 keV/u (22 keV
   for B-11), scales it as E^0.5 (proportional to velocity); the book scales as V^0.75 below its
   crossover and uses Brandt-Kitagawa above it. (Earlier in this session the crossover was said to be
   about 94 keV; the script uses 30.3 keV from the p. 3-38 criterion; p. 3-37 lists three criteria.)
4. A position-dependent charge state does not help (book_recipe.py, last table): gamma with the
   local Fermi velocity of the channel background (0.1193 e/A^3, VF = 0.806) is 0.365-0.375 against
   0.361-0.371 with SRIM's VF; with Cai's 0.060 e/A^3 reading 0.38. The factor (V0/VF)^2 / 2 cancels
   the VF in the logarithm, so gamma barely moves (and moves up, not down, in the channel).
Conclusion: the charge-state route cannot supply the missing channel contrast. The book's gamma
(0.36) explains most of the gap between Cai's formulas (0.26) and SRIM (0.40), and would put random
stopping at about 0.75-0.8 of SRIM at 35-80 keV, similar to what Cai's own curves imply off axis
(Phase 5h, 11-17 % too deep). density_charge='srim' remains the option with SRIM's random stopping.
Also settled: the 1980 handbook in refs/ is Volume 5 (Ziegler, "Handbook of Stopping Cross-Sections
for Energetic Ions in All Elements", 200 keV/amu - 2 GeV/amu); it has no Brandt-Kitagawa treatment.
The ZBL 1985 book (Volume 1, "The Stopping and Range of Ions in Solids") is a different book.

# VALIDATION - Phase 5k (Hobler-Murthy channel stopping against the Cai boron SIMS), 2026-11-16

New options, OFF by default (crystal.py, crystal_kernel.py):
- K1 stopping='hobler', hobler_table='imsil': Hobler and Murthy, Proc. IIT 2000, eqs. 1-6, with IMSIL's
  boron defaults printed there (k/k_L = 1.5, c = 0.9, x_nl(1 eV) = 0.15, q = 0.11, f = 0.8). CALIBRATION
  of IMSIL, boron only. Coded with S_e = k sqrt(E); the Bethe-Bloch interpolation (Hoessinger eqs.
  3.135-3.137) changes S_e by 0.02 / 0.07 / 0.26 % at 15 / 35 / 80 keV; refused where it exceeds 1 %.
- K2 stopping='hobler_srim', hobler_table='imsil': the same local / non-local partition applied to the
  SRIM-2013 stopping. A construction of this code.
Metric validation/phase5k/METRIC.md (the Phase 5f rule, unchanged), committed with the code and
predisclosure.log (0a6e374) before any comparison. Script compare_hobler.py; logs compare_hobler.log
(nominal), compare_hobler_div0.5 / _div1.0 / _tilt0.5.log; 51,200 ions per run; implant_si(oxide 16 A,
no damage, 300 K). Depth error against SIMS per level (k = 1, 2, 3[, 4]); "fits" = all within 10 %.

Nominal row, on axis <100> (DECISION):
| | 15 keV | 35 keV | 80 keV |
|---|---|---|---|
| srim (default) | -11, -19, -22 % | -12, -16, -19 % | -19, -22 % |
| theses table "f, eV" | -13, +4, +12 % | +14, +18, +17 % | +11, +10 % |
| K1 imsil | -7.5, -6.7, -6.1 % (fits) | +5.5, +4.0, +0.7 % (fits) | +2.7, +0.1 % (fits) |
| K2 imsil on SRIM | -6.0, -2.1, -1.1 % (fits) | +9.2, +7.5, +5.1 % (fits) | +4.4, +1.3 % (fits) |
Nominal row, 7/30 (VETO):
| | 15 keV | 35 keV | 80 keV |
|---|---|---|---|
| srim (default) | +4, 0, -4, -11 % | -3, -5, -8 % (fits) | +1, -1, -7 % (fits) |
| theses table "f, eV" | -6, -7, -1, +1 % (fits) | -13, -13, -11 % | -8, -10, -12 % |
| K1 imsil | +1, -2, -2, -9 % (fits) | -5, -7, -9 % (fits) | +2, -1, -3 % (fits) |
| K2 imsil on SRIM | +3, 0, +2, -3 % (fits) | -3, -4, -8 % (fits) | +1, -1, -5 % (fits) |
Mean / worst: K1 on axis -0.9 / -7.5 %, off axis -3.3 / -8.9 %; K2 on axis +2.3 / +9.2 %, off axis
-1.7 / -7.8 %; srim on axis -17.5 / -22.2 %.

Sensitivity rows (fits on axis 15/35/80 | 7/30 15/35/80):
| row | srim | K1 | K2 |
|---|---|---|---|
| nominal | nnn / nYY | YYY / YYY | YYY / YYY |
| divergence 0.5 deg | nnn / nYY | nYY / YYY (15 keV level 1: -11.1 %) | YYY / YYY |
| tilt 0.5 deg (on axis) | nnn / nYY | nYY / YYY (15 keV level 1: -10.8 %) | YYY / YYY |
| divergence 1.0 deg | nnn / YYY | nnn / YYY | nYn / YYY |
(Park et al. 1991, UT Austin, state a divergence of "typically <= 0.5 deg" for their implanter; Cai et
al. do not state theirs.)
Clause 3 of the Phase 5f rule, level by level (clause3.py, log; reading: a level passes a row if it
is within 10 %, or if its excess over 10 % is not larger than srim's own shift between that row and
the nominal row at that level): K1 and K2 BOTH pass the 0.5-deg divergence row and the 0.5-deg tilt
row (K1's two misses, 1.1 and 0.8 points, are smaller than srim's shifts of 2.1 and 0.9), and BOTH
fail the 1.0-deg divergence row on axis. So the sensitivity rows do not separate them.

DECISION by the rule fixed beforehand: two candidates fit all six curves in the nominal row, so
NONE IS CHOSEN ("if several candidates satisfy 1, none is chosen"); defaults unchanged. What the
numbers say, with their scope: for boron at 1e13 cm^-2, 15-80 keV, along <100> and at 7/30, both
candidates fit every level of all six curves; there the 11-22 % on-axis deficit of the default
stopping (Phases 5a-5j) is gone and the off-axis profiles are not spoiled. K1 is the published IMSIL
boron calibration run in this code's crystal engine. K2 applies x_nl and f outside the stopping they
were fitted with (R5 restricts fitted parameters to their conditions), so K1 is the candidate for a
labelled boron preset; the choice is the user's. The <110> case below is NOT understood, so
compensating errors in the <100> agreement cannot be excluded yet.

Reported only, <110> (emulation on a (100) crystal, never verified): srim -11 to -25 %; K1 +32 to
+58 %; K2 +36 to +66 %; theses "f, eV" +39 to +80 % (report_110.log). Hobler and Murthy calibrated
their model on [110] data, yet it is far off here: not investigated; open (MISSING.md).
One independent check of the engine: the vibration amplitudes used here (0.0836 A at 300 K, 0.1261 A
at 723 K, Debye temperature 490 K) agree with those printed for IMSIL (0.083 and 0.125 A; Current,
Hobler et al., IIT 2018). The IMSIL numbers of ref. [55] and the boron point of Fig. 1 (k/k_L = 1.5)
were checked on the page images.
Default path unchanged: pytest 71 passed; determinism, gate3, gate4 and gate_kadm logs byte-identical to
validation/pc_run (validation/phase5k/regress_*.log; kadm_series.npz identical); gate_cascades identical
apart from run times. Unit test test_hobler_murthy_partition: with a
non-local fraction of 1 the new kernel mode equals the default path bit for bit.
Predisclosure (no SIMS): K1 random stopping / SRIM 1.07 / 0.96 / 1.01; <100> axis / random 0.70 /
0.72 / 0.75; the partition conserves the random stopping (K2 / srim mean depth 1.0065 +- 0.0067 with
randomised lattice positions).

After Phase 5k (2026-11-16): the user chose K1 as the recommended boron setting; it is available as
`preset='boron_imsil'` (crystal.PRESETS), identical bit for bit to stopping='hobler', hobler_table='imsil'
(test_preset_boron_imsil). Nothing is switched on by default; pytest 72 passed; gate3 and gate4 logs identical.

# VALIDATION - Phase 5l (diagnosis of the <110> case), 2026-11-16

No code change; scripts and logs in validation/phase5l. Cai et al. Fig. 2 (boron 1e13, <110>), our
emulated <110> runs of Phase 5k.
1. Shapes (shapes.py, log): it is not an artefact of the metric's levels. In the SIMS the deepest
   channelled ions end near 3300-3700 A (15 keV), 5500-6500 A (35 keV), 8500-9500 A (80 keV); K1 has a
   flat plateau of channelled ions to 4500-4700 A, 6500-7000 A and about 10,000 A (99 % depth 4660 /
   7074 / 10,394 A). The default srim stopping ends at 2600 / 4000 / 6000 A (too shallow, as on <100>).
   Cai's own simulation follows their SIMS.
2. Beam divergence does not remove the plateau (divergence_110.py, log; B 15 keV): 99 % depth 4659 /
   4611 / 4542 / 4344 A at 0 / 0.5 / 1.0 / 2.0 deg. Diagnostics, not models: doubled vibration
   amplitude 4005 A, doubled oxide 4395 A.
3. Stopping on the channel axis relative to random with the IMSIL boron set (axis_110.py, log; eq. 3
   summed over the real atom positions): <100> 0.68 / 0.70 / 0.73, <110> 0.53 / 0.57 / 0.60 at 15 / 35 /
   80 keV (nearest strings at 1.358 and 2.037 A).
Finding: with the IMSIL boron calibration this engine stops boron too weakly in the <110> channel
compared with Cai's SIMS (deepest ions about 30-40 % too deep at 15 keV), while <100> and 7/30 fit.
Cai's data show a smaller difference between the two channels than the model's local term gives.
Not decided which is at fault: Hobler and Murthy state the model was calibrated on [110] and [100]
data together (other measurements than Cai's; not held), and the alignment of Cai's (110) wafers is
not stated. (Phase 5n: for phosphorus this engine reproduces the [110] range of Herzog's SIMS with the
published parameters in the same emulation, which points away from the engine.) Needed: an independent <110> boron data set with stated alignment (Hobler et al.,
J. Appl. Phys. 77, 3697 (1995); Wilson's channelling profiles). The emulation itself differs from a
real (110) wafer only at the surface.

# VALIDATION - Phase 5m (phosphorus with the IMSIL set against the Cai phosphorus SIMS), 2026-11-16

New: phosphorus in hobler_table='imsil' (Herzog et al., ESSDERC 95: k = 1.3 k_L, f = 0.55, y_nl = 0.26
eV^-0.05, q = 0.05; CALIBRATION of IMSIL; OFF by default; no kernel change). Data: Cai et al., arXiv
physics/9901057, SIMS curves from the PDF vector paths (data/cai1999p; extract_cai_p.py), themselves
digitised by Cai from Wilson 1986 and Schreutelkamp 1991; divergence, oxide and temperature of the
experiments unknown. Metric validation/phase5m/METRIC.md, committed (68af992) with the code, the
curves and predisclosure.log before any comparison. compare_p.py, log compare_p.log (+ json); 51,200
ions per run, implant_si(oxide 16 A, no damage, 300 K); rows: divergence 0 / 0.5 / 1.0 deg.
Candidates: srim; P1 = stopping='hobler', table 'imsil'; P2 = stopping='hobler_srim', table 'imsil'.

Depth error per level (k = 1, 2, 3), 1e13 cm^-2 curves:
| curve | row | srim | P1 imsil | P2 imsil on SRIM |
|---|---|---|---|---|
| 15 keV on axis | 0 | -10, -12, -18 % | -14, -16, -14 % | -12, -14, -10 % |
| | 0.5 | -8, -13, -18 % | -13, -15, -14 % | -13, -14, -10 % |
| 50 keV on axis | 0 | -5, -18 % | -16, -6 % | -17, +3 % |
| | 0.5 | -10, -19 % | -20, -11 % | -20, -4 % |
| 100 keV on axis | 0 | +6, -17, -27 % | +24, +8, -1 % | +19, +21, +16 % |
| | 0.5 | 0, -19, -27 % | -2, -1, -5 % (fits) | +2, +8, +9 % (fits) |
| 100 keV 10/15 | 0 | +8, +5, +5 % (fits) | +1, -4, -1 % (fits) | +7, +5, +11 % |
| | 0.5 | +9, +6, +13 % | +1, -1, +3 % (fits) | +8, +6, +12 % |
At 1.0 deg every candidate is 10-35 % too shallow on axis.

RESULT by the rule fixed beforehand: NO candidate passes (none fits the three on-axis curves and the
off-axis curve in one row). P1 at 0.5 deg fits 100 keV on axis and off axis and misses 15 keV (-13 to
-15 %) and 50 keV (-20, -11 %). Nothing is recommended or preset for phosphorus.
What the numbers show, without changing that verdict:
- The deepest level, which the channel stopping controls, is far better with P1 than with the
  default: -14 / -6 / -1 % at 15 / 50 / 100 keV (row 0) against -18 / -18 / -27 %; reported 200 keV
  (3e13, no damage simulated): +1 % against -30 %.
- Off axis P1 is within 4 % at all levels (srim +5 to +8 %): its higher random stopping (1.13-1.26 x
  SRIM) does not hurt there.
- The misses are at the first level (the shoulder between the random peak and the channelled part),
  which is the level most sensitive to the unknown divergence and oxide, and at 15 keV, where all
  three candidates including srim are 10-18 % too shallow at every level: at 15 keV phosphorus is
  dominated by nuclear stopping, so that deficit is not an electronic-stopping matter (not
  investigated: oxide thickness, interatomic potential, the digitised SIMS).
- P2 is too deep on axis at 100 keV in row 0 (+16 to +21 %) and worse than P1 off axis.
Reported only (3e13 cm^-2, simulated without damage): first levels 40-80 % too deep on axis in row 0
for P1 / P2 (damage and dechanneling missing), deepest level within about 10 % for P1.
pytest 73 passed (validation/phase5m/pytest.log); kernel unchanged in this phase.

# VALIDATION - Phase 5n (phosphorus 25 keV against the Herzog et al. SIMS), 2026-11-16

No code change. Data: Herzog et al., ESSDERC 95, Fig. 1, lowest-dose SIMS curves of panels a (7 deg),
c ([100]) and d ([110], (110) wafer) digitised from the scan (digitise_herzog.py; axes from the tick
marks, residuals <= 0.0009 um and <= 0.007 decades; SIMS polyline separated from the paper's
simulation staircase by stroke direction; overlays inspected; data/herzog1995). The flat tops are not
digitised, so levels are absolute concentrations. Metric validation/phase5n/METRIC.md, committed
(2d49006) before any comparison. compare_herzog.py, log compare_herzog.log (+ json); 51,200 ions;
implant_si with the stated doses; rows for the two things the paper does not state (oxide, divergence).

Depth error at the levels (c: 3e17, 1e17; a: 3e17, 1e17, 3e16; d: 1e17, 3e16 cm^-3):
| row | candidate | c [100] | a 7 deg | d [110] (emulated) |
|---|---|---|---|---|
| oxide 0, damage on | srim | +15, -15 % | +4, -3, -14 % | -40, -44 % |
| | P1 imsil | +13, -2 % | +4, -1, -5 % (fits) | +5, +1 % (fits) |
| | P2 imsil on SRIM | +14, +3 % | +4, +4, -2 % (fits) | -28, +23 % |
| oxide 10 A, damage on | srim | -13, -25 % | -5, -8, -17 % | -42, -45 % |
| | P1 imsil | -15, -23 % | -7, -9, -12 % | -48, -2 % |
| | P2 imsil on SRIM | -14, -20 % | -4, -6, -7 % (fits) | -54, +9 % |
| oxide 20 A, damage on | P1 imsil | -30, -36 % | -13, -16, -16 % | -63, -26 % |
| oxide 10 A, div 0.5, damage on | P1 imsil | -17, -23 % | -8, -9, -11 % | -50, -3 % |
| oxide 10 A, no damage (reported) | P1 imsil | +14, -2 % | +8, +10, -2 % (fits) | +6, +1 % (fits) |

RESULT by the rule fixed beforehand: NO candidate passes (none fits panel c and panel a in one row).
P1 without oxide fits panel a and misses panel c at its upper level only (+13 %; the 1e17 level is
within 2 %); with 10 A oxide it is 15-23 % too shallow on panel c. The two rows bracket the data.
25 keV phosphorus turns out to be very sensitive to both unstated quantities in this engine: a
10 A oxide alone lowers the mean depth on axis by 29 %, the damage at 1.5e13 alone by 23 % (12,800-ion
check: 1324 A -> 943 A and -> 1017 A). No phosphorus preset.

The <110> diagnostic (stated beforehand: within 10 % at both levels = "reproduces"): P1 reproduces
panel d in the rows without oxide (+5 %, +1 %; also without damage +6 %, +1 %). The END of the
channelled plateau (3e16 level, 5961 A in the SIMS) is within 3 % in every row with 0 or 10 A oxide
(+0.7, -1.9, -3.2, +0.7 %); the 1e17 level fails with oxide because the plateau then sinks below
1e17, i.e. the fraction channelled is too small, not the range. The default srim stopping ends
40-45 % too shallow. So, for the data the model was calibrated on, this engine's <110> range with the
published parameters is right, in the same emulation that Phase 5l used. That moves the open boron
<110> question (K1 30-40 % deeper than Cai's SIMS) away from the engine and the emulation and
towards those boron data or the boron parameters; it does not settle it (different ion).

# VALIDATION - Phase 5o (independent boron check: Hobler et al., ESSDERC 90, <100> channeling), 2026-11-16

No code change. Data: Hobler et al., ESSDERC 90, Fig. 6: B into <100> Si, no tilt, 1e13 cm^-2, 150 /
100 / 45 / 17 keV (Vienna / Erlangen; incidence angle known to about 0.1 deg). Digitised: the falling
edge of the SIMS line behind the channeling peak (digitise_hobler90.py; overlays inspected; depth
axis within 0.009 um of the 0.1 um ticks; data/hobler1990). Metric validation/phase5o/METRIC.md,
committed (d4f6b75) before any comparison. compare_hobler90.py, log (+ json); 51,200 ions;
implant_si(no damage, 300 K); nominal row: oxide 20 A (the paper's own assumption).

SIMS edge depths (A) at concentration / dose = 1e4 and 1e3 cm^-1: 17 keV 3003 / 3393; 45 keV 5060 /
5538; 100 keV 8017 / 8707; 150 keV 9806 / 10,582.
Depth error at 1e4 / 1e3 cm^-1 (supplement.py: every candidate judged on its own ion count):
| row | candidate | 17 keV | 45 keV | 100 keV | 150 keV |
|---|---|---|---|---|---|
| oxide 20 A (nominal) | srim | -24, -27 % | -21, -25 % | -23, -27 % | -21, -25 % |
| | K1 preset 'boron_imsil' | -14, -12 % | -4, -5 % | -5, -8 % | -4, -6 % |
| | K2 imsil on SRIM | -11, -8 % | -2, -3 % | -4, -6 % | -2, -3 % |
| oxide 10 A | K1 preset | -9, -10 % | -1, -4 % | -3, -7 % | -2, -6 % |
| | K2 imsil on SRIM | -4, -5 % | +1, -1 % | -3, -5 % | 0, -2 % |
Other rows (1e4 level): tilt 0.1 deg changes nothing (K1 -14, -4, -5, -4 %); divergence 0.5 deg makes
everything shallower (K1 -16, -8, -10, -10 %).

RESULT by the rule fixed beforehand (both levels within 10 % at all four energies, nominal row): NO
candidate passes. Two reasons, to be kept apart:
- real: at 17 keV with the 20 A oxide K1 is 12-14 % too shallow (K2 8-11 %); with 10 A it is within
  10 %. The oxide of the samples was not measured (20 A is what the paper assumed in MARLOWE).
- an artefact of the rule as written: a level was used only if EVERY candidate had >= 20 ions beyond
  it, and the default srim profile ends so abruptly that it has 15-20 ions beyond the 1e3 level; the
  script therefore dropped that level at 17, 45 and 100 keV for all candidates and counted those
  energies as not fitting. The supplement above evaluates K1 / K2 on their own counts (24-53 ions).
What the numbers show: the default stopping is 21-27 % too shallow at every energy, on a second,
independent data set. The boron preset is within 8 % at 45, 100 and 150 keV (the last two beyond the
15-80 keV range of Phase 5k) and slightly too shallow at 17 keV, in the same direction as on Cai's
15 keV curve (-6 to -8 %, Phase 5k). The preset is unchanged.

# VALIDATION - Phase 5p (dose-dependent comparisons re-run with the boron preset), 2026-11-16

No code change. validation/phase5p/METRIC.md committed (d23936e) before the runs. Nothing is chosen.

A. Tian et al. 1998 boron SIMS (Phase 5a data and quantities; tian_reruns.py, log, json). RMS relative
depth error over the levels common to both stoppings, default srim -> preset 'boron_imsil':
| curve | statistical dose model | KADM (amorphous_is_si) |
|---|---|---|
| fig10b B 80 keV 1e13, 0/0 | 21.8 % -> 2.9 % BETTER | - |
| fig10a B 15 keV 5e14, 7/30 | 1.3 -> 1.5 % EQUAL | 0.7 -> 6.0 % WORSE |
| fig10a B 15 keV 2e15, 7/30 | 4.9 -> 2.2 % BETTER | 2.0 -> 0.2 % BETTER |
| fig10a B 15 keV 8e15, 7/30 | 2.6 -> 3.9 % WORSE | 3.3 -> 4.7 % WORSE |
| fig9a B 15 keV 8e15, 1/0 | 1.9 -> 2.3 % EQUAL | 13.6 -> 12.8 % EQUAL |
| fig9a B 35 keV 8e15, 1/0 | 1.6 -> 4.8 % WORSE (level 4: +9 %) | 11.1 -> 7.5 % BETTER |
| fig9a B 80 keV 8e15, 1/0 | 7.1 -> 3.1 % BETTER | 11.4 -> 7.5 % BETTER |
Mean depth error on the 8e15 near-axis curves (15 / 35 / 80 keV): statistical model -1 / -1 / -7 % with
srim, -1 / +2 / -1 % with the preset; KADM -13 / -10 / -11 % with srim, -13 / -7 / -7 % with the preset.
With the preset the deepest level becomes measurable (>= 20 ions) on all three fig9a curves and is
within 6 % for the statistical model (+0.1, +3.8, +5.6 %) and within 12 % for KADM (-12, -1, -3 %).
What this says about the damage models:
- The low-dose channel profile (fig10b, the same measurement as Cai's 80 keV curve) is repaired
  (22 % -> 3 %), as expected from Phase 5k.
- The statistical dose model stays within 5 % RMS on every boron curve with either stopping; at
  80 keV, 8e15 its earlier 7 % deficit was a channel-stopping deficit, not a damage-model one. At
  35 keV it now slightly overshoots one level.
- KADM remains 7-13 % too shallow on the 8e15 near-axis curves even with the preset. Less than half
  of its deficit at 35 and 80 keV was channel stopping; the rest, and all of it at 15 keV, is the
  damage model (too much dechanneling), so the Phase 5b-5d conclusion stands.
- Off axis at 15 keV (fig10a, one or two levels each) the changes are 1-5 points either way.

B. Screen-oxide tests of Phase 5i with the preset (park_preset.py, log; nominal row): T1, T2, T3, T5
PASS at both levels; T4 FAILS at both levels by its numerical criterion. T4 asks that at 80 keV
through 40 nm oxide the 0/0 - 7/30 depth difference be significant AND at least one third of the
bare difference. The difference through the oxide is still significant (+427 +- 132 A at 1e17;
+482 +- 159 A at 3e16), which is what the paper states; but the bare difference has grown from 1014 A
to 2454 A, because the preset deepens the bare on-axis profile most, so the one-third threshold (a
choice of this code in Phase 5i) is no longer met. The qualitative finding of the paper (not fully
randomised at 80 keV) is still reproduced; the threshold was tuned to nothing but is evidently
stopping dependent. Bare 80 keV 0/0 at 1e17: 7258 A with the preset (5618 A with srim); the paper's
figure shows about 0.75 um by eye.

# VALIDATION - Phase 5q (why KADM is too shallow for boron at high dose), 2026-11-16

A diagnosis; no code change, nothing fitted or chosen. Scripts and logs in validation/phase5q.
1. Stated in Tian et al. 1998 (p. 1235, read on the page image) and not used before: the implants of
   that study were done at "medium beam current (5-20 uA/cm^2)"; reported boron amorphisation doses
   range from 5e15 (50 uA/cm^2) to 8e16 cm^-2 (0.2 uA/cm^2), "largely due to the dose rate effect";
   their simulation amorphises boron at about 7e15 cm^-2. implant_kadm's default flux, 1e-3 A/cm^2,
   is the example of the paper's footnote 1 (printed "1 A/cm^2"; eq. 3 gives its 0.5 ms for 1 mA/cm^2).
2. The stated beam current hardly changes this implementation (onset_flux.log; B 15 keV, 1/0):
| flux | 1e15 | 3e15 | 7e15 |
|---|---|---|---|
| 1e-3 A/cm^2 (dt 0.54 ms) | amorphous fraction 0.62, layer 810 A | 0.99, 1020 A | 1.00, 1050 A |
| 2e-5 A/cm^2 (dt 27 ms) | 0.52, 720 A | 0.97, 960 A | 1.00, 1050 A |
   Boron is amorphous between 1e15 and 3e15 in both; the paper's model: about 7e15.
3. Retained fraction of the generated defect pairs (retention.py; low dose, cascades not overlapping):
   boron 0.39 (1e13), 0.29 (1e14), 0.52 (1e15, amorphous cells no longer recombine); phosphorus 0.60;
   arsenic 0.67. UT-MARLOWE's fitted survival factors of its 1997 statistical model: B 0.08, P 0.4,
   As 0.6 (CALIBRATION; relative to the Kinchin-Pease number). This implementation agrees for arsenic,
   is high for phosphorus and keeps 4-6 times too much for boron.
4. The too-shallow tails follow from the early amorphisation (amorph_switch.py: a diagnostic switch,
   not a model; Fig. 9(a) curves, preset stopping; mean depth error over the levels):
| amorphisation criterion | B 15 keV | B 35 keV | B 80 keV |
|---|---|---|---|
| 10 % of the atom density (the model) | -12.5 % (layer 1080 A) | -6.7 % (2070 A) | -6.9 % (3780 A) |
| 30 % | +12.9 % (900 A) | +12.4 % (1800 A) | +6.9 % (3360 A) |
| off | +26.9 % | +23.8 % | +12.3 % |
   The SIMS lies between "amorphous as early as this model" and "amorphous much later". No value is
   adopted (that would be a fit on three curves).
Conclusion: the dechanneling rules are not the problem. For boron this implementation of KADM retains
too many point defects, so the surface layer is amorphous after 1-3e15 instead of about 7e15, and
most of an 8e15 dose is implanted through an amorphous layer. The step the paper describes only in
one sentence is the suspect: the "quench" after each cascade, "taken into account only
approximately by recombining the close interstitial-vacancy pairs, as in Klein's model and
Jaraiz's model" (sect. II-A); how close, and how it differs from the later reaction radius
(0.8 a), is not stated. Its reference for the details is S. Tian's Ph.D. thesis (UT Austin, 1997).

# VALIDATION - Phase 5r (phosphorus dose dependence against Herzog et al.; IMSIL damage numbers), 2026-11-15

Code change: one new input, implant_si(rho_dechannel=...), the density rho_a of the de-channeling
rule (default None = 2e22 as before; pytest 74 passed; gate4 log identical to the Phase 5k regression
log except a timing). Data: Herzog et al., ESSDERC 95, Fig. 1 panels a and c, the two higher doses
digitised (digitise_herzog_doses.py; overlays inspected; in panel c the 1.5e14 and 1.5e15 SIMS lines
share one tail beyond 0.17 um, taken as one straight line, scatter 0.042 decades). METRIC.md committed
(33f3d12) before the runs; addendum (more dose steps, more ions) committed before the comparison.

Preconditions (predisclosure.log, steps800.log):
- The default of 50 dose steps is NOT converged for phosphorus at 1.5e15 on axis: ratio at the 1e18
  level, D1, 51,200 ions: 0.790 +- 0.013 (50 steps), 0.540 +- 0.018 (200), 0.510 +- 0.059 (400),
  0.512 +- 0.163 (800). 400 steps used; 204,800 ions per run.
  Earlier high-dose results of implant_si (Phases 5a, 5e, 5p: Tian curves up to 8e15) were run with
  50 steps and have NOT been re-checked for this (next step).
- De-channeling probability at the damage peak, 1.5e14: D0 0.29, D1 0.24, D2 0.10, D3 0.05; at 1.5e15:
  1, 1, 0.79, 0.39. Changing f_rec and N_sat alone (D0 -> D1) changes little; rho_a is the lever.

Candidates, all with the IMSIL phosphorus stopping: D0 = default (f_rec 1.0, N_sat 2e22, rho_a 2e22);
D1 = Herzog's f_rec 0.8, N_sat = N_Si with rho_a 2e22 (hybrid); D2 = same with rho_a = N_Si; D3 = same
with rho_a = 2 N_Si (this code's reading of "interstitials at random positions"). Quantity: depth of a
level divided by the depth of the 1e17 level of the lowest-dose curve of the same panel (SIMS and
simulation each with their own). Error of that ratio against the SIMS ratio, range over the levels
(compare_doses.log has every level with its jackknife error and the absolute depth errors):
| row | candidate | c [100] 1.5e14 | c [100] 1.5e15 | a 7 deg 1.2e14 | a 7 deg 1.2e15 |
|---|---|---|---|---|---|
| oxide 0 | D0 | -16 to -27 % | -9 to -24 % | -7 to -18 % | -7 to -25 % |
| | D1 | -16 to -24 % | -11 to -24 % | -9 to -15 % | -10 to -27 % |
| | D2 | -0 to -3 % (fits) | -0 to -18 % | -3 to -8 % (fits) | -15 to -20 % |
| | D3 | +6 to +21 % | -11 to +19 % | -6 to +5 % (fits) | -9 to -19 % |
| oxide 10 A | D0 | -11 to -26 % | -19 to +11 % | -12 to +1 % | -21 to +2 % |
| | D1 | -11 to -24 % | -18 to +8 % | -12 to -1 % | -18 to -1 % |
| | D2 | -4 to -10 % (fits) | -11 to +2 % | -4 to +1 % (fits) | -7 to -14 % |
| | D3 | +6 to +10 % (fits) | -4 to +12 % | +1 to +10 % (fits) | -3 to -9 % (fits) |

RESULT by the rule fixed beforehand (every ratio within 10 % on panel c AND panel a, same row): NO
candidate passes. Nearest: D3 with 10 A oxide, which fits panel a at both doses and panel c at
1.5e14, and misses two of the five panel-c levels at 1.5e15 by +11.6 and +11.7 % (the common tail,
1e18 and 3e17); its absolute depths are within 9 % of the SIMS at all eight panel-c levels and within
14 % on panel a. Nothing is adopted.
What the numbers show:
- With this code's rule and rho_a = 2e22 (D0, D1) the tail collapses too early: 15-27 % too shallow at
  the levels of the channeling tail at both higher doses, with or without oxide, for the two
  (f_rec, N_sat) sets tested. For phosphorus on axis the default dose model, run here with the IMSIL
  stopping (not the default srim stopping), de-channels too strongly.
- Herzog's f_rec and N_sat only work together with a weaker de-channeling rule (rho_a of N_Si to
  2 N_Si), i.e. they belong to IMSIL's mechanism, as expected. The data lie between D2 and D3.
- The near-surface levels at 1.5e15 (3e19, 1e19) are 9-18 % too shallow in ratio for D2 / D3 without
  oxide, because their lowest-dose reference is 8-11 % too deep there (the Phase 5n baseline problem);
  in absolute depth they are within 0-11 %.
- This is the phosphorus counterpart of the Phase 5e / 5q finding: the unstated part is how defects
  act on the ion (random partner against added interstitial), not the defect count.

How firm the nearest miss is (checked after the comparison; steps800_204800.log; the formal result stands):
D3 with 10 A oxide fails on two panel-c ratios at 1.5e15 (1e18: +11.6 %, 3e17: +11.7 %; limit 10 %).
- Statistics: 0.762 +- 0.013 and 1.043 +- 0.049, i.e. +11.6 +- 1.9 % and +11.7 +- 5.2 %.
- Dose steps, 800 instead of 400 at 204,800 ions: 1e18 0.762 +- 0.024 (+11.6 %), 3e17 0.983 +- 0.011
  (+5.3 %); the other three levels within 4 %. D2: 3e18 -13.5 % (400 steps: -11.3 %), 1e18 -7.7 %.
- Digitising: both levels come from the common tail of panel c. The separately traced 1.5e15 line
  lies 0.06-0.13 decades ABOVE that straight line where it ends (0.142-0.169 um), the 1.5e14 line
  0.01-0.05 decades below; 0.085 decades are about 110 A, i.e. 6 % at the 1e18 level, in the direction
  that makes the D3 miss smaller.
So the +12 % is inside the combined uncertainty of the data and the run; "no candidate passes" is the
result of the rule, and "D3 with 10 A oxide is not distinguishable from a fit" is the fair reading.
Erratum to the METRIC.md addendum: "400 and 800 steps agree within 2 % at every level that has enough
ions" is not true for D3 at 3e18 with 51,200 ions (0.620 +- 0.055 against 0.531 +- 0.180; a plateau
shoulder where the deepest crossing jumps); with 204,800 ions that level agrees (0.530 against 0.520).

# VALIDATION - Phase 5s (dose-step convergence of the earlier implant_si results), 2026-11-15

A numerical check; no code change apart from a note in the implant_si docstring; nothing chosen, no
default changed. validation/phase5s/METRIC.md committed (b0ca533) before the runs. steps.py (log,
json), spot.py (log); 64,000 ions as in Phases 5a / 5p; the 50-step runs are the cached ones;
chunk does not change results (chunk_check.log, bit for bit).

Result: implant_si's default of 50 dose steps was enough for every off-axis (7/30) curve and for
every low-dose run, and NOT enough for the high-dose curves implanted near a channel (tilt 1/0 or
0/0): there the deep levels come out 5-18 % too deep with 50 steps (the first steps see too little
damage). 200 and 400 steps agree on every curve by the rule (3 % or 2 sigma); on four curves only
through the 2-sigma clause (As 1/0: 6.9 % at a level with +-141 A; preset fig9a: 3-4 %). For those
four, 800 steps were added afterwards (steps800.py, an addition beyond METRIC.md): the means and RMS
values hold (table below); single deep levels move by a few per cent from one step number to the
next, because the deepest crossing sits on few ions. The means and RMS values are the stable numbers.
| curve | 200 steps (RMS, mean) | 400 steps | 800 steps |
|---|---|---|---|
| As 50 keV 1e14 1/0, srim | 32.0, -31.8 % | 32.4, -32.2 % | 32.5, -32.4 % |
| fig9a B 15 keV, preset | 4.3, -4.1 % | 3.3, -3.0 % | 4.8, -4.6 % |
| fig9a B 35 keV, preset | 1.9, +0.2 % | 2.9, +0.1 % | 1.7, -1.5 % |
| fig9a B 80 keV, preset | 3.5, -3.2 % | 3.8, -3.3 % | 3.6, -3.4 % |

RMS depth error against the Tian 1998 SIMS (Phase 5a / 5p quantities), 50 steps -> 400 steps:
| curve | default srim | preset 'boron_imsil' | by the pre-set rule |
|---|---|---|---|
| fig10b B 80 keV 1e13, 0/0 | 21.8 -> 21.7 % | 2.9 -> 2.9 % | converged at 50 |
| fig10a B 15 keV 5e14 / 2e15 / 8e15, 7/30 | 1.3 -> 1.4, 4.9 -> 4.3, 2.6 -> 2.0 % | 1.5 -> 2.7, 2.2 -> 1.6, 3.9 -> 5.0 % | converged at 50 |
| fig9a B 15 keV 8e15, 1/0 | 1.9 -> 7.3 % | 2.0 -> 3.3 % | NOT converged (both) |
| fig9a B 35 keV 8e15, 1/0 | 1.6 -> 4.2 % | 4.6 -> 2.9 % | srim "converged" only by the 2-sigma clause (one level -7 %); preset NOT |
| fig9a B 80 keV 8e15, 1/0 | 7.1 -> 8.2 % | 3.7 -> 3.8 % | "converged" by the 2-sigma clause (deepest levels -3 / -9 %) |
| As 50 keV 1e14, 7/30 (fig1a, fig2a) and 5e14 (fig2a) | 25.1 -> 25.4, 18.3 -> 18.4, 9.5 -> 9.7 % | - | converged at 50 |
| As 50 keV 1e14, 1/0 (fig1a) | 22.6 -> 32.4 % | - | NOT converged (levels -4, -18, -15 %) |
| P 80 keV 5e14, 7/30 (fig4a) | 4.8 -> 6.2 % | - | converged at 50 |
| P 80 keV 5e14, 0/0 (fig4a) | 10.2 -> 8.2 % | - | NOT converged (deepest level +14 % -> -7 %) |
Spot checks, 400 against 50 steps: B 80 keV 1e14 bare 0/0 (Park case): 0.0 / -0.1 %; B 15 keV 1e13 0/0
with the preset: 0.0 %. Phosphorus 25 keV, 1.5e13, [100] (Phase 5r predisclosure.log): depth of the
1e17 level 2740 / 2726 / 2730 A (D1) and 3002 / 2998 / 2996 A (D3) with 50 / 200 / 400 steps. On this
evidence the 1e13-1.5e13 comparisons (Phases 5f-5o) and the screen-oxide tests are not affected
(not every one of those runs was repeated).

Earlier statements that change (the earlier sections are left as written; this is the correction):
- Phase 5p, "the statistical dose model stays within 5 % RMS on every boron curve with either
  stopping": true with the preset (1.6-5.0 %), NOT with the default srim stopping, where the 8e15
  near-axis curves are 4.2-8.2 % RMS (mean -3.6 to -7.9 %): the channel-stopping deficit shows at all
  three energies, not only at 80 keV.
- Phase 5p, mean depth error of the statistical model on the 8e15 near-axis curves (15 / 35 / 80
  keV): srim -1 / -1 / -7 % becomes -6 / -4 / -8 % (400 steps); preset -1 / +2 / -1 % becomes -3 to
  -5 / 0 to -2 / -3 % (200-800 steps). Single levels are not stable enough to quote one number: the
  deepest measurable level with the preset, +0.1 / +3.8 / +5.6 % at 50 steps, is -6 to -2 / +1 to +3 /
  -1 to -3 % over 200-800 steps (15 keV at 400 steps: 2376 +- 219 A); the "+9 % at one level" of the
  35 keV curve is +1.4 / +5.4 / -1.3 % at 200 / 400 / 800 steps.
- Phase 5a consistency rows: As 50 keV 1e14 at 1/0 is 32 % too shallow in RMS (not 23 %); P 80 keV
  5e14 at 0/0 no longer overshoots at its deepest level (+14 % becomes -8 +- 23 % / -6.5 +- 9 % at
  200 / 400 steps).
- NOT changed: Gate 5a (decision curve at 1e13 and the 7/30 veto curves are converged); the KADM
  results (no dose steps of this kind); the conclusion of Phases 5p / 5q that the statistical model
  fits the boron curves and KADM is 7-13 % too shallow (with the preset the statistical model is
  now -3 to -5 / 0 to -2 / -3 % in the mean, KADM -13 / -7 / -7 %).
- Phase 5e (damage_model 'tian1997', "near-axis high-dose profiles far too deep") was run with 50
  steps and is NOT re-checked; more steps would make those profiles shallower, so that verdict is open.

# VALIDATION - default number of dose steps raised from 50 to 400 (the user's decision, 2026-11-15)

implant_si(n_batches=400) is now the default (was 50; reason: Phases 5r / 5s). A deliberate change of
default results, the only one: implant_si with damage on. Not touched: kernels, simulate_si,
implant_kadm, the amorphous engine; with damage=False implant_si is independent of the step number
(gate4 check 1: identical arrays). n_ions must now be a multiple of n_batches (before: of n_batches x
chunk); chunk is reduced automatically to divide the ions per step and does not change results
(unit test test_default_dose_steps; chunk_check.log).
- pytest: 75 passed.
- gate4 PASSED with the new default; old log validation/phase5r/regress_gate4.log, new reference
  validation/phase5s/gate4_default400.log. The changed numbers are within about one combined sigma (largest:
  the 1e13 row, 1.2 sigma) (As 50 keV 7/30,
  99 % depth, 50 -> 400 steps: 1267 +- 38 -> 1302 +- 38 A at 1e12, 1077 +- 36 -> 1146 +- 44 at 1e13,
  804 +- 9 -> 798 +- 11 at 5e14, 789 +- 13 -> 777 +- 6 at 2e15; amorphous layers the same except
  P 80 keV 5e14: 1360 -> 1440 A; B 15 keV 8e15: 1229 +- 20 -> 1214 +- 17 A). Low-dose rows change
  although nothing has to converge there: the kernel draws the de-channeling random number only
  where the damage probability is above zero (crystal_kernel: `pdv > 0.0 and rnd(rs) < pdv`), so an
  ion that used to fall into the damage-free first step (2 % of the dose) now has a shifted random
  sequence; same statistics, other sample (the 1e8 check: KS p 0.670 -> 0.758, damage nil).
- The scripts of the earlier phases (pc_run error checks, phases 5a-5p) are pinned to the 50 steps
  they were run with (one line each: functools.partial(C.implant_si, n_batches=50)), so their logs
  stay reproducible: phase5p tian_reruns.py and phase5n compare_herzog.py re-run from their caches
  give identical logs. Their statements are corrected in the Phase 5s section above, not rewritten.
- To reproduce any old default result: pass n_batches=50. Checked through the new code
  (validation/phase5s/pin_check.log): the pinned call of phase5a compare.py reproduces the cached
  Phase 5a run (B 15 keV, 5e14, 7/30, 64,000 ions) with identical stopped depths.
- Speed: the automatic chunk gives a step about 16 chunks for the threads (As 5e14, 6400 ions, 400
  steps: 2.2 s with one chunk per step, 0.4 s with chunk 1).

# VALIDATION - Phase 5t (the Phase 5e test of damage_model='tian1997' with 400 dose steps), 2026-11-15

No code change. validation/phase5t/METRIC.md committed (e83369c) before the runs; tian1997_steps.py
(log, json); 13 Tian 1998 curves, default srim stopping, 64,000 ions, amorphous_at 0.90 / 0.95 / 0.99.
The 50-step re-run reproduces the Phase 5e log (median |z| 6.6 / 10.4 / 6.0 against 3.4).
| dose steps | quantity | default dose model | tian1997 at 0.90 | at 0.95 | at 0.99 |
|---|---|---|---|---|---|
| 50 | median abs z over 39 levels | 3.4 | 6.6 | 10.4 | 6.0 |
| 50 | levels with abs z < 3 | 19 | 10 | 11 | 14 |
| 50 | near-axis curves, mean depth error (18 levels) | -4.8 % | +38.3 % | +38.3 % | +38.3 % |
| 400 | median abs z over 40 levels | 2.9 | 6.0 | 7.5 | 5.8 |
| 400 | levels with abs z < 3 | 21 | 14 | 9 | 14 |
| 400 | near-axis curves, mean depth error (19 levels) | -10.3 % | +37.2 % | +37.2 % | +37.2 % |
STATEMENT by the rule fixed beforehand (400 steps): 'tian1997', as mapped onto this code, is WORSE than
the default dose model. The Phase 5e verdict stands; the number of dose steps was not the reason.
- Near axis (As 1e14 at 1/0, P 5e14 at 0/0, B 8e15 at 1/0) its profiles stay 37 % too deep on
  average, hardly different from 50 steps (38 %), and converged (400 against 800 steps at 0.95:
  every level within 0.8 %). Too little de-channeling: with gamma = 0.1 the probability of meeting a
  defect stays at or below 10 % until a bin is amorphous.
- Off axis (7/30) it is mixed as before: better than the default on some deep arsenic levels, too
  deep on phosphorus.
- Arsenic amorphous layer against the RBS edges, 400 steps: 197-203 +- 5 A at 1e14 (RBS 338 +- 12) and
  466-481 +- 9 A at 5e14 (RBS 562 +- 12): too thin, unchanged from 50 steps.
The suspect named in Phase 5e remains: this code randomises the collision partner where the paper
adds an interstitial (a kernel change, next step (b) in CONTINUE.md).

# VALIDATION - Phase 5u (defects as added random interstitials; phosphorus dose dependence), 2026-11-15

Code change (kernel): implant_si(dechanneling='interstitial', vacancy_sites='keep' | 'remove'), OFF by
default. The stable interstitials of the dose model are added collision partners at random positions
(Herzog et al. 1995: "Interstitials are located at random positions in the lattice"); no density
rho_a is needed. vacancy_sites is a required input (not stated in the paper). METRIC.md committed
(023223a) with the code before any comparison with data.

Default path (new mode off; validation/phase5u/regress.sh): pytest 77 passed; determinism, gate3,
gate_cascades, gate_kadm identical to the Phase 5k regression logs and gate4 identical to
validation/phase5s/gate4_default400.log (only timings differ). Those gates use the default stopping;
the stopping of this comparison was checked separately (stopping_regress.log): a Phase 5r run with the
IMSIL stopping and damage (panel c, 1.5e15, D3, 10 A oxide, 204,800 ions) repeated through the new
kernel gives identical stopped depths.
Correction before the merge: in the first version added atoms could lie above the surface on the
first flight (encounter rate 1.004-1.008 of the expected one); such atoms are now rejected (rate
1.000-1.001), and limits, steps and the comparison below were re-run with the corrected kernel.
Checks without data (limits.py, 12,800 ions): no damage in the new mode = default path, ion for ion;
fully damaged (N_I = N_Si at random, no lattice) against the existing "every partner at random" limit,
mean depth: +0.3 +- 0.5 % (As 50 keV), +0.8 +- 0.6 % (P 25 keV), +0.1 +- 0.5 % (B 15 keV) with the
default stopping; +1.6 +- 0.6 % (P, IMSIL stopping) and +0.3 +- 0.5 % (B, preset). The two limits are
not the same procedure (a Poisson number of random atoms against one random atom per lattice
partner), so a difference of 1-2 % is not an error.
Precondition (steps.log): 400 against 800 dose steps agree for I1 and I2 (levels within 1.3 %; the
3e17 level of I1 within its error of 11 %).

Comparison = Phase 5r unchanged (Herzog Fig. 1 a, c; ratio of each level depth to the own lowest-dose
1e17 depth; 10 %; 204,800 ions; 400 steps; IMSIL phosphorus stopping; f_rec 0.8, N_sat = N_Si).
I1 = lattice kept, I2 = vacant sites removed. D3 (Phase 5r: old rule with rho_a = 2 N_Si) for
comparison. Error of the ratio against the SIMS ratio, range over the levels, and the number of the
18 ratios outside 10 % (compare_inter.log has every level with its error and the absolute errors):
| row | candidate | c [100] 1.5e14 | c [100] 1.5e15 | a 7 deg 1.2e14 | a 7 deg 1.2e15 | outside 10 % |
|---|---|---|---|---|---|---|
| oxide 0 | I1 | +5 to +23 % | -19 to +15 % | -4 to +9 % (fits) | -31 to -8 % | 9 |
| | I2 | +4 to +19 % | -11 to +14 % | -6 to +6 % (fits) | -17 to -8 % | 9 |
| | D3 | +6 to +21 % | -11 to +19 % | -6 to +5 % (fits) | -19 to -9 % | 9 |
| oxide 10 A | I1 | +7 to +12 % | -14 to +14 % | 0 to +11 % | -26 to -4 % | 8 |
| | I2 | +6 to +9 % (fits) | -2 to +13 % | +1 to +9 % (fits) | -10.0 to -5 % | 3 |
| | D3 | +6 to +10 % (fits) | -4 to +12 % | +1 to +10 % (fits) | -9 to -3 % (fits) | 2 |

RESULT by the rule fixed beforehand: NO candidate passes. Nothing is adopted.
What the numbers show (all of it for phosphorus at 25 keV with the IMSIL stopping, on the one data
set on which f_rec and N_sat were calibrated by its authors):
- I2 with 10 A oxide comes about as close as D3 did, WITHOUT the free density rho_a: 15 of its 18
  ratios are within 10 %; the three misses are +12.5 +- 1.7 % and +12.8 +- 9.6 % at the two
  common-tail levels of panel c at 1.5e15 (the same two levels D3 misses; the digitised common tail
  may be up to 6 % too shallow for that dose, Phase 5r) and -10.0 +- 0.5 % at the 1e19 level of panel a
  at 1.2e15 (at the limit). Its absolute depths are within 8.5 % of the SIMS on panel c and within
  14.3 % on panel a (largest at 1.2e14).
- I1 (lattice kept) is too shallow near the surface at the highest dose (3e19 level: -14 to -31 %):
  with N_I approaching N_Si on top of a complete lattice the target is up to twice as dense. Removing
  the vacated sites (I2) repairs that. Of the two readings, the one that conserves the atom density
  is the one these data favour.
- Phase 5r's finding is reproduced with a mechanism instead of a chosen density: for this case the
  default rule (rho_a = 2e22) de-channels too strongly (Phase 5r: D0 15-27 % too shallow in the
  tail), and random interstitials at the density the damage model itself gives are about right.
Not tested here: boron and arsenic with this mode (their IMSIL damage numbers: f_rec 0.3 / 2, held
only from the MeV papers; boron N_sat 4e21), the Tian curves, and the amorphous-layer thickness
(the mode has no amorphisation criterion).

# VALIDATION - Phase 5v (the added-interstitial mode on the Tian 1998 SIMS curves), 2026-11-15

No code change. validation/phase5v/METRIC.md committed before the runs; tian_inter.py (log, json);
13 curves, Phase 5a quantities, 64,000 ions, 400 dose steps. REF = default de-channeling rule; J1 =
interstitial mode (vacant sites removed) with this code's default f_rec / N_sat; J2 = the same with
the IMSIL numbers held (P 0.8, N_Si: 25 keV calibration; B 0.3 and As 2: from MeV papers; As N_sat
not held). Stopping per species the same for all models: boron preset, phosphorus IMSIL set,
arsenic srim. Nothing is adopted.

RMS depth error against the SIMS and the verdict fixed beforehand (1 point):
| curve | REF | J1 | J2 |
|---|---|---|---|
| B 80 keV 1e13, 0/0 | 2.9 % | 3.0 % EQUAL | 3.0 % EQUAL |
| B 15 keV 5e14 / 2e15, 7/30 | 2.7, 1.6 % | 2.8, 1.0 % EQUAL | 2.7, 1.7 % EQUAL |
| B 15 keV 8e15, 7/30 | 5.0 % | 0.5 % BETTER | 0.9 % BETTER |
| As 50 keV 1e14, 7/30 (fig1a, fig2a) | 25.4, 18.4 % | 4.2, 3.5 % BETTER | 4.4, 3.7 % BETTER |
| As 50 keV 5e14, 7/30 | 9.7 % | 8.5 % BETTER | 9.1 % EQUAL |
| P 80 keV 5e14, 7/30 | 9.7 % | 1.9 % BETTER | 2.4 % BETTER |
| As 50 keV 1e14, 1/0 | 32.4 % (mean -32 %) | 20.9 % BETTER (mean +19 %) | 22.2 % BETTER (mean +21 %) |
| P 80 keV 5e14, 0/0 | 12.0 % (-11 %) | 35.0 % WORSE (+32 %) | 39.8 % WORSE (+37 %) |
| B 15 keV 8e15, 1/0 | 3.3 % (-3 %) | 27.2 % WORSE (+25 %) | 16.6 % WORSE (+15 %) |
| B 35 keV 8e15, 1/0 | 3.2 % (0 %) | 24.4 % WORSE (+24 %) | 16.7 % WORSE (+17 %) |
| B 80 keV 8e15, 1/0 | 4.2 % (-4 %) | 14.8 % WORSE (+14 %) | 9.9 % WORSE (+9 %) |
Counts (BETTER / EQUAL / WORSE): boron J1 1 / 3 / 3, J2 1 / 3 / 3; phosphorus 1 / 0 / 1 both; arsenic J1
4 / 0 / 0, J2 3 / 1 / 0.
Convergence (J2, near-axis curves, 400 against 800 steps): three curves agree; on the 35 and 80 keV
boron curves the deepest level is 4.9 % shallower at 800 steps (outside the criterion). 1600 steps
added (weak_rule.log): mean depth error at 400 / 800 / 1600 steps +16.6 / +14.9 / +15.8 % (35 keV) and
+9.4 / +8.2 / +7.9 % (80 keV); the deepest level scatters by a few per cent, the means by about 1 point.

What the numbers show:
- Off axis (7/30) the interstitial mode (and equally the weak old rule W, below) is as good as or
  better than the default rule on every curve, and much better for arsenic at 1e14 (25 / 18 % -> 4 %), phosphorus at 5e14 (10 % -> 2 %)
  and boron at 8e15 (5 % -> 0.5 %). With arsenic this is with the plain srim stopping: the default
  rule's large off-axis deficit there was a de-channeling effect, not (only) a stopping deficit.
- Near a channel at high dose (1/0, 0/0) it is 9-37 % too deep on a bare surface, where the default
  rule is within 0-11 % for B and P and 32 % too shallow for As (srim stopping).
- Those near-axis numbers depend on a surface oxide the paper does not state. Sensitivity row added
  after the result was seen (oxide_row.py, NOT part of the metric): with the 16 A oxide that Cai et
  al. state for the UT Austin boron samples, mean depth error REF / J2: As 1/0 -41 / -8 %; P 0/0
  -19 / +13 %; B 15 / 35 / 80 keV -12 / +7 %, -4 / +11 %, -4 / +7 %. So with a thin oxide the two rules
  bracket the near-axis data (boron: about equally far off, opposite signs; arsenic: J2 close, REF
  far too shallow).
- Parameters: J1 against J2 differ little except for near-axis boron, where the larger f_rec of J2
  (0.3 against 0.139) helps; none of these numbers was calibrated for this mechanism at these
  energies except phosphorus at 25 keV.
- The same pattern is already in Phase 5u: on a bare surface I2 is 15-31 % too deep in absolute
  depth on Herzog's on-axis panel at 1.5e14 and fits with 10 A oxide.
Mechanism or only strength? (second addition after the result was seen, weak_rule.py.) With vacant
sites removed the mode drops a lattice partner with probability C / N_Si and adds random atoms at
density C: in expectation the OLD rule with rho_a = 2 N_Si. Run W = old rule with
rho_dechannel = 2 N_Si and the same f_rec / N_sat as J1: on all 13 curves W and J1 agree in mean
depth error within 1.1 points, except As 1e14 at 7/30 (-1.7 against -4.0 %) and P 80 keV at 7/30
(+3.2 against -1.6 %, RMS 8.8 against 1.9 %, from deepest levels whose difference is +20 +- 35 %);
near axis W is +19 / +32 / +31 / +25 / +15 % where J1 is +19 / +32 / +30 / +24 / +14 %.
Conclusion: the interstitial mode behaves like the old rule made five times weaker. It removes the
need for an unstated density (rho_a follows from atom conservation), and adds no new behaviour. A
weaker rule repairs the off-axis profiles of all three species and overshoots for ions that start in
a channel on a bare surface; the default strength does the opposite. What decides between them near
axis is the surface oxide of these samples, which is not stated (MISSING.md), and possibly the
stopping; this phase cannot separate them.

# VALIDATION - Phase 5w (phosphorus 140 keV against Posselt et al. 2003), 2026-11-15

No code change. Data: Posselt, Maeder, Groetzschel, Behar, APL 83, 545 (2003), Figs. 1 and 2: eight SIMS
curves digitised (digitise_posselt.py; tick residuals <= 0.002 decades; overlays inspected;
data/posselt2003): [001] and 7 deg / 22.5 deg, about 5e13 and 5e15 cm^-2, room temperature and
300 / 350 C. METRIC.md committed (a218705) before any comparison. compare_posselt.py (log, json);
409,600 ions, 400 dose steps, 200 A bins; nominal row: 15 A oxide (the authors' simulation setting),
sensitivity row: no oxide. FITS = every used level within 10 % in depth (SIMS depth accuracy stated
by the authors: 5-10 %).

Part A - the four curves at 300 / 350 C, no damage model (the paper: no damage buildup there): tests
stopping and lattice vibrations only. Depth error per level:
| row | stopping | [001] 5.77e13 (3e17, 1e17) | 7 deg 5.42e13 | [001] 5.16e15 (3e19, 1e19, 3e18) | 7 deg 5.98e15 (4 levels) |
|---|---|---|---|---|---|
| oxide 15 A | srim | -4, -13 % | -5, -4 % (fits) | -2, -12, -22 % | +3 to -5 % (fits) |
| | IMSIL P set | +7, +7 % (fits) | -10, -6 % (fits) | +9, +9, +2 % (fits) | -2 to +5 % (fits) |
| no oxide | srim | +1, -11 % | -6, -6 % (fits) | +2, -9, -21 % | +2 to -6 % (fits) |
| | IMSIL P set | +21, +15 % | -10, -9 % | +25, +17, +7 % | -4 to +1 % (fits) |
(Table as CORRECTED after the result was first seen: the on-axis 5.16e15 curve had been digitised
with a gap from about 520 to 755 nm, and its 3e19 and 1e19 levels lay in the straight-line
interpolation across it; the stretch is now traced (overlay inspected; every used level of all eight
curves now has digitised neighbours within 9 nm). SIMS depths of that curve: 5775 / 7161 / 8455 A
before, 6048 / 7187 / 8455 A now. First version: compare_posselt_v1.log, where the IMSIL set had
+14, +10, +2 % on that curve and nothing passed.)
Part B - the four room-temperature curves, with damage: REF = default dose model; I2 = interstitial
mode, vacant sites removed, f_rec 0.8, N_sat = N_Si (equivalent to the old rule five times weaker,
Phase 5v):
| row | model | [001] 5.94e13 (3e17, 1e17, 3e16) | 7 deg 6.61e13 | [001] 4.8e15 (1e19 ... 1e17) | 7 deg 6.71e15 (1e19) |
|---|---|---|---|---|---|
| oxide 15 A | srim, REF | -34, -32, -33 % | +10, -2, -14 % | -10, -19, -28, -21 %, tail missing | +1 % (fits) |
| | srim, I2 | +1, -20, -30 % | +14, +7, -1 % | -6, -10, -2, -9 %, tail missing | +1 % (fits) |
| | IMSIL, REF | -32, -32, -19 % | +5, -6, -16 % | -14, -22, -31, -31, -12 % | -4 % (fits) |
| | IMSIL, I2 | +9, +1, -5 % (fits) | +9, +4, +3 % (fits) | -9, -10.3, -3, +7, -5 % | -3 % (fits) |
| no oxide | IMSIL, REF | -22, -18, -11 % | +4, -7, -14 % | -14, -21, -27, -14, -5 % | -5 % (fits) |
| | IMSIL, I2 | +29, +9, -1 % | +8, +2, -1 % (fits) | -5, -1, +15, +22, +2 % | -3 % (fits) |

RESULT by the rule fixed beforehand, with the corrected curve: Part A: the IMSIL phosphorus stopping
PASSES with the 15 A oxide (all four hot curves within 10 %); srim does not. Part B: no pair passes.
(With the first digitisation nothing passed.) Nothing is adopted.
What the numbers show:
- Stopping (Part A): with the 15 A oxide the IMSIL phosphorus set fits all four hot curves (every
  level within 10 %, on axis +2 to +9 %); the default srim stopping is 11-22 % too shallow at the deep on-axis levels,
  as at 25 keV. The IMSIL set, whose published values come from 25 keV and "higher-energy data",
  holds at 140 keV. Off axis both are within 10 %. Without oxide the IMSIL set is 15-30 % too deep on
  axis: this data set wants the oxide.
- Damage (Part B), same oxide: the default de-channeling rule is 20-33 % too shallow on axis at BOTH
  doses, already at 5.94e13 cm^-2, with either stopping. The weak rule (I2) with the IMSIL stopping
  fits the two low-dose RT curves, misses one level of the on-axis high-dose curve by 0.3 point (3e18:
  -10.3 +- 0.6 %); all its 12 levels are within 10.3 %. (The fourth RT curve, 7 deg at 6.71e15, has one
  usable level, which every model fits: it does not discriminate.) Without the oxide the weak rule is
  up to 29 % too deep on axis; REF is too shallow in both oxide rows.
- Rule or parameters? (addition after the result was seen, weak_rule.py): the OLD rule with
  rho_dechannel = 2 N_Si and REF's own f_rec / N_sat gives, with the IMSIL stopping, +6, 0, -6 % on
  the low-dose on-axis curve and -8, -11, -5, +6, -5 % on the high-dose one, i.e. the same as I2. It
  is the strength of the rule, not f_rec / N_sat, at 140 keV as well.
- The paper's main finding, the sign of the temperature effect on axis: at low dose the profile is
  deeper at RT than at 350 C (SIMS: +1349 A at the 1e17 level). REF gets the wrong sign (-495 +- 21 A
  with srim, -1917 +- 36 A with IMSIL: its damage at 6e13 outweighs the vibrations); I2 gets the right
  sign (+547 +- 8, +925 +- 35 A). At high dose (3e18 level) the SIMS is 4058 A shallower at RT; all
  models have that sign (-2664 to -5194 A; IMSIL with I2: -4690 +- 28 A).
- Dose steps (steps.log, fig2a on axis, 400 against 800): srim I2 and IMSIL I2 agree; srim REF agrees
  only through its error at one level (5719 +- 1133 against 4593 +- 33 A); IMSIL
  REF is 7-8 % shallower still at its two deepest levels with 800 steps (so REF is no better than
  shown).
Taken together with Phases 5r / 5u (25 keV): for phosphorus, on two independent data sets, the
default de-channeling rule is too strong by a wide margin whatever the oxide; the rule five times
weaker is about right IF a thin oxide is assumed (10 A by this code's row for Herzog, 15 A by the
authors' simulation setting for Posselt; neither measured) and too deep without one. No damage
treatment passed a pre-set rule completely, the misses of the best combination being 0.3 to 3
points outside 10 %. For boron and arsenic the Tian curves (oxide unstated) do not decide
(Phase 5v). Whether to offer "IMSIL stopping + interstitial mode" as a named phosphorus setting is
the user's decision; it is NOT made here.

# VALIDATION - Phase 5x (arsenic and 5 keV boron against Cai et al., Figs. 4-6), 2026-11-15

No code change. Data: Cai et al., arXiv physics/9901056, page 10, vector paths (extract_cai_p10.py; tick
check 0.0017 decades; every curve integrates to 0.99-1.04e13 cm^-2): As <100> 0/0 at 15, 50, 180 keV;
As 8/30 at 15, 100 keV; B 5 keV at 0/0 and 7/7. METRIC.md committed (fa8a894) before the comparison.
compare_cai_as.py (log, json); 102,400 ions; oxide 16 A (stated); Phase 5f quantities (depth at
C_max x 10^(-k/2), 50 A bins, 10 %).

Part 1 - arsenic, damage off (as Cai et al. simulate), srim and the eight unverified "Hobler table"
readings: NO candidate passes (none fits all five curves; none fits any on-axis curve).
| curve (levels k) | srim | best and worst of the eight readings |
|---|---|---|
| As 15 keV 0/0 (k = 1-5) | -19, -16, -20, -30, -34 % | f_keV_H: -20, -15, -16, -21, -15 %; a_eV_H: -20 to -36 % |
| As 50 keV 0/0 (k = 1-4) | +25, +23, -1, -12 % | f_eV_W: +13, +17, +4, +2 %; a_eV_H: +19, +20, -7, -20 % |
| As 180 keV 0/0 (k = 1, 2) | +29, +15 % | a_eV_H: +21, 0 %; f_keV_W: +5, +34 % |
| As 15 keV 8/30 (k = 1-5) | -8 to 0, -9 % (fits) | f readings fit (three of four); a readings -11 % at k = 1 |
| As 100 keV 8/30 (k = 1-3) | -8, -10, -9 % (fits) | all eight -11 to -17 % |
- Off axis the default srim stopping fits both arsenic curves; on axis nothing does. At 15 keV on
  axis every candidate is 15-36 % too shallow at every level; at 50 and 180 keV the SHAPE is wrong:
  the levels just below the maximum come out 12-29 % too deep and the deep ones too shallow (srim) or
  the reverse. The levels are relative to each curve's own maximum, so part of this is the height of
  the simulated maximum (a channelled profile has a low, broad maximum).
- None of the eight readings is singled out; the arsenic question of MISSING.md stays open.

Part 2 - what the dose model does at 1e13 (srim stopping; damage off / REF = default / W = old rule
with rho_a = 2 N_Si):
| curve | damage off | REF (default) | W |
|---|---|---|---|
| As 15 keV 0/0 | -19 to -34 % | -21 to -49 % | -18 to -37 % |
| As 50 keV 0/0 | +25 to -12 % | -10 to -52 % | +15 to -21 % |
| As 180 keV 0/0 | +29, +15 % | -48, -58 % | -18, -16 % |
| As 15 keV 8/30 | -9 to 0 % (fits) | -6 to -22 % | -5 to -12 % |
| As 100 keV 8/30 | -8 to -10 % (fits) | -3 to -16 % | -6 to -9 % (fits) |
The levels of that table are relative to each profile's own maximum, and a de-channelled profile has
a higher maximum (simulated maxima, damage off / REF: 10^18.66 / 18.73 at 15 keV, 18.06 / 18.28 at
50 keV, 17.43 / 17.79 at 180 keV; SIMS 18.53, 18.14, 17.43), which by itself moves the levels. Redone
at ABSOLUTE concentrations (addition after the result was seen, absolute_levels.py; valid because the
SIMS curves integrate to 1e13), depth error at 3e17, 1e17, 3e16 cm^-3:
| curve | damage off | REF (default) | W |
|---|---|---|---|
| As 15 keV 8/30 | +3, +1, -4 % | -12, -16, -22 % | -1, -4, -9 % |
| As 100 keV 8/30 | -4, -5, -11 % | -2, -9, -19 % | -4, -7, -11 % |
| As 15 keV 0/0 | -7, -12, -26 % | -34, -38, -43 % | -15, -18, -29 % |
| As 50 keV 0/0 | +13, +6, -5 % | -16, -44, -44 % | +8, -12, -17 % |
| As 180 keV 0/0 | -, +14, +18 % | -, -34, -47 % | -, -10, -8 % |
- Cleanest evidence, off axis at 15 keV: there the srim stopping is right with damage off (all three
  absolute levels within 4 %), and the default dose model at 1e13 makes the profile 12-22 % too
  shallow; the weak rule W 1-9 %.
- On axis the default dose model is 34-47 % too shallow at the 1e17 and 3e16 levels at all three
  energies. That number also contains the stopping error of srim (damage off: -26 to +18 %, different
  sign at different energies), so only its direction and rough size are to be read: the default rule
  de-channels arsenic far too strongly already at 1e13. How strong the rule should be is NOT
  determined for arsenic (W is still 8-29 % too shallow at 15 and 50 keV on axis, with a stopping that
  is itself off).
- With a beam divergence of 0.5 deg (not stated by Cai; damage off) the on-axis errors change by
  less than 9 points (15 keV -7, -14, -23 %; 50 keV +11, +3, -7 %; 180 keV +7, +9 %): at absolute levels
  srim is within 14 % on axis at 50 and 180 keV and too shallow in the tail at 15 keV.
- Cai et al. neglect damage at 1e13 and reproduce these curves; that is a simulation assumption
  inside a model whose one stopping parameter was calibrated on the same curves, not an independent
  proof that damage is negligible.

Part 3 - boron 5 keV, damage off:
| curve | srim | preset 'boron_imsil' |
|---|---|---|
| 0/0, oxide 16 A | -2, -9, -16, -19 % | -7, -7, -7, -5 % (FITS) |
| 7/7, oxide 16 A | +6, -4, -9, -11 % | +3, -3, -7, -5 % (FITS) |
| 0/0, oxide 3 A (sensitivity) | +62, +14, -5, -12 % | +74, +33, +13, +7 % |
| 7/7, oxide 3 A (sensitivity) | +16, +2, -9, -14 % | +14, +4, -4, -8 % |
- IF the oxide of those samples was about 16 A (not stated for them), the boron preset fits both
  5 keV curves (all eight levels within 7 %) and the default srim stopping is 16-19 % too shallow in
  the on-axis tail. With a 3 A oxide both are far too deep near the maximum (+62 / +74 % at the first
  level). The curves are second-hand (13-14 points each, Cai's rendering of Gaertner's SIMS). So: the
  preset is consistent with 5 keV data under a normal native oxide; its checked range with stated
  conditions remains 15-150 keV.

# VALIDATION - Phase 5y (amorphous-layer thickness of the dose model against stated values), 2026-11-15

No code change. validation/phase5y/METRIC.md committed before the runs; layers.py (log, json). Thickness
= deeper edge of the layer where the dose model's stable Frenkel pairs C(z) >= 1e22 cm^-3 (the code's
criterion rho_V + rho_I >= rho_a; 20 % of the atom density), linear interpolation between bins; 25,600
ions, 400 dose steps, error = scatter of 5 seeds.
| case | model | thickness (A) | stated | difference | threshold that would match |
|---|---|---|---|---|---|
| P 140 keV [001] 4.8e15, 15 A oxide | srim, REF | 3004 +- 14 | 2800 (RBS/C, Posselt 2003) | +7.3 % FITS | 0.33 N_Si |
| P 140 keV 7/22.5 6.71e15 | srim, REF | 3038 +- 17 | 2800 | +8.5 % FITS | 0.35 |
| P 140 keV [001] | IMSIL, REF | 2843 +- 7 | 2800 | +1.5 % FITS | 0.23 |
| P 140 keV 7/22.5 | IMSIL, REF | 2876 +- 9 | 2800 | +2.7 % FITS | 0.26 |
| P 140 keV [001] | srim, H | 3114 +- 6 | 2800 | +11.2 % | 0.49 |
| P 140 keV 7/22.5 | srim, H | 3049 +- 14 | 2800 | +8.9 % FITS | 0.50 |
| P 140 keV [001] | IMSIL, H | 2982 +- 20 | 2800 | +6.5 % FITS | 0.34 |
| P 140 keV 7/22.5 | IMSIL, H | 2877 +- 13 | 2800 | +2.7 % FITS | 0.28 |
| As 50 keV 7/30 5e14, no oxide | srim, REF | 641 +- 2 | 650 (diff. reflectometry, Tian 1998) | -1.4 % FITS | 0.18 |
| As 50 keV 7/30 5e14 | srim, W | 638 +- 1 | 650 | -1.9 % FITS | 0.17 |
REF = default damage numbers and rule; H = Herzog's f_rec 0.8, N_sat = N_Si with the interstitial mode;
W = default numbers with rho_dechannel = 2 N_Si (the thickness is still evaluated at C >= 1e22).
RESULT by the statement fixed beforehand (within 10 %): the default dose model FITS all three stated
thicknesses (both Posselt orientations with either stopping; Tian's arsenic value); with Herzog's
damage numbers three of four Posselt cases fit (one +11 %).
What that does and does not show (sensitivity.py, an addition after the result was seen; one seed):
| case | 0.1 N_Si | 0.2 (default) | 0.3 | 0.4 | max C |
|---|---|---|---|---|---|
| P 140 keV [001] 4.8e15, IMSIL, default rule | 3035 A | 2855 | 2693 | 2207 | 0.40 N_Si |
| the same with the weak rule W | 3267 | 3026 | 2872 | 2321 | 0.40 |
| P 140 keV 7/22.5 6.71e15, IMSIL | 3022 | 2871 | 2728 | 2299 | 0.40 |
| As 50 keV 7/30, 2e13 | 340 | 31 | none | none | 0.20 |
| As 50 keV 7/30, 5e13 | 480 | 378 | 277 | 28 | 0.41 |
| As 50 keV 7/30, 1e14 | 559 | 476 | 416 | 356 | 0.65 |
| As 50 keV 7/30, 5e14 | 699 | 643 | 597 | 563 | 0.99 |
| B 15 keV 1/0, 8e15, preset | none | none | none | none | 0.08 |
(all layers start at the surface)
- The fits confirm the DEPTH EXTENT of the damage profile, not the amorphisation criterion: far above
  the threshold dose the edge sits where the damage falls steeply, and any criterion from 0.1 to 0.3
  of the atom density gives the stated thickness within 10 % (P: 269-304 nm; As 5e14: 597-699 A).
- Near threshold the criterion matters and the default (0.2) is too low for arsenic: it gives a
  layer already at 2e13 and 378 A at 5e13, where Tian's text puts the amorphisation threshold near
  1e14; at 1e14 the layer is 476 A against the only value held, the RBS edge 338 A. A criterion of 0.4
  would give 28 A at 5e13, 356 A at 1e14 and 563 A at 5e14, i.e. the RBS edges (338, 562 A) and the
  threshold dose; it cannot be applied to phosphorus with the default numbers (N_sat = 0.4 N_Si is
  only reached asymptotically). Not adopted: three numbers of one species.
- Boron is outside this test: with N_sat = 4e21 (0.08 N_Si) the default model never reaches any of
  these criteria, while Tian reports boron amorphous at about 7e15 (medium beam current).
- The de-channeling rule changes the thickness little off axis (As: 641 against 638 A) and by 6 % on
  axis (P [001]: 2855 A with the default rule, 3026 A with W): the damage profile near its maximum
  decides, but on axis the weaker rule lets ions and their damage go deeper.
- Secondary (carries the unstated normalisation of Tian's amorphisation percentage, Phase 5d): against
  the RBS edges by Tian's extrapolation measure (338 A at 1e14, 562 A at 5e14) the same model is 41 %
  and 14 % too thick; those edges would need a threshold of about 0.40-0.43 N_Si. At 5e14 the
  reflectometry value (650 A) and that RBS edge (562 A) are two measurements of the same layer, 15 %
  apart; the model sits on the former.

# VALIDATION - Phase 5z (arsenic amorphous-layer thickness against Tian's measured points), 2026-11-15

No code change. Data: Tian et al. 1998, Fig. 3: 13 measured thickness points for arsenic (6 RBS, 7
differential reflectometry), read on the 300 dpi page image (data/tian1998/fig3_thickness_points.csv;
check_points.log: every symbol re-found within 1.7 nm of the listed position). METRIC.md committed
before the runs. thickness.py (log, json): As, 7/30, srim, default dose model and rule, 25,600 ions,
400 dose steps, 3 seeds; thickness at C >= f N_Si.
| E (keV) | dose | technique | measured (nm) | f = 0.2 (code) | f = 0.3 | f = 0.4 |
|---|---|---|---|---|---|---|
| 50 | 1e14 | RBS | 29 | 47.9 (+65 %) | 41.6 (+43 %) | 35.4 (+22 %) |
| 50 | 1e14 | reflectometry | 17 | 47.9 (+182 %) | 41.6 | 35.4 (+108 %) |
| 50 | 5e14 | RBS | 57 | 64.1 (+12 %) | 59.9 (+5 %) F | 56.6 (-1 %) F |
| 50 | 5e14 | reflectometry | 65 (stated in the text) | 64.1 (-1 %) F | 59.9 (-8 %) F | 56.6 (-13 %) |
| 50 | 2e15 | reflectometry | 84 | 74.8 (-11 %) | 71.5 (-15 %) | 68.7 (-18 %) |
| 50 | 8e15 | reflectometry | 96 | 83.7 (-13 %) | 81.0 (-16 %) | 78.6 (-18 %) |
| 180 | 5e14 | RBS | 165 | 193.6 (+17 %) | 183.2 (+11 %) | 174.2 (+6 %) F |
| 180 | 5e14 | reflectometry | 210 | 193.6 (-8 %) F | 183.2 (-13 %) | 174.2 (-17 %) |
| 180 | 8e15 | RBS | 215 | 239.9 (+12 %) | 233.2 (+8 %) F | 227.6 (+6 %) F |
| 15 | 5e14 | RBS | 22 | 25.0 (+14 %) | 23.2 (+5 %) F | 21.5 (-2 %) F |
| 15 | 5e14 | reflectometry | 28 | 25.0 (-11 %) | 23.2 (-17 %) | 21.5 (-23 %) |
| 15 | 8e15 | reflectometry | 47 | 34.1 (-27 %) | 32.8 (-30 %) | 31.6 (-33 %) |
| 100 | 5e14 | RBS | 104 | 115.2 (+11 %) | 108.6 (+4 %) F | 103.0 (-1 %) F |
(seed scatter of the model 0.0-1.7 nm; F = fitted: within 10 % or the reading uncertainty)
Counts by the statement fixed beforehand: f = 0.2: RBS 0 of 6, reflectometry 2 of 7; f = 0.3: RBS 4 of
6, reflectometry 1 of 7; f = 0.4: RBS 5 of 6, reflectometry 0 of 7. No criterion is adopted.
(One data value corrected after the first run, thickness_v1.log: the 50 keV / 5e14 reflectometry
point is taken as the 650 A stated in the paper's text instead of the 62 nm read from the symbol,
which reads 62 nm in panel b and 64 / 70 nm in panel a; with 62 nm f = 0.4 had fitted it. The symbol
check shows that the listed positions are where the symbols are, not that a reading is exact:
triangles are good to about 3 nm.)
What the numbers show:
- Against RBS the code's criterion (0.2 of the atom density) is 11-17 % too thick at 5e14-8e15 for
  every energy from 15 to 180 keV, and 65 % too thick at 1e14; a criterion of 0.4 is within 6 % at
  five of the six RBS points (15, 50, 100, 180 keV) and still 22 % too thick at 1e14. This repeats,
  with thicknesses stated by the authors, what Phase 5y saw on the digitised RBS edges.
- The two techniques do not agree with each other: reflectometry gives a thinner layer than RBS at
  1e14 (17 against 29 nm) and a thicker one at 5e14 (62 against 57 nm at 50 keV; 210 against 165 nm
  at 180 keV). No single criterion can fit both sets.
- Criterion or retained damage? They are one knob in this test (degeneracy.py, an addition after
  the result was seen): in implant_si the stable pairs of a bin are a fixed function of the pairs
  generated there, C = N_sat (1 - exp(-f_rec G / N_sat)), so a criterion on C is a criterion on G.
  For arsenic "criterion 0.4" equals "f_rec 0.92 instead of 2.1, read at 0.2": 56.5 +- 0.2 against
  56.4 +- 0.2 nm at 50 keV, 5e14. What the RBS points constrain is therefore the GENERATED damage at
  the amorphous / crystalline edge: about 2.3 times more of it than the code's criterion asks for.
  The two readings differ elsewhere: a smaller f_rec would also weaken arsenic de-channeling (the
  direction Phase 5x asks for), a higher criterion would not. Nothing is fitted (R2, R5).
- Dose dependence above 5e14: against RBS at 180 keV the measured layer grows by 50 nm between 5e14
  and 8e15 (165 -> 215 nm) and the model's by 46 / 50 / 53 nm for f = 0.2 / 0.3 / 0.4: right. Against
  reflectometry at 50 keV the measured layer grows from 65 to 96 nm and the model's from 64 to 84 nm,
  and at 15 keV, 8e15 the model is 27-33 % too thin; there is no RBS point above 5e14 at those
  energies, so this shortfall is seen against reflectometry only.
- For scale: UT-MARLOWE's own points in the same figure (filled circles) lie 9 % and 14 % above the
  RBS points at 180 keV (180 against 165 nm, 245 against 215 nm): the 11-17 % of this code's criterion
  is the size of the reference model's own deviation there.
- Near threshold (1e14) the model is too thick for every criterion tested and both techniques:
  damage builds up too early in dose (the same direction as the de-channeling findings of Phase 5x
  for arsenic at 1e13).
Limits: one species; srim stopping (right off axis at 1e13, Phase 5x); no oxide; points read by eye.

# VALIDATION - Phase 5aa (arsenic into amorphous Si, and arsenic 5 keV, against Cai et al. Figs. 7, 8), 2026-11-15

No code change. Data: Cai et al., arXiv physics/9901056, page 11, vector paths (extract_cai_p11.py; tick
check <= 0.0028 decades): Fig. 7 As 180 keV into amorphous Si (integral 1.02e13 cm^-2); Fig. 8 As 5 keV
at 0/0 and 10/22 (integrals 1.00e12 cm^-2 each). METRIC.md committed before the comparison.
compare_p11.py (log, json).

Part 1 - the amorphous engine (SRIM-2013 physics, default srim stopping) against a MEASURED profile,
As 180 keV into amorphous silicon, 200,000 ions:
| quantity | SIMS (A) | simulation (A) | difference |
|---|---|---|---|
| mean depth Rp (0-3000 A) | 1161 | 1219 +- 1 | +4.9 % AGREES |
| standard deviation dRp | 428 | 410 +- 1 | -4.2 % AGREES |
| depth of the maximum | 1129 | 1175 (50 A bins) | +4.1 % AGREES |
| falling side, C_max x 10^(-k/2), k = 1 ... 5 | 1775, 2087, 2322, 2528, 2684 | 1845, 2136, 2343, 2501, 2666 | +4.0, +2.3, +0.9, -1.1, -0.7 % AGREE |
| rising side, k = 1, 2 | 494, 299 | 555 +- 3, 361 +- 3 | +12 %, +21 % (61 and 62 A) |
With 16 A SiO2 on top the numbers are the same within 1 point (Rp +4.9 %, dRp -4.6 %).
- Read as one statement: the simulated profile sits about 60 A deeper around its maximum (Rp +58 A,
  maximum +46 A, first falling level +70 A, rising levels +61 / +62 A) and is 3-4 % narrower, so the
  deep falling side coincides with the SIMS (within 1 %) and the surface side does not. All of it is
  within 5 % of the depth except on the rising side, where 60 A is 12-21 % of a small depth (outside
  the tolerance set beforehand: 10 % or 50 A). The simulated maximum is 10^17.98 for 1e13 cm^-2
  against 10^18.00 measured.
- The first check of the amorphous engine against experiment (Phase 1 proved equivalence with
  SRIM-2013, not agreement with a measurement). Scope: one ion, one energy, one curve.
- Not stated and able to move a profile by this much: the depth origin and calibration of the SIMS,
  the tilt, how the amorphous layer was made and its density (the simulation uses SRIM's silicon
  density, the crystalline one; a less dense amorphous layer would move the simulation deeper).
- The SIMS moments do not depend on how the 28 points are integrated: linear trapezoid Rp 1161.2,
  dRp 428.0 A; log-linear interpolation on a fine grid 1160.3, 422.2 A (additions.log); against the
  latter the simulated straggling is -2.9 %.

Part 2 - arsenic 5 keV in the crystal, 1e12 cm^-2, damage off, oxide 3 A (stated), 10 A bins:
| curve | srim | the eight table readings |
|---|---|---|
| 0/0 (k = 1, 2, 3) | -13, -18, -22 % | -13 to -24 %; best f_keV_H: -14, -16, -14 % |
| 10/22 (k = 1-4) | -8, -5, -6, -2 % (FITS) | f readings fit (four of four); a readings -10 to -12 % at k = 1 |
| 0/0 with 16 A oxide (sensitivity) | -49, -59, -58 % | - |
| 10/22 with 16 A oxide (sensitivity) | -10, -12, -8, -3 % | - |
RESULT by the rule fixed beforehand: no candidate passes (none fits the on-axis curve).
The levels of that table are relative to each profile's own maximum, and the simulated maxima are
higher than the measured ones (0/0: 10^17.90 with 3 A oxide, 10^18.19 with 16 A, SIMS 10^17.76; 10/22:
10^18.18 / 10^18.22, SIMS 10^18.10). At ABSOLUTE concentrations (additions.py, made after the result
was seen; valid because both SIMS curves integrate to 1.00e12), srim, depth error at 1e17, 3e16, 1e16:
| curve | oxide 3 A (stated) | oxide 16 A (sensitivity) |
|---|---|---|
| 0/0 | -4, -16, -16 % | -40, -47, -45 % |
| 10/22 | -4, +1, -4 % | -4, +3, -1 % |
- Off axis the default srim stopping fits arsenic at 5 keV within 4 % (as at 15 and 100 keV, Phase
  5x). On axis the channelled tail is 16 % too shallow with the stated 3 A oxide; with a normal 16 A
  oxide it would be 40-47 % too shallow, so the thin oxide stated for these wafers matters.
- Across energies, on axis, srim at absolute levels (Phases 5x and this one): 5 keV -4 to -16 %;
  15 keV -7 to -26 %; 50 keV +13 to -5 %; 180 keV +14, +18 %. So arsenic on axis is too shallow at 5
  and 15 keV and slightly too deep at 180 keV: the error changes sign with energy, and none of the
  eight readings of the unverified table removes it. "No candidate fits on axis" holds at every
  energy; "too shallow" only at the low ones.

# VALIDATION - implant_si(amorphous_density=...): the amorphisation criterion as its own input, 2026-11-15

Code change, no physics: the density used by amorphous_layers() (a depth bin is amorphous where
rho_V + rho_I >= that density) can now be given separately from the de-channeling density. Default
None = as before (the de-channeling density; none for the interstitial mode). It only reads the
damage profile; the ions are not affected (unit test: FIN and the Frenkel profile identical for any
value). Reason: with the criterion tied to the rule, the weak rule (rho_dechannel = 2 N_Si) removed
the amorphous layers and the interstitial mode had none (Phases 5y, 5z); the user's pending decision
on the rule strength can now be taken without that side effect.
pytest: 78 passed. gate4 identical to validation/phase5s/gate4_default400.log
(validation/amorphous_criterion/regress_gate4.log; only timings differ). No kernel change.

# VALIDATION - Phase 5ab (the boron sets of Hobler and Poetzl, IEDM 1991), 2026-11-15

Code change: hobler_table='hobler1991' (x_nl = min(0.035 E^0.25, 1), f = 1 - 0.5 x_nl) and
'hobler1991_const' (x_nl = 0.4, f = 0.8), k = 1.5 k_L, boron only, OFF by default; kernel argument f_var
(screening length depending on x_nl), 0 on every earlier path. Regression (validation/phase5ab/
regress.sh): pytest 80 passed; determinism, gate3, gate4, gate_cascades, gate_kadm identical to the
Phase 5u logs (timings apart); the preset path (stopping 'hobler', f_var 0) reproduces a cached Phase
5x run with identical stopped depths. METRIC.md committed (9c3cb42) before the comparison.
compare_h91.py (log, json). K1 = preset 'boron_imsil'; H91c, H91 = the two 1991 sets.

Part A, Cai boron SIMS, 1e13, oxide 16 A, damage off, 102,400 ions; depth error per level:
| curve | K1 (preset) | H91c | H91 |
|---|---|---|---|
| <100> 0/0, 15 keV | -8, -7, -6 % | -6, -6, -7 % | -6, -5, -5 % |
| <100> 0/0, 35 keV | +6, +4, +1 % | +8, +5, +2 % | +7, +5, +3 % |
| <100> 0/0, 80 keV | +3, 0 % | +6, +3 % | +4, +2 % |
| 7/30, 15 / 35 / 80 keV | +2 to -10 % | +2 to -8 % | +2 to -8 % |
| <110> (emulated), 15 keV | +58, +44, +38 % | +52, +37, +31 % | +65, +54, +48 % |
| <110>, 35 keV | +56, +50 % | +55, +49 % | +66, +60 % |
| <110>, 80 keV | +40, +32 % | +47, +38 % | +46, +38 % |
| 5 keV, 0/0 (oxide 16 A assumed) | -7, -7, -7, -5 % | -7, -7, -8, -7 % | -7, -7, -8, -6 % |
| 5 keV, 7/7 | +3 to -7 % | +3 to -7 % | +4 to -6 % |
RESULT by the rule fixed beforehand: all three candidates PASS part A (every level of the three <100>
and the three 7/30 curves within 10 %); all three fit both 5 keV curves; none fits any <110> curve.
Part B, Hobler et al. 1990 <100> edges (depth error at concentration / dose = 1e4, 1e3 cm^-1):
| row | set | 17 keV | 45 keV | 100 keV | 150 keV |
|---|---|---|---|---|---|
| oxide 20 A | K1 | -14, -12 % | -4, -5 % | -5, -8 % | -4, -6 % |
| | H91c | -14, -13 % | -3, -4 % | -3, -4 % | 0, -2 % |
| | H91 | -13, -11 % | -3, -4 % | -4, -6 % | -2, -5 % |
| oxide 10 A | K1 | -8, -10 % | -1, -4 % | -3, -7 % | -2, -6 % |
| | H91c | -8, -10 % | 0, -3 % | 0, -3 % | +2, -1 % |
| | H91 | -7, -9 % | +1, -2 % | -2, -5 % | -1, -5 % |
What the numbers show:
(Jackknife errors of the simulated depths, in compare_h91.log: 0.1-0.8 % at every level of part A and
0.1-0.5 % in part B, where the 1e3 level has 24-52 ions beyond it; so differences of 2-4 points
between the sets are statistically real, though small.)
- Three published boron calibrations of the same model (IMSIL's later default and the two 1991 sets)
  give nearly the same results in this engine wherever data are held: within about 4 points of each
  other on <100> and off axis from 5 to 150 keV. H91c is 2-4 points closer to the Hobler 1990 edges
  at 100-150 keV; K1 is 2-3 points closer to Cai's 80 keV curve. Nothing changes: the preset stays
  the user's choice.
- The 17 keV shortfall (11-14 % with 20 A oxide) is the same for all three: choosing among these
  three sets does not remove it.
- <110> is 31-66 % too deep against Cai's SIMS with all three: choosing among these three sets does
  not help there either. That is a narrower statement than "not the parameters": the three share
  k = 1.5 k_L and have non-local shares of 0.4-0.6 at these energies, and the <110> channel is
  dominated by the non-local part, so they could hardly differ there. The sharper evidence is one
  number: the refined 1991 set, calibrated by its authors on <100> and <110> channeling experiments
  at 17 and 150 keV, is 48-65 % deeper than Cai's <110> SIMS at 15 keV, 2 keV from its own
  calibration energy. So either this engine's <110> is off for boron (it reproduces Herzog's
  phosphorus [110] range within 3 %, Phase 5n; the emulation of a (110) wafer differs only at the
  surface, Phase 5l), or Cai's <110> boron curves differ from the data the 1991 sets were fitted
  to. Those data are not held: ref. [7] of the 1991 paper is G. Hobler et al., NASECODE VII Proc.,
  p. 85 (1991). (The ESSDERC 90 paper that is held has <111> and <100>, checked on the page.)

# VALIDATION - Phase 5ac (boron along <111>: Hobler et al. ESSDERC 90, Fig. 5), 2026-11-15

No code change. Data: Fig. 5 of the paper (B into <111> Si in channeling direction, 1e13, 17 / 45 / 100 /
150 keV): falling edge of the SIMS line digitised as Fig. 6 was in Phase 5o (digitise_fig5.py; overlays
inspected; data/hobler1990/fig5_*). METRIC.md committed before the comparison. compare_111.py (log,
json): the (111) wafer emulated on the (100) crystal (beam along [111]: tilt 54.7356, twist 90; oxide
x cos(tilt); depth along the beam); 102,400 ions; damage off.
Depth error where concentration / dose = 1e4, 1e3 cm^-1 (jackknife errors of the simulation 0.0-0.3 %;
98-322 ions beyond the 1e3 level):
| row | setting | 17 keV | 45 keV | 100 keV | 150 keV |
|---|---|---|---|---|---|
| oxide 20 A (nominal) | srim | -17, -18 % | -15, -17 % | -21, -22 % | -18, -20 % |
| | K1 = preset 'boron_imsil' | -4, -5 % | +2, +1 % | -3, -5 % | -2, -4 % |
| | H91 (Hobler-Poetzl 1991) | -4, -4 % | +3, +3 % | -2, -3 % | -1, -3 % |
| oxide 10 A | srim | -15, -18 % | -15, -17 % | -20, -22 % | -18, -20 % |
| | K1 | -1, -3 % | +4, +2 % | -2, -4 % | -1, -3 % |
| | H91 | 0, -3 % | +5, +3 % | -1, -3 % | 0, -2 % |
RESULT by the rule fixed beforehand: K1 and H91 FIT at all four energies, in both oxide rows (every
level within 5 %); the default srim stopping does not (15-22 % too shallow).
By the reading fixed beforehand: this engine, with a (111) wafer emulated on the (100) crystal,
reproduces boron channeling along <111> at the two edge levels; the <110> excess against Cai's SIMS
(Phases 5l / 5ab) is therefore not a general fault of the engine off the normal axis.
Scope and disclosure (R5): Fig. 5 is a second ORIENTATION from the same paper, laboratory and SIMS as
Fig. 6 (Phase 5o), not an independent data set; K1 and H91 come from the same group and may have been
calibrated on these or sister measurements. This tests the engine and the emulation, not the
parameters. Edges only (two levels behind the peak, not the profile shape); the concentration axis
rests on the frame lines.
Also:
- The default srim stopping is 15-22 % too shallow along <111>, as along <100> (21-27 %, Phase 5o).
- The 17 keV shortfall of the preset appears on the <100> data (Cai 15 keV: -6 to -8 %; Hobler 17 keV:
  -12 to -14 % with 20 A oxide) and not on <111> (-4, -5 %).
- Little dependence on the oxide here (1-3 points between 10 and 20 A).

Two additions made on 2026-11-16, after the result was seen (additions.py, log):
1. Depth of the emulated wafer. The scripts use depth = x / cos(tilt), exact only for an ion on the
   beam axis; the exact depth below a surface perpendicular to the beam is the projection of the
   ion's position on the beam direction. One case re-run with lateral positions (B 150 keV, [111],
   preset, 20 A): edges 9359 / 9635 A as used, 9353 / 9616 A exact (-1.8 / -3.7 % against -1.9 / -3.9 %).
   No difference that matters; the same holds for the earlier emulations (Phases 5f, 5k, 5l, 5n, 5ab),
   whose wording "differs only at the surface" should read "and in the lateral-displacement term,
   which is negligible for channelled ions".
2. Cai Fig. 2 (<110>) and the factor 1 / cos 45. The simulation / SIMS ratios of Phase 5ab on that
   figure are 1.31-1.66, close to sqrt 2. Cai's caption says "<110> direction ... Zero tilt and
   rotation angles", i.e. a (110) wafer at normal incidence, for which depth along the beam is the
   right axis (and with that axis this engine reproduces Herzog's phosphorus panel, which is
   labelled (110), within 3 %, Phase 5n). Evaluated instead with depth = x, i.e. as if the samples
   had been (100) wafers tilted by 45 deg onto <110> with the SIMS depth normal to the surface, the
   same runs give, per level: K1 +12, +2, -2 % (15 keV); +10, +6 % (35 keV); -1, -7 % (80 keV); H91c
   +8, -3, -7 %; +10, +6 %; +4, -2 %; H91 +17, +9, +5 %; +17, +13 %; +3, -3 %. So the whole <110>
   "excess" is one factor sqrt 2. Either it is a coincidence, or the geometry of those samples is
   not what the caption says. The paper cannot decide it (no wafer orientation is stated beyond the
   caption; the SIMS came from UT Austin's earlier work). Recorded in MISSING.md; nothing is changed.

# VALIDATION - Phase 5ad (boron 150 keV near <111>: tilt series of Hobler et al. ESSDERC 90, Fig. 4), 2026-11-16

No code change. Data: the SIMS line of the four panels (0, 0.4, 0.8, 1.2 deg from <111>) read at 0.50
and 0.85 um (read_fig4.py; data/hobler1990/fig4_tilt_points.csv; reading uncertainty about 0.03
decades per value). METRIC.md committed before the comparison. compare_tilt.py (log, json): (111)
wafer emulated, depth = exact projection on [111], oxide 20 A, damage off, 102,400 ions; two azimuths
of the tilt (not stated in the paper). R = log10[C(0.85 um) / C(0.50 um)]: the channeling peak
against the shoulder.
| tilt | SIMS | K1 row A | K1 row B | H91 row A | H91 row B |
|---|---|---|---|---|---|
| 0 deg | +0.58 | +0.519 +- 0.007 | (same run) | +0.490 +- 0.006 | (same run) |
| 0.4 deg | +0.42 | +0.379 +- 0.006 | +0.398 +- 0.006 | +0.372 +- 0.007 | +0.393 +- 0.008 |
| 0.8 deg | +0.06 | -0.023 +- 0.008 | -0.006 +- 0.005 | -0.013 +- 0.006 | +0.006 +- 0.006 |
| 1.2 deg | -0.29 | -0.475 +- 0.008 | -0.532 +- 0.006 | -0.447 +- 0.006 | -0.514 +- 0.008 |
| R = 0 at | 0.87 deg | 0.78 | 0.79 | 0.79 | 0.80 |
RESULT by the statements fixed beforehand: R agrees (within 0.15) at 0, 0.4 and 0.8 deg for both
parameter sets in both azimuths (differences -0.02 to -0.09), and not at 1.2 deg (-0.16 to -0.25): no
candidate passes. R falls monotonically in every case.
The overlay (fig4_overlay.png) was inspected after the run, enlarged: all eight read positions lie on
the SIMS line, including the 0.8 deg / 0.50 um one at the knee.
Additions made after the result was seen (additions.py, log; preset only):
| check | 0 deg | 0.4 deg | 0.8 deg | 1.2 deg |
|---|---|---|---|---|
| difference from the SIMS as fixed (rows A / B) | -0.06 | -0.04 / -0.02 | -0.08 / -0.06 | -0.19 / -0.25 |
| both windows scaled by 0.97 (the simulated edge is 2-4 % short, Phase 5ac) | -0.11 | -0.04 / -0.03 | -0.02 / -0.01 | -0.08 / -0.15 |
| row C: tilt azimuth 15 deg off the {110} plane (rows A, B lie in {110}, {112} planes) | - | -0.02 | -0.07 | -0.23 |
| oxide 10 A instead of 20 A (row A) | +0.07 | - | - | -0.17 |
What the numbers show:
- The engine reproduces how the channeling peak fades with a small tilt along <111> at 150 keV: the
  peak-to-shoulder ratio is within 0.1 decade (25 %) of the measured one up to 0.8 deg, and passes
  through "peak = shoulder" at 0.78-0.80 deg where the SIMS does at 0.87 deg; that gap of 0.08 deg is
  inside the reading uncertainty plus the stated accuracy of the angle (0.1 deg).
- The miss at 1.2 deg (0.16-0.25 decades too little channeling at fixed depths) is largely a
  depth-scale effect: with the windows moved by the 3 % by which the simulated edge is short, the
  differences become -0.08 (row A) and -0.15 (row B), and all four tilts are then within 0.15. So
  "fades too fast" is not established; what is established is the small range deficit of Phase 5ac.
- Azimuth of the tilt: rows A and B are both planar directions; a generic azimuth (row C) gives the
  same as row B within 0.02. So the azimuth changes R by up to 0.06 at 1.2 deg and less below.
- A real beam divergence would LOWER the measured R, and the simulation, which has none, is already
  slightly below the SIMS, so divergence is not the explanation (0.2 deg would lower the simulated R
  by another 0.05). A thinner oxide raises R at 0 deg (+0.13 from 20 to 10 A) and not at 1.2 deg.
- The two parameter sets differ by 0.03.
Limits: one energy, one axis, two depths read from a scan; same source as Phases 5o / 5ac (R5: a test
of the engine, not of the parameters). What it says about other on-axis comparisons is limited to
this: at 150 keV along <111> a misalignment of a few tenths of a degree changes the peak-to-shoulder
ratio by a factor of two, and the engine follows that. Critical angles are larger at 15-35 keV, so
the same angle matters less there; that was not tested.

# VALIDATION - Phase 5ae (boron 80 keV on axis at 2e15 and 5e15: Tian 1998, Fig. 10(b)), 2026-11-16

No code change. Data: the two high-dose SIMS curves of Fig. 10(b), digitised in Phase 5a and unused
until now; assigned by the argument that a profile can only grow with dose (upper = 5e15, lower =
2e15; their integrals are 5.45e15 and 1.91e15 cm^-2). METRIC.md committed before the comparison.
compare_fig10b.py (log, json): preset stopping, 204,800 ions, 400 dose steps (400 against 800: within
1.4 %), absolute levels, a level used only where the digitised points bracket it within 0.05 um.
REF = default dose model and rule; W = rho_dechannel = 2 N_Si; none = damage off.
| row | setting | 5e15: 3e18, 1e18 | 5e15: 3e17, 1e17 | 2e15: 1e18, 3e17 | 2e15: 1e17, 3e16 |
|---|---|---|---|---|---|
| oxide 16 A | REF | -1.6 +- 0.5, -3.4 +- 0.5 % | no tail | +5.0 +- 0.2, +2.1 +- 0.5 % | no tail |
| | W | +9.0, +1.6 % | no tail | +9.6, +4.8 % | no tail |
| | none | +14.7, +5.2 % | no tail | +12.4 %, no tail | no tail |
| oxide 0 A | REF | +5.6, +0.2 % | no tail | +8.4, +4.7 % | no tail |
| | W | +12.1, +3.5 % | no tail | +11.5 %, no tail | no tail |
| | none | +15.9, +6.2 % | no tail | +13.4 %, no tail | no tail |
(SIMS depths: 5e15: 6316, 6954, 7383, 7678 A; 2e15: 6461, 6865, 7098, 7346 A. "no tail": fewer than 20
simulated ions beyond the level.)
RESULT by the statement fixed beforehand, with 204,800 ions: neither REF nor W fits both curves in
either oxide row, because the two deepest levels of each curve have fewer than 20 simulated ions
beyond them. That is an ion-count artefact (the Phase 5o lesson again), not a missing tail: the
levels WERE crossed, with 1-16 ions beyond, at depths within 7 % of the SIMS.
Addition after the result was seen (more_ions.py, log): REF and W with the 16 A oxide re-run with
1,638,400 ions; depth error per level (ions beyond the level):
| setting | 5e15: 3e18 | 1e18 | 3e17 | 1e17 | 2e15: 1e18 | 3e17 | 1e17 | 3e16 |
|---|---|---|---|---|---|---|---|---|
| REF | -1.0 % | -3.0 % | -4.8 % | -7.3 % (23) | +4.3 % | +2.1 % | +0.5 % | -1.2 % (13) |
| W | +9.1 % | +1.8 % | -2.5 % | -5.2 % (18) | +9.5 % | +4.9 % | +2.6 % | +0.2 % (8) |
(jackknife errors 0.1-0.3 %.) By the rule, REF now FITS the 5e15 curve; its 2e15 curve and both W curves
have every level within 10 % but one level each with fewer than 20 ions beyond it (13, 18, 8). Nothing
is adopted.
What the numbers show:
- With a 16 A oxide both rules put every level of both curves within 10 % of the SIMS: the default
  rule within 7 % (-7 to +4 %), the weak rule within 10 % (-5 to +10 %, deep side at the upper
  levels). Without any damage the profile is 5-15 % too deep at the upper levels. Without oxide (the
  204,800-ion row) everything is 4-7 points deeper: REF within 8 % on the levels reached there, W
  12 % too deep at one level of each curve.
- So boron on axis at 80 keV is compatible with either strength of the rule and sits slightly
  nearer the default; the lever is short (the whole effect of damage on these levels is 6-16
  points, because boron's damage saturates low, N_sat = 4e21), and the difference between the rules
  (5-10 points) is of the size of the preset's own range error at 80-100 keV (+3 to -8 %, Phases 5k,
  5o).
- The 16 A oxide is Cai et al.'s SIMULATION setting for the 1e13 sample of this figure, carried over
  to the high-dose samples by assumption; it is not a measured value. The statement that holds in
  both oxide rows: the default rule is within about 8 % on the levels reached.
Limits: sparse digitised points (25 and 18); the dose assignment is an argument, supported by the
integrals; one energy.

# VALIDATION - Phase 5af (boron 80 keV through screen oxides, magnitudes: Park et al. IEDM 1991, Figs. 2, 3), 2026-11-16

No code change. Data: depth at which each of the eight SIMS curves crosses 3e17 and 1e17 cm^-3 (B 80 keV,
1e14 cm^-2; bare and through 10 / 20 / 40 nm of thermal oxide; Fig. 2 at 0/0, Fig. 3 at 7/30), read from
the scan (read_park.py; tick residuals 0.0005 um and 0.003 decades; data/park1991). METRIC.md committed
before the comparison. compare_park.py (log, json): implant_si with the default damage model, 102,400
ions, depth from the top surface.
Depth error at 3e17, 1e17 (jackknife errors of the simulation 0.0-2.2 %):
| curve | SIMS (A) | srim | preset 'boron_imsil' |
|---|---|---|---|
| 0/0, bare | 6939, 7241 | -19.9, -22.4 % | +2.8, +0.2 % |
| 0/0, 10 nm | 6190, 6646 | -13.5, -17.5 % | -0.3, -0.4 % |
| 0/0, 20 nm | 5634, 6376 | -7.8, -15.0 % | -0.5, -1.7 % |
| 0/0, 40 nm | 5287, 6106 | -9.0, -13.6 % | -2.8, -3.3 % |
| 7/30, bare | 4270, 4867 | -0.8, -5.2 % | +1.1, -1.8 % |
| 7/30, 10 nm | 4592, 5331 | -5.9, -12.8 % | -2.3, -3.3 % |
| 7/30, 20 nm | 4749, 5456 | -6.5, -11.8 % | -3.7, -2.1 % |
| 7/30, 40 nm | 4914, 5669 | -8.6, -13.7 % | -5.6, -3.6 % |
RESULT by the rule fixed beforehand: the preset PASSES (fits all eight curves in the nominal row;
every level within 5.6 %); the default srim stopping fits one curve of eight (bare at 7/30).
Sensitivity rows: with a 16 A native oxide on the "bare" wafers the preset still fits both bare curves
(+0.2, -1.8 % and +2.1, +1.6 %); with a beam divergence of 0.5 deg it still fits all eight (every
level within 5.1 %). srim fits one of eight in every row.
Size of the oxide effect, D(40 nm) - D(bare) at 1e17:
| | SIMS | srim | preset | preset, divergence 0.5 deg |
|---|---|---|---|---|
| 0/0 (oxide makes it shallower) | -1135 A | -344 +- 16 A | -1354 +- 18 A | -1111 +- 27 A |
| 7/30 (oxide makes it deeper: the "paradox") | +802 A | +280 +- 31 A | +687 +- 43 A | +565 +- 61 A |
Checked after the run (overlay_fig2.png, overlay_fig3.png, written by read_park.py and inspected
enlarged): at both levels each of the four marked crossings lies on a separate curve; the solid line
(bare) is the outermost in Fig. 2 and the innermost in Fig. 3; the dotted line (10 nm) is next to it in
both; the dashed and dash-dotted lines follow. The depth axis includes the oxide: both figures carry
vertical lines at about 8.5, 18 and 38 nm from the origin, drawn in the line styles of the 10, 20 and
40 nm curves, i.e. the oxide / silicon interfaces (without the oxide in the depth the 40 nm curves
would read 7-8 % differently).
What the numbers show:
- With the preset this engine reproduces boron at 80 keV through a measured screen oxide of 0-40 nm
  in magnitude: every level of all eight curves within 5.6 %; the pre-set rule is passed. It tests
  the chain oxide (amorphous engine) -> hand-over of energy, direction and position at the interface
  -> crystal with the channel stopping.
- How much each figure weighs: in Fig. 2 (0/0) the four curves are 3-17 % apart, so fitting each is
  informative. In Fig. 3 (7/30) the three oxide curves lie within 7 % of each other and would fit
  under any assignment (worst permutation -9 %); the informative number there is the shift.
- The oxide-induced shift D(40 nm) - D(bare): at 0/0 the simulation gives 119 % of the measured size
  (98 % with 0.5 deg divergence); at 7/30, the "paradox" (deeper through thicker oxide), 86 % (70 %
  with divergence). The default srim stopping gives 30 % and 35 %.
- The preset's error drifts with the oxide thickness, from about +2 % bare to -3 to -6 % through
  40 nm, in both figures. Not explained; the SiO2 density used (2.32 g/cm^3) and the stopping in the
  oxide (SRIM) are candidates.
- The default srim stopping is too shallow by 8-23 % in seven of the eight curves, including the
  implants through 40 nm of oxide, where the beam is largely randomised: ions scattered into
  channels behind the oxide matter there too.
- Not tested here: the damage model (1e14 of boron hardly damages).
Scope: one energy, one dose, two levels per curve read from a scan. As far as the papers held show,
the preset was calibrated by its authors on other measurements (TU Wien / Erlangen), not on these UT
Austin data; its calibration sources are not all held, so "independent" is not verified.

# VALIDATION - Phase 5ag (boron 35 keV: bare, through 40 nm oxide, preamorphised; Park et al. 1991, Figs. 6, 8), 2026-11-16

No code change. Data: read_park2.py (overlays inspected BEFORE the comparison; a first assignment of
the Fig. 6 curves was wrong and was corrected on the overlay); data/park1991/fig6_fig7_fig8_levels.csv.
Consistency of the readings between figures of the paper: about 1 % for most curves, 3-6 % for the
40 nm curves (Fig. 6 against Fig. 8; Fig. 7 against Fig. 2). METRIC.md committed before the comparison.
compare_park2.py (log, json): 102,400 ions; default damage model.
Depth error at 1e17, 3e16 against the Fig. 6 readings:
| case | SIMS (A) | srim | preset 'boron_imsil' |
|---|---|---|---|
| bare, 0/0 | 4756, 4951 | -22.4, -24.4 % | -2.4, -4.7 % (fits) |
| bare, 7/30 | 3718, 4134 | -23.5, -22.9 % | -18.4 +- 0.5, -17.0 +- 1.3 % |
| 40 nm oxide, 0/0 | 3411, 3900 | -8.5, -12.6 % | -1.4, -2.9 % (fits) |
| 40 nm oxide, 7/30 | 3411, 3900 | -10.5, -13.7 % | -3.1, -3.1 % (fits) |
RESULT by the rule fixed beforehand (curves assigned as Fig. 6 labels them): no candidate passes. The
preset fits three of the four cases and is 17-18 % too shallow on the curve labelled bare 7/30; srim
fits none. Sensitivity rows: 16 A native oxide on the bare wafers: -15.7, -14.4 %; 0.5 deg divergence:
-18.5, -17.3 %; the other three cases still fit.

THE TWO FIGURES OF THE PAPER CONTRADICT EACH OTHER (found after the result was seen; no simulation
involved). The text says Fig. 8 shows "the profile of boron implanted through a completely randomizing
oxide (in Figure 6)". But the solid "40 nm oxide" curve of Fig. 8 is NOT the solid curve of Fig. 6: it
starts at the surface, has its maximum near 0.17 um, and reads 0.259 / 0.314 / 0.363 / 0.415 um at 1e18 /
3e17 / 1e17 / 3e16, which is the DOTTED inner curve of Fig. 6 (labelled bare, 7/30: 0.260 / 0.311 / 0.364-
0.372 / 0.413 um) to within 0.003 um. The thick solid curve of Fig. 6 (labelled 40 nm oxide; it starts at
the oxide interface, maximum near 0.14 um) reads 0.241 / 0.296 / 0.341 / 0.385-0.395 um, 0.02 um shallower
everywhere. So one of the two figures has its labels exchanged for these two curves, and the paper
does not let one decide which. Both assignments, preset stopping, nominal row:
| | assignment A (Fig. 6 labels) | assignment B (Fig. 8 label) |
|---|---|---|
| through 40 nm oxide, 1e17 / 3e16 | SIMS 3411 / 3900 A: -1 to -3 % (fits) | SIMS 3625 / 4149 A: -7 to -9 % (fits) |
| bare, 7/30, 1e17 / 3e16 | SIMS 3718 / 4134 A: -18, -17 % | SIMS 3411 / 3900 A: -11, -12 % |
| oxide shift at 7/30, D(40 nm) - D(bare) at 1e17 | SIMS -307 A, simulation +271 A: opposite sign | SIMS +214 A, simulation +271 A: same sign |
| bare, 0/0 | -2, -5 % (fits) | the same |
Under either assignment the preset fits three of the four cases and misses the bare 7/30 profile, by
17-18 % (A) or 11-12 % (B); srim is 9-24 % too shallow throughout. Nothing is adopted.
Against the Fig. 8 reading of its solid curve the preset is 7-9 % too shallow, srim 6-19 %.
Reported:
- Preamorphised silicon (Fig. 8), amorphous engine: 2183 +- 3 A at 1e18 (SIMS 2153; +1.4 %), 2471 +- 5 A
  at 1e17 (SIMS 2667; -7.3 %). The second check of the amorphous engine against a measured profile
  (after As 180 keV, Phase 5aa); both levels within 10 %, the tail 7 % short.
- Residual channeling through the "completely randomizing" 40 nm oxide, D(40 nm) - D(amorphous) at
  1e17: SIMS +958 A (within Fig. 8); preset +834 to +891 A; srim +583 to +649 A.
- Through 40 nm the simulated 0/0 and 7/30 profiles differ by 56 +- 56 A (preset) and 66 +- 27 A (srim)
  at 1e17: "almost identical", as the paper says.
What the numbers show:
- With the preset, boron at 35 keV on axis into bare silicon is within 5 %, and through 40 nm of
  oxide within 3 % (assignment A) or 9 % (B); the default stopping is 9-24 % too shallow.
- The bare 7/30 profile at 35 keV, two decades below its maximum, is 11-18 % too shallow with the
  preset, depending on which figure's labels are right. Whether the oxide makes the 7/30 profile
  deeper or shallower at 35 keV cannot be read from the paper, so "the sign of the oxide effect"
  is not a finding. (Earlier off-axis results at 15-35 keV, Cai 7/30 at 1e13: -5 to -10 % going down
  the tail, inside the tolerance.)
- The same kind of inconsistency between figures, smaller, at 80 keV: the 40 nm 0/0 curve reads
  0.529 um at 3e17 in Fig. 2 and 0.544 um in Fig. 7. It does not change Phase 5af (the preset stays
  within about 8 % either way).

## Phase 5ah - phosphorus 25 keV into (110) wafers off the [110] axis: Herzog et al. 1995, panels b, e, f (2026-11-16)
Branch phase5ah-herzog-panels. METRIC.md, the digitised lowest-dose curves (data/herzog1995/b_, e_,
f_sims_lowdose.csv) and the script were committed before the comparison (18db832). Logs:
validation/phase5ah/compare_bef.log (pre-set), supplement.log (additions made after it was seen).
The (110) wafer is emulated on the (100) crystal: beam direction converted to tilt / twist, depth =
projection of the stopping point on [110], oxide scaled to the right path length. 102,400 ions, 400
dose steps, jackknife over 20 groups. P1 = IMSIL phosphorus stopping; REF = default dose model; W =
weak de-channeling rule (rho_dechannel = 2 N_Si). e and f are run exactly on a channeling plane /
axis with no beam divergence.

Pre-set result (difference of the depth from SIMS at the three levels of each panel, highest first):
| panel (nominal direction) | oxide | P1 REF | P1 W | P1 no damage | srim no damage |
|---|---|---|---|---|---|
| b, 7 deg from [100], levels 1e18 / 3e17 / 1e17 | 0 | +3, -6, -15 % | +2, -7, -16 % | +2, -8, -17 % | +6, -4, -15 % |
| b | 10 A | +5, -4, -12 % | +4, -3, -8 % FITS | +3, -3, -9 % FITS | +6, +1, -8 % FITS |
| e, 10 deg from [110] in a {111} plane, 1e18 / 3e17 / 1e17 | 0 | +14, +4, -5 % | +3, +14, +57 % | -5, +17, +79 % | -1, +111, +39 % |
| e | 10 A | +14, -2, -18 % | +9, +6, +18 % | +5, +7, +38 % | +8, +19, +31 % |
| f, along [211], 3e17 / 1e17 / 3e16 | 0 | +34, +19, +0 % | +53, +59, +7 % | +51, +65, +9 % | +136, +10, -30 % |
| f | 10 A | +3, -20, -16 % | +18, +19, -2 % | +20, +32, +1 % | +71, +6, -32 % |
Statistical errors 0.2-2 % except where a level runs along a plateau of the simulated profile (errors
of 12-27 % in the log: e W 1e17 at 10 A, f no-damage 3e17 at 0 A, f srim 3e17 at 10 A: ill-defined
crossings, not to be read as percentages; the same holds for srim's +111 % (e) and +136 % (f), which
are crossings behind a second hump of its profile).
RESULT by the rule fixed beforehand: no candidate fits all three panels in any row. Without oxide
nothing fits any panel; with 10 A, P1 W, P1 without damage and srim fit panel b; nothing fits e or f.
Alternative reading of the directions (oxide 0, P1 REF / no damage): b +9, -3, -15 % / +10, 0, -12 %;
e +21, +1, -24 % / +27, +23, -11 %; f -16, -51, -60 % / -3, -43, -58 %: with the alternative direction
(tilt towards [001]) f is 43-60 % too shallow at the two lower levels with P1, which supports the
paper's "[211]". For b the two readings cannot be told apart.

ADDITIONS after the result was seen (supplement.py):
1. Error found in the emulation: the damage profile of implant_si is per unit area of the (100)
   surface, so the dose given to it has to be dose x cos(tilt in this code) / cos(wafer tilt) (b 1.26,
   e 0.78, f 0.94), like the oxide. Re-run for REF and W (concentrations still from the stated dose):
   | panel | oxide | P1 REF | P1 W |
   |---|---|---|---|
   | b | 0 / 10 A | +3, -6, -16 % / +5, -4, -13 % | +2, -7, -16 % / +3, -3, -9 % (within 10 %) |
   | e | 0 / 10 A | +14, +8, +8 % / +13, +1, -14 % | +1, +16, +61 % / +9, +6, +16 % |
   | f | 0 / 10 A | +35, +24, +1 % / +5, -18, -13 % | +52, +60, +7 % / +18, +21, -2 % |
   No verdict changes. (Remaining approximation: the damage is still a function of the (100) depth
   only; exact on the beam axis, not for sideways spread.)
2. Overlays (overlays/sim_panel_b/e/f.png, all three inspected; the digitised trace of panel f
   checked on overlays/panel_f_traced.png): in e and f the measured profile is a peak followed by a
   long, slowly falling shoulder. The simulations with P1 have this shape. srim: the shoulder ends
   abruptly near 0.25 um (f: 30 % too shallow at 3e16) and is too high.
   The SIMS level depths themselves are well defined (first and deepest crossing differ by at most
   76 A: supplement2.log, section 1).
   Simulated / measured concentration at fixed depths on the shoulder (supplement2.log, section 2;
   +-100 A windows, jackknife errors 0.01-0.08), P1, dose-corrected:
   | panel, oxide | model | 1000 A | 1500 A | 2000 A | 2500 A | 3000 A | 3500 A |
   |---|---|---|---|---|---|---|---|
   | e, 0 | REF | 1.09 | 1.04 | 1.12 | 1.04 | 0.87 | - |
   | e, 0 | W | 1.22 | 1.81 | 2.33 | 2.40 | 2.05 | - |
   | e, 10 A | REF | 0.92 | 0.72 | 0.79 | 0.60 | 0.48 | - |
   | e, 10 A | W | 1.06 | 1.25 | 1.33 | 1.31 | 1.08 | - |
   | f, 0 | REF | 1.68 | 1.37 | 1.34 | 1.41 | 1.52 | 1.02 |
   | f, 0 | W | 1.45 | 1.65 | 2.05 | 2.64 | 3.51 | 2.62 |
   | f, 10 A | REF | 1.15 | 0.79 | 0.64 | 0.60 | 0.63 | 0.34 |
   | f, 10 A | W | 1.27 | 1.18 | 1.20 | 1.33 | 1.33 | 0.82 |
   (no damage: e 1.1-3.1 / 1.1-1.7, f 1.3-4.4 / 1.2-1.7 without / with 10 A.) So: e without oxide with the
   default rule is within 13 % in concentration over the whole shoulder; with 10 A the default rule
   is 8-52 % low and the weak rule 6-33 % high. f: without oxide everything is high (REF 1.0-1.7);
   with 10 A REF is 0.34-1.15 and W 0.82-1.33. The deepest level of f (3e16) lies between -16 and +9 %
   across the rows; e has no usable level below 1e17, so the end of its shoulder is not tested.
3. WITHDRAWN IN PHASE 5ai (2026-11-16): the deficit described in this item is an artefact. The
   digitised curves of b, e, f lack their maxima (the automatic digitiser started behind them and
   kept a few stray points at tick marks near the surface); with the maxima read in, the SIMS curves
   hold 0.90-1.03 of what the simulation holds. The scale sensitivity below is void. Original text:
   Dose and SIMS scale (supplement2.log, section 3). Over the depth window of each digitised curve
   the simulation holds MORE phosphorus than the SIMS curve, whatever the model: b 1.32-1.34 times,
   e 1.31 times, f 1.23-1.39 times (jackknife +-0.002). The SIMS curves integrate to 0.68, 0.68 and
   0.63 of the stated dose over their windows, the simulation to about 0.9. cos(wafer tilt) = 0.79,
   0.98, 0.87 does not explain it (e). So the concentration scale of the SIMS curves and the stated
   doses disagree by 0.09-0.14 decade in these panels (SIMS calibration, retained dose, or the
   digitised peak: the peak regions were digitised with 60 and more points, largest gap 190 A in e, f).
   For panel a the peak was not digitised (window from 618 A: simulation / SIMS 1.07 at twist 0, 0.43
   at twist 45), and neither for c and d: the same check is not possible there with the data held.
   Sensitivity, NOT a result (section 4): with the simulated concentrations multiplied by 0.75 the
   weak rule with 10 A oxide is within 10 % at every level of e (-5, -6, -5 %) and f (-5, -2, -5 %) and
   -7, -9, -15 % on b; the default rule with 10 A is then 21-31 % too shallow in the tails of e and f.
   A scale error of this size changes which de-channeling rule looks right.
4. Side check of Phase 5n (pre-set in METRIC.md): panel a (tilt 7 on (100)), P1 REF, no oxide: this
   code's twist 0 (tilt towards [011], beam inside a {110} plane; what Phases 5n, 5r, 5u ran for
   "rotate 0"): +5, 0, -6 %; twist 45 (towards [010], inside a {100} plane): -22, -31, -33 %; other
   twists not run. The paper does not say from which direction the rotation is counted, so the fit
   of panel a in Phase 5n rests on an assumed twist. Pair b / a: data depth ratio 0.75 / 0.70 / 0.69 at
   1e18 / 3e17 / 1e17 (METRIC.md compares it with cos 38 / cos 7 = 0.794, which ignores that the
   concentration scale changes too and assumes that a and b lie in the same plane); simulation at
   3e17 / 1e17: 0.63 / 0.58 with a at twist 0, 0.84 / 0.85 with a at twist 45: neither reproduces the
   pair. Whether an intermediate twist or beam divergence would was not run. The paper's sentence
   that b has "the same incidence direction with respect to the crystallographic axis" as a fixes
   the angle to [100] only, not the plane.
What the numbers show:
- Off the [100] axis on a (110) wafer (b): within 10 % at 1e18 and 3e17, 8-17 % too shallow at 1e17,
  for every model including srim: little channeling, little to discriminate.
- Planar ({111}) and minor-axis ([211]) channeling of phosphorus: the IMSIL set gives the measured
  shape (peak plus long shoulder), srim does not. The height of the shoulder is reproduced within
  about +-50 % by the default rule (10 A oxide: low; none: on e right, on f high) and by the weak
  rule with 10 A (high by 6-33 %); which is right cannot be said, because the oxide is not stated,
  and the divergence was not run. (A third reason given here at first, a 30 % disagreement between
  the SIMS scale and the dose, was an artefact of the digitising: withdrawn in Phase 5ai.) Nothing
  is adopted or changed.

## Phase 5ai - Herzog et al. 1995: wafer rotation of the 7 deg panel; SIMS scale against the stated dose (2026-11-16)
Branch phase5ai-herzog-twist-scale. METRIC.md, the peak points read by eye (data/herzog1995/
peak_points.csv) and the script were committed before the runs (aeb863e). Logs: validation/phase5ai/
twist_scale.log (pre-set), scale_bef.log (addition).

Part A - do the SIMS curves hold the stated dose? The surface-to-maximum part of each curve, which
the digitisers had not captured, was read by eye on 4x enlargements (reading error +-5 px = +-6 % in
concentration) and joined to the digitised part. S = SIMS integral / simulated content of the same
depth window (P1, default dose model; the same for oxide 0 and 10 A to 0.01):
| curve | SIMS integral / stated dose | S |
|---|---|---|
| a (tilt 7), 1.3e13 / 1.2e14 / 1.2e15 | 0.96 +- 0.04 / 0.94 +- 0.02 / 1.01 +- 0.03 | 0.97 / 0.95 / 1.02 |
| c ([100]), 1.5e13 / 1.5e14 / 1.5e15 | 0.94 +- 0.01 / 0.92 +- 0.01 / 1.04 +- 0.03 | 0.95 / 0.94 / 1.06 |
| ADDITION: b, 1.2e13 | 0.98 +- 0.04 | 1.03 |
| ADDITION: e, 1.5e13 | 0.87 +- 0.03 | 0.91 |
| ADDITION: f, 1.3e13 | 0.89 +- 0.02 | 0.90 |
RESULT by the rule fixed beforehand (S within 0.85-1.15): all six curves of panels a and c AGREE with
the stated dose. The same check on b, e, f, added afterwards, also agrees (0.90-1.03); e and f pass
the rule but sit about 10 % low (0.91 +- 0.03, 0.90 +- 0.02), more than the reading error: a real,
small deficit or a part of the curve read too low; not pursued. The read points drawn back on the
figure lie on the SIMS lines (overlays/check_read_points.png: a, b, f lowest dose).
CORRECTION OF PHASE 5ah: its statement that the SIMS curves of b, e, f hold 1.23-1.39 times less than
the simulation is withdrawn. Cause: data/herzog1995/b_, e_, f_sims_lowdose.csv start behind the
maximum (b from 0.032 um, e from 0.038 um, f from 0.027 um) and b and e contain 4 and 8 stray points at
tick marks near the surface; the integral over such a curve misses the maximum. The level depths used
in Phase 5ah (deepest crossings, all behind the maximum) and its concentration ratios at 1000 A and
deeper are not affected; its 0.75-scale sensitivity is void. Lesson recorded in CONTINUE.md.

Part B - panel a (tilt 7, "rotate 0") at this code's twist 0, 22.5 and 45; P1 stopping; D0 = default
dose model, D3 = weak rule (f_rec 0.8, N_sat = N_Si, rho_dechannel = 2 N_Si); 102,400 ions, 400 dose
steps; number of levels within 10 % of SIMS (lowest dose: 3 levels; 1.2e14 and 1.2e15 together: 10):
| twist | oxide | D0 low | D3 low | D0 mid + high | D3 mid + high |
|---|---|---|---|---|---|
| 0 | 0 | 3 of 3 (+4, 0, -7 %) | 1 (+22, +15, +2 %) | 2 | 6 |
| 0 | 10 A | 2 (-6, -8, -12 %) | 3 of 3 (+5, +4, -3 %) | 2 | 8 |
| 22.5 | 0 | 0 (-23, -30, -30 %) | 0 (-23, -30, -29 %) | 1 | 8 |
| 22.5 | 10 A | 0 (-20, -26, -23 %) | 0 (-18, -22, -19 %) | 1 | 9 |
| 45 | 0 | 0 (-22, -32, -32 %) | 0 (-23, -31, -32 %) | 1 | 3 |
| 45 | 10 A | 0 (-21, -29, -27 %) | 0 (-20, -25, -25 %) | 1 | 8 |
Statistical errors 0.2-2.7 %, except on five entries where a level runs along a flat part (errors of
15-25 % in the log: ill-defined crossings). Three of them are counted as "within 10 %" for D3 with
10 A (one at twist 0, two at twist 22.5) and one as outside for D0; without them D3 has 7 against
D0 2 (twist 0) and 7 against 1 (twist 22.5): the verdict below does not depend on them.
Full numbers: twist_scale.log.
RESULT by the rules fixed beforehand:
- "The weak rule is closer than the default rule at the two higher doses" HOLDS at each of the three
  twists and both oxides: ROBUST. The default rule is 6-35 % too shallow at 1.2e14 and 1.2e15 at
  every twist (1-2 of 10 levels within 10 %). So the Phase 5r / 5u conclusion for panel a does not
  depend on the unstated wafer rotation.
- Of the three twists run, only 0 is COMPATIBLE with the lowest-dose curve; at 22.5 and 45 every model is 18-32 % too
  shallow there, damage model and oxide making no difference (at 1.3e13 the tail off the {110} plane
  is not a damage effect).
What the numbers show:
- With the IMSIL phosphorus stopping the measured 7 deg profile at 1.3e13 is reproduced with the
  beam in a {110} plane (tilt towards [011]) and not at 22.5 or 45 deg from it; nothing between 0
  and 22.5 was run, so how close to the plane it must be is not known. That is a consistency
  argument, not a statement of the paper.
- At the weak rule and twist 22.5 / 45 the two higher doses fit (8-9 of 10 with 10 A oxide) while the
  lowest dose does not, and at twist 0 the highest dose fits (5-6 of 6) while the middle dose is
  9-24 % too deep without oxide: none of the 12 combinations run (3 twists, 2 oxides, 2 rules) fits
  all three doses of panel a. The nearest is twist 0, weak rule, 10 A oxide: 11 of 13 levels within
  10 %, the two misses at +12.6 and +12.9 % (middle dose).
Nothing is adopted or changed.

## Phase 5aj - boron 35 keV and arsenic 50 keV along [001], HF-cleaned surface: Posselt et al., FZR-448 (2005) (2026-11-16)
Branch phase5aj-fzr448. METRIC.md, the curves and the script were committed before the comparison
(aa1ecbb). Log: validation/phase5aj/compare_fzr.log; overlays sim_B.png, sim_As.png (inspected).
Data: the figures of the report are vector drawings, so the SIMS points were read exactly
(data/posselt2005; each curve integrates to 0.96-1.05 of its fluence). Beam aligned to [001] by
channeling RBS; surface HF-cleaned; the authors assume 0.5 nm oxide in their own simulation: the
NOMINAL row here. SIMS depth accuracy stated: 5 %. Tolerance here: 10 %.
From the data alone (arsenic, depth at equal concentration per fluence): the profile is the same at
8.1e10 and 1.2e12 (within 5 %) and already shallower at 1.2e13 (247 against 322 nm at C / fluence =
1e4 cm^-1), then 137 nm at 7.6e13 and 118 nm at 1.3e14: read as arsenic's own damage de-channeling
it from about 1e13 on (the samples are separate pieces; a different surface oxide on the 1.2e13
piece would act in the same direction, see the oxide rows below, but the trend continues
monotonically to 7.6e13 and 1.3e14).

Nominal row (oxide 5 A, no divergence), difference of the level depths from SIMS, highest level first:
| curve | run | differences | verdict |
|---|---|---|---|
| B 2.3e13 (levels 10^17.5, 17, 16.5) | srim, default dose model | -16, -21, -23 % | no |
| B 2.3e13 | preset, default dose model | +1.0, -1.5, -3.4 % | FITS |
| B 5.6e15 (10^20 ... 17.5; 1.6M ions) | preset, default rule | -16, -18, -14, -5, -3, -3 % | no |
| B 5.6e15 | preset, weak rule | +7, +15, +12, +4, +2, 0 % | no |
| As 8.1e10 (C / fluence 10^4.5, 4.25, 4.0) | srim, default | +3, +1, -8 % | FITS |
| As 1.2e12 (10^4.5 ... 3.5) | srim, default | +7, -5, -15, -16, -22 % | no |
| As 1.2e12 | srim, no damage | +5, +9, -4, -7, -18 % | no |
| As 1.2e13 | srim, default | -26, -36, -40, -42, -40 % | no |
| As 1.2e13 | srim, weak rule | +3, +4, -1, -5, -12 % | no (one level) |
| As 1.2e13 | srim, no damage | +7, +33, +25, +14, 0 % | no |
| As 7.6e13 (409,600 ions) | srim, default / weak | -23 ... -45 % / -5, -3, -1, 0, +1 % | no / FITS |
| As 1.3e14 (409,600 ions) | srim, default / weak | -18 ... -41 % / -5, -5, -4, -2, 0 % | no / FITS |
Statistical errors 0.1-1.7 %. The lowest boron level of 5.6e15 (10^17.0) has 11-14 ions beyond it even
with 1.6M ions and is left out by the 20-ion rule (-3 / -2 % there).
RESULTS by the statements fixed beforehand:
- BORON stopping: the preset fits the 2.3e13 curve and is the closer one; srim does not (16-23 % too
  shallow). On the overlay the preset follows the whole measured profile, plateau and edge
  (concentration ratios 0.92-1.01 at 100-300 nm, 1.31 at 400 nm on the falling edge).
- BORON dose effect (5.6e15, preset): neither rule fits in the nominal row; the weak rule is the
  closer by the pre-set measure (largest deviation 15 % against 18 %). There the measured profile
  lies between the two: the default rule 16-18 % too shallow at 1e20-3e19, the five times weaker
  rule 12-15 % too deep at 3e19-1e19. This depends on the row (see the sensitivity rows): with 15 A
  oxide or 0.5 deg divergence the weak rule is within 8 %, the default rule 13-21 % too shallow.
- ARSENIC stopping: srim with the default dose model does NOT reproduce on-axis arsenic at 50 keV
  by the rule: it fits 8.1e10 but not 1.2e12 (-15, -16, -22 % at the three lower levels). Two causes,
  separable with the no-damage run at 1.2e12 (+5, +9, -4, -7, -18 %: four of five levels within
  10 %): the middle levels fail because the default dose model already de-channels at 1.2e12; only
  the deepest level is a matter of stopping. The overlay shows the latter: the simulated profiles
  follow the measured ones to about 300-350 nm and then drop to nothing near 450 nm, while the SIMS
  tails run on beyond 500 nm (simulation / SIMS at 400 nm: 0.30 at 8.1e10; 0.39 without damage at
  1.2e12; 0.72 without damage and 0.29 with the weak rule at 1.2e13; 0.33 / 0.24 with the weak rule at
  7.6e13 / 1.3e14). The best-channelled arsenic ions stop too early with the srim stopping. That
  the long tail is real and reachable by a stopping model: the paper's own Crystal-TRIM histograms
  are 0.73-1.20 of the SIMS at 300-490 nm for all five fluences (data/posselt2005/*_ctrim.csv).
  The one arsenic fit (8.1e10) is lost with 0 or 15 A oxide and with 0.5 deg divergence (-13 %).
- ARSENIC dose effect: the default rule is far too strong at 1.2e13, 7.6e13 and 1.3e14 (18-45 % too
  shallow; concentration 0.2-0.3 of the measured one at 100-300 nm at the two higher fluences); the
  weak rule fits 7.6e13 and 1.3e14 and misses 1.2e13 by one level (-12 %); it is the closer at all
  three. Depth at C / fluence = 1e4 cm^-1, measured 335 / 322 / 247 / 137 / 118 nm: default 308 / 274 / 147 /
  89 / 85 nm; weak rule (from 1.2e13) 245 / 136 / 113 nm. The default model already de-channels at
  1.2e12 (-15 % against -4 % without damage), where the data show no dose effect yet.
Sensitivity rows:
- Boron 2.3e13: barely moves (the preset fits with 0, 5 and 15 A and with 0.5 deg divergence).
- Boron 5.6e15, preset, the six levels that pass the 20-ion rule:
  | row | default rule | weak rule |
  |---|---|---|
  | oxide 0 | -13, -15, -7, -2, -1, -2 % | +12, +21, +14, +5, +2, +1 % |
  | oxide 5 A (nominal) | -16, -18, -14, -5, -3, -3 % | +7, +15, +12, +4, +2, 0 % |
  | oxide 15 A | -18, -21, -21, -12, -6, -5 % | 0, +6, +7, +2, 0, -1 % |
  | oxide 5 A, divergence 0.5 deg | -16, -20, -18, -11, -7, -6 % | +3, +8, +7, +1, -1, -2 % |
  The default rule is 13-21 % too shallow near the top in every row; the weak rule goes from 21 %
  too deep (no oxide) to within 8 % (15 A, or 0.5 deg). (The log prints no FITS for the last two
  only because of the seventh level, which has 15-16 ions.)
- Arsenic moves a great deal with the oxide: at 8.1e10 the three levels are +35, +24, +2 % without
  oxide and -16, -23, -27 % with 15 A; the fit at 5 A rests on the authors' assumed oxide. Dose
  effect: the default rule is 17-51 % too shallow in every row and the weak rule is the closer in
  every row; the weak rule itself is -12 to +4 % at 5 A, 0 to +22 % without oxide and -10 to -23 %
  with 15 A, so HOW MUCH weaker the rule must be is tied to the assumed oxide.
- Divergence 0.5 deg, arsenic: 1.2e12 +5, -11, -19, -21, -24 %; the weak rule still fits 7.6e13 and
  1.3e14.
What the numbers show:
- Boron 35 keV on axis at low dose: the preset is right over the whole profile on a third data set
  (after Park and Cai); the default stopping is 16-23 % too shallow.
- Boron at 5.6e15: the default rule is too strong (13-21 % too shallow near the top in every row);
  the five times weaker one is too weak on a bare or 5 A surface without divergence and about right
  with 15 A or 0.5 deg. This is in tension with Phase 5ae (80 keV on axis, 2e15 / 5e15, Tian: default
  within 7 %); the two data sets differ in energy and in what is known about the surface.
- Arsenic 50 keV on axis: with a 5 A oxide the srim stopping gives the right profile down to about
  a tenth of the maximum, and too short a maximum range. From 1e13 on, the default de-channeling
  rule is far too strong for arsenic whatever the oxide; the five times weaker one is about right
  with the assumed 5 A, too weak without oxide, too strong with 15 A.
Nothing is adopted or changed.

## Phase 5ak - implant sequences in the crystal: B 35 keV then As 50 keV, As then B, along [001] (Posselt et al., FZR-448) (2026-11-16)
(Note added 2026-11-16, Phase 5al: Hoessinger's dissertation, sect. 4.5.1, read after this phase, says MCIMPL
stores the damage of a step and uses it "to set an initial damage distribution" of the next: 'continue'
is this code's reading of that. Only the case of earlier damage above the new ion's N_sat stays unsourced.)
Branch phase5ak-implant-sequence. New option implant_si(prior_damage=earlier result, prior_rule=
'continue' | 'sum'), OFF by default (commit eff214b): the damage profile of an earlier implant is the
starting damage of the next (Tian et al. 1997, sect. III). With damage_model='tian1997' the rule is
the paper's ('continue'); with the default model, where N_sat differs between species and no source
read says what happens then, prior_rule is a required input: 'continue' (the new ion's accumulation
law acts on the total; nothing added above its N_sat, nothing removed) or 'sum' (own damage as in a
single implant, de-channeling sees earlier + own; Posselt's rule for Crystal-TRIM transferred).
Regression (validation/phase5ak/regress.sh): 82 tests pass (two new: refusals; a prior without damage
changes nothing; a split arsenic dose, 1e14 + 1e14 at 50 keV on axis, with 'continue' gives 1.000 of
the stable damage of the single 2e14 implant and 'sum' 1.31 of it; boron after arsenic damage above
boron's N_sat removes nothing; the earlier damage makes boron shallower; the same zero-prior and
split-dose checks with damage_model='tian1997' and with dechanneling='interstitial'); gate4 identical to the reference log (timings apart); three cached
runs of Phases 5ai / 5aj reproduced bit for bit. No kernel change.

Comparison (METRIC.md and the curves committed before it, 3eca249; log compare_seq.log). Quantity:
R = depth at a fixed C / fluence with the pre-implant / depth without it, simulated against
measured; a combination REPRODUCES a curve if every R is within 10 % of the measured R. Curves
reproduced (three arsenic-after-boron, three boron-after-arsenic) and mean absolute deviation of R:
| oxide | de-channeling rule | hand-over rule | As after B 5.6e15 | B after As |
|---|---|---|---|---|
| 5 A | default | continue / sum | 0 of 3 (28 %) | 0 of 3 (13 %) |
| 5 A | weak | continue / sum | 2 of 3 (5 %) | 3 of 3 (4 %) |
| 15 A | default | continue / sum | 1 of 3 (17 %) | 0 of 3 (14 %) |
| 15 A | weak | continue / sum | 1 of 3 (9 %) | 3 of 3 (3 %) |
Jackknife errors of R: 0.00-0.02. Examples (5 A, weak rule, 'continue'; measured R / simulated R):
As 1.0e12 after B: 0.93 0.68 0.55 0.52 0.47 / 0.92 0.63 0.55 0.52 0.50; As 1.0e13 after B: 0.86 0.76 0.67 0.61
0.56 / 0.90 0.73 0.63 0.56 0.53; B 6.4e15 after As 7.6e13: 0.74 0.70 0.68 0.72 / 0.72 0.66 0.70 0.76; B 1.0e16
after As 1.3e14: 0.72 0.68 0.66 0.69 / 0.69 0.63 0.65 0.71; B 5.5e15 after As 1.1e13: 0.93 0.92 0.91 0.94 /
0.88 0.87 0.92 0.95. The one miss at 5 A: As 1.3e11 after B, top level (R 0.94 against 0.80; the other
two levels +2 %); that SIMS curve is the noisiest (maximum at 10 nm, integral 0.92 of the fluence).
Default rule at 5 A: arsenic after boron 7-41 % too low in R (the boron damage de-channels arsenic
far too much), boron after arsenic 15-22 % too high at the upper levels and 22-28 % too low at the
lower ones for the smallest arsenic dose.
RESULT by the statements fixed beforehand: with the weak de-channeling rule the sequences are
reproduced in 5 of 6 curves at the authors' 5 A oxide (4 of 6 at 15 A); with the default rule in 0 of
6 (1 of 6 at 15 A). The two hand-over rules give the same result within 3 % in R everywhere: these
data do not tell them apart.
Reported, no rule (absolute depth of the second implant against SIMS; 'continue'; 'sum' the same
within 2 points; levels from the highest down):
| oxide, rule | As 1.3e11 after B | As 1.0e12 after B | As 1.0e13 after B | B after As 1.1e13 | B after As 7.6e13 | B after As 1.3e14 |
|---|---|---|---|---|---|---|
| 5 A, default | -23, -37, -46 % | -34 ... -52 % | -31 ... -53 % | -19, -24, -29, -29 % | -1, -5, -10, -12 % | +1, -3, -7, -12 % |
| 5 A, weak | +22, +5, -7 % | +6, -2, -7, -11, -13 % | +9, -1, -8, -12, -15 % | +5, +9, +8, +4 % | +7, +8, +9, +8 % | +6, +6, +5, +5 % |
| 15 A, default | -27, -40, -48 % | -36 ... -54 % | -33 ... -54 % | -20, -25, -29, -29 % | -1, -5, -10, -12 % | +1, -2, -7, -11 % |
| 15 A, weak | +6, -8, -17 % | -8, -13, -18, -21, -21 % | -5, -13, -18, -20, -21 % | 0, +5, +5, +3 % | +7, +7, +8, +8 % | +6, +6, +7, +8 % |
In ABSOLUTE depth the weak rule at 5 A has every boron-after-arsenic level within 10 %, but each
arsenic-after-boron curve has levels outside 10 % (misses of 11-22 %). So "5 of 6" is a statement
about the CHANGE caused by the first implant, not about the profiles themselves.
Why the arsenic ratio can agree where the absolute depth does not: at the two deepest arsenic levels
the reference run (arsenic alone) is itself 12-18 % too shallow (Phase 5aj), and so is the run after
boron: two errors of the same sign in numerator and denominator, not a cancelling common factor
(those levels lie near 190-215 nm, where the single-implant profile is still right, so this is not
the short maximum range). ADDITION after the result was seen: counting only the arsenic levels with
C / fluence >= 1e4 cm^-1, where the reference is within 10 %, changes nothing at 5 A (weak rule 2 of 3,
default 0 of 3; at 15 A 1 of 3 each).
What the numbers show, and what they do not:
- The effect of an earlier implant on the next one's channeling is reproduced in size, in both
  orders, when the de-channeling rule is five times weaker than the default, and not with the
  default. For arsenic this is the verdict of the single implants of Phase 5aj again; for boron
  at 5.6e15 Phase 5aj found the weak rule too weak on a 0-5 A surface, and here boron after arsenic
  is still 4-9 % too deep in absolute depth with it. Both phases use the same report and the same
  assumed oxide: this is not independent evidence, it is the same samples looked at differently.
- It is a joint test (METRIC.md): damage level left by the first implant x rule strength x hand-over
  rule. That the weak rule works in both orders (boron damage acting on arsenic, arsenic damage on
  boron) says the PRODUCT is about right for both species' damage; it does not show that each
  factor is.
- 'continue' against 'sum': not distinguished here (the second implant's own damage matters little
  at these fluences, or the first is already saturated); the split-dose test shows that they differ
  in principle. Neither is adopted as a default.
Nothing is adopted; no default changes.

## Phase 5al - the arsenic stopping-table readings against Posselt's low-dose on-axis arsenic curves (2026-11-16)
Branch phase5al-arsenic-tables. METRIC.md and the script committed before the runs (4110a67). Log:
validation/phase5al/compare_as_tables.log. As 50 keV along [001], damage OFF, 102,400 ions; candidates:
srim and the eight unverified readings of the TU Wien "Hobler" table for arsenic (column f / a, unit
eV / keV, table Wittmann / Hoessinger). Depth at fixed C / fluence against SIMS; nominal oxide 5 A.
| candidate | 8.1e10 (10^4.5, 4.25, 4.0) | 1.2e12 (10^4.5 ... 3.5) | C / SIMS at 400, 450 nm (1.2e12) | fits |
|---|---|---|---|---|
| srim | +2, +4, -8 % | +5, +9, -4, -7, -18 % | 0.39, 0.04 | Y n |
| f_eV_W | -12, -3, -6 % | -10, +2, -2, -1, -4 % | 0.98, 0.74 | n n |
| f_eV_H | 0, -1, -9 % | +2, +4, -5, -5, -13 % | 0.64, 0.33 | Y n |
| f_keV_W | -12, -3, -8 % | -10, +2, -4, +2, -2 % | 1.03, 0.87 | n n |
| f_keV_H | -22, -11, -11 % | -20, -6, -7, +5, +7 % | 1.19, 1.16 | n n |
| a_eV_W | +5, +1, -12 % | +7, +6, -8, -10, -18 % | 0.37, 0.11 | n n |
| a_eV_H | +11, +2, -13 % | +13, +7, -10, -16, -22 % | 0.19, 0.01 | n n |
| a_keV_W | +8, +1, -10 % | +10, +6, -6, -10, -17 % | 0.48, 0.18 | Y n |
| a_keV_H | -4, -2, -9 % | -2, +3, -5, -6, -9.9 % | 0.76, 0.56 | Y Y |
Statistical errors 0.4-4.9 % (two entries of 8 % on f_keV_H). With oxide 0 or 15 A no candidate fits
either curve (0 A: the a readings and srim 6-45 % too deep at the upper levels, the f readings 18-41 %
too shallow at the top level and up to 27 % too deep below it; 15 A: everything 11-31 % too shallow).
RESULT by the rule fixed beforehand: one candidate PASSES, a_keV_H (column a, keV, Hoessinger's
table). The pass is MARGINAL: its deepest level at 1.2e12 is -9.9 +- 0.6 %, so it is within one
standard error of failing, and it holds only for the assumed 5 A oxide. Nine candidates were tried
and one passed by 0.1 point: that is what selection alone can produce.
Part 2 (pre-set for a passing candidate; oxide 5 A): a_keV_H with the dose effect:
| fluence | default rule | weak rule (rho_dechannel = 2 N_Si) |
|---|---|---|
| 1.2e13 | -28 ... -42 % | -2, -1, -5, -6, -7 % (within 10 %) |
| 7.6e13 | -26 ... -45 % | -6, -5, -2, 0, +2 % (within 10 %) |
| 1.3e14 | -20 ... -42 % | -8, -7, -5, -5, 0 % (within 10 %) |
ADDITION after the result was seen (addition.py; Part 1 ran the two lowest fluences with damage off
only): the same two curves WITH the dose model, oxide 5 A:
| curve | a_keV_H, weak rule | a_keV_H, default rule | srim, weak rule | srim, default rule |
|---|---|---|---|---|
| 8.1e10 | -5, -5, -10 % (within 10 %) | -5, -6, -10.5 % | +3, +2, -8 % (within 10 %) | +3, +1, -8 % (within 10 %) |
| 1.2e12 | -3, -1, -9, -8, -10.4 +- 0.7 % | -3, -9, -17, -16, -18 % | +8, +6, -7, -11, -17 % | +7, -5, -15, -16, -22 % |
So with the weak rule applied at every fluence a_keV_H is within 10 % on FOUR of the five single
arsenic curves at 5 A and misses the fifth (1.2e12) at one level by 0.4 point; srim with the weak
rule: three of five (8.1e10, 7.6e13, 1.3e14). The deep tail of a_keV_H is still low: concentration
0.5-0.8 of the SIMS at 400-450 nm (srim: 0.04-0.4).
What this is and is not:
- It is NOT a verified arsenic stopping. The same reading failed all five arsenic curves of Cai et
  al. in Phase 5x, which was run WITH DAMAGE OFF (15-180 keV, 1e13, 16 A oxide, levels relative to the
  maximum; at 50 keV on axis its two upper levels were 11-20 % too deep). Posselt's data now show
  that on-axis arsenic at 1.2e13 is already 23 % shallower than at 1.2e12, so "damage is small at
  1e13" (the premise of Phase 5x Part 1) does not hold on axis, and upper levels too deep is what
  missing damage produces. The discriminating test (the readings with the weak rule against Cai's
  curves at absolute levels) was run in Phase 5am: not confirmed; see there. Which column, unit and table of the TU Wien parameter
  list is right is still unknown (MISSING.md), and a reading picked because it fits one data set at
  one assumed oxide is a fit, not a source (R2, R5).
- The readings with the best deep tail (f_eV_W, f_keV_W: 0.74-1.03 of the SIMS at 400-450 nm, levels
  from C / fluence 10^4.25 down within 4 %) miss only the top level (-10 to -12 %): the table can
  give the long tail that srim cannot; no reading gives top and tail together better than a_keV_H.
- All of this uses the samples of Phase 5aj and their assumed oxide; arsenic on axis moves by tens
  of percent between 0 and 15 A.
Nothing is adopted; no default, no preset.

## Phase 5am - arsenic stopping candidates WITH the dose model against Cai's arsenic curves, absolute levels (2026-11-16)
Branch phase5am-arsenic-cai-damage. METRIC.md and the script committed before the runs (634ec56). Logs:
validation/phase5am/compare_cai_damage.log, addition.log. As 1e13 (Cai et al., Figs. 5, 6), oxide 16 A
as the paper states for its simulations, 102,400 ions, depth at 3e17 / 1e17 / 3e16 cm^-3.
Curves fitted (15 keV 0/0, 50 keV 0/0, 180 keV 0/0, 15 keV 8/30, 100 keV 8/30) and largest deviation:
| stopping | damage off | weak rule | default rule |
|---|---|---|---|
| srim | n n n Y n (26 %) | n n n Y n (29 %) | none (47 %) |
| a_keV_H | n Y n Y n (23 %) | none (27 %) | none (45 %) |
| f_eV_W | n Y n Y n (30 %) | n n n Y n (25 %) | none (46 %) |
| f_keV_W | n Y n Y n (28 %) | n n n Y n (23 %) | none (46 %) |
As 50 keV 0/0 in detail (3e17, 1e17, 3e16): a_keV_H off +8, +2, -4 % (fits); weak rule +4, -14, -19 %;
default rule -18, -44, -43 %; srim: off +13, +6, -5 %; weak rule +8, -12, -17 %. Errors 0.2-2 % (a few of
5-9 % on flat parts).
RESULT by the statements fixed beforehand: no pair passes. THE CHECK of Phase 5al (a_keV_H with the
weak rule): NOT CONFIRMED (0 of 5 curves; on the 50 keV on-axis curve it is 14-19 % too shallow, and
the same reading WITHOUT damage fits that curve).
ADDITIONS after the result was seen (addition.py): Cai's on-axis curves with other oxides (srim and
a_keV_H; the paper states 16 A for its simulations, the wafers' oxide was not measured), and the two
measured 50 keV profiles compared directly.
| curve, oxide | no damage (srim / a_keV_H) | weak rule (srim / a_keV_H) | default rule (srim / a_keV_H) |
|---|---|---|---|
| 50 keV, 16 A | +13, +6, -5 / +8, +2, -4 % | +8, -12, -17 / +4, -14, -19 % | -16, -44, -44 / -18, -44, -43 % |
| 50 keV, 10 A | +30, +24, +3 / +23, +19, +7 % | +18, 0, -11 / +17, -2, -9 % | -11, -36, -37 / -12, -36, -37 % |
| 50 keV, 5 A | +50, +38, +6 / +30, +36, +17 % | +32, +11, -4 / +25, +13, +2 % | -5, -30, -27 / -5, -29, -30 % |
| 180 keV, 16 A | +14, +18 / +6, +21 % | -10, -8 / -11, -10 % | -34, -47 / -35, -45 % |
| 180 keV, 10 A | +41, +22 / +15, +33 % | 0, 0 / -2, -2 % (within 10 %) | -31, -43 / -32, -42 % |
| 180 keV, 5 A | +64, +25 / +28, +41 % | +11, +8 / +12, +9 % | -28, -39 / -30, -38 % |
The two measured 50 keV on-axis profiles at equal C / fluence (data only): Posselt 1.2e13 / Cai 1e13 =
131 / 106, 184 / 150, 247 / 224, 311 / 289, 376 / 351 nm: Posselt's is 24, 23, 10, 8, 7 % deeper.
What the numbers show:
- The default de-channeling rule fails every on-axis curve of Cai at every oxide tried (5, 10, 16 A)
  and with both stoppings, 5-47 % too shallow, as on Posselt's samples: for arsenic at 1e13 it is too
  strong on both data sets.
- Cai's 180 keV curve agrees with Posselt about the weak rule: it brackets the SIMS between 5 and
  16 A (+11 / +8 % and -10 / -8 %) and fits at 10 A; no damage is 14-64 % too deep at every oxide.
- Cai's 50 keV curve does not: with the weak rule no oxide tried brings all three levels within
  10 % (16 A: +4 to +8 at the top, -12 to -19 below; 10 A: +17 to +18, 0, -9 to -11; 5 A: +25 to +32,
  +11 to +13, 0); the simulated profile is too steep there. Without damage the three table readings
  fit it at 16 A (srim: top level +13 %), and are 19-50 % too deep at the upper levels at 5-10 A.
- So "the two data sets disagree" is true for the 50 keV curve only, and there the measured
  profiles themselves differ in shape (Posselt 24 % deeper near the top, 7 % in the tail), which an
  oxide change in the simulation (21-27 points at every level per 10 A) does not reproduce.
- The stopping readings matter on Cai's curves too: up to 17 points at 180 keV without damage, and
  they turn srim's near-miss at 50 keV (no damage, 16 A) into a fit.
- At 15 keV on axis every candidate is 7-29 % too shallow with 16 A, and at 5 A the top level is
  14-33 % too deep (the paper mentions 3 A for its low-energy arsenic wafers).
Conclusion: a_keV_H with the weak rule is NOT confirmed by the pre-set check (16 A) and stays an
unverified reading. For arsenic on axis near 1e13: "weaker than the default" holds on both data
sets at every oxide tried; the five times weaker rule is compatible with Posselt's five curves
(5 A) and with Cai's 180 keV curve (10 A), and not with Cai's 50 keV curve at any oxide tried (5, 10,
16 A only). Nothing is adopted.

## Phase 5an - presets 'phosphorus_imsil' and 'arsenic_weak' (the user's decision, 2026-11-16)
Branch phase5an-presets. The user decided to add the phosphorus and arsenic settings as named,
opt-in presets; defaults are unchanged. No new physics and no new comparison: a preset is exactly
the options it names.
- 'phosphorus_imsil' = stopping='hobler', hobler_table='imsil', f_rec = 0.8, n_sat = N_Si, rho_dechannel
  = 2 N_Si, amorphous_density = 2e22: candidate D3 of Phases 5r / 5ai. Re-run through the preset, the
  Phase 5ai run (P 25 keV, 1.2e14, 7 deg, 10 A oxide, 102,400 ions) comes out bit for bit.
- 'arsenic_weak' = default stopping, rho_dechannel = 2 N_Si, amorphous_density = 2e22: the "weak rule"
  runs of Phases 5aj / 5ak / 5am. The Phase 5aj run (As 50 keV, 7.6e13, on axis, 5 A, 409,600 ions) comes
  out bit for bit (validation/phase5an/preset_identity.log).
- Both keep amorphous_layers() on the default criterion (2e22), which otherwise would follow
  rho_dechannel; that criterion with these presets has NOT been compared with any measurement.
- Refused: a preset for another ion; a preset together with f_rec / n_sat / rho_dechannel /
  amorphous_density, damage_model or dechanneling.
Regression (validation/phase5an/regress.sh): 83 tests (one new); gate4 identical to the reference log;
three cached runs made without presets reproduced bit for bit.
What the presets were checked against, and their limits: README.md ("Recommended settings"), and
the phases named above. They are CALIBRATIONS (R5): phosphorus and arsenic in (100) silicon, at the
energies and doses of those data; the unverified arsenic table reading of Phase 5al is NOT part of
'arsenic_weak'.
ADDITION (after a review of the settings page; validation/phase5an/seq_presets.py): the six measured
sequence curves of Posselt 2005 (Phase 5ak quantities, oxide 5 A, hand-over 'continue') run with the
PRESETS as they are, i.e. boron steps with the default de-channeling rule, arsenic steps with the weak
one: arsenic after boron 1 of 3 curves (R off by up to 16 %), boron after arsenic 0 of 3 (R +19 to +22 %
at the top levels, -12 to -29 % below). Phase 5ak, same rule in both steps: weak 5 of 6, default 0 of 6.
So the presets do not cover sequences; for those the boron step needs rho_dechannel = 2 N_Si as well
(README.md says so). implant_kadm refuses the two dose presets (they are options of implant_si).

## Phase 5ao - arsenic channel stopping: figure readings, then the set found printed (2026-11-16)
Branch phase5ao-arsenic-hobler-murthy. METRIC.md and its two additions were committed before any
result was read.
1. Hobler and Murthy 2000, Figs. 1-3, measured in pixels (read_figs.py; check: 1.502 / 0.806 / 0.550
   where the paper prints 1.5 / 0.8 / 0.55): arsenic k/k_L = 0.994, (k/k_L) x_nl = 0.295, f = 0.398 (eq. 6:
   0.427). The paper states neither the exponent q nor the energy of that x_nl: taken alone, an
   incomplete set (hobler_table='hobler_murthy_fig' refuses to run without hobler_q, hobler_e_ref, hobler_f).
2. Web search (asked by the user). Two open sources of TU Wien, read:
   - IMSIL manual 2021-09 (G. Hobler), sect. 3.5, 5.9 (and parts of 3.3, 5.7): default f = 1.37 / Z1^(1/3); x_nl defaults
     0.15 / 0.32 at 1 eV / 1 keV (boron) and 0.25 / 0.50 at 1 eV / 1 MeV (phosphorus), which confirm
     the sets in the code (q = 0.110, 0.050); arsenic "according to" Hobler and Murthy, no number;
     damage defaults f_rec: B 0.3, BF2 1.2, Si and P 0.8, As 2.0; saturation default: none.
   - W. Bohmayr, dissertation TU Wien 1995, Table 2.5 (Hobler's stopping parameters): As k_corr 1.00,
     f 0.40, q 0.00, y_nl 0.30 eV^-q (P: 1.30, 0.55, 0.05, 0.25; B, BF2: 1.50, 0.60, 0.12, 0.16), with
     eqs. 2.31 (S_e = k_corr k sqrt(E), k from Lindhard and Scharff) and 2.42-2.47 = the model coded.
     Read: the section text, eqs. 2.31, 2.42-2.47 and both tables as images at full size. Eq. 2.42 prints
     a_OR = a_I / 3 where every other source has a / 0.3: taken as a lost decimal point, because the
     phosphorus row then equals Herzog's set and the arsenic f equals the point of Hobler and Murthy's
     Fig. 3, which is defined on a_ZBL / 0.3. Of the IMSIL manual, sect. 3.5 and 5.9 were read in full,
     sect. 3.3 and 5.7 for the parameters quoted here only. It agrees with the three figure readings and supplies q = 0.
     Table 2.6 (damage): N_sat, f_rec = B 4e21, 0.125; BF2 5e22, 1.2; P 2e22, 1.0; As 5e22, 2.0
     (the code has Hoessinger's 0.139 for boron and 2.1 for arsenic; not changed).
   The arsenic row is now in the 'imsil' table (stopping='hobler', hobler_table='imsil'; opt-in,
   CALIBRATION). The primary paper (Simionescu et al. 1995) is still not held.
3. Sensitivity to the inputs the figures leave open (compare_fig.py, addition.py; eight sets: f point or
   eq. 6, q from 0 to 0.245, reference energy 10 to 873 keV). Spread between the eight sets, per level
   (largest minus smallest deviation, points): Posselt 8.1e10: 8, 6, 3; 1.2e12: 8, 6, 3, 4, 5; Cai 8/30: 2-5;
   Cai 50 keV on axis: 3-6; Cai 180 keV on axis: 10, 10 without damage and 5, 8 with the weak rule. The
   pre-set threshold (10 points) is not exceeded, but it is reached (9.7 and 9.8) on the 180 keV
   curve, in cells whose jackknife errors are up to 24 points; and there f alone (0.40 against
   0.427, sets p0 and e0) moves one level by 10 points (-9.0 +- 0.7 against +0.8 +- 0.3). So: the
   unstated inputs move the profiles by up to about 10 points, mostly 2-8.
4. The sourced set ('imsil', = set p0) against srim, deviation in depth from SIMS, 102,400 ions
   (409,600 at 7.6e13 and 1.3e14); levels and oxides as fixed in METRIC.md:
| curve | srim | 'imsil' arsenic |
|---|---|---|
| Posselt 50 keV [001], 8.1e10, no damage, 5 A | +2, +4, -8 % (fits) | -13, -6, -7 % |
| Posselt, 1.2e12, no damage | +5, +9, -4, -7, -18 % | -11, -1, -3, 0, -1 % |
| Cai 15 keV 8/30, 1e13, 16 A | +3, +1, -4 % (fits) | +2, +4, 0 % (fits) |
| Cai 100 keV 8/30 | -4, -5, -11 % | -7, -8, -13 % |
| Cai 50 keV on axis, no damage | +13, +6, -5 % | +5, +4, +2 % (fits) |
| Cai 50 keV on axis, weak rule | +8, -12, -17 % | +1, -15, -14 % |
| Cai 180 keV on axis, no damage | +14, +18 % | -9, +34 % |
| Cai 180 keV on axis, weak rule | -10, -8 % | -10, -6 % (fits) |
| Posselt 1.2e13, weak rule, 5 A | +3, +4, -1, -5, -12 % | -2, 0, -3, -3, -3 % (fits) |
| Posselt 7.6e13, weak rule | -5, -3, -1, 0, +1 % (fits) | -5, -4, -1, +1, +3 % (fits) |
| Posselt 1.3e14, weak rule | -5, -5, -4, -2, 0 % (fits) | -6, -5, -4, -2, -1 % (fits) |
| Posselt 1.2e13-1.3e14, default rule | 18-45 % too shallow | 19-44 % too shallow |
   ADDITION after the result was seen (lowdose.py), the two lowest fluences WITH the weak rule: 8.1e10:
   srim +3, +2, -8 % (fits), 'imsil' -13, -7, -8 %; 1.2e12: srim +8, +6, -7, -11, -17 %, 'imsil' -12, -5,
   -5, -3, -2 %.
   Statistical errors (jackknife) are 0.2-2 points in most cells, larger in a few (the logs have them).
   As fixed in METRIC.md (Addition 2), curves A-C (the first eight rows): srim has every level within
   10 % on 2 of 8 curves, largest deviation 18 %; 'imsil' on 3 of 8, largest deviation 34 % (Cai
   180 keV on axis without damage, deepest level). One of the three is not a separable difference:
   Cai 180 keV with the weak rule, 'imsil' -9.6 +- 4.2 against srim -10.4 +- 2.3 at the same level.
What the numbers show:
- The deep channelling tail is repaired: at the deepest levels of Posselt's 1.2e12 and 1.2e13 curves
  'imsil' is within 1-3 % where srim is 12-18 % short.
- Near the top of the low-dose on-axis profiles 'imsil' is 11-13 % too shallow (srim +2 to +8 %), so
  it misses the 10 % rule at the two lowest fluences.
- Posselt's five fluences with the weak rule and 5 A oxide: 'imsil' fits 3 of 5 (largest miss 13 %),
  srim fits 3 of 5 (largest miss 17 %): different curves, the same count.
- Cai: 'imsil' fits the 50 keV on-axis curve without damage and the 180 keV one with the weak rule;
  the 50 keV curve with the weak rule fits with neither; off axis at 100 keV 'imsil' is 2-4 points
  shallower than srim (k/k_L = 1.0 is not the SRIM stopping).
- The default de-channeling rule fails with either stopping.
Regression (regress.sh, run again after the last code change): 84 tests; gate4 identical to the
reference log; three cached runs reproduced bit for bit. Nothing is a default, no preset is changed.

## Phase 5ap - the SIMS profiles of Bohmayr's dissertation: stated oxide, tilt and twist (2026-11-16)
Branch phase5ap-bohmayr-sims; METRIC.md committed before the runs. Seven SIMS profiles digitised from
the GIF figures of chapter 6 (digitise.py; integrals 0.88-1.04 of the stated doses; reading error about
1 pixel). 102,400 ions, oxide and angles as printed, depth from the oxide surface (assumed), deviation
in depth at fixed concentrations, jackknife errors in the log (mostly 0.2-2 points).
| curve | default | preset | note |
|---|---|---|---|
| B 40 keV, 5e13, 7 / 0 (printed 180), 10 nm oxide | -2, -7, -10, -9, -11 % | boron_imsil: -4, -6, 0, +1, +1 %: FITS (with twist read as 0; not with 45) | twist 45 instead: preset -6, -13, -7, +1, -1 % |
| P 50 keV, 3e14, 7 / 0, 10 nm | +2, -2, -8, -18, -24 %, lowest level not reached | phosphorus_imsil: -1, +1, +2, 0, +14 +- 7, +4 %: five of six levels within 4 %, one miss | twist 45: -1, +1, +1, 0, +10, 0 % |
| As 50 keV, 1e14, 7 / 0, 10 nm | -1, -10, -12 % | arsenic_weak: -3, -8, -7 %: FITS; 'imsil' stopping + weak rule: -5, -10, -8 %: FITS | twist 45: the same within 2 points |
| As 30 keV, 1e14, 30 / 0, 10 nm | -10, -13 % | arsenic_weak -12, -12 %; 'imsil' + weak -13, -13 % | every setting 10-14 % too shallow |
| B 280 keV, 5e13, 7 / 63, 10 nm (no verdict) | +8, +6, +2, -3, -6 % (within 10 %) | boron_imsil REFUSES (Bethe-Bloch guard, 1.9 %) | - |
| B 5 keV, 5e13, 7 / 22, no oxide (no verdict) | +30, +25, +19, +9, -2 % | boron_imsil +28, +22, +17, +13, +4 % | with 15 A oxide +26 to +14 % |
| B 10 keV, the same (no verdict) | +25, +18, +13, +2 % | boron_imsil +20, +15, +13, +6 % | with 15 A oxide +26 to +16 % |
Verdicts fixed beforehand (nominal rows): boron_imsil fits its curve (1 of 1); arsenic_weak fits 1 of 2;
the Phase 5ao option ('imsil' stopping + weak rule) fits 1 of 2; phosphorus_imsil does not fit by the
rule (one level of six at +14 +- 7 %); the default fits none of the four.
ADDITIONS after the result was seen (addition.py):
- Depth origin (assumed in METRIC: oxide surface). Centre of the region above 70 % of the maximum,
  simulated / measured: B40 +2.5 %, P50 +1.0 %, As50 -4.2 %, As30 -13.0 % with depth from the oxide
  surface; -4, -15, -31, -56 % if it were from the silicon surface. So the oxide-surface reading is
  right, and the verdicts above do not hinge on it. For As30 the MAXIMUM itself is 13 % too shallow:
  the whole profile is shifted, not only its tail.
- Phosphorus 50 keV, what the preset gains from what (same levels):
  | setting | deviation |
  |---|---|
  | default | +2, -2, -8, -18, -24 %, lowest level not reached |
  | IMSIL stopping, default dose model | -2, -6, -11, -21, -17, -19 % |
  | IMSIL stopping, f_rec 0.8, N_sat = N_Si, default rule | -2, -5, -12, -17, -17 +- 8, -16 +- 38 % |
  | preset (the same with the weak rule) | -1, +1, +2, 0, +14 +- 7, +4 % |
  The stopping and the damage numbers do not remove the shortfall; the weak rule does.
What the numbers show:
- First comparison with a thick, stated oxide (10 nm). The presets hold: boron within 6 %, arsenic
  at 50 keV within 8 %, phosphorus within 4 % at five of six levels. The default is 9-24 % too
  shallow in the tails of all three ions, the same direction as on the thin-oxide data.
- So the weak de-channeling rule is not an artefact of the unknown thin oxides of the earlier data.
  For phosphorus (3e14) the additions isolate it: 17-21 % too shallow in the tail with the default
  rule whatever the stopping and damage numbers, within 4 % (one level +14 +- 7) with the weak rule.
  For arsenic (1e14) the evidence is MARGINAL: default -1, -10, -12 % against -3, -8, -7 %, a gain of
  2-5 points, and the two 'fits' rest on levels at -8 to -10 %.
- Arsenic 30 keV at 30 deg tilt: all three settings are 10-14 % too shallow and equal to each
  other, so this is not the dose model or the channel stopping. Not explained: at this energy much
  of the profile lies within 30-50 nm, where the oxide thickness, the depth origin of the SIMS and
  its surface transient all matter (the dissertation's own simulation is also too shallow in the
  tail of this figure).
- Boron 5 and 10 keV on a bare surface: 13-30 % too deep at the upper levels against the SIMS
  curve digitised (primary beam at 0 deg, 2 keV primary ions). The figures show a second SIMS
  measurement of the same implants (primary beam at 40 deg) that lies clearly deeper than the first;
  it was not digitised, so how the simulation compares with it is not quantified. No verdict (as
  fixed); the data cannot decide at the 10 % level.
- Twist: with 45 instead of 0 the boron curve changes by up to 7 points at one level, phosphorus and
  arsenic by less than 4.
No code was changed in this phase.

### Phase 5ap, investigation: arsenic 30 keV at 30 deg tilt (asked by the user, 2026-11-16; as30.py, as30.log)
Diagnosis only (no rule fixed beforehand, nothing adopted). 102,400 ions; deviation from the SIMS of
Bohmayr's Fig. 6.24 in: centre of the top 30 % of the profile / depth at 1e19 / depth at 3e18.
| run | deviation | maximum against SIMS |
|---|---|---|
| amorphous (TRIM) engine, 10 nm oxide, tilt 30 | -10 / -10 / -13 % | +35 % |
| crystal, arsenic_weak, 10 nm oxide, tilt 30 (nominal) | -13 / -12 / -12 % | +32 % |
| crystal, no damage | -17 / -13 / -4 % | +33 % |
| amorphous, 5 nm oxide / no oxide, tilt 30 | -8 / -8 / -12 % and -6 / -7 / -10 % | +27, +23 % |
| amorphous, 10 nm oxide, tilt 7 / tilt 0 | +5 / 0 / -5 % and +5 / 0 / -4 % | +26, +25 % |
| crystal, arsenic_weak, 10 nm oxide, tilt 20 | -6 / -6 / -7 % | +27 % |
| crystal, arsenic_weak, 10 nm oxide, tilt 7 | 0 / -2 / -3 % | +22 % |
For comparison, As 50 keV at 7 deg (Fig. 6.14): amorphous -1 / -1 / -10 %, crystal with the preset
-4 / -3 / -8 %, maximum +35 and +29 %.
The dissertation's OWN simulation, read from the figures (their_sim.py: the step line, 69 and 68 steps;
its integral is 0.99e14 and 0.87e14):
| figure | their simulation against the SIMS | ours (crystal, preset) | ours (amorphous) |
|---|---|---|---|
| As 30 keV, 30 deg (Fig. 6.24) | -3 / -4 / -6 %, maximum +42 % | -13 / -12 / -12 %, +32 % | -10 / -10 / -13 %, +35 % |
| As 50 keV, 7 deg (Fig. 6.14) | 0 / -1 / -3 %, maximum +16 % | -4 / -3 / -8 %, +29 % | -1 / -1 / -10 %, +35 % |
What this shows:
- The shortfall is not specific to the crystal, damage or channel-stopping models: the amorphous
  engine (SRIM-2013 physics, checked against the reference) has the same 10-13 %; so has the run with
  the IMSIL arsenic stopping (-13, -13 %) and the one with twist 45 (-11, -12 %).
- Its size is that of the tilt effect, cos 30 deg = 0.87: run at 7 deg (or 0), both engines here
  reproduce the measured depths within 0-5 %. The oxide explains at most 3-4 points.
- BUT the dissertation's own simulator, at the stated 30 deg, is within 3-6 % of the SIMS, i.e. about
  8-10 % deeper than ours, while at 50 keV and 7 deg the two simulators agree within 1-4 % at the
  maximum and the first level. So "the wafer was not at 30 deg" does not follow: a peer simulator
  with the same nominal inputs reproduces the measurement.
- Three possibilities remain, and the data held cannot decide between them: (i) simulation and
  measurement of that figure share a geometry that is not a 30 deg tilt in the sense used here
  (its Fig. 6.25 shows the beam in a {100} plane, 30 deg from the normal, which is what the twist-45
  row ran); (ii) the two simulators differ in the range of 30 keV arsenic through 10 nm of oxide
  (stopping in the oxide, low-energy collisions), which matters less at 50 keV; (iii) the SIMS depth
  scale. Against (ii) as a general range error: Cai's 15 keV arsenic profile at 8 / 30 fits within
  4 % with the same engine (Phase 5x / 5aa).
- In both arsenic figures every simulation, theirs included, has a maximum 16-42 % above the SIMS:
  the measured profiles are lower and broader than any simulated one (SIMS broadening of a shallow
  profile is a possible cause, not shown).
The by-eye remark in the main Phase 5ap text ("the dissertation's own simulation is also too shallow
in the tail of this figure") is replaced by the numbers above: it is 4-6 % too shallow there.

## Phase 5aq - range against tilt angle: SIMS tables of Claudio's thesis against the amorphous engine (2026-11-16)
Branch phase5aq-tilt-range; METRIC.md committed before the runs. Data: G. Claudio, PhD thesis, University
of Surrey 2004, Tables 6-7 and 6-11 (R_p from SIMS on wafers pre-amorphised with Ge; stated accuracy 5 %).
Amorphous engine, no oxide, 102,400 ions per tilt; statistical errors of the simulated values 0.1-0.3 nm.
| ion | tilt | measured R_p, ratio to tilt 0 | simulated maximum, ratio | deviation of the ratio | cos(tilt) |
|---|---|---|---|---|---|
| Sb 70 keV | 15 | 35.8 nm, 0.942 | 39.0 nm, 0.965 | +2.4 % | 0.966 |
| | 30 | 31.9, 0.839 | 34.8, 0.859 | +2.4 % | 0.866 |
| | 45 | 25.3, 0.666 | 28.2, 0.697 | +4.7 % | 0.707 |
| | 60 (not judged) | 16.6, 0.437 | 19.8, 0.489 | +12 % | 0.500 |
| B 10 keV | 15 | 39.8, 0.954 | 41.0, 0.966 | +1.2 % | 0.966 |
| | 30 | 33.5, 0.803 | 36.7, 0.865 | +7.6 % | 0.866 |
| | 45 | 28.0, 0.671 | 30.0, 0.707 | +5.3 % | 0.707 |
| | 60 (not judged) | 17.5, 0.420 | 22.8, 0.536 | +28 % | 0.500 |
(With the mean depth instead of the maximum the boron deviations are larger: +11, +15 %; antimony +3, +6 %.)
At tilt 0: antimony simulated maximum 40.5 nm against 38.0 (+6.5 %; mean 42.7, +12 %); boron 42.4 against
41.7 (+1.8 %).
VERDICT fixed beforehand (ratios within 5 % at 15, 30, 45 deg): antimony AGREES at all three; boron agrees
at 15 deg and DOES NOT at 30 and 45 deg (+7.6, +5.3 %).
What the numbers show:
- The outcome fixed beforehand is MIXED: four of the six judged ratios agree (antimony at 15, 30, 45 deg,
  boron at 15 deg), boron at 30 and 45 deg does not (+7.6, +5.3 %). By METRIC the tilt handling is
  therefore "in question" for boron at 30-45 deg at the level of 5-8 %.
- In an amorphous target the simulated maximum scales with cos(tilt) by geometry (0.965, 0.859-0.865,
  0.697-0.707). What the antimony rows show is that the MEASUREMENT follows cos(tilt) within 2-5 %: a
  real 30 deg implant of a heavy ion has about 0.84 of the untilted depth. For boron the measured
  range falls faster than cos(tilt) (0.80 at 30 deg), which geometry alone cannot give; the thesis
  does not explain it (the first 7 nm of its SIMS are unreliable; how R_p was taken from the curves
  is not said).
- Absolute, at tilt 0: antimony +6.5 % (maximum) or +12 % (mean), boron +1.8 %.
ADDITIONS after the result (not in METRIC):
- Direction: wherever the two differ, the measured tilted profiles are SHALLOWER than the simulated
  ones. The retained doses of the boron table (0.94, 0.90, 0.74 of the dose at 30, 45, 60 deg) compare
  with the simulated fraction of ions stopped (0.95, 0.90, 0.81). The width column of the tables is a
  full width (factor 2.4 in the thesis): simulated 2.355 sigma is within about 7 % of it at every tilt.
- The thesis (sect. 3.2) reports a published observation we have not read: Antony and Keenan (1995)
  found for arsenic against tilt angle that TRIM "underestimated the projected range and the peak
  location". That is the direction of our As 30 keV / 30 deg result, from an independent source.
Bearing on Phase 5ap (As 30 keV at 30 deg, Bohmayr Fig. 6.24, measured 13 % deeper than simulated):
- what is now established: the cos(tilt) reduction is real for a heavy ion, so a profile at a true
  30 deg cannot be explained by "tilt has less effect than cos";
- what is untouched: Claudio's wafers have no arsenic and no thick oxide, so "the simulators differ
  for 30 keV arsenic through 10 nm of oxide" is neither supported nor excluded by this phase. What
  brackets it is in earlier logs: the amorphous engine is within 1 % at the maximum for As 50 keV
  through the same oxide (as30.log), and Cai's 15 keV curve at 8 / 30 (16 A oxide) is within 4 %;
- Bohmayr's own simulator matching the SIMS at 30 deg, and the reported finding of Antony and Keenan,
  both speak for a real effect that SRIM-type ranges miss for tilted low-energy arsenic; the antimony
  data here speak against a general one. OPEN. The paper of Antony and Keenan is the next thing to
  read. Nothing is changed.

## Phase 5ar - BF2 in the crystal engine, model A "boron with BF2 damage numbers" (2026-11-16)
Branch phase5ar-bf2; METRIC.md committed with the code before any comparison run. The user chose model A
only, as an explicit option (implant_si('BF2', ..., bf2_damage='bohmayr')), no preset.
Model: the boron atom of the molecule at E0 m_B / m_BF2 = 0.2247 E0; fluorine not followed; damage numbers
of the molecule f_rec 1.2, N_sat 5e22 (Bohmayr Table 2.6; CALIBRATION of another simulator). 102,400 ions.
Regression (regress.sh): 85 tests (one new); gate4 identical to the reference log; three cached runs
bit for bit.
Deviation in depth from SIMS at the fixed levels (Tian 1e13: simulated / measured concentration at 60,
100, 125 nm), with the preset 'boron_imsil'; jackknife errors 0.2-1.3 points unless given:
| curve | boron alone (no fluorine) | model A | model A, weak rule |
|---|---|---|---|
| Bohmayr, BF2 40 keV, 5e13, 7 / 63, 10 nm oxide | -7, -8, -6, -1, +3 %: fits | -7, -12, -15, -13, 0 % | -7, -9, -6, -6 +- 9, +2 %: fits |
| Tian, BF2 65 keV, 1 / 0, 1e13, bare | 0.69, 0.88, 1.11 | 0.74, 0.99, 1.16 | 0.69, 0.89, 1.12 |
| Tian, 5e14, bare | +40, +41 % | +10, +3 %: fits | +32, +29 % |
| Tian, 2e15, bare | +29, +28 % | +7, +3 %: fits | +21, +17 % |
| Tian, 8e15, bare (no verdict: 4 points) | +13 % | +5 % | +8 % |
With the default stopping instead of the preset: model A +11, +4 % (5e14) and +10, +3 % (2e15), i.e. one
level just outside; Bohmayr's curve 12-15 % too shallow at the lower levels with every damage setting.
Sensitivity, Tian with a 16 A oxide: model A +3, -2 % (5e14), +7, +1 % (2e15), +5 % (8e15); boron alone
+17, +18 % and +18, +15 %; the 1e13 ratios become 1.37, 1.03, 0.87 (model A) against 0.74, 0.99, 1.16 bare.
VERDICT fixed beforehand (model A with boron_imsil, nominal rows): fits 2 of 4 curves (Tian 5e14 and
2e15; the 5e14 one MARGINALLY: +9.6 % at one level, where the reading error of the SIMS depth alone is
about 1 %, each SIMS depth rests on two digitised points, and the default stopping gives +10.8 %); "needed" on those two (boron alone is 28-41 % too deep there); "does harm" on one (Bohmayr's
5e13 curve, which boron alone fits and model A makes 12-15 % too shallow at three levels).
What the numbers show:
- The robust result is the GAIN at 5e14-8e15 near the axis: 28-41 % too deep without the fluorine
  damage, 3-10 % with model A (3-7 % with a 16 A oxide), with numbers fitted in another simulator and
  nothing adjusted here. Whether a given level lands inside 10 % is within the reading error.
- At 5e13 through 10 nm of oxide model A is 12-15 % too shallow at three levels; boron alone, or
  model A with the five-times-weaker rule, fits; that weaker rule is 17-32 % too deep on Tian's
  curves. What was run is two rule strengths at one (f_rec, N_sat) pair, on curves that differ in
  dose, oxide, tilt and energy; no value in between was tried. Two cautions: Bohmayr's numbers were
  fitted in a simulator whose de-channeling constant is not printed, so pairing them with this
  code's default rule is a transfer (R5); and Bohmayr's curve is 6-7 % too shallow at its top level
  with EVERY setting, before any damage effect. Whether following the fluorine atoms (model B) would
  change the 5e13 result is not tested.
- Tian's 1e13 curve fits with no setting: the simulated profile is 26-33 % low at 60 nm on a bare
  surface and 27-37 % high with a 16 A oxide. It is governed by the unknown oxide, not by the BF2
  model (damage hardly matters at 1e13: boron alone and model A differ by 0.05-0.11).
- Limits of the data: Tian's digitised curves are sparse (8, 11 and 4 points; none beyond 0.13 um)
  and their y calibration is flagged (factor 1.065); the comparison uses two levels per curve.
Nothing becomes a default; no preset is added.

## Phase 5as - BF2 amorphous-layer thickness against Tian's measured points (2026-11-16)
Branch phase5as-bf2-thickness; METRIC.md, the data file and the script committed before the runs. Eleven
measured points of Tian et al. 1998, Fig. 8 (5 RBS, 6 differential reflectometry). Model A of Phase 5ar with
the preset 'boron_imsil', 7/30, no oxide, 3 seeds of 25,600 ions (seed-to-seed spread 0.1-0.7 nm).
| energy, dose | measured (RBS / reflectometry) | model A, criterion 0.2 N_Si | 0.3 | 0.4 | boron alone |
|---|---|---|---|---|---|
| 65 keV, 5e14 | 80 / 80 nm | 52.5 nm (-34 %) | no layer | no layer | no layer |
| 65 keV, 2e15 | 90 / 103 | 86.2 (-4 / -16 %) | 78.4 | 71.1 | no layer |
| 65 keV, 8e15 | 100 / 120 | 102.4 (+2 / -15 %) | 97.5 | 93.6 | no layer |
| 35 keV, 5e14 | 40 / - | 30.2 (-25 %) | no layer | no layer | no layer |
| 35 keV, 8e15 | 70 / 70 | 63.0 (-10 %) | 59.4 | 56.4 | no layer |
| 15 keV, 5e14 | - / 27 | 13.7 (-49 %) | no layer | no layer | no layer |
| 15 keV, 8e15 | - / 45 | 32.6 (-28 %) | 30.4 | 28.7 | no layer |
FITTED by the rule fixed beforehand (within 10 % or the reading uncertainty): criterion 0.2: 2 of 5 RBS
points, 0 of 6 reflectometry points; 0.3 and 0.4: 1 of 5 and 0 of 6. (35 keV, 8e15 misses by a hair: 63.0
against 70 with a tolerance of 7.) Sensitivity: 5e14 at 1/0 instead of 7/30 changes the thickness by
less than 1 nm.
One count turns on rounding: the 35 keV, 8e15 point is listed as 70 nm and reads 69.8 on the image; with
69.8 it would pass (3 of 5 RBS, 1 of 6 reflectometry). The difference is 0.2 nm against a reading
uncertainty of 3 nm.
ADDITION after the result was seen (addition.py): the amount of damage, and the criterion 0.1 N_Si (the
amorphisation level of Tian's own Table I):
| energy, dose | measured (RBS / refl.) | maximum C / N_Si | thickness at 0.10 | at 0.15 | at 0.20 |
|---|---|---|---|---|---|
| 65 keV, 5e14 | 80 / 80 nm | 0.24 | 75.0 nm | 64.4 | 52.5 |
| 65 keV, 2e15 | 90 / 103 | 0.67 | 95.7 | 90.5 | 86.2 |
| 65 keV, 8e15 | 100 / 120 | 0.99 | 108.8 | 105.2 | 102.4 |
| 35 keV, 5e14 | 40 / - | 0.26 | 43.7 | 37.1 | 30.2 |
| 35 keV, 8e15 | 70 / 70 | 0.99 | 68.0 | 65.2 | 63.0 |
| 15 keV, 5e14 | - / 27 | 0.26 | 21.2 | 17.3 | 13.7 |
| 15 keV, 8e15 | - / 45 | 0.99 | 35.7 | 34.0 | 32.6 |
With 0.10 nine of the eleven points are within 10 % (the two 15 keV points stay 21 % too thin); with
0.15 five; with 0.20 two. (Not a pre-set verdict.)
What the numbers show:
- With the code's criterion (0.2 N_Si) model A makes the BF2 layers too thin: 25-49 % at 5e14, 10-28 % at
  35 and 15 keV at 8e15; only the 65 keV points at 2e15 and 8e15 agree with RBS (-4, +2 %).
- The cause is mostly the AMOUNT of damage against the threshold, not its place: at 5e14 the damage
  reaches only 0.24-0.26 N_Si, just above the criterion, so the layer edge is very sensitive to it;
  with the criterion 0.1 (Tian's own) the 35 and 65 keV points all fit. Phase 5ar points the same way:
  at these doses the boron profiles were 3-10 % too deep, i.e. slightly too little damage.
- The 15 keV points stay 21 % too thin at every criterion tried: there the place of the damage (the
  fluorine atoms are not followed) or the surface may matter; not shown.
- "Boron alone" gives no layer anywhere, but that is forced by the model: boron's own N_sat is 4e21,
  below every threshold tried, so no dose could give one. It shows nothing about the fluorine.
- Arsenic (Phase 5z) came out 11-17 % too THICK with 0.2 and wanted about 0.4; BF2 wants about 0.1. A
  change of the criterion moves both the same way, so it cannot fix both: the amorphisation
  criterion as one number for all species is not supported by these two data sets. (Relevant to
  the user's open decision; nothing is decided here.)
- Whether following the fluorine atoms (model B) would change the thickness is not shown; after the
  addition the thickness is weaker evidence for it than it first looked (only the 15 keV points).
Nothing is changed. The command line's BF2 note now says that the printed layers are too thin.

## Phase 5at - junction depth against tilt angle, 0-60 deg (Claudio 2004) (2026-11-16)
Branch phase5at-tilt-junction; METRIC.md committed before the runs. X_j = depth at 1e18 cm^-3 (the thesis's
definition, read on the page image), nominal dose 5e14, 102,400 ions; jackknife errors 0.2-2.7 nm unless given.
Part 1, amorphous engine against the pre-amorphised wafers: X_j AGREES (within 10 %) at all ten points:
| tilt | B 10 keV: simulated / measured X_j | Sb 70 keV | retained dose B (sim / meas) |
|---|---|---|---|
| 0 | 98.0 / 95 nm (+3 %) | 88.5 / 90 (-2 %) | 0.97 / 1.00 |
| 15 | 97.0 / 94 (+3 %) | 86.3 / 86 (0 %) | 0.97 / 1.00 |
| 30 | 93.6 / 90 (+4 %) | 81.5 / 79 (+3 %) | 0.95 / 0.94 |
| 45 | 89.4 / 84 (+7 %) | 71.8 / 70 (+3 %) | 0.90 / 0.90 |
| 60 | 80.8 / 76 (+6 %) | 60.2 / 59 (+2 %) | 0.81 / 0.74 |
The simulated maxima are 6-14 % below the measured ones for both ions at every tilt.
Part 2, crystal engine, B 10 keV into (100) Si, preset 'boron_imsil' (twist not stated: 0 / 22.5 / 45 run):
| tilt | measured X_j | bare surface: twist 0 / 22.5 / 45 | 15 A oxide: twist 0 / 22.5 / 45 |
|---|---|---|---|
| 0 (no verdict) | 216 nm | 211.8 (-2 %) | 193.6 (-10 %) |
| 15 | 177 | 140 / 127 / 123 (-21 / -28 / -31 %) | 140 / 125 / 125 (-21 / -30 / -30 %) |
| 30 | 157 | 132 +- 10 / 121 / 126 +- 7 (-16 / -23 / -20 %) | 140 / 129 +- 16 / 118 (-11 / -18 / -25 %) |
| 45 | 122 | 116 +- 7 / 116 / 281 (-5 / -5 / +130 %) | 114 +- 17 / 122 / 255 (-7 / 0 / +109 %) |
| 60 | 109 | 102 / 116 / 102 (-6 / +6 / -6 %): FITS | 107 / 111 / 112 (-2 / +2 / +3 %): FITS |
VERDICT fixed beforehand (boron_imsil, tilt 15-60): 1 of 4 tilts fits, at either oxide (60 deg); 45 deg DEPENDS
ON TWIST (fits at 0 and 22.5; at 45 the beam runs along a <110> axis and the profile is 2.3 times too deep);
15 and 30 deg do not fit: 11-31 % too shallow at every twist. With the default stopping the picture is
the same (15 and 30 deg: 13-32 % too shallow; tilt 0: -19 %).
ADDITIONS after the result:
- addition.py, tilt 15 and 30 deg WITHOUT the dose model: X_j 154 / 120 / 120 nm and 137 / 113 / 114 nm (-13 to
  -32 %). The damage accounts for about a third of the shortfall at twist 0 (15 deg: -21 % to -13 %) and
  for none at the other twists; it does not close it.
- The thesis's own figures, by eye (Figs. 6-63, 6-69 to 6-72): the measured crystalline profiles at 15 and
  30 deg do carry a long tail (down to 1e17 near 220 nm), smaller than the on-axis shoulder but far
  beyond the amorphised profile; and the thesis's OWN Monte Carlo simulation (SSUPREM4, 100,000 ions,
  sect. 6.4.3) follows those tails closely at 15, 30, 45 and 60 deg. A second simulator at the same
  nominal conditions reproduces what this code does not.
- Several cells have jackknife errors of 7-17 nm (marked +- in the table): there the simulated profile
  crosses 1e18 more than once within the noise, so the deepest crossing jumps; those cells are
  uncertain by about the tolerance.
What the numbers show:
- Amorphised silicon: X_j is within 7 % for boron and 3 % for antimony from 0 to 60 deg, and the loss
  of boron dose at large tilt is reproduced. X_j changes little with tilt (95 to 76 nm), so this is
  a weak test of the tilt handling; the simulated excess grows with tilt (+3 to +6.5 % for boron), the
  same direction as the range ratios of Phase 5aq. For boron the level 1e18 is itself taken from a
  figure (METRIC), so the boron rows are not a clean validation.
- Crystalline silicon, on axis (no verdict): X_j -2 % on a bare surface, -10 % with a 15 A oxide, with
  the preset (default -19 / -23 %).
- Crystalline silicon at 45 and 60 deg: within 7 %, except along the <110> axis (twist 45 at 45 deg).
- Crystalline silicon at 15 and 30 deg: the measured junction is 11-31 % deeper than simulated, and
  the measured maximum is 5.4e19 and 6.8e19 where the simulation has 8-9e19.
- Because the thesis's own simulator matches these profiles, "the wafer geometry was different" loses
  support, as it did for Bohmayr's arsenic figure in Phase 5ap. The evidence now leans towards THIS
  CODE giving too little channeling for 10 keV boron at intermediate tilts (15-30 deg), by an amount
  the dose model does not explain. What in the transport would do that is not known; against a
  general lack of channeling stand the on-axis result here (-2 %) and Phase 5ah (planar and minor-axis
  channeling of phosphorus right in shape). Twist, divergence and oxide of the wafers remain unstated,
  and what SSUPREM4 assumed for them is not said either. OPEN; a candidate for a later diagnosis.
No code change.

## Phase 5au - amorphous layers from deposited energy (CED criterion of Bohmayr's chapter 5), opt-in (2026-11-16)
Branch phase5au-energy-criterion; METRIC.md committed with the code before the comparison. The user chose the
scope (B, Si, P, As as published) and that nothing becomes a default. New: result.amorphous_layers(criterion=
'energy'), result.ced(), result.deposited_energy(); no kernel change. Regression: 86 tests (one new); gate4
identical to the reference log; three cached runs bit for bit.
CORRECTION (METRIC.md): the first run used the raw nuclear energy transfer and a reference made in a perfect
crystal; both were wrong choices of this code, found in review. The numbers below are from the corrected
runs (damage energy; reference in a randomised lattice); the first ones are kept in v1_*.log. The verdict
is the same in both.
Coding checks against the dissertation's figures (silicon ions):
- damage energy for 300 keV: maximum 21.8-21.9 eV per A and ion at 0.32-0.35 um (Fig. 5.3: 21.8 at 0.335 um);
  at the surface 11.1 (Fig. 5.3: about 10 simulated, 7 measured);
- threshold at the maximum: 12.0, 16.6, 33.8, 45.7 eV per atom at 82, 197, 274, 296 K (Fig. 5.4: about 12, 16, 33, 45);
- threshold against depth at 296 K: 72, 55, 49, 46, 50 at 0.02, 0.10, 0.20, 0.31, 0.43 um (figure: about 84, 62, 50,
  45, 50); at 274 K: 39, 35, 34, 34, 34 (figure: 43, 36, 33, 33, 36). Within 15 % at the surface, 5 % elsewhere.
RESULT, arsenic (Tian's 13 measured thicknesses; same runs for both criteria; 3 seeds, spread 0.0-1.7 nm):
| energy, dose | measured RBS / refl. | default criterion (0.2 N_Si) | energy criterion, 300 K | at 280 / 320 K |
|---|---|---|---|---|
| 50 keV, 1e14 | 29 / 17 nm | 47.9 | no layer (18 eV per atom deposited, threshold 21) | none |
| 50 keV, 5e14 | 57 / 65 | 64.1 | 46.6 | 49.0 / 43.9 |
| 50 keV, 2e15 | - / 84 | 74.8 | 53.6 | 56.5 / 51.6 |
| 50 keV, 8e15 | - / 96 | 83.7 | 56.1 | 59.1 / 54.3 |
| 180 keV, 5e14 | 165 / 210 | 193.6 | 148.0 | 154.2 / 140.5 |
| 180 keV, 8e15 | 215 / - | 239.9 | 174.6 | 177.1 / 165.9 |
| 15 keV, 5e14 | 22 / 28 | 25.0 | 16.8 | 17.9 / 15.5 |
| 15 keV, 8e15 | - / 47 | 34.1 | 21.8 | 22.1 / 19.9 |
| 100 keV, 5e14 | 104 / - | 115.2 | 86.1 | 90.1 / 81.5 |
Fitted (10 % or the reading uncertainty): default criterion 0 of 6 RBS and 2 of 7 reflectometry points
(largest deviation +182 %, at 1e14; -27 % at 15 keV, 8e15; otherwise within 17 %); energy criterion 0 of 6 and
0 of 7 (10-54 % too thin; no layer at 1e14; the 180 keV, 5e14 RBS point misses by a hair: -10.3 %).
ARSENIC VERDICT fixed beforehand: the energy criterion does WORSE (0 against 2 of 13 points).
Phosphorus 140 keV (Posselt 2003: about 280 nm): default criterion 287-305 nm (fits, all four rows); energy
criterion 200-213 nm (24-29 % too thin).
ADDITION after the result (addition.py), ONE threshold for all depths (25-26 eV per atom for arsenic at
300 K): fits 1 of 13 points, 2-42 % too thin. The threshold each measured point would need ranges from 21 eV
per atom down to below 1 (the high-dose points); the two 1e14 points need 12-17, between the model's low-
temperature value (12) and its room-temperature value (21).
What the numbers show:
- The published energy criterion, coded and checked against the dissertation's own figures, is NOT an
  improvement on the measured thicknesses held: 10-54 % too thin for arsenic and 24-29 % for phosphorus,
  where the default defect criterion is within 17 % at most points from 5e14 up. It stays in the code as
  an opt-in option that the documents advise against.
- One reason can be named from the equations: the position dependence (eqs. 5.3, 5.4) forbids
  amorphisation at any dose where the damage energy is below a fixed fraction of its maximum, so the
  layer stops growing with dose while the measured ones keep growing (50 keV: 57 / 65 -> 84 -> 96 nm from 5e14
  to 8e15; the criterion gives 47 -> 54 -> 56). The model was built from threshold-dose data of silicon ions.
- Even one threshold for all depths leaves the high-dose layers 26-39 % too thin: where those measured
  interfaces lie, this code has deposited almost no damage energy. A CONJECTURE for why: recoils are not
  followed in implant_si, so their energy stays at the collision site. Against it as the whole story:
  the default criterion uses defects generated at the same sites and is within 13 % at 50 keV, 8e15.
  Not tested.
- Near the threshold dose (1e14) the criterion gives no layer where one was measured: the deposited
  18 eV per atom is below the room-temperature threshold of 21 and above the low-temperature 12.
- Temperature matters as the model says: 20 K change the arsenic thickness by 3-8 nm. Julliard et al.
  (SISPAD 2020, HAL; carbon 60 keV, 1.5e15: 80 / 100 / 110 nm by TEM for three wafer-cooling pressures)
  measured an effect of that kind near the threshold dose.
- For the user's open decision 3: an energy criterion does not, at this stage, do better than the
  defect fraction; the default stays as it is.

## Phase 5av - diagnosis: boron 10 keV at 15-30 deg tilt too shallow in the crystal (2026-11-16)
Branch phase5av-tilt-diagnosis; METRIC.md (a diagnosis, no verdict) committed before the runs. B 10 keV, 5e14,
preset 'boron_imsil', bare, 51,200 ions; X_j = depth at 1e18 (jackknife errors 0.3-2 nm in most rows, 5-15 nm
in the rows where the profile crosses 1e18 more than once). Measured (Claudio 2004): 177 nm / maximum 5.4e19
at 15 deg, 157 nm / 6.8e19 at 30 deg.
| change (one at a time) | X_j, twist 0 | X_j, twist 22.5 or 45 | maximum |
|---|---|---|---|
| base case, tilt 15 | 144 nm | 122-125 | 8.0e19 / 9.0e19 |
| tilt 10 to 30 (11 values at twist 0, 9 at twist 45) | 132-149 | 118-128 | 7.4-8.7e19 / 8.4-9.3e19 |
| twist 0, 2, 5, 10, 22.5, 35, 40, 43, 45 at tilt 15 | 144, 142, 137, 128 | 122, 123, 126, 125, 125 | 8.0-9.1e19 |
| beam divergence 0.5 / 1 / 2 deg | 141 / 146 +- 15 / 137 | 123 / 126 / 126 | 8.2-8.9e19 |
| no dose model | 157 | 119 | 6.8e19 / 9.2e19 |
| weak de-channeling rule | 152 | 127 | 7.2e19 / 9.1e19 |
| 77 K instead of 300 K | 164 | 133 | 7.7e19 / 9.0e19 |
| pmax 2.715 A | 144 | 127 +- 11 | 8.0e19 / 8.9e19 |
| rules 'mcimpl-as-read' | 145 | 125 | 7.5e19 / 8.0e19 |
| randomised lattice (amorphous limit) | 95 | - | 9.4e19 |
What the scan shows:
- NO single change reaches the measured 177 nm; the largest is 164 nm (77 K, twist 0), which is not the
  condition of the experiment. The maximum stays at 7-9e19 against the measured 5.4e19 in every row but
  one (no damage at twist 0: 6.8e19).
- At twist 0 the junction depth hardly depends on the tilt between 10 and 30 deg (132-149 nm): what this
  code has there is PLANAR channeling in the plane containing [100] and [011], worth about 20 nm over
  the other twists; it dies out within 10 deg of twist. The minor axes ([511], [411], [311]; [510], [410], [310],
  [210]) leave no mark at 10 keV.
- At the other twists the crystal adds 25-30 nm to the amorphous limit (95 nm), almost independently
  of tilt, twist, divergence, pmax and the collision rules: ions scattered into channels.
- Damage (12 nm at twist 0) and lattice vibration (10-20 nm) are the only quantities that move the
  result by a third of what is missing; beam divergence up to 2 deg and the two transport options do
  nothing.
- So the missing 30-50 nm are not a setting of this code (changes C to F were run at tilt 15 only; the oxide
  was varied in Phase 5at, 0 and 15 A, not here).
ADDITION after the result: the measured data sets compared with each other at C / dose = 2000 per cm:
| data | depth at C / dose = 2000 per cm | maximum C / dose | this code |
|---|---|---|---|
| Bohmayr, B 10 keV, 5e13, 7 / 22, bare, crystalline | 128 nm | 2.0e5 per cm | +2 % (default), +6 % (preset) at that level |
| Bohmayr, BF2 40 keV (boron at 9 keV), 5e13, 7 / 63, 10 nm oxide | 145 nm | 1.9e5 | boron alone, preset: -1 % |
| Claudio, B 10 keV, 5e14, amorphised wafers, 0-30 deg | 95-90 nm | 2.1e5 | +3 to +4 % |
| Claudio, B 10 keV, 5e14, crystalline, 15 deg | 177 nm | 1.1e5 | -21 to -31 % |
| Claudio, B 10 keV, 5e14, crystalline, 30 deg | 157 nm | 1.4e5 | -11 to -25 % |
- The two crystalline data sets disagree with each other by about the size of the gap, and in the
  direction opposite to what tilt and dose should do: Claudio's wafers at 15 and 30 deg, at ten times
  the dose, are 30-50 nm DEEPER than Bohmayr's at 7 deg and have half its maximum, i.e. far more of the
  boron is channeled. Bohmayr's crystalline profile at 7 deg has the same maximum as Claudio's
  amorphised wafers.
- This code agrees with Bohmayr's 7 deg profiles (within 6 % at this level; 13-30 % too deep at the
  upper levels against the SIMS curve digitised, a second SIMS curve lying deeper) and not with Claudio's
  15-30 deg ones. Each thesis's own simulator follows its own measurement.
- So this is NOT shown to be a general weakness of the code for low-energy boron. Other results at
  these energies: on axis at 10 keV -2 % (Phase 5at); Tian's 15 keV within 2-5 % (Phase 5p); 15-17 keV on
  <100> 6-14 % too shallow (Phases 5k-5o). What is established: Claudio's crystalline junction depths at
  15 and 30 deg are not reproduced, no option of the code closes the gap, and they are also at odds
  with another measurement. Unknown for Claudio's wafers: twist, oxide, beam divergence and scan mode
  of the implanter; unknown for both: who is right.
No code change; nothing adopted.

## Phase 5aw - boron at tilt 0, 4, 9 deg with stated rotation (Klein, Park, Tasch 1990) (2026-11-16)
Branch phase5aw-klein-tilt; METRIC.md, the data and the scripts committed before the runs; asked for by the
user. Data: Figs. 3 and 4 of the IEDM 1990 paper held in refs/IEEE: boron 15 and 35 keV, 1e13, (100) Si; the depth
at which each SIMS curve falls through 1e17, 10^16.5 and 1e16, read from the figure (band centre +- half width
1.6-13.6 nm; the 0 deg curve, drawn in both panels, repeats within 1.2 nm). 102,400 ions; jackknife errors
0.2-2 nm in most cells (5-12 nm in five). Deviation in depth at the three levels (~ = the 4 and 9 deg SIMS
curves are one band there):
| energy, rotation, tilt | default | preset 'boron_imsil', bare | preset, 15 A oxide (sensitivity) |
|---|---|---|---|
| 15 keV, on axis | -12, -18, -21 % | +7, 0, -3 %: fitted | - |
| 15 keV, 0 deg, tilt 4 | +2~, -10, -14 % | +8~, -3, -5 %: fitted | +4~, -4, -5 % |
| 15 keV, 0 deg, tilt 9 | 0~, -7, -14 % | +8~, +2, -4 %: fitted | -1~, -2, -7 % |
| 15 keV, 30 deg, tilt 4 | -14, -17, -20 % | -14, -13, -14 % | -7, -6, -8 % |
| 15 keV, 30 deg, tilt 9 | -4, -11, -16 % | -6, -11, -14 % | -2, -3, -4 % |
| 35 keV, on axis | -11, -16, -19 % | +10.4, +6, +3 % | - |
| 35 keV, 0 deg, tilt 4 | -2~, -3~, -9~ %: fitted | +8~, +7~, +2~ %: fitted | +4~, +4~, +2~ % |
| 35 keV, 0 deg, tilt 9 | 0~, -6~, -13~ % | +10.6~, +7~, +1~ % | +5~, +4~, -2~ % |
| 35 keV, 30 deg, tilt 4 | -6, -12, -15 % | -8, -10, -11 % | -4, -4, -5 % |
| 35 keV, 30 deg, tilt 9 | +4, -1, -10 %: fitted | +2, -4, -5 %: fitted | +3, -1, -4 % |
With a beam divergence of 0.5 deg instead (preset, bare) the picture is that of the bare row within 1-4 points.
VERDICT fixed beforehand (preset, bare, the eight off-axis curves): 4 of 8 fitted; the four misses are by
10.6-14 % at their worst level. PHASE 5av QUESTION (the four 15 keV off-axis curves): UNDECIDED by the rule
(2 fitted; 2 miss with every level negative, by 6-14 %).
What the numbers show:
- Off axis at 15 keV the preset is within 8 % at rotation 0 and 6-14 % too shallow at rotation 30 on a bare
  surface. Nothing like the 20-30 % shortfall against the Surrey (Claudio) wafers appears on this third data set.
- SENSITIVITY (not a verdict; the oxide is not stated): with a 15 A native oxide every one of the eight
  off-axis curves is within 8 %. The oxide makes the rotation-30 profiles deeper (it scatters ions into
  channels) and the rotation-0 ones slightly shallower. So these data are compatible with the preset
  if the wafers carried a native oxide, which implanted wafers normally do; this is a plausible reading,
  not an established one.
- On axis the preset is within 7 % at 15 keV and 3-10 % too deep at 35 keV (one level at +10.4 %); the default
  is 11-21 % too shallow, as in every on-axis boron comparison before.
- Off axis the default and the preset differ little at rotation 30 and by 5-12 points at rotation 0 (where
  planar channeling in the plane of [100] and [011] is present): the preset matters for channeled ions only.
- Bearing on Phase 5av: of the three measurements of low-energy boron off axis, two (Bohmayr 10 keV at 7 deg;
  Klein 15 keV at 4 and 9 deg) are met within 6-14 % or better, and one (Claudio 10 keV at 15 and 30 deg) is
  not. That leaves the Surrey crystalline wafers as the odd ones, without explaining them.
No code change; nothing adopted.

ADDITIONS after the result (Phase 5aw, addition.py; review points):
- On axis with the same 15 A oxide (preset): 15 keV -4, -5, -5 % (bare +7, 0, -3 %); 35 keV +5, +3, 0 % (bare +10.4, +6, +3 %).
  So with a 15 A oxide all twelve curves, on and off axis, are within 8 %; bare, the on-axis rows have no verdict
  and four of the eight off-axis ones miss. The other side: on the bare 10 keV curve of Bohmayr (Phase 5ap) a 15 A
  oxide made the preset worse (from +13-20 % to +16-26 % too deep). The oxide of these wafers is not stated.
- Beam divergence 0.5 deg (preset, bare): 6 of 8 off-axis curves fitted, not 4: the 35 keV misses at +10.6 % and
  -11.0 % are marginal (they flip inside the tolerance); the two 15 keV rotation-30 misses (11-14 %) stay.
- Absolute scale of the SIMS (not checked before the comparison): highest SIMS band about 1.0e18 or more at 15 keV
  (the reading is capped at the top tick) and 6.8e17 / 8.6e17 at 35 keV; simulated maxima off axis 1.34e18 (15 keV,
  9 / 30) and 8.1e17 (35 keV, 9 / 30). The scales agree within about 6 % at 35 keV and 30 % at 15 keV; no dose
  integral could be formed from the figure, so the fixed levels rest on the figure's axis as printed.
- NOT inspected: the overlay of the 36 crossings on the page (written to runs/overlay_fig3.png, overlay_fig4.png).
  One cell is uncertain: Fig. 4(b), tilt 4, 1e16: runs at 376 and 401 nm, the second taken as an arrow fragment; if it
  is the curve, the oxide row there is -11 % and "all twelve within 8 %" becomes eleven.
- Correction of a sentence above: Bohmayr's 10 keV curve is met within 6 % at the level compared in Phase 5av, but its
  upper levels are 13-30 % too deep (Phase 5ap); it is not "met within 6-14 % or better".

### Phase 5aw, note of 2026-11-16 (after the push): the overlays were inspected
runs/overlay_fig3.png and overlay_fig4.png viewed: all 36 crossings sit on the SIMS curves of their panel, and the one cell
that was uncertain (Fig. 4(b), tilt 4 deg, 1e16) is on the 4 deg curve at 376 nm, as tabulated. The table above stands.
Conditions found afterwards in the journal version (IEEE TED 39, 1614): beam divergence 0.5 deg stated; oxide thickness
still not stated for these wafers (about 1 nm for the same implanter's arsenic and BF2 wafers). No result is re-judged.

## Phase 5ax - the Klein boron curves with the stated divergence and an inferred 10 A oxide (2026-11-16)
Branch phase5ax-klein-conditions; METRIC.md and the script committed before any run (commit 69fd071).
NOT "at the stated conditions": the divergence (0.5 deg) is stated for these wafers (IEEE TED 39, 1614); the 10 A oxide is
inferred from the arsenic and BF2 wafers of the same implanter (Yang 1992, Gupta 1992) and is a choice of this comparison.
Setting: preset 'boron_imsil', 1e13, 300 K, oxide 10 A, 409,600 ions; divergence 0.25 deg (Gaussian standard deviation with
the variance of a uniform cone of half angle 0.5 deg; verdict setting) and 0.167 deg (three sigma = 0.5 deg; sensitivity).
Data and criterion as in Phase 5aw (crossings at 1e17, 10^16.5, 1e16; 10 % or the half width of the band); new: a level
within two jackknife errors of the tolerance line is borderline, and a curve with only borderline doubts is UNDECIDED.
Deviation from SIMS in % at the three levels (compare_conditions.log has the depths with their jackknife errors, 0.3-3.1 nm):
| curve (keV, rotation / tilt) | divergence 0.25 (verdict) | state | divergence 0.167 | state |
|---|---|---|---|---|
| 15, 0 / 4 | +3.6, -3.5, -4.6 | fitted | +3.7, -2.2, -4.8 | fitted |
| 15, 0 / 9 | +2.2, +0.3, -5.4 | fitted | +3.8, +0.2, -5.5 | fitted |
| 15, 30 / 4 | -9.5, -8.6, -10.4 (all three borderline) | UNDECIDED | -8.8, -10.2, -11.4 | missed |
| 15, 30 / 9 | -3.6, -4.2, -7.9 | fitted | -3.5, -5.2, -9.5 (borderline) | undecided |
| 35, 0 / 4 | +4.3, +5.1, +1.4 | fitted | +4.9, +4.6, +1.4 | fitted |
| 35, 0 / 9 | +5.6, +4.2, -1.9 | fitted | +6.6, +4.5, -1.8 | fitted |
| 35, 30 / 4 | -4.7, -4.4, -7.0 | fitted | -5.2, -5.5, -7.1 | fitted |
| 35, 30 / 9 | +2.2, -2.2, -3.8 | fitted | +2.0, -2.1, -4.4 | fitted |
| on axis 15 | -0.3, -3.4, -4.8 | fitted | not run | |
| on axis 35 | +5.6, +3.1, +0.7 | fitted | not run | |
VERDICT (off axis, 10 A, divergence 0.25): 7 fitted, 1 undecided, 0 missed of 8. Sensitivity (0.167): 6 fitted, 1 undecided,
1 missed. On axis (two curves; rotation has no meaning at tilt 0, so Phase 5aw's "all twelve" were ten distinct curves): both fitted.
Like for like with Phase 5aw (plain rule, no borderline class): 7 of 8 at either reading of the divergence (15 keV 30 / 4 is a
miss by about 1 nm at 1e16 with 0.25 deg, at two levels with 0.167 deg; 15 keV 30 / 9 is inside at both); bare 4 of 8, 15 A 8 of 8.
Phase 5av question (15 keV off axis): by the rule fixed beforehand "NOT too shallow off axis at low energy" (3 of 4 fitted, none
missed) at the verdict setting ONLY. The same rule applied to the 0.167 deg rows gives "undecided" (2 fitted, 1 undecided,
1 missed), as did the bare surface in Phase 5aw. So the answer holds for the inferred oxide together with the cone reading. The one curve that does not pass, 15 keV at rotation 30 / tilt 4, is 9-11 % too shallow at every level with both
divergence readings: a real, small shortfall there, not noise (errors 0.5-1.6 nm).
What this does not show: the oxide is inferred, the result was bracketed in advance (bare 4 of 8, 15 A 8 of 8), and the
divergence model of the original simulations is unknown; the verdict depends mildly on that reading (7 or 6 of 8).
Picture inspected: runs/profiles.png (plot_conditions.py): the simulated curves pass through or just inside the SIMS points
as the table says; the 15 keV 30 / 4 curve runs to the shallow side of all three points.
Nothing adopted or changed; no code change; no further oxide, divergence or tilt value tried.

## Phase 5ay - BF2 35 keV dose series at 0 / 0 and 8 / 30 (Gupta et al. 1992, Fig. 3a) (2026-11-16)
Branch phase5ay-gupta-bf2-dose; METRIC.md, the digitised data (19 crossings, overlay inspected) and the scripts committed
before any run (commit c5ccf7e). Conditions STATED for these wafers: native oxide about 1 nm, half-angle divergence about
0.5 deg, wafers at -20 C; SIMS depth within 10 %, concentration within 50 %. Runs: boron at 7.86 keV, preset 'boron_imsil',
oxide 10 A, divergence 0.25 deg (conversion of Phase 5ax), 253 K (vibration amplitude only; nothing else in the dose model
depends on temperature, by a search of crystal.py and crystal_kernel.py), 102,400 ions. V = model A (bf2_damage='bohmayr'), B = boron alone,
W = model A with the weak rule. Deviation of the depth from SIMS in % (compare_gupta.log has depths and jackknife errors):
| curve | levels (log10) | V model A | B boron alone | W weak rule |
|---|---|---|---|---|
| 1e13, 0 / 0 | 17.5 | +14.6: missed, within 20 % | +21.0: missed | +19.9: missed, within 20 % |
| 1e13, 8 / 30 | 17.5, 17, 16.5 | -5.4, -6.9, -6.6: FITTED | -7.3, -5.3, -5.7: undecided (error 69 A) | -7.2, -5.3, -5.7: undecided |
| 1e14, 0 / 0 | 18.5, 18, 17.5 | +12.5, +14.9, +8.0: missed, within 20 % | +58, +53, +27: missed | +50, +49, +26: missed |
| 1e14, 8 / 30 | 18.5, 18, 17.5, 17 | -2.8, -2.9, -3.1, -7.0: undecided (last level, error 61 A) | +0.5, +5.7, +13.0, -2.5: missed, within 20 % | -1.7, +3.2, +8.2, -1.5: undecided |
| 8e15, 0 / 0 | 20.5 ... 18 | -0.5, -2.2, -3.8, -3.9, +0.4, no tail: missed (statistics) | +5.7, +7.2, +14, +30, +55, no tail: missed | +0.3, +0.8, +4.4, +20, +35, no tail: missed |
| 8e15, 8 / 30 | 18.5, 18 | -4.4, no tail: missed (statistics) | +11.4, no tail: missed | +1.5, no tail: missed |
VERDICT 1 by the rule as fixed (BF2 damage option, four curves at 1e14 and 8e15): model A fits 0 of 4 (1 undecided, 1 missed
within 20 %, 2 missed for lack of ions); needed on 0, harm on 0. Boron alone: 0 of 4.
VERDICT 2 (low-energy boron at 1e13): 8 / 30 FITTED (5-7 % shallow); 0 / 0 missed at +14.6 % (within the data's error class).
Ratio of depths 8 / 30 to 0 / 0 (called "scale-free" in the METRIC; it is NOT: the two orientations are two samples with two
crater depths, each good to 10 %, so the ratio carries about 14 %): by the 10 % rule not reproduced: measured 0.67 (1e13),
0.91 / 0.81 / 0.74 (1e14), 0.97 (8e15); simulated 0.55, 0.78 / 0.69 / 0.67, 0.93. Same sign at every level (the simulation
separates the orientations more), 5-17 %: within the combined depth error of two craters. The 1e14 level 10^17.5 (-10 %)
is no miss: its measured side is the hidden reading (+-59 A).
Second statement (8e15: both orientations one curve from 10^20.5 to 10^19): reproduced with model A (0.6-2.6 % apart); NOT
with boron alone (6-16 %) nor with the weak rule (up to 19 %).
Maxima (simulated / measured, 0 / 0): model A 0.97, 1.03, 0.82; boron alone 0.91, 0.71, 0.79: all consistent within 1.5.
Not judged: the simulated maxima lie at 340-390 A, the read tops at 260-310 A (the tops are flat; SIMS depth good to 10 %).
ADDITION after the result (addition.py; statistics only, no physical parameter changed): all six curves again with
1,638,400 ions (at 8e15 the level 1e18 is 3 ions per bin with 102,400 ions: "no tail" said nothing about the physics), and
setting V at 8e15 once more with a second seed. States with 1,638,400 ions (addition.log):
| curve | V model A | B boron alone | W weak rule |
|---|---|---|---|
| 1e13, 0 / 0 | +11.8: missed, within 20 % | +19.7: missed, within 20 % | +19.0: missed, within 20 % |
| 1e13, 8 / 30 | -7.2, -6.7, -7.5: FITTED | -7.1, -5.7, -7.6: FITTED | -7.2, -6.1, -6.9: FITTED |
| 1e14, 0 / 0 | +12.6, +15.0, +9.2: missed, within 20 % | +59, +54, +27: missed | +51, +48, +25: missed |
| 1e14, 8 / 30 | -3.1, -3.2, -1.5, -8.1 (borderline): undecided | -1.2, +4.8, +7.9, -0.2: FITTED | -1.1, +4.3, +8.5, 0.0: FITTED |
| 8e15, 0 / 0 | -0.1, -1.4, -3.4, -4.7, -1.0, +5.9: FITTED | +6, +8, +14, +32, +48, +36: missed | +1.5, +1.5, +4.3, +15, +34, +28: missed |
| 8e15, 8 / 30 | -7.6, -9.6 (borderline): undecided | +14.5, +19.2: missed, within 20 % | +4.5, +9.9 (borderline): undecided |
Read with the addition (four dose-affected curves): model A 1 fitted, 2 undecided (every level inside 10 %, one within two
errors of the line), 1 missed at +9 to +15 %; boron alone 1 fitted, 3 missed by up to 59 %. By the definitions of the
METRIC model A is "needed" on one curve (8e15 on axis) and "does harm" on one (1e14 at 8 / 30, where boron alone is fitted and
model A is undecided at -8 %). On axis at 1e14 and at both orientations at 8e15 the fluorine damage is what brings the
profile from 14-59 % too deep to within 15 %.
R7, found here: the jackknife error of a 102,400-ion run UNDERSTATES the scatter of the level depths. The same curves with
1,638,400 ions differ by up to 8 jackknife errors (boron alone, 1e14, 8 / 30, 10^17.5: 1194 +- 4 against 1140 +- 5 A; that
difference changed a state from missed to fitted). Two seeds at 1,638,400 ions agree within 2.5 errors (at most 29 A, at
the wiggly level 10^18.5). Borderline flags and states from 102,400-ion runs at these doses are therefore not reliable;
the states of the addition are the ones to read. Earlier phases that used 102,400 ions and levels with few ions per bin
may carry the same understatement (not re-examined).
(CORRECTED in Phase 5az: the single-run jackknife is erratic, not systematically too small; the simulation does not depend on the ion number.)
What this shows: the fluorine damage numbers are necessary on axis and at 8e15, and about right at 35 keV (third data set
after Phase 5ar; here oxide, divergence and temperature are stated). What it does not show: the depth scale of this paper
is good to 10 % only; the damage numbers were fitted elsewhere, not for -20 C wafers (R5); SIMS beam mixing is not
modelled; one figure, 19 readings, curve assignment by eye.
Picture inspected: runs/profiles.png (plot_gupta.py). Nothing adopted or changed; no code change; no other value tried.

## Phase 5az - why small and large runs differ; screening of earlier verdicts (2026-11-16)
Branch phase5az-error-check; METRIC.md fixed before the analysis; the user asked for the re-check. No code change.
Question (from Phase 5ay): the same curves with 102,400 and 1,638,400 ions differed by up to 8 logged jackknife errors.
Candidates: (a) the jackknife error is wrong, (b) the reading is biased at low counts, (c) the simulation depends on the
number of ions per dose step.
Step 1, no new runs (subsets.py): each 1,638,400-ion run of Phase 5ay split into 16 disjoint 102,400-ion subsets; 51 levels
(6 left out: not reached by every subset).
- (a) scatter of the subsets / mean jackknife error of the subsets: median 0.90, maximum 1.5 -> by the rule the jackknife
  is ADEQUATE on average.
- (b) subset mean against the full run: beyond three standard errors and 1 % at 1 of 51 levels -> reading not biased.
- (c) the actual small runs against the subsets: |z| > 3 at 3 of 51 levels (6 %; by 1-2 % of the depth), rms z 1.31 -> no
  ion-number dependence indicated by the rule (10 %); slightly more outliers than chance.
Step 2, new runs (seeds.py): eight independent seeds at 102,400 ions:
| case | level | mean of 8 seeds | scatter (sd) | jackknife error of the single runs | large run |
|---|---|---|---|---|---|
| A: BF2 model A, 1e13, 0 / 0 | 10^17.5 | 1265 A | 17.7 A (1.4 %) | 2.5 ... 63 (mean 22) | 1257 |
| B: boron alone, 1e14, 8 / 30 | 10^18.5 | 704 | 4.5 (0.6 %) | 2.0 ... 5.5 | 701 |
| | 10^18 | 907 | 10.0 (1.1 %) | 5.5 ... 20 | 905 |
| | 10^17.5 | 1159 | 25.2 (2.2 %) | 3.7 ... 101 (mean 41) | 1140 |
| | 10^17 | 1397 | 32.3 (2.3 %) | 4.4 ... 159 (mean 54) | 1383 |
| C: control, no damage: B 15 keV, 1e13, 30 / 4 | 1e17 | 1632 | 22.0 (1.3 %) | 6.2 ... 28 | 1640 |
| | 10^16.5 | 2028 | 31.5 (1.6 %) | 7.0 ... 127 | 2035 |
| | 10^16 | 2331 | 19.2 (0.8 %) | 3.4 ... 72 | 2322 |
The means of the small runs agree with the large runs (all within 2.2 standard errors; under 1.7 % of the depth).
D, convergence: BF2 model A, 1e14, 0 / 0 with 6,553,600 ions against 1,638,400: +0.26, +0.14, -0.11 % -> converged (1 % rule).
ANSWER: neither (b) nor (c) was found. No dependence of the simulation on the ion number was found; it is bounded at about
2 % of the depth (limits of that statement: 256 ions per step was tested on two damage cases only; all five of their mean
differences from the large run are positive, +2 to +19 A; step 1 had 3 outliers of 51; run D compares 4,096 with 16,384
ions per step). The reading is not biased. The cause is (a) in a particular form, NOT one of the three readings fixed
beforehand (found afterwards): the delete-one-group jackknife of the "deepest crossing" depth
is right ON AVERAGE but ERRATIC for a single run: for a true scatter of 18 A it returned anything from 2.5 to 63 A (the
depth of a crossing of a noisy histogram is a step-like statistic; the control without damage shows the same, so it is
not the dose model). The "8 errors" of Phase 5ay were a real difference of 2-5 % divided by an error that happened to
come out several times too small. The true scatter of a level depth at 102,400 ions is 0.6-2.3 % of the depth.
This CORRECTS the wording of Phase 5ay ("understates"): single logged errors can be several times too small OR too
large; verdicts are affected only where a level lies within about 2-5 % of its tolerance line.
Step 3, screening without new runs (screen.py): honest error = scatter of 8 disjoint subsets of the cached run / sqrt 8.
| phase (verdict then) | levels | within two honest errors of the tolerance line | curves concerned |
|---|---|---|---|
| 5k Cai boron, preset set (all six curves fit) | 18 | 2 | 7 / 30 at 15 keV (-8.7 +- 1.8 %) and 35 keV (-8.9 +- 1.4 %): fits that could be misses |
| 5aw Klein bare (4 of 8) | 30 | 5 | 15 keV 0/9, 30/9; 35 keV 0/9, 30/4: the count could be 3 to 6 of 8 |
| 5ax Klein, 10 A + divergence 0.25 (7 fitted, 1 undecided) | 30 | 2 | only 15 keV 30/4, the curve already undecided |
| 5ax, divergence 0.167 (6 / 1 / 1) | 24 | 2 | 15 keV 30/4 and 30/9, already missed / undecided |
| 5ar BF2 model A (2 of 4) | 18 | 2 | Tian 5e14 at 3e19 (+9.6 +- 0.5 %: the marginal fit already noted); Bohmayr at 1e17 (a miss either way: other levels out) |
Honest errors are 0.1-2.2 % of the depth throughout. No verdict changes; the exposed levels are the ones already recorded
as marginal, plus the two 7 / 30 curves of Phase 5k (the basis of the boron preset): they fit by about one honest error.
Step 4 (METRIC addendum; rerun.py): the exposed levels re-run with 16 times the ions, every setting as then:
| result | then | now (deviation +- honest error, %) | state |
|---|---|---|---|
| 5k, Cai 7 / 30, 15 keV, preset set | +0.9, -1.6, -1.7, -8.7: fits | +0.9 +- 0.1, -1.7 +- 0.1, -1.7 +- 0.3, -7.8 +- 0.5 | FITTED, unchanged |
| 5k, Cai 7 / 30, 35 keV | -4.6, -6.8, -8.9: fits | -4.2 +- 0.1, -6.2 +- 0.1, -8.6 +- 0.3 | FITTED, unchanged |
| 5ar, Tian BF2 5e14, model A | +9.6, +3.0: fits | +9.2 +- 0.1, +3.1 +- 0.1 | FITTED, unchanged |
| 5aw, Klein bare, 15 keV 0 / 9 | +8.3, +2.2, -4.1: fitted | +8.4 +- 0.1, +3.3 +- 0.2, -4.1 +- 0.2 | FITTED, unchanged |
| 5aw, 35 keV 0 / 9 | +10.6, +7.0, +0.6: missed | +11.0 +- 0.0, +6.9 +- 0.1, -0.5 +- 0.1 | MISSED, unchanged |
| 5aw, 35 keV 30 / 4 | -7.6, -9.9, -11.0: missed | -8.0 +- 0.1, -10.0 +- 0.3, -11.0 +- 0.2 | MISSED, unchanged |
Every re-run state is the state logged then; the depths moved by at most 1.1 % of the depth. The boron preset's basis
(Phase 5k) holds: both 7 / 30 curves fit by three or more honest errors.
Phase 5ay re-judged with honest errors (1,638,400-ion runs; model A): 1e14 at 8 / 30 FITTED (was "undecided": so model A
does harm on NO curve); 8e15 on axis fitted at the five levels with an honest error, and the sixth (1e18, +5.9 %, second
seed +7.5 %) is inside by more than the seed difference; 8e15 at 8 / 30 stays borderline (-9.6 %; no honest error at 1e18);
1e14 on axis and 1e13 on axis missed; 1e13 at 8 / 30 fitted. Boron alone fits only the two 8 / 30 curves at 1e13 and 1e14.
The estimator: on the 24 seed runs the honest estimate of a single run is 0.62-1.45 of the true scatter (it tends to
come out low, about three quarters in the middle); the single-run jackknife is under HALF the true scatter in 20 of 64 cases.
Step 4b, generic screen of the other phases from their cached runs (screen_generic.py; approximate: it does not redo
their comparisons): honest error of level depths in % of the depth (median / 90th percentile) and the share of logged
deviations lying within twice that 90th percentile of a 10 % line:
| phase | honest error, median / 90th pct | logged deviations near a 10 % line |
|---|---|---|
| 5af Park screen oxides (boron) | 0.4 / 0.9 | 7 of 72 |
| 5ag Park 35 keV (boron) | 0.5 / 1.0 | 5 of 42 |
| 5p Tian re-runs (boron, high dose) | 0.5 / 1.7 | 20 of 79 |
| 5s dose steps | 0.5 / 1.7 | (no such values stored) |
| 5n Herzog phosphorus | 1.3 / 2.8 | 46 of 105 |
| 5r phosphorus dose dependence | 0.7 / 2.1 | 59 of 144 |
| 5w Posselt phosphorus 140 keV | 0.3 / 1.4 | 51 of 272 |
| 5aj Posselt boron / arsenic | 0.3 / 1.8 | 35 of 331 |
| 5am Cai arsenic with damage | 1.1 / 2.4 | 65 of 168 |
Reading: the statistical error of a level depth is 0.3-1.3 % typically and under 3 % for nine levels in ten in every
phase; so a logged deviation is statistically safe unless it lies within about 2-6 % of its line. The phosphorus and
arsenic phases have many deviations in that band (their verdicts were already recorded as mixed or dependent on the
oxide); those individual levels were NOT re-run. The counts include every setting and sensitivity row of those phases,
not only the verdict rows.
For later phases: take the error of a level depth from disjoint subsets (or independent seeds), not from the
delete-one-group jackknife of a single run; choose the ion number from the lowest level.

## Phase 5ba - arsenic 15 / 50 / 180 keV, 1e14, against tilt and rotation (Yang et al. 1992, Fig. 1) (2026-11-16)
Branch phase5ba-yang-arsenic-tilt; METRIC.md, the digitised data (56 readings; overlays inspected) and the scripts committed
before the comparison runs (commit a353fb7). STATED for these wafers: native oxide about 1.0 nm, half-angle divergence
below 0.5 deg, cut error below 0.5 deg, SIMS depth within 5 %. NOT stated: wafer temperature (300 K used: a choice), the
Cs+ energy of the 50 keV profiles. Runs: 819,200 ions, oxide 10 A, divergence 0.25 deg; errors from 8 disjoint subsets.
Curves: t0 = tilt 0; t2 = tilt 2 (band of rotations 0 / 22 / 45); t10r0 = tilt 10, rotation 0; t10r = tilt 10, rotations 22 / 45.
Deviation of the depth from SIMS in % at 1e18, 10^17.5, 1e17, 10^16.5, 1e16 (levels a curve does not have are left out;
compare_yang.log has the honest errors, 0.0-2.3 %):
| energy, curve | P: preset 'arsenic_weak' (VERDICT) | H: channel stopping + weak rule | D: default |
|---|---|---|---|
| 15 keV, t0 (three levels) | +7, -8, -20: missed | +16, +6, -8: missed, within 20 % | -27 to -36: missed |
| 15 keV, t2 | +23, +19, +7, -2, -16: missed | +23, +22, +16, +10, -1: missed | -15 to -31: missed |
| 15 keV, t10r0 | +11, +17, +10, +4, -8: missed, within 20 % | +12 to +19: missed, within 20 % | -7 to -20: missed |
| 15 keV, t10r | +15, +21, +17, +9, +2: missed | +15 to +23: missed | +3 to -14: missed, within 20 % |
| 50 keV, t0 | +2, +1, -3, -13, -20: missed, within 20 % | +3, +3, +1, -3, -3: FITTED | -24 to -45: missed |
| 50 keV, t2 | +4, +5, +5, -1, -7: FITTED | +5, +6, +8, +6, +8: undecided | -16 to -35: missed |
| 50 keV, t10r0 (four levels) | +5, +5, +6, -1: FITTED | +5, +5, +9, +7: undecided | -6 to -28: missed |
| 50 keV, t10r (four levels) | +7, +6, +5, +4: FITTED | +6, +7, +8, +7: FITTED | +2 to -22: missed |
| 180 keV, t0 | -7, -8, -5, -9, -18: missed, within 20 % | -8, -7, -5, -2, +1: FITTED | -22 to -46: missed |
| 180 keV, t2 | -5, -7, -8, -5, -11: undecided | -7, -7, -6, 0, -5: FITTED | -13 to -41: missed |
| 180 keV, t10r0 (three levels) | -5, -8, -4: FITTED | -7, -7, -2: FITTED | -15 to -34: missed |
| 180 keV, t10r | +1, 0, -2, -4, -7: FITTED | -3, -2, -3, -3, -1: FITTED | -1 to -26: missed |
THE VERDICT as fixed (preset 'arsenic_weak', twelve curves, by tilt group): 5 fitted, 1 undecided, 3 missed within 20 %,
3 missed. Tilt 0: 0 of 3 fitted (one missed, two within 20 %). Tilt 2: 1 fitted, 1 undecided, 1 missed. Tilt 10 at
rotation 0: 2 fitted, 1 missed within 20 %. Tilt 10 at rotations 22 / 45: 2 fitted, 1 missed.
H (channel stopping + weak rule, in no preset): 6 fitted, 2 undecided, 2 within 20 %, 2 missed; "helps" on 3 curves, "harms"
on 2 (both from fitted to undecided at 50 keV, +8 to +9 %). D (the default): 0 of 12, up to 46 % too shallow (a few top
levels within 3 %); it over-de-channels arsenic, as in Phases 5x, 5aj.
Reading by energy (chosen AFTER the result was seen):
- 50 and 180 keV off axis (tilt 2 and 10; six curves): five fitted, one undecided (-11 % at 1e16);
- 50 and 180 keV on axis: right down to 1e17, then 9-20 % too shallow at 10^16.5 and 1e16: the known limit (no arsenic
  channel stopping; expected from the timing runs disclosed in the METRIC). H repairs both (every level within 8 %);
- 15 keV: no curve fits with P or H. Off axis P is 15-23 % too deep between 1e18 and 10^17.5 and comes back to the
  measurement lower down; on axis it is 20 % too shallow at 1e16. H is WORSE than P off axis there (further from the
  measurement at 14 of 18 levels at 15 keV).
Rotation at tilt 10 (rotation 0 deeper than 22 / 45): measured ratios 1.08-1.14 (15 keV), 1.10-1.24 (50 keV), 1.15-1.30
(180 keV); P gives 0.99-1.09, 1.08-1.20, 1.08-1.30; H 1.06-1.08, 1.09-1.24, 1.09-1.32. By the 10 % rule: reproduced at 50
and 180 keV by P and H, not by the default (1.01-1.13). At 15 keV the rule cannot tell: the default passes it with
1.01-1.04, and P gives 0.99 at 1e16 (the wrong sign). Simulated rotations 22 and 45 coincide within 5 % except at 15 keV
at the two lowest levels (45 deg 5-6 % shallower); measured: one curve.
Sensitivity rows (preset; fixed beforehand): tilt 0.5 instead of 0 and divergence 0 change the on-axis curves by 0-6
points and no state for the better; tilt 1.5 / 2.5 instead of 2 moves the tilt-2 curves by 2-7 points (50 keV: 2.0 fits,
1.5 too deep, 2.5 undecided; 180 keV: 1.5 fits best); at 15 keV nothing in that range removes the +19 to +25 % at the top.
ADDITION after the result, not judged (addition.py): the absolute scale. Measured maxima of the tilt-2 curves (read on
the figure): 15 keV about 2.2e19 at 160 A (just under the frame, not cut); 50 keV about 1.9e19; 180 keV about 7.4e18.
Simulated (preset, tilt 2): 5.3e19 at 125 A; 2.1e19 at 350 A; 8.0e18 at 1300 A. At 50 and 180 keV the heights agree
within 10 %. At 15 keV the measured maximum is 2.4 times LOWER than the simulated one, and the drawn curve cannot hold
the stated dose: its envelope integrates to 5.4e13 from 87 A down to 1e17, and to at most 7.5e13 (75 % of 1e14) even if
the first 87 A are counted at the maximum. So the 15 keV SIMS curves are low or broadened near the top (SIMS transient /
beam mixing at 6 keV Cs+ / quantification: not known), and the comparison at fixed absolute levels is NOT CLEAN at
15 keV: measured concentrations that are too low put the measured level depths too shallow, which is the sign of the
+15 to +23 % found there. (The envelope bounds for 50 and 180 keV, 1.6e14, include the higher tilt-10 curves cut by the
frame and say nothing.) At 15 keV and 1e16 the subset errors rest on about 5 ions per bin in a subset; no state depends on it.
What this shows: at 50 and 180 keV and 1e14 the preset reproduces the measured dependence on tilt and rotation off
axis, and with the optional channel stopping also on axis: the first arsenic test with stated oxide and divergence.
What it does not show / open: arsenic at 15 keV, 1e14: no fit, but that panel's absolute scale does not hold the stated
dose, the oxide is only "estimated", and no oxide row was run: open between the damage-rule strength, the oxide and
the data's scale. The data reproduce themselves to about 10 % at 50 keV (Fig. 3 against Fig. 1). The identity of the two
tilt-10 branches at 180 keV rests on the figure's arrows.
Picture inspected: runs/profiles.png (plot_yang.py). Nothing adopted or changed; no code change.

## Phase 5bb - boron from BF2 at 1e13: concentration at a fixed depth against tilt and rotation (Gupta et al. 1992, Fig. 4) (2026-11-16)
Branch phase5bb-gupta-contours; METRIC.md, the contour readings (19, overlays inspected; one mis-assignment in panel (b)
corrected before any run) and the scripts committed before the runs (commit 501fa74). Conditions as in Phase 5ay (oxide
10 A, divergence 0.25 deg, 253 K, preset 'boron_imsil'); 409,600 ions; tilt 0-10 deg in half degrees at rotations 0 and 45;
concentration in a +-50 A window; errors from 8 disjoint subsets (1-8 %). The contours are the authors' interpolation.
R = simulated / contour concentration at the read tilt (range over the +-0.2-0.3 deg of the reading), setting V = model A:
| point | 35 keV, 1500 A | 65 keV, 2000 A |
|---|---|---|
| on axis (label 140 / 200) | 1.21: consistent | 1.45: consistent |
| contour 100, rotation 0 (2.3 deg) | 0.72 (0.64-0.81): consistent | 1.14 (1.00-1.30): consistent |
| contour 100, rotation 45 (1.9 / 2.0 deg) | 0.93 (0.82-1.04): consistent | 1.30 (1.04-1.59): consistent |
| contour 50 / 60, rotation 0 (4.3 deg) | 0.50: within the depth scale | 0.74: consistent |
| contour 50 / 60, rotation 45 (3.8 / 4.0 deg) | 0.55: within the depth scale | 0.56 (0.48-0.66): OUTSIDE |
| contour 20 / 25, rotation 0 (7.5 / 7.9 deg) | 0.37: within the depth scale | 1.13: consistent |
| contour 20 / 25, rotation 45 (5.9 / 5.3 deg) | 0.49: within the depth scale | 0.71: consistent |
| not judged: 10 at rot 0; 10 and 5 (35 keV), 15 and 10 (65 keV) at rot 45 | 0.47; 0.52, 0.88 | 0.84, 0.68 |
Judged points: 35 keV 3 consistent, 4 within the depth scale, 0 outside; 65 keV 6 consistent, 0, 1 outside.
THE VERDICT (trend, model A): T = +0.34 at 35 keV (the simulation is higher on axis and lower beyond 5 deg by a factor
2.2 between the two ends), T = +0.16 at 65 keV (factor 1.45, under the threshold of 1.5): MIXED by the rule. The errors
+-0.02 / +-0.01 are statistics only; over the reading uncertainty of the tilts the 65 keV value spans about 0.08-0.23,
which straddles the threshold: "mixed or exaggerates". Boron alone: +0.37 and +0.18 (it is higher on axis: R = 1.53, 1.75).
Seen as tilt (last column of the log): at 35 keV the simulation reaches every contour value at a smaller tilt than read,
by 0.15 to 2.7 deg (rotation 0: 100 at 1.8 instead of 2.3; 50 at 2.9 instead of 4.35; 20 at 4.8 instead of 7.5 deg). At
65 keV it is not one-sided: contour 100 is reached LATER (2.5 against 2.26 deg at rotation 0; 2.4 against 2.0 at rotation
45), contour 25 at rotation 0 is never reached inside 10 deg (read 7.85), the other three earlier by 0.65-0.9 deg.
Rotation 0 at 65 keV: the simulated concentration stops falling beyond 6 deg (2.6-2.9e16 from 7 to 10 deg, the {110}
planes); the map's contour 25 meets rotation 0 at 7.9 deg and its contours 15 and 10 never reach it: consistent within the
concentration accuracy (the simulation stays just above 25 where the map goes just below). At rotation 45 the simulation
falls to 6e15 at 9-10 deg (map: 10 at 8.3 deg). At 35 keV the map's difference between the rotations (20 at 7.5 against
5.9 deg) is larger than the simulated one (4.8 against 4.5 deg).
Sensitivity (fixed beforehand): tilt 0.5 instead of 0: R on axis 1.17 and 1.39.
ADDITION after the result (addition.py; no new runs): T by rotation, and at 0.9 / 1.1 times the depth:
| | rotation 0 | rotation 45 |
|---|---|---|
| 35 keV at 1500 A | +0.40 (0.35-0.43 over the reading uncertainty) | +0.33 (0.26-0.42) |
| 35 keV at 1350 / 1650 A | +0.17 / +0.56 | +0.21 / +0.40 |
| 65 keV at 2000 A | +0.06 (0.02-0.09) | +0.29 (0.19-0.39) |
| 65 keV at 1800 / 2200 A | -0.23 / +0.48 | +0.15 / +0.44 |
So at the nominal depth the fall with tilt is exaggerated by about a factor 2 along rotation 45 at BOTH energies and
along rotation 0 at 35 keV; the 65 keV average is low only because of the planar plateau at rotation 0. But a 10 % change
of the depth moves T by 0.1 to 0.4: with the depth 10 % smaller every value is at or under the threshold (one is
negative). The map cannot decide the question within the paper's stated depth accuracy.
What this shows: the sign agrees with Phase 5ay (on axis a little high, off axis low) and with the Surrey wafers (Phase
5av) for boron below 15 keV. What it does not show: whether that is the simulation or the 10 % depth scale; the map is not
independent of Phase 5ay (same implants) and is the authors' interpolation; SIMS beam mixing (not modelled) raises
measured tails on steep off-axis profiles.
Nothing adopted or changed; no code change; no other value tried.

## Close of the validation phase (2026-11-16)
Phases 5a-5bb are complete: every comparison planned in CONTINUE.md was made, each with its rule fixed before the comparison
(NOT every data set held: see the list at the end of this note). The state
is summarised in SCORECARD.md ("What this adds up to") and in README.md ("Recommended settings ...: state at the close").
At the close: pytest 86 passed (validation/phase5bc/pytest.log); no package code was changed in Phases 5av-5bb (last change: Phase 5au).
Open at the close (none blocks use within the stated limits): arsenic on axis / at 15 keV / at 30 deg tilt; boron below
about 15 keV off axis; boron along <110>; KADM for boron; one de-channeling strength for all species; the amorphisation
criterion near threshold; the error of the KADM amorphous-layer depth (same kind of estimator as the level depths of
Phase 5az, not examined; the same holds for the percentile errors used by the Phase 3-4 crystal gates: order statistics,
same 20-group jackknife). Held and NOT compared: Gupta Figs. 1, 2; Yang Figs. 3, 4; Klein, Park, Tasch, NIM B 59/60, 60 (1991),
Figs. 2, 3 (boron dose series at 15 keV on axis and 35 keV at 7 / 30, 1e13 to 8e15, bare wafers; may overlap with Tian's
Figs. 9, 10 of the same laboratory: not checked); Klein, Park, Tasch, APL 57, 2701 (1990), Figs. 1-3 (boron 15 / 35 / 80 keV,
1e13, on axis and 7 / 30; possibly the data of Cai's Figs. 1, 3: not checked); Di Li's dissertation ch. 3 (boron 3 keV, BF2 5 keV). Held unread: four papers on two-dimensional
and dual-Pearson models. The user's decisions still open: the amorphisation criterion (decision 3), BF2 model B.

## Phase 5bd - boron 15 keV on axis, dose series 1e13 to 8e15 (Klein, Park, Tasch 1991, Fig. 3a) (2026-11-16; after the close)
Branch phase5bd-klein91-boron-dose; METRIC.md, the digitised data (11 readings, 2 of them by eye; overlay inspected) and
the scripts committed before any run (commit 240dc6e). The user left the choice of the next step to this session.
Stated: room temperature, SIMS depth within 5 %. Divergence 0.5 deg stated for the implanter elsewhere; oxide NOT stated
(10 A inferred, as in Phase 5ax). New against earlier phases: the on-axis curves at 5e14 and 2e15. 819,200 ions per run;
errors from 8 disjoint subsets (0.1-1.1 %). Depth where the profile normalised to 5e14 falls through 10^18.5, 1e18, 10^17.5:
deviation from SIMS in %:
| dose | VERDICT: 10 A oxide, divergence 0.25, default rule | row: bare | row: tilt 1 | row: weak rule |
|---|---|---|---|---|
| 1e13 (two levels) | -1.9, -4.1: FITTED | +2.2, -1.5: fitted | -6.0, -6.6: fitted | -1.9, -4.2: fitted |
| 5e14 (new) | -5.1, -3.0, -3.1: FITTED | +4.6, +1.5, +0.9: fitted | -10.1, -7.0, -5.4: undecided | +7.6, +2.5, +0.9: fitted |
| 2e15 (new) | -8.2, -6.5, -0.7: FITTED | +7.3, +3.8, +4.6: fitted | -10.9, -11.0, -4.8: undecided | +26.9, +12.4, +8.1: missed |
| 8e15 | -10.4, -13.0, -8.6: MISSED | -4.0, 0.0, +1.8: fitted | -11.6, -14.6, -13.5: missed | +24.7, +24.5, +11.0: missed |
THE VERDICT (preset, default rule, 10 A oxide inferred): 3 of 4 curves fitted, both new ones among them (2e15 at -8.2 %
at its top level); 8e15 missed, 9-13 % too shallow. Dose effect (depth relative to the 1e13 curve; measured 0.886 / 0.917,
0.687 / 0.807, 0.569 / 0.647): simulated 0.857 / 0.928, 0.643 / 0.786, 0.520 / 0.587: reproduced at all three doses by the 10 %
rule, at 8e15 close to the line (-8.6 and -9.3 %).
Rows (no verdict): on a bare surface all four curves fit (within about 8 %); with tilt 1 instead of 0 everything is 2-6
points shallower; with the weak rule (run with the 10 A oxide only) the 2e15 and 8e15 curves are 8-27 % too DEEP and the
dose effect is not reproduced (0.888 against 0.687).
ADDITIONS after the result, not judged (addition.py; no new runs):
- the 1e13 chain is the curve of Klein 1990 Fig. 3 used in Phases 5aw / 5ax (267.4 and 288.4 nm here against 264.0 and
  286.5 nm interpolated there: within 1.3 %): NOT independent; it confirms the calibration and the normalisation;
- the 8e15 chain against Tian 1998 Fig. 9(a) (15 keV, 8e15, labelled 1 / 0): Tian's curve is 3-5 % shallower at the same
  absolute levels: the same implant condition, the same or a sister measurement: NOT independent. Phases 5p / 5s ran that
  curve at tilt 1 with no oxide and found 2-5 % RMS; here, with 10 A oxide and tilt 0, the same data are 9-13 % too
  shallow, and on a bare surface they fit: the two verdicts differ by the ASSUMED SURFACE, not by the data;
- absolute scale: simulated maximum of the normalised 8e15 profile 6.85e19 at 66 nm; the top of the SIMS chain about
  6.9e19 near 60 nm (by eye): consistent.
What this shows: at 15 keV on axis the default de-channeling rule is far closer than the weak rule from 5e14 to 8e15
(8-13 % too shallow at worst against 8-27 % too deep) and gives the measured compaction with dose; this is consistent
with leaving the boron preset on the default rule. At 8e15 it is slightly too strong IF the surface carried the 10 A that
Phase 5ax favoured for the off-axis curves of these wafers (4, 7, 8 of 8 with 0, 10, 15 A); with a bare surface it is right.
What it does not show: the oxide cuts both ways on these wafers and is not stated; one energy, one figure; only the
5e14 and 2e15 curves are new; the other on-axis high-dose boron set (Posselt, 35 keV, 5.6e15, Phase 5aj) goes the other
way (default 13-21 % too shallow at any oxide, weak rule within 8 % at 15 A): the same sign as the 8e15 curve here.
Nothing adopted or changed; no code change; no other value tried.

## Correction (2026-11-16): the package's own error estimates WERE examined earlier
The closing note above and Phase 5az say the errors of percentiles and of the KADM amorphous-layer depth were "not
examined". That was wrong: it was done when the gates were first run on the PC (validation/pc_run/error_check.py,
error_check_orderstat.py, error_check_amorph.py; all three logs read again today, not re-run).
- Percentiles in the Phase 3-4 gates do NOT use the jackknife: pct_err() uses an order-statistic error.
- error_check_orderstat.log (the estimator the gates use for percentiles; jackknife for means and amorphous depths; 10
  seeds, 23 quantities): estimated error / seed-to-seed scatter: median 0.99, range 0.45-1.54.
- error_check.log (the same quantities with the delete-d jackknife also for percentiles, NOT what the gates use):
  median 0.94, range 0.37-1.67.
- error_check_amorph.log (KADM amorphous depth, four cases, 10 seeds): mean estimate / scatter 0.53-1.13; the estimate of a
  single run varies by up to a factor of about 12 between seeds within one case (4 to 49 A for a scatter of 14 A): the
  same erratic behaviour as the level depths of Phase 5az, of similar size.
So: right on average, a single value can be off by a factor of about 3 either way. Nothing new was run for this note.

## Phase 5be - a cone model for the beam divergence (opt-in) and what it changes (2026-11-16)
Branch phase5be-cone-divergence; code, test, METRIC.md and scripts committed before the comparison (commit 1d3e701).
Option: `divergence_model='cone'` (beam_directions, engine.simulate, simulate_si, implant_si, implant_kadm; `--divergence-model
cone`): directions uniform in solid angle within a cone of half angle `divergence`; the first of the two UT-MARLOWE models
described in Klein, Park, Tasch, IEEE TED 39, 1614 (1992). Default 'gaussian': unchanged.
Regression (regress.sh): pytest 87 passed (one new test); gate4 identical to its reference log (0 differing lines); four
cached runs reproduced exactly with the default model (no divergence, Phase 5aw; divergence 0.25 through 10 A oxide, 5ax;
8e15 with damage, 5bd; BF2 at 253 K, 5ay).
Comparison (compare_cone.py): the ten Klein boron curves of Phase 5ax (preset, 10 A oxide, 409,600 ions) with the cone of
half angle 0.5 deg against the Gaussian of standard deviation 0.25 deg (equal variance): the 30 level depths differ by
at most 1.05 % of the depth (errors of the differences 0.1-1.2 %); no curve changes state: both models give 7 fitted,
1 undecided (15 keV, 30 / 4), 0 missed off axis and both on-axis curves fitted (states with honest errors).
By the rule fixed beforehand: the Gaussian of equal variance WAS an adequate stand-in for these curves (boron at 15 and
35 keV, 1e13, tilt 0-9 deg).
ADDITION after the result (addition.py; two new runs): the case most exposed to the shape of the spread, arsenic 180 keV,
1e14, at tilt 0 and at tilt 2 / rotation 0 (Phase 5ba, at the critical angle): cone minus Gaussian in % of the depth at
1e18 ... 1e16: tilt 0: 0.0, +0.2, -1.0, +1.7, +0.1; tilt 2: +0.1, +0.3, +1.6, -0.3, -1.0 (errors of the differences 0.2-1.6 %):
under 2 % everywhere, none beyond 2.5 errors. Not tested: BF2 (Phases 5ay, 5bb) and the high-dose boron of Phase 5bd.
The command line was run once with the option (summary.json now records divergence_model); pytest 87 again.
tcad.Implant / tcad.run (the amorphous TCAD front end) do not take the option.
Nothing becomes a default; no preset changes.

## Phase 5bf - command line: random seed and implant sequences (2026-11-16)
Branch phase5bf-cli-sequence. No physics and no kernel touched; only openimplant/__main__.py (the `crystal` command).
- `--seed A B` (default 0 0 = the seed implant_si has always used: the default path is unchanged).
- `--prior-damage DIR --prior-rule continue|sum`: the implant starts from the damage of an earlier `crystal` run whose output
  folder is DIR (Phase 5ak's prior_damage; same --depth and --oxide required). Every run with damage now also writes
  damage.npz (the damage grid in full precision; damage.csv is rounded to six digits), which is what a later run reads.
- summary.json records seed, prior_damage, prior_rule; a note says that the presets as they are do not reproduce the
  measured sequences (Phases 5ak, 5an).
Check: pytest 88 passed (one new test: a boron run followed by an arsenic run on the command line gives exactly the
damage grids of the two Python calls; --prior-rule without --prior-damage is refused). The earlier command-line test
passes unchanged. No comparison with measurements was made in this phase (the sequences were compared in Phase 5ak).
Guards: a run without damage removes a damage.npz left in its folder by an earlier run; --prior-damage without --prior-rule,
with --no-damage, or on a folder without damage.npz stops with one line; summary.json of the second run names the first
implant (ion, energy, dose). The README example pair was run once from the command line (800 ions).

## Phase 5bg - the damage profile of the dose model against RBS amorphisation profiles (Tian et al. 1998) (2026-11-16)
Branch phase5bg-damage-rbs; chosen by the user. ORDER: METRIC.md and compare_rbs.py were written before any run but, by
a slip, committed only after the run had started (69a4433; both files unchanged from before the run; noted in the METRIC).
Data: depth where the RBS falling edge passes 75 % (As: from the points of Phase 5c; P 80 keV and B 8e15: read by eye on
gridded crops, +-60 to 100 A) and the height of the boron maxima. Simulation: implant_si, bare, 102,400 ions, two seeds;
percentage = 100 x Frenkel pairs / (A N), capped; A = 0.20 is the criterion amorphous_layers() uses (THE VERDICT), 0.10 and
0.05 are the two readings of the paper's own normalisation. Damage grid 20 A (As), 60 A (P), 50-140 A (B).
Edge at 75 %, simulated (deviation from RBS); seed differences 0-6 A:
| curve | RBS edge (A) | preset, A = 0.20 | default, A = 0.20 | preset, A = 0.10 | preset, A = 0.05 |
|---|---|---|---|---|---|
| As 50 keV 1e14, 7 / 30 | 375 +- 70 | 504 (+34 %) | 514 (+37 %) | 584 (+56 %) | 664 (+77 %) |
| As 50 keV 5e14, 7 / 30 | 644 +- 24 | 665 (+3 %) FITTED | 666 (+3 %) FITTED | 727 (+13 %) | 795 (+24 %) |
| P 80 keV 5e14, 7 / 30 | 1440 +- 60 | 1392 (-3 %) FITTED | 1526 (+6 %) FITTED | 1574 (+9 %) FITTED | 1727 (+20 %) |
| P 80 keV 5e14, 1 / 0 | 1590 +- 60 | 1800 (+13 %) | 1611 (+1 %) FITTED | 2098 (+32 %) | 2397 (+51 %) |
| B 15 keV 8e15, 1 / 0 | 480 +- 60; max about 85 % | NO LAYER, max 40 % | no layer, max 40 % | 818 (+71 %), max 80 % | 1089 (+127 %), max 100 % |
| B 35 keV 8e15, 1 / 0 | 1380 +- 80; max about 90 % | NO LAYER, max 40 % | no layer, max 40 % | 1687 (+22 %), max 80 % | 2105 (+53 %) |
| B 80 keV 8e15, 1 / 0 | 2600 +- 100; max about 90 % | NO LAYER, max 40 % | no layer, max 40 % | 3248 (+25 %), max 79 % | 3812 (+47 %) |
THE VERDICT (presets, A = 0.20): 2 of 7 edges fitted. Default: 3 of 7 (it also fits P at 1 / 0). A = 0.10: 1 of 7; A = 0.05: none.
Heights for boron (pre-declared, raw readings 85 / 90 / 90 %): A = 0.20: NOT consistent (40 % at every energy); A = 0.10:
consistent at all three (79-80 %); A = 0.05: 100 %.
- Arsenic and phosphorus at 5e14: the damage edge is right within about 3 % off axis with the presets (default 3-6 %);
  near the axis the phosphorus preset (weak rule, IMSIL stopping) puts it 13 % too deep, the default 1 %.
- Arsenic at 1e14: 34 % too deep against a reading of 375 +- 70 A (19 % uncertain): the same sign as Phases 5z, 5c (too
  early in dose).
- Boron at 8e15: in the dose model the boron damage saturates at N_sat = 4e21 pairs = 0.08 N (the published MCIMPL number
  in RECOMB_SI), i.e. 40 % of the criterion at every energy and dose; with the paper's possible normalisation 0.10 N the
  height is 80 % and the damaged zone 22-71 % deeper than the RBS edge.
- Kinetic model, boron 8e15: ONE run of 8 windows each (no statistical error), the default amorphous_is_si=False, measure
  = fraction of amorphous cells (not the measure used for the dose model): 100 % at every energy, edges 771 / 1681 / 3143 A
  (61, 22, 21 % deeper than the RBS edges).
ADDITION after the result (overlay_rbs.py; not judged): the by-eye readings drawn back on Figs. 4(b), 9(b) and inspected
(edges and maxima sit on the dashed curves; the 15 keV boron edge lies next to its maximum, the least certain reading).
THE RBS BACKGROUND: the paper says only that "the flat tails ... are due to RBS background noise, and hence should be
ignored"; how it enters inside the damaged layer is not said. Read here: tails of about 18 % (15 keV), 39 % (35 keV), 42 %
(80 keV) behind the boron layers, while in front of the 35 and 80 keV layers the same curves are at 3-5 %: the background
builds up through the layer (dechanneling), so the true damage at the maxima lies between the raw reading and the
reading minus the tail: 67-85 %, 51-90 %, 48-90 %. The model's 40 % (criterion 0.20 N) is below even the lower bounds, by
8 to 27 points; so "the dose model gives too little boron damage" stands in sign, but its size is not established, and the
75 % boron edges (and the verdict on the kinetic model) carry the same doubt. Also on record: for boron the paper's
thickness techniques (RBS, reflectometry, TGP; Fig. 11) disagree among themselves.
What this shows: the damage PROFILE of the dose model is usable for arsenic and phosphorus well above threshold (edge
within about 3-6 % off axis); for boron it is too low by an amount the RBS background leaves open, and its extent is
too deep with any normalisation tried; arsenic at 1e14 comes out too deep. For the user's decision 3 (numbers only):
lowering the criterion below 0.20 N makes every arsenic / phosphorus edge deeper (worse); raising it would help As at
1e14 (Phase 5z: 0.4 N); for boron the limit in this model is N_sat, not the criterion.
Limits: readings by eye for five of seven curves; RBS percentages carry a background of 20-45 % (ignored, as the paper
says); the paper's own normalisation is not stated; oxide not stated; coarse damage grid for boron (up to 140 A).
Nothing adopted or changed; no code change.

## Phase 5bh - wafer orientations other than (100) (opt-in) (2026-11-16)
Branch phase5bh-wafer-orientation; the user said "Start". Code, tests, METRIC.md and check scripts committed before the
regression and check runs (0e00b57); the diagnosis was fixed in an addendum and committed before it was run (e01a878, 5f83756).
Option: `wafer=` ('110', '111' or a normal (h, k, l)) and `flat=` (direction parallel to the primary flat, cubic axes) in
crystal.Setup / simulate_si / implant_si, `--wafer`, `--flat` on the command line. The lattice is rotated inside the kernel
(crystal_kernel.run_crystal_ions: rot, ROT); the crystal still fills 0 <= x <= thickness along the wafer normal, so
oxide, dose model, damage grid and back-scattering belong to the real wafer. No physics added. The flat MUST be given
(no source read fixes it for (110) / (111) wafers: R4). implant_kadm refuses other wafers.
Check 1, default path after the kernel change: pytest 90 passed (two new tests); determinism, gate3, gate4 identical to
their reference logs; gate_cascades and gate_kadm identical except one timing figure each; four cached runs of earlier
phases reproduced exactly (oxide + divergence; damage at 8e15; BF2 at 253 K; arsenic 180 keV with the preset).
Checks 2-4 (boron 45 keV, perfect crystal, 4 seeds x 51,200 ions each way; mean and 50 / 90 / 99 % depths):
| check | result |
|---|---|
| 2: (100) wafer through the rotated path against the default path (tilt 7 / twist 30 and tilt 0) | EQUIVALENT: all within 2.5 standard errors (largest 0.72 %) |
| 3: (111) wafer, normal incidence, against the emulation of Phase 5ac | equivalent by the rule: mean -0.46 % (4.2 standard errors, inside the 0.5 % clause), the others within 0.21 % |
| 4: (110) wafer, flat (0,0,1), tilt 7 / twist 0, against the emulation in the manner of Phase 5ah | NOT EQUIVALENT: mean -2.1 %, median -1.7 % (18 and 13 standard errors); 90 % and 99 % depths agree (0.4 %, 0.1 %) |
By the rule fixed beforehand check 4 FAILED. Diagnosis (addendum; diagnose.py): the premise "the emulation differs only
in the first few angstroms" was wrong. The emulated crystal ends at its (100) face; ions scattered sideways across that
face are counted as back-scattered although that place is inside the real wafer:
- D1, back-scattered fraction: emulation 4.93 % against 0.74 % on the (110) wafer; 0.70 % against 0.07 % on the (111) wafer.
- D2, ions stopping deeper than d per INCIDENT ion: (110): +0.2 %, +2.6 %, +4.0 % at 1500 / 2500 / 3500 A (0.9, 1.9, 1.7
  standard errors); (111): 0.0 %, 0.0 %, +0.7 % at 3000 / 4000 / 4500 A (under 1 standard error): holds at every depth.
- D3: removing from the rotated-wafer sample the 3.8 % (0.65 %) of ions that rest in front of the emulated face
  reproduces the emulation: mean +0.11 % and median -0.19 % for (110); +0.02 % and -0.02 % for (111).
So the failure is the emulation's, not the option's: the option is merged, with the failure reported.
CONSEQUENCE for earlier phases that used the emulation: Phase 5ah ((110) wafer, P 25 keV) and Phase 5ac ((111)) lost a few
per cent of shallow ions and their stopped-ion statistics (mean, median, levels defined relative to the maximum) are
biased deep by up to about 2 % at 7 deg off [110] and 0.5 % along [111] (measured here for boron 45 keV only); their
deep edges are not shown to be affected (D2 passes; on (110) the deep counts differ by +0.2, +2.6, +4.0 % with rising depth,
all under 2 standard errors: under about 1 % in depth). Those phases were NOT re-run with the new option.
Second addendum (fixed before running; verify_more.py), the rotated path describing the SAME (100) wafer as the default:
- E1, wafer=(0,1,0), flat=(1,0,1) (cubic axes permuted: the surface cut runs along another lattice axis), boron 45 keV,
  perfect crystal, tilt 7 / twist 30 and tilt 0: EQUIVALENT (largest 0.28 %; at most 2.7 standard errors).
- E2, dose model with 10 A oxide (As 50 keV, 5e14, 7 / 30, preset): EQUIVALENT (largest 0.86 % at the 99 % depth, 1.1
  standard errors; amorphous layer to 640 A both ways).
- E3, the same with dechanneling='interstitial', vacancy_sites='remove': EQUIVALENT (largest 0.49 %).
  The first run of the script printed "NOT EQUIVALENT" for E3's amorphous depth, 0.0 against 0.0 (that mode reports no
  layer): the script compared with "<" and two identical zeros failed it; corrected to "<=" and re-run (the first log is
  kept as verify_more_first.log). No simulated number changed.
stopping='density' is REFUSED with a rotated wafer (its rotated branch in the kernel is not exercised by any check).
The sign of `flat` matters and is now documented and unit-tested: at twist 0 the beam tilts towards (flat x normal);
(111) wafer with flat=(1,-1,0): tilt 54.74 deg at twist 0 is [001], tilt 35.26 deg at twist 180 is [110].
pytest 91 passed. Not measured: the speed of the default path after the kernel change (two extra branches per site).
summary.json: the 'engine' string no longer says "(100) Si"; a 'wafer' entry says which wafer was run.
No comparison with measurements was made in this phase.

## Phase 5bi - Phases 5ac and 5ah again with the real wafer option (2026-11-16)
Branch phase5bi-rerun-wafers; METRIC.md and the script committed before any run (0a2e4ae). Every setting as then, except
that the wafer is now really (111) or (110) (lattice rotated; oxide given as it is; damage binned along the true normal).
102,400 ions per run; errors from 8 disjoint subsets. 54 rows (rerun_wafers.log gives each: then -> now; an earlier
commit message said 78: wrong).
- Phase 5ac, boron along [111] at 17 / 45 / 100 / 150 keV, two oxides, three settings (24 rows): every deviation from the
  SIMS edge moved to the shallow side by 0.1 to 2.7 points (preset and hobler1991: 0.1-1.3 points; srim at 17 keV up to 2.7).
  Preset: -5.6 to +3.2 % (then -4.9 to +3.5 %); srim 15-23 % too shallow (then 15-22 %). No row changes: the preset and
  hobler1991 fit all four energies, srim none. These shifts are larger than Phase 5bh's estimate for deep edges and are
  NOT the lost-ion effect: Phase 5ac took the depth of the emulation as x / cos 54.74 deg, not as the projection of the
  ion's position on [111], which adds the sideways spread to the depth. ADDITION (addition.py, one run, 17 keV, preset,
  20 A): emulated edges 2632 / 2875 A as Phase 5ac read them, 2621 / 2853 A by projection, real (111) wafer 2619 / 2855 A:
  the projection reproduces the real wafer within 0.1 %. Checked at this one energy and setting only.
- Phase 5ah, phosphorus 25 keV on (110) wafers, panels b, e, f (30 rows): most levels move by under 2 points; up to 10
  points at single levels on the channeling shoulders, with and without damage (for example panel e, default rule, 1e17:
  -4.5 -> +5.1 %; panel e, no damage, 3e17: +16.9 -> +9.1 %; panel f, no damage, 3e17: +51.4 -> +42.3 +- 17 %): the "then"
  values carry no honest error, so these are not separated from noise. No row changes between fits and not fits: panel b
  with 10 A oxide fits with three of four models, panels e and f fit with none, as then.
By the rule fixed beforehand: THE VERDICTS OF PHASES 5ac AND 5ah STAND. The emulation bias found in Phase 5bh is real but
did not decide any of these rows. The flat of the (110) wafers is still not stated in the source: the "nominal" and
"alternative" directions of Phase 5ah are the two readings, as then. Nothing adopted or changed; no code change.

## Phase 5bj - boron along <110> (Cai et al., Fig. 2) on a real (110) wafer (2026-11-16)
Branch phase5bj-cai-110; METRIC.md and the script committed before any run (9949b84). wafer='110' at normal incidence,
oxide 16 A, no damage, 1e13, 102,400 ions; depth k half-decades below the profile's own maximum; errors from 8 subsets.
Deviation from SIMS in % (in brackets: the emulation of Phase 5k, where a value was logged):
| energy | preset boron_imsil, levels 1, 2, 3 | srim |
|---|---|---|
| 15 keV | +54.5 [+57.9], +43.5 [+44.2], +38.1 | -10.8, -19.8, -22.8 |
| 35 keV | +55.9 [+55.9], +50.4 [+50.4], (level 3: no tail) | -12.5 [-12.6], -15.3 [-15.3], -19.5 |
| 80 keV | +39.9 [+39.9], +32.2 [+32.2] | -20.6 [-20.7], -24.7 [-24.7] |
By the rule fixed beforehand: THE EXCESS STAYS (preset: +32 to +56 % at every level reached; level 3 at 35 keV has no
tail). The real wafer gives the emulation's numbers within 0.1 point at 35 and 80 keV; at 15 keV the emulation was 3.4
points deeper at level 1 (error 0.4): the sign and energy trend of the depth-definition effect of Phase 5bi (x / cos
instead of the projection), not tested here.
The same depths times cos 45 (the reading "as if (100) wafers had been tilted by 45 deg"): preset -6.6 to +10.3 %: the
factor sqrt 2 still describes the excess, as in Phase 5ac. The cause remains OPEN: the sample geometry of Cai's Fig. 2
(captioned zero tilt, i.e. (110) wafers) or a real excess of <110> channeling in this code with every published boron
set; srim alone is 11-25 % too shallow. Needs independent <110> boron data (MISSING.md). Nothing adopted or changed.
ADDITION after the result (addition.py): the reading "(100) wafers tilted by 45 deg" run as its own geometry (default
wafer, tilt 45 / twist 45, oxide 16 A, depth normal to the surface; preset): 15 keV -20.5 +- 1.9, -0.6, -3.3 %; 35 keV +9.3,
+6.0 %; 80 keV -1.3, -6.7 %: within 10 % at six of seven levels (the first 15 keV level, just below the maximum, is not).
This is a real geometry, not an emulation; it does not say which geometry the samples had.
SPEED of the default path after the kernel change of Phase 5bh (bench_crystal.py, 16 threads, old and new kernel run one
after the other on the same day): new / old = 0.993, 0.972, 0.990, 0.985, 0.967, 0.986, 0.994 over the seven cases: 1-3 %
slower. (Both are 6-16 % below the figures of 2026-11-15 in BENCHMARKS.md: the machine, not the code.)

## Phase 5bk - boron 20 keV on real (110) and (100) wafers: Hobler et al. 1995, Figs. 3-7 (2026-11-16)
Branch phase5bk-hobler95; METRIC.md, the digitised SIMS lines (data/hobler1995), the digitiser with its seeds and overlays, the
geometry check and the comparison script committed before any run (004d8bb). Second measurement of boron along <110>:
real (110) wafers, the group whose stopping model the preset is. Oxide 10 A / 15 A = the authors' fitted values (not
measured); no divergence (not stated); 300 K. Quantity: depth k half-decades below the own maximum, deviation from SIMS;
errors from 8 subsets (all below 1 point unless given). Tolerance 10 % (the SIMS depth scale alone is +-5 %).
LOW DOSE (1e13, no damage), every verdict level:
| direction | preset boron_imsil | srim |
|---|---|---|
| [110], (110) wafer (PRIMARY) | +1.2, -3.4 %  FITTED | -44, -46 % |
| [100], (100) wafer (CONTROL) | +2.5, -1.5, -3.4 %  FITTED | -8, -17, -21 % |
| parallel to a (111) plane ((110) wafer tilted 10 deg) | +6.3, +1.8 %  FITTED | -20, -24 % |
| [211] ((110) wafer tilted 30 deg) | +1.7, -2.1 %  FITTED | -31, -34 % |
By the rule fixed beforehand: THE EXCESS IS NOT CONFIRMED: the preset fits the independent <110> data. The disagreement
of Phases 5k / 5l / 5ab / 5ac / 5bj (+32 to +56 %) is therefore with Cai's Fig. 2 ONLY: this paper's 20 keV profile along
[110] (edge at 5418 A) is deeper than Cai's 35 keV profile (4566 A). Why Cai's figure is shallower is NOT known (its
depths are matched if the samples were (100) wafers tilted 45 deg, Phase 5bj; the caption says zero tilt): a hypothesis.
Rows, no verdict, [110] at 1e13: bare surface +2.1 / -2.7 %; oxide 20 A -4.1 / -4.9 %; divergence 0.5 deg -0.2 / -4.2 %;
[211] with tilt 31: -2.7 / -5.0 %: the edge depths do not hang on the oxide, the divergence or 1 deg of misalignment (as
the paper says). The share of the profile behind the valley does hang on the oxide ([110]: 0.75 bare, 0.59 at 10 A,
0.46 at 20 A; SIMS 0.56). The shape of the simulated [110] edge is steeper than measured (levels 3, 4 at 1e14: -5, -7 %;
the authors report the same of their simulation, "not understood").
DOSE SERIES, preset with the default damage numbers and de-channeling rule (13 curves with the 1e13 ones):
- 1e13 (4 curves): FITTED, as without damage (the levels differ by at most 2.2 points: Fig. 5 level 2, +4.1 against +6.3 %).
- 1e14 (4 curves): every level with enough ions within 6.6 %; UNDECIDED as fixed (too few ions at the lowest levels).
  ADDITION with 819,200 ions: all levels of all four curves within 8.5 %.
- 1e15 and 1e16 (5 curves): NOT fitted: 3 FAR, 2 MISSED. The lowest levels stay within 10 % (the edge is where it should
  be) but the upper levels are far too shallow ([110] 1e15: -43 % at level 2; 1e16: -61, -54 %; [100] 1e15: -21, -25,
  -17 %): the channeled part of the simulated profile is 2.4 to 3 times too small (share behind the valley: [110] 0.155
  against 0.369; [100] 0.049 against 0.134; (111) 0.032 against 0.084; [211] 0.053 against 0.131). The default rule shuts
  the channels too strongly for these implants. The paper's own damage NUMBERS passed explicitly (f_rec 1/8, N_sat 4e21;
  the code has 0.139, 4e21) change nothing (row: -34 % at level 2).
ADDITIONS AFTER THE RESULT (addition.py; no verdict changes):
- A2, the paper's damage MECHANISM as far as this code has it (dechanneling='interstitial': displaced atoms as added
  collision partners at random positions, with f_rec 1/8 and N_sat 4e21; vacated sites 'keep' / 'remove' give the same
  within 2 points): [110] 1e15 +1.8 to -7.4 %; [110] 1e16 +9.4 / +2.2 / -1.3 %; (111) +5.3 / -0.1 / -3.5 %; [211] +2.8 /
  -0.9 / -2.7 %; [100] +14.8 / +5.4 / -1.4 / -3.5 % (level 1 outside 10 %). 16 of 17 levels
  within 10 %. The channeled share is then somewhat too LARGE at 1e15 ([110] 0.485 against 0.369; [100] 0.176 against
  0.134; [211] 0.225 against 0.131) and right at 1e16 (0.126 against 0.120).
- A3, the weak rule (rho_dechannel = 2 N_Si), run on TWO curves only: [110] 1e15 +1.3 to -7.6 %; [100] 1e15 +11.8 / +4.4 /
  -1.7 / -3.3 % (7 of 8 levels within 10 %; one level with too few ions): like A2 on these two curves.
With A2 and A3 the level depths fit, but the channeled share at 1e15 is then 1.2 to 1.7 times too LARGE: the default rule
shuts the channels too much, these two too little; the data lie between, nearer the weak side.
AGAINST KLEIN'S 15 keV ON-AXIS SERIES (Phase 5bd), in the same terms (its three levels re-expressed from the cached runs:
2.0 to 4.7 half-decades below the simulated maximum, i.e. the range of levels 2-5 here): there the default rule gave
-0.7 to -8 % at 2e15 and -9 to -13 % at 8e15 (shallow, mostly inside 10 %), and the weak rule +8 to +27 % (too deep). Here
at 1e15 the default gives -9 to -25 % ([100], levels 2-5) and the weak rule +4 to -3 %. So with the default both sets are
on the shallow side, Klein's mildly and these strongly; the weak rule fits these and is too deep for Klein's. One rule
does not fit both within 10 %; NOT explained (dose, dose rate and implanter differ; not tested). Tian's 1 / 0 curves fit
with the default (Phase 5p). Nothing adopted or changed.
CHECK OF THE DIGITISATION after the correction below: all 13 curves scanned for kinks (second difference above 0.05
decades) and gaps: only small kinks away from the verdict levels (Fig. 3 1e14 at 0.374 um, 0.09 decades; curve ends);
the upper and middle parts of the 1e15 / 1e16 curves of Figs. 3, 5, 6, 7 looked at on 1.6x close-ups of the overlays: on
the SIMS lines.
CORRECTION AFTER THE RESULT, stated openly: in Fig. 4 at 1e15 a stretch of the first reading (0.16-0.22 um) had followed
the authors' dotted histogram instead of the SIMS line (seen on the comparison picture, confirmed on the overlay). Seed
moved, curve re-read (first reading kept: fig4_1e15_first_reading.csv, compare_hobler95_first.log). Effect: SIMS level 1
2221 -> 2039 A; that curve FAR -> MISSED (-27.3 -> -20.8 % at level 1); nothing else changed.
Limits: the SIMS lines coincide with the authors' histograms over most of their length (reading of a maximum uncertain
by about 0.03 decades there); the integral of Fig. 5 at 1e15 is 1.31 of the nominal dose (not explained; the quantity is
relative to the own maximum); the paper's own stopping set (q 0.12, y 0.16, f 0.6) was NOT run (not in the code).
Picture: validation/phase5bk/profiles.png.

## Phase 5bl - boron at high dose on axis: one de-channeling strength for Klein 1991 and Hobler 1995? (2026-11-16)
Branch phase5bl-boron-rule; METRIC.md and the script committed before any new run (1689e74). Preset boron_imsil; each data
set read as in its own phase (Klein: 15 keV, depths at three normalised levels; Hobler: 20 keV, level depths below the own
maximum, plus the channeled share at 1e15 relative to 1e13, simulated / measured, tolerance 0.80-1.25). Deviations in %:
| setting | Klein 2e15 | Klein 8e15 | Hobler [100] 1e15 (share ratio) | Hobler [110] 1e15 (share ratio) | Hobler [110] 1e16 |
|---|---|---|---|---|---|
| rule 2e22 (default) | -8, -7, -1 FITS | -10, -13, -9 NOT | -21 ... -9 (0.35) NOT | -43, -7, -7, -9 (0.40) NOT | -61, -54, -7 NOT |
| rule 4e22 (scan value) | +9, +4, +3 FITS | +1, +3, +1 FITS | -9 ... -7 (0.67) NOT | -2, -4, -6 (0.74) NOT | -53, -26, -4 NOT |
| rule 7e22 (scan value) | +22, +9, +6 NOT | +15, +17, +9 NOT | +5 ... -5 (1.00) FITS | +1, -3, -6 (1.03) UNDECIDED (one level: too few ions) | -29, -2, -2 NOT |
| rule 2 N_Si = 1e23 (weak) | +27, +12, +8 NOT | +25, +25, +11 NOT | +12 ... -3 (1.20) NOT | +1 ... -8 (1.18) FITS | -6, +1 UNDECIDED (one level: too few ions) |
| the paper's mechanism (interstitial, 1/8, 4e21) | +28, +13, +8 NOT | +29, +25, +12 NOT | +15 ... -4 (1.26) NOT | +2 ... -7 (1.26) NOT (share) | +9, +2, -1 FITS |
By the rule fixed beforehand: NONE of the four strengths fits both data sets, and the paper's mechanism does not either.
- Klein's series: only 4e22 fits both curves (every level within 9.3 %); the default 2e22 fits 2e15 and misses 8e15
  (-10 to -13 %); everything weaker, including the paper's mechanism, is 6-29 % too deep (as Tian's 1 / 0 curves were in
  Phase 5v).
- Hobler's curves: 4e22 and below fail all three (channeled share 0.35-0.74 of the measured one). 7e22 fits both 1e15
  curves (level depths within 6 %, share 1.00 and 1.03; one level short of ions) but is far too strong at 1e16 (-29 % at
  the first level). The weak rule comes closest over the three curves: [110] 1e15 fits, [110] 1e16 -5.7 / +0.5 % with one
  level short of ions, [100] 1e15 misses at one level (+11.8 +- 0.4 %). The paper's mechanism fits the level depths of
  the [110] curves and misses the same [100] level (+14.8 %); its share ratios are 1.258 +- 0.008 and 1.264 +- 0.005
  against the limit 1.25: BORDERLINE, counted NOT as fixed. (Whether the strength needed in Hobler's data changes with
  dose cannot be said: only [110] has two high doses, and the weak rule is not excluded there.)
- So the two sets do not overlap: Klein at most 4e22, Hobler at least 7e22.
- The dose is not the reason (Klein's 5e14 and 2e15 bracket 1e15; METRIC). What differs and is NOT in the model: dose rate
  (below 0.1 uA/cm^2 for Hobler; not stated by Klein), implanter, wafer temperature during the implant. Not tested: no
  option of the statistical model depends on them.
- 4e22 and 7e22 are scan values of this project, not published values: diagnosis only. Nothing adopted or changed.
CORRECTION of the plan given to the user: Fig. 2 of Hobler 1995 (35 keV, tilt 7) is NOT data of the same laboratory; its
measured lines are from Tasch et al. 1989 (Texas). Not used.

## Phase 5bm - arsenic on axis, dose series (Yang 1996, Fig. 7): not digitisable (2026-11-16)
No comparison was made. The dotted SIMS curves lie on top of each other in the tails and under the solid model lines;
a band reading at fixed depths was tried and gave 1-9 dots per window (validation/phase5bm/NOTE.md, read_bands.log). No
data file kept. High-dose on-axis arsenic stays without data here.

## Phase 5bn - BF2 amorphous-layer thickness at 5, 10, 20 keV (Tian 2004, Table 2) (2026-11-16)
METRIC.md, data/tian2004/table2_bf2_thickness.csv and the script committed before any run. Model A (boron alone, damage
numbers of the molecule), preset boron_imsil, no oxide, geometry as stated, 3 seeds; the measured values are QUOTED in
Tian 2004 from other papers. The boron atom has 1.1 / 2.2 / 4.5 keV: below the validated range of the preset.
| implant | measured | f = 0.2 (the code's criterion) | f = 0.1 | Tian 2004's simulator |
|---|---|---|---|---|
| 5 keV, 5e14, (4, 30) NEW | 7.8 nm | 4.2 +- 0.2 (-46 %) | 8.3 (+7 %) fits | 6.9 |
| 10 keV, 5e14, (4, 30) NEW | 9.2 nm | 0.6 (-93 %) see below | 15.4 (+67 %) | 12.7 |
| 20 keV, 1e15, (0, 0) NEW | 30.0 nm | 27.6 +- 0.1 (-8 %) fits | 34.6 (+15 %) | 30.8 |
| 35 keV, 5e14, (0, 0) (known) | 40.0 nm | 30.3 +- 0.9 (-24 %) | 48.8 (+22 %) | 42.0 |
| 65 keV, 5e14, (1, 0) (known; read as 80 in Phase 5as) | 75.0 nm | 53.9 +- 2.2 (-28 %) | 84.9 (+13 %) | 76.0 |
As fixed: 1 of 3 new points fitted with f = 0.2, 1 of 3 with f = 0.1. Row with 10 A oxide: 3.2 / 8.2 / 26.1 nm (f = 0.2).
ADDITION after the result (addition.py): the 0.6 nm at 10 keV is an artefact of the fixed reading ("first region from the
surface"): the simulated defect density is FLAT at 0.21-0.25 N_Si down to 9.4 nm, i.e. just above the threshold, and
one bin at 0.7 nm dips to 0.185 (the same in all three seeds). The last bin above 0.2 N_Si is at 9.4 nm (measured 9.2);
at 5 keV the plateau is at 0.21-0.22 N_Si and ends at 3.7 nm (too thin against 7.8).
SECOND ADDITION (addition2.py; all five implants, seed 0): no cap is involved (the accumulation law saturates at
N_sat = N_Si for BF2); the density is the free result. Within the MEASURED layer the simulated density is, median
(maximum): 5 keV 0.20 (0.29), 10 keV 0.23 (0.31), 35 keV 0.20 (0.22), 65 keV 0.17 (0.21) N_Si at 5e14, and 0.38 (0.42)
at 20 keV 1e15. So at 5e14 the simulated damage lies AT the threshold of 0.2 N_Si at all four energies, and the
thickness read from it depends strongly on the threshold (65 keV: 54 nm at 0.2, 69 nm at 0.15, 84 nm at 0.10; measured
75); at 1e15 it lies well above and the edge is firm (26 / 31 / 34 nm; measured 30). At the measured edges the simulated
density is 0.11, 0.21, 0.15, 0.14 (5e14) and 0.16 (1e15) N_Si. This is a property of model A with these damage numbers
at this dose, shown on seed 0 only. Nothing adopted or changed.

## Phase 6a - trajectory splitting ("rare event" approach; branch phase6a-splitting, 2026-11-17)
Option of implant_si, OFF by default: split_depths, split_factor (both required inputs; Yang, Lim, Morris, Tasch, NIM B
102, 242 (1995), read in full, gives neither). METRIC.md fixed before the code was run; amended before the gate (seed).
DEFAULT PATH (regress.sh): pytest 95 passed (91 + 4 new); determinism, gate3, gate4, gate_cascades, gate_kadm identical
to the Phase 5bh logs but for run times; the four cached runs (B 15 keV 1e13 4/30; B 15 keV 8e15 on axis with damage;
BF2 35 keV; As 180 keV) identical bit for bit.
UNBIASED (gate6a.py; split run of 102,400 primary ions, 10 copies at the depths beyond which 10 %, 1 %, 0.1 % of the
ions of the reference stop, seed (3, 4), against the cached unsplit runs of 819,200 / 819,200 / 409,600 ions): 25
quantities (stopped fraction, mean, standard deviation, 5-6 level depths per case): largest |z| 2.49 (B 15 keV 8e15,
level 3, +0.8 %); all level depths within 1.2 % of the reference. PASS.
  FIRST RUN, stated openly (gate6a_unbiased_first.log): the rule as written gave FAIL through one line: As 180 keV,
  stopped fraction, z = -7.5. In that case every ion stops in both runs (819,200 of 819,200; weights sum to 102,400):
  both fractions are exactly 1, both errors zero, and the "difference" is rounding of the weight sum (1e-16). The script
  now prints such a quantity as "equal" with z = 0; nothing else changed and the runs were not repeated.
DAMAGE (B 15 keV 8e15 on axis, 8 seeds, 51,200 ions, split against unsplit with the same seed): total of generated
defects -0.0002 % (t = -0.03), maximum of the Frenkel-pair profile -0.002 % (t = -1.6). PASS.
DETERMINISM: 1, 4, 16 threads identical (depths, weights, parents, damage). PASS.
GAIN as fixed in METRIC.md (error of the level depths from 8 subsets): the numbers are in gate6a_unbiased.log (0.1 to
30) but they are NOT USABLE: the error of a level depth from 8 subsets scatters by a factor of several (the deepest
crossing is not a smooth quantity; with 32 groups one case gives values from 0.3 to 83, addition.log). A first version
of this section read "3-30 times from two decades below the maximum" from them: WITHDRAWN.
ADDITION after the gate (addition.py, cached runs only; labelled as an addition):
- Weights of each stage: the weighted share of ions stopping beyond each split depth, split against reference
  (binomial), 9 values: |z| <= 2.1 (B 15 keV 8e15: -0.2, -2.0, -2.1; As 180 keV: -1.8, +0.1, -0.2; B 15 keV 1e13: +0.7,
  +0.2, +0.7). The third stage of the arsenic case lies below its deepest verdict level and is covered only by this.
- Gain measured where the unsplit error is exact (share of the ions stopping beyond a depth: binomial), at equal
  primaries, = variance ratio x time ratio; split variance from 32 groups of primary ions (known to about 25 %; the
  last column rests on about 25 reference ions):
  | case | time, split / unsplit | share 10 % | 1 % | 0.1 % | 1e-4 | 3e-5 |
  |---|---|---|---|---|---|---|
  | B 15 keV 8e15 on axis | 2.2 | 0.4 | 0.9 | 2.9 | 17 | 37 |
  | As 180 keV 1e14, 2 / 22 | 3.4 | 0.3 | 0.8 | 2.3 | 6.9 | 13 |
  | B 15 keV 1e13, 4 / 30 | 2.3 | 0.3 | 0.6 | 1.3 | 4.0 | 9.8 |
  So: for the part of the profile that holds 99 % of the ions the option is a LOSS (it costs 2-3.5 times the run time);
  at the 0.1 % share it gains 1.3-3; it pays only deeper (4-17 at 1e-4, 10-37 at 3e-5). The copies of one ion are
  strongly correlated (whether an ion goes deep is largely decided by how it entered the channel), which is why
  hundreds of thousands of entries do not give the gain their number suggests.
- Exploration on one case (B 15 keV 1e13; not part of the gate): 4 copies at 6 depths, 2 copies at 12 depths, 10 copies
  at 3 deeper depths: gains 0.4-0.8 down to the 1 % share, 1.5-1.7 at 0.1 %, 2.8-5.1 at 1e-4, 6-11 at 3e-5: no setting
  tried is clearly better. Yang's 66x / 212x (another code; "time required to have the same number of ions enter the
  tail region", which counts entries, not errors) are not comparable and not reached.
- Sideways positions (not covered by the gate: the cached runs hold depths only): new tests, split against unsplit with
  a 50 A oxide at tilt 20 / twist 30, on the (100) wafer and with wafer='110': weighted mean and spread of y and z agree
  (means within 6 errors, spreads within 5 %), also for the deep entries alone.
- Other options together with splitting are only RUN in the tests (weights conserved, damage present), NOT validated:
  dechanneling='interstitial', damage_model='tian1997', cascades=True, prior_damage, BF2.
- Default-path speed after the kernel change (bench_crystal.py 16, validation/phase6a/bench_crystal_16.out): 1-3 % below
  the Phase 5bj numbers (e.g. B 15 keV perfect 11,907 -> 11,655 ions/s; As 50 keV dose model 28,394 -> 27,850).
- Other splitting rules in sources held: Schmidt, Posselt, Strecker, Feudel (FZR-212, pp. 26-29; eqs. 1-2 read on the
  page image 2026-11-17): the state stored includes "the positions of neighbouring target atoms, in particular those of
  the last collision partners" (as here); copies in powers of two, w = 1 / 2^L; a split is made on entering a cell K
  when s_K / s_s < 2 w_m, with s_J = (1 / A_J) sum w_i l_i the weighted trajectory density of cell J and s_s that of the
  surface cell; the only input is the maximum level. NOT built (an adaptive rule; a possible later option). The 1994
  NUPAD paper of Yang et al. (read 2026-11-17) says the same as the 1995 one.
pytest: 101 passed (91 + 10 new). Not done: command line, tcad, implant_kadm; no energy balance for split runs.

## Phase 6b - two-dimensional profile at a mask edge on a flat wafer (branch phase6b-mask-edge, 2026-11-17)
New module openimplant/mask2d.py (mask_edge): the 2-D map in the cross-section perpendicular to a straight mask edge, from
the ion list of a finished 1-D run, by summing the point responses over the open region (Hobler and Poetzl, IEDM 1991:
"convolution of point responses assuming an impenetrable mask"; the same in UT-MARLOWE, Klein et al. 1991). The sum over
entry positions is exact (overlap lengths), so the map has no noise beyond that of the run. No existing module was
changed (git diff master: only new files under openimplant/), so the default path is untouched; pytest 110 passed
(101 + 9 new). METRIC.md fixed before the code; amended once before the gate (a chi-square over correlated bins replaced
by the largest |z|).
THERE IS NO MEASURED 2-D PROFILE for an ideal mask: the three Klein papers (read in full for this phase) say so, and the
one lateral-SIMS curve held (Simionescu et al.) is dominated by ions scattered out of the mask wall. So the gate is
identities, a known answer, directions, SRIM, and code against code.
A. IDENTITIES (crystal B 15 keV 4 / 30, 102,400 ions; amorphous As 50 keV tilt 7, 100,000 ions; edge_angle 0 and 37): two
   complementary masks add up to the 1-D profile; the map of an opening summed sideways = 1-D profile x width; a column
   2 um inside an opening = the 1-D profile. Deviations 0 to 1.7e3 cm^-3 on profiles of 1e18 (1e-15). PASS.
B. KNOWN ANSWER: 1,000,000 synthetic ions, Gaussian sideways displacement (sigma 300 A): lateral dose at the edge against
   dose x 0.5 erfc, 40 bins of 50 A: largest |z| 1.90 (edge_angle 0), 2.32 (37); limit 3.5. Ions displaced by +400 A along
   y move the edge by +400 / +200 / 0 / -400 A at edge_angle 0 / 60 / 90 / 180, exactly. PASS.
C. DIRECTIONS (B 15 keV, tilt 7, 51,200 ions): mean displacement along the beam azimuth +86.1 A (81 errors) at twist 0 and
   +88.4 A (83) at twist 90 on the (100) wafer, +32.1 A (29) and +49.8 A (46) on wafer='110', flat (0,0,1); across the beam
   -0.6 to +2.4 A (|z| <= 2.1; zero by symmetry). C2 (trend of Klein et al. 1991, Fig. 4: B 15 keV, tilt 7, edge along
   <110>): boron under the mask per cm of edge 1.387e7 with the beam towards the mask against 5.42e6 away from it
   (difference 78 errors). C3: a mask 2000 A thick shifts the opening by 245.6 A on the side the beam comes from, exactly
   as the thin mask with the cut opening. PASS.
D. SRIM (case KP_As50_Si_7deg of Gate 1; lateral dose at a mask edge from 409,600 ions of the fast engine against the
   cached run of the untouched lunasrim engine, 16,384 ions): dose under the mask 7.192e6 +- 1.1e4 against 7.154e6 +-
   6.8e4 per cm of edge (z = +0.56). Bin by bin, STATED OPENLY, three runs of this test:
   (1) gate6b_ABCD_first.log: FAIL through a 0 / 0 (far inside the opening both runs give exactly the full dose with zero
       error; the same slip as in Phase 6a); such bins now get z = 0.
   (2) gate6b_ABCD_second.log: FAIL as written, largest |z| 5.14 in the bin at u = 575 A. There the lunasrim run has NO
       ion displaced that far (1.2 expected at its size), so its dose is 0 with an estimated error of 0: the z has no
       meaning. The test as written did not foresee empty bins of the small run.
   (3) rule added AFTER that run (the 40-entry rule of the Phase 6a metric: a bin is tested only if at least 40 ions of
       the smaller run are displaced beyond its start and 40 are not): 13 bins from -225 to +375 A, largest |z| 1.21.
   PASS under the added rule; the first two logs are kept. No run was repeated or re-seeded.
E. CODE AGAINST CODE, no pass mark: Hobler and Poetzl 1991, Figs. 2, 3, 4, 6 (B 5 keV into (100) Si, 1.5 nm oxide, no
   damage; contours of log10(C / dose [cm^-1])). Ours: 3,200,000 ions each, their own stopping set of that paper
   (hobler_table='hobler1991'), bins 100 A x 100 A, beam towards the mask. From the paper only the outermost contour
   (label 1, four decades below the top) is read (read_hp91.py; reading error 1 nm, their contours are jagged by 10-20 nm).
   | figure | ours, reach of contour 1 under the mask (nm) | paper (nm) | ours / paper | 1-D depth of contour 1: ours / paper (nm) |
   |---|---|---|---|---|
   | Fig. 2: 7 / 45, edge along [001] | 119 (beam away from the mask: 90) | 147 | 0.81 | 166 / 168 |
   | Fig. 3: 7 / 45, edge along [011] | 102 (away: 86) | 114 | 0.90 | 166 / 167 |
   | Fig. 4: tilt 0, edge along [001] | 98 | 139 | 0.71 | 165 / 167 |
   | Fig. 6: Fig. 2 with 11.6 nm oxide | 158 (away: 136) | 162 | 0.97 | 186 from the top of the oxide = 174 in silicon / 167 |
   So: the ONE-DIMENSIONAL depth of that contour agrees with theirs within 1-2 nm in three figures (7 nm with the thick
   oxide), with their own stopping numbers; the SIDEWAYS reach under the mask is 3-29 % shorter than in their figures WITH 100 A BINS (with 50 A bins, below: 14 % shorter to 7 % longer).
   Their three statements hold in our runs with the right sign at every contour (reach, Fig. 2 - Fig. 3: +0.7, +0.7,
   +2.7, +16 nm at contours 4, 3, 2, 1, paper +33 at contour 1; tilt 7 - tilt 0: +4.2, +5.2, +10.7, +21, paper +8; thick
   oxide - thin: +2.3, +9.2, +33, +39, paper +15). With preset boron_imsil (another stopping set): reach 0.84 / 0.84 / 0.76
   / 0.96 of the paper, 1-D depth 157 nm (6 % shallower).
   ERRORS, stated: for contours 4, 3, 2 the statistical error is below 1.5 nm (8-group jackknife). For contour 1 the
   jackknife gives 0.5 to 19 nm and is NOT reliable (the reach is the largest value over all depths of a crossing that
   rests on about 30 ions per bin: not a smooth quantity; the same lesson as Phase 6a). With 50 A bins (the picture
   maps_hp91.png) the same runs give 129 / 104 / 119 / 173 nm: the bin size alone moves contour 1 by up to 20 nm. A fair
   statement is: ours 100-170 nm, +- 10-20 nm, against 114-162 nm: mostly shorter (ratios 0.71-0.97 with 100 A bins, 0.86-1.07
   with 50 A bins; only Fig. 6 with 50 A bins comes out longer). [Corrected after review: the first text said "on the short
   side in all four", which the 50 A numbers of this same paragraph contradict.]
   NOT KNOWN: their bin sizes, number of ions, Debye temperature and vibration amplitude, the sense of the beam along
   [010] (both senses are printed; "towards the mask" is the closer one), and how their contouring smooths.
Not done: results of trajectory splitting and of implant_kadm (refused); command line; real mask shapes, side-wall
scattering, transmission through the mask corner; the lower damage under the mask (a run with damage is refused unless
lateral_damage='uniform' is given, and that mode is not validated).
ADDITION after the gate (review point; addition.log): the sideways offset picked up in a THICK oxide (part C used 10 A).
B 15 keV, oxide 300 A, tilt 30, 51,200 ions, twist 0 / 90: mean displacement along the beam +339.5 / +339.9 A for the ions
that stop in the silicon (214 errors) and +255.9 / +255.8 A for those that stop in the oxide (82 errors); across the beam
+0.7 to +1.8 A (|z| <= 0.83). Signs and frames are right for both twists. Also checked: the reader took the oxide / silicon
interface as depth zero in Fig. 6 (surface_y of hp91_reach.json), so "174 in silicon against 167 nm" compares like with like.

## Phase 7 - a local page in the browser (branch phase7-browser-page, 2026-11-17)
`python -m openimplant ui` (or double-click start_openimplant.bat): a page on this computer only (127.0.0.1) with a form
for the crystal implant command; it starts `python -m openimplant crystal ...` as a separate process and draws the
profile.csv the command writes. No physics, no numbers of its own. Criteria: validation/phase7/METRIC.md, fixed before
the page was first run.
1. COMMAND LINE UNCHANGED (cli_unchanged.sh / .log): the parser moved into build_parser() and a `ui` sub-command was
   added; the same crystal run before and after gives byte-identical profile.csv and damage.csv, identical summary.json
   (but for 'seconds'), identical damage.npz arrays, identical printed text (but for time and folder), identical
   `crystal --help`; the top-level help differs by the new sub-command only. PASS.
2. SAME FILES AS THE COMMAND LINE: a run started through the page's server against the same arguments from a terminal:
   profile.csv and damage.csv byte-identical, summary.json equal but for 'seconds'. PASS (test).
3. NO DEFAULTS OF ITS OWN: the pre-filled values are read from the command-line parser at run time; empty fields are
   not passed; an empty depth is refused. PASS (test).
4. REFUSALS AS THEY ARE: preset boron_imsil with arsenic ends as "failed" and the page shows the program's sentence
   "ValueError: preset 'boron_imsil' is a calibration for Z1 in (5,) only". PASS (test and by hand).
5. SAFETY: listens on 127.0.0.1 only; wrong token or wrong Host header -> 403; no http(s) address in the page; form
   values checked and passed as an argument list, never through a shell; 13 hostile inputs refused. PASS (test).
   FOUND BY THE TEST ON ITS FIRST RUN and corrected: a run name of ".." was accepted by the name pattern (it could have
   pointed one folder above the runs folder for reading a summary.json / profile.csv); names are now letters, digits,
   "_" and "-" only.
6. ONE RUN AT A TIME, CANCEL: PASS (test).
7. SEEN IN A BROWSER (by hand, in the built-in browser of this session; page_run_finished.jpg, page_refusal_shown.jpg):
   B 35 keV 1e13 on axis, oxide 16 A, no damage, preset boron_imsil: finished in 19 s, drawn with error bars, numbers
   and the program's note shown; the refused run shows the program's sentence; dark colours readable; at phone width
   (375 px) no sideways overflow after a correction (long folder names now wrap; the chart scrolls sideways).
   SLIP FOUND THERE, stated: an edit of mine put a line break inside a quoted string of the page's script, which stopped
   the whole script (the form came up empty); corrected, and a tripwire test added. The script of the page is otherwise
   checked by hand only (no automated browser test).
8. pytest: 117 passed (110 + 7 new).
NOT VERIFIED: start_openimplant.bat was not double-clicked by me (the `ui` command it calls was run); other browsers
than the built-in one; the page with very long runs.
NOT IN THE PAGE (available in Python or on the command line only): amorphous (TRIM.IN) runs, the 2-D mask-edge map,
trajectory splitting, the kinetic damage model, the tcad outputs, other stopping options than the three presets. No
progress bar (the engine reports nothing while it runs; the page shows the elapsed time).
AFTER REVIEW (Phase 7, same day; three more faults, all found by checking a claim instead of trusting it):
a. NEGATIVE VALUES were refused: the page passed "--flat" and "-1,1,0" as two words, and the command-line parser takes a
   word that starts with a minus sign for an option ("expected one argument"); the same for a tilt such as -1e-05.
   Every option is now passed as one word (--flat=-1,1,0); tested through the real parser (flat, tilt, twist, seed).
   (Typed by hand in a terminal the same holds: write --flat=-1,1,0.)
b. THE CANCEL TEST COULD NOT FAIL (a 40,000,000-ion run never writes its summary within the test). It now cancels a run
   that finishes in under 25 s when left alone, waits 25 s and checks that no summary.json appeared, and runs the same
   run to the end as the counter-check. PASS: Cancel does reach the process that does the work (the venv's python.exe
   starts the real interpreter as a child).
c. A RUN OUTLIVED THE PAGE'S SERVER: with the server ended (as the Task Manager does), the two processes of a run in
   progress were left running unseen (seen in a first, ad-hoc trial: 2 python processes left). Corrected: on Windows the
   server puts itself into a job object that the system closes when the server ends (rule: end every process of the
   job), after the browser has been opened so that the browser is not part of it. validation/phase7/stop_server.ps1
   (+ .log): 4 processes while the run is going, 0 six seconds after the server was ended, no summary.json. PASS.
   NOT TESTED: the click on the X of the window itself (not possible from a script here); it ends the same server
   process. Other operating systems: nothing is done.
d. A second start while the page is running now prints one plain sentence (port in use) and opens the page that is
   already there, instead of a traceback. Not tested by a script.
The page was run once more in the browser after these changes (B 15 keV, tilt -7: finished and drawn). pytest 117.

## Phase 7b - the mask-edge map from the command line and in the page (2026-11-17, branch phase7b-mask-edge-cli)
The user (following remotely, could not open the page): "Keep working on something else". Chosen: the two "not done"
items of Phases 6b and 7 that belong together. NO physics added; openimplant/mask2d.py is not changed. Criteria fixed
and committed before anything was built (validation/phase7b/METRIC.md).
Built: `crystal ... --save-ions` (one more file, ions.npz; OFF by default); `python -m openimplant mask-edge RUN_DIR
--opening=A,B --edge-angle D --mask-thickness T --lateral=LO,HI,STEP --depth=LO,HI,STEP [--lateral-damage uniform]
[--level C] [-o DIR]` (writes mask2d.json, mask2d.csv, mask2d_lateral.csv, mask2d.npz); in the page a box "Keep the
ion positions" (unticked) and a card "Two-dimensional map at a mask edge" (picture of the map, dose against lateral
position, numbers, the program's notes).
| criterion | result |
|---|---|
| 1 default unchanged (cli_unchanged.sh on output saved before the change; cli_unchanged.log) | profile.csv, damage.csv, damage.npz, summary.json (but for seconds), printed text: identical. `crystal --help`: the new option only. Top-level help: the new sub-command, AND its other lines are re-wrapped because the new name is longer (same words) |
| 2 with --save-ions: other files identical, one file more, one printed line more | PASS (test) |
| 3 same numbers as mask2d.mask_edge in Python, bit for bit ((100) wafer with a 2000 A mask and tilt 7 / twist 30 / edge angle 20; (110) wafer with flat 0,0,1) | PASS: conc, err, lateral dose and its error, edges, opening after the shadow: numpy.array_equal |
| 4 exact copy (mask2d.npz) | PASS (it is what criterion 3 compares) |
| 5 nothing assumed: five required inputs each refused when left out; tilt / twist / dose cannot be typed; run without ions.npz refused in a plain sentence; ions.npz of another run refused | PASS |
| 6 a damaged run read from disk is still refused unless --lateral-damage uniform; with it the output carries a note "not validated" | PASS |
| 7 a stale ions.npz is removed by a run without --save-ions | PASS. Added after review (not in the METRIC): a crystal run into a folder also removes the mask2d.* files of an earlier run there (tested) |
| 8 the page: box unticked; map form not pre-filled; request checked and passed as an argument list (15 hostile or wrong inputs refused); token and Host rules hold for the new request; map through the page = map from the command, bit for bit; reach shown with its caution and the "other simulations only" note (both come from the program) | PASS |
| 9 seen in the built-in browser | a run with the box ticked (B 15 keV 1e13, 102,400 ions, 9.8 s), the map of a 100 nm window under a 200 nm mask drawn (page_map_drawn.jpg): shadow 24.6 nm on the side the beam comes from (2000 A x tan 7 deg: as expected), 1e16 reaches 36 / 73 nm under the two edges; a run without positions: the plain sentence, no form; a damaged run: the program's refusal in red (page_damaged_run_refused.jpg) |
| 10 pytest | 128 passed (117 + 11 new; validation/phase7b/pytest.log) |
Honest notes:
- All criteria passed at the first run of the tests. Nothing was found wrong in the physics path (none was touched).
- Found by looking at the page, corrected: the opening after the shadow was shown with 14 decimals; two fields were
  labelled just "to"; a remark in the picture's legend ran out of the picture (moved below it).
- In the browser the first map was made by filling the form field by field; for the two refusal cases and the final
  picture the map fields were set by a script and the real buttons pressed.
- NOT looked at for the new card: dark colours, phone width, other browsers (after review the picture got the same sideways-scroll rule as the profile chart; not seen at phone width). The picture is limited to 20,000 cells
  (the command line: 400,000); both are limits of the tools, not physics.
- Single coloured cells far from the rest of a map are single simulated ions (about 2e14 cm^-3 each in the test).
- Before this phase, `start_openimplant.bat` was started from a command prompt in another folder (not by mouse): the
  page answered on port 8765 and no process was left after ending it. The double-click itself is still untried. (That check opened a browser tab on the PC, which now points at a server that is no longer running.)

## Phase 7c - amorphous (SRIM-type) implants from the command line and in the page (2026-11-17, branch phase7c-amorphous-page)
The user: "Let's make [sure] we update continue md as we go. Do whatever is recommended by you". Criteria fixed and
committed before building (validation/phase7c/METRIC.md). NO physics added: the new command is a thin wrapper around
openimplant.tcad.run (Phase 2); tcad.py, engine.py and the kernels are not changed.
Built: `python -m openimplant amorphous ION KEV DOSE --substrate M [--layer M,A ...] [--width A] [--tilt --twist
--divergence --calc -n --seed --bins -t -o]` (openimplant/cli_amorphous.py; writes summary.json, profile.csv in cm^-3
with errors, vacancies.csv); in the page a choice "Target: silicon crystal / amorphous layers", the amorphous fields,
and both kinds of run drawn in the same chart.
| criterion | result |
|---|---|
| 1 `run` and `crystal` unchanged (unchanged.sh on output saved before the change; unchanged.log) | all files, printed text, `run --help`, `crystal --help`: identical; top-level help: the new sub-command (lines re-wrapped) |
| 2 command = tcad.run in Python, exactly (boron through SiO2 on Si with tilt and twist; BF2, two species; arsenic with full cascades, given width, divergence, 50 bins) | PASS: every moment and its error ==; profile.csv and vacancies.csv equal the Python arrays written with the same format |
| 3 defaults are tcad's (read from the signatures of tcad.Implant, tcad.run, ImplantResult.edges); the page's pre-filled amorphous values are the parser's | PASS |
| 4 nothing hidden: energies per target atom, densities, substrate width and how it was chosen, "amorphous: no channeling", materials outside Gate 1 named | PASS (the reported values are read from the target description that was used) |
| 5 refusals in plain sentences (material without density, unknown material / ion, layer without thickness, thickness <= 0, width 0, fewer than 20 ions); more than 0.1 % of the ions through the back: a WARNING | PASS |
| 6 an amorphous run removes the crystal files of an earlier run in its folder | PASS |
| 7 the page: page run = terminal run; 17 wrong or hostile inputs refused; listed as amorphous; no map from it (own sentence); Phase 7 and 7b page tests untouched | PASS, after one correction: my first version changed what cli_defaults() returns and the untouched Phase 7 test failed; the amorphous defaults got their own function |
| 8 seen in the built-in browser (page_amorphous_over_crystal.jpg) | B 15 keV 1e13, tilt 7 / twist 30, 10 nm SiO2: the crystal run (preset boron_imsil, no damage, 102,400 ions) and the amorphous run (100,000 ions, 0.27 s) drawn together: same maximum region, the crystal profile continues in a channeled tail to about 300 nm where the amorphous one ends near 150 nm; the refused material SiO3 shown with the program's sentence ("give the density (g/cm3) of SiO3") |
| 9 pytest | 140 passed (128 + 12 new; validation/phase7c/pytest.log) |
FINDING (not caused by this phase; it has been so since Gate 1 / Phase 2): the targets built by validation/cases.py take
lattice binding 3 eV for every atom and surface binding = heat of sublimation, which is 0 eV for oxygen (the values of
lunasrim.api). SRIM's own example file third_party/LunaSRIM-main/tests/reference/ColFC2Lay/TRIM.IN has silicon 2 eV
lattice binding and oxygen 2 eV surface binding. Measured (validation/phase7c/binding_energies.py, .log; same seed,
boron 15 keV and arsenic 50 keV through 100 A SiO2 into Si):
| quantity | quick (Kinchin-Pease) | full cascades |
|---|---|---|
| ion end positions | identical | identical |
| range, straggling | identical | identical |
| vacancies per ion | identical | +2.5 % with SRIM's example values |
| sputtered atoms per ion | 0 in both | +41 % (B), +44 % (As) with SRIM's example values |
So ion profiles and the Phase 2 concentrations do not depend on it; full-cascade damage by 2.5 %; sputtering yields of
oxide targets from this path are NOT to be trusted. Nothing was changed (it would change Gate 1 / Phase 2 numbers); the
command states the energies in use in every run and warns in sputtering mode. `run TRIM.IN` is not affected: it takes
the energies from the file. Recorded in MISSING.md.
Honest notes:
- One commit of this phase (eeabe2d) was made with 6 of 7 tests failing: a quote inside a note I had just edited broke
  the module, and the commit was chained after the patch. Corrected in the next commit (ee5a93a). The same slip as
  the lesson of Phase 5bg.
- In the browser the fields were set by a script and the real buttons pressed; the choice of target was made in the
  page's own list. NOT looked at: dark colours, phone width, other browsers; a BF2 run (two curves) in the browser
  (tested through the server only).
- The page offers damage calculations 1 and 2 only (3 is for sputtering: command line), three layers on top of the
  substrate (the command line: any number), no beam divergence for amorphous runs.
AFTER REVIEW (Phase 7c, same day): one statement above is WRONG and is corrected here; two gaps closed.
a. CORRECTION of the finding. "Surface binding 0 eV for oxygen" is what the target description holds, but the engine
   (lunasrim/trim_setup.py, and so ours) replaces a surface binding of 0 by 4 eV: TRIM's rule for a missing value. Run
   with 0 and with 4 eV: tallies identical. Each change alone (binding_energies_split.py, .log; As 50 keV, 100 A SiO2 on
   Si, full cascades, 4,000 ions, same seed):
   | Si lattice / O surface (eV) | vacancies per ion | sputtered atoms per ion |
   |---|---|---|
   | 3 / 0 (this code; = 3 / 4 in effect) | 1119.2 +- 0.7 | 2.95 +- 0.08 |
   | 2 / 0 (silicon as in SRIM's example file) | 1146.2 +- 0.8 (+2.4 %) | 2.97 +- 0.07 |
   | 3 / 2 (oxygen as in SRIM's example file) | 1120.6 +- 0.7 | 4.29 +- 0.10 (+45 %) |
   | 2 / 2 (both) | 1147.4 +- 0.8 | 4.24 +- 0.09 |
   So: the vacancy difference comes from silicon's lattice binding (3 against 2 eV), the sputtering difference from
   oxygen's surface binding (4 in effect against 2 eV). These numbers are for this test case, not general. "Sputtering
   yields are not meaningful with 0 eV", written in the program's first warning, was wrong and is removed; the note now
   says what the engine does. Still true: ion end positions identical; nothing changed in the physics path.
b. Criterion 7, the error hint: it is a FIXED text ("from 20 groups of ions"), not read from the run shown as the METRIC
   said. It is true for both kinds of run (both use 20 groups). Reported as: not built as written, statement correct.
c. `--calc 3` had never been run when the phase was called done. Now tested (argon 1 keV into SiO2, 400 ions: finishes,
   vacancies.csv written, the note on the 4 eV rule present). The list of runs now reads the kind of a run from its
   summary.json (it used the presence of vacancies.csv).
pytest 141 passed (one test added).

## Phase 7d - progress of a run shown in the page (2026-11-17, branch phase7d-progress)
Criteria: validation/phase7d/METRIC.md (committed before building). No physics. The user's decision of the same day is
recorded there and in CONTINUE.md: the binding energies of the amorphous targets STAY as they are ("Do as recommended").
What was built: crystal.implant_si and tcad.run take a named argument progress=None (a function called once per dose
step / once per stage); openimplant/progress.py writes one line per call into a file and reads it back; the commands
`crystal` and `amorphous` pass such a function ONLY when the environment variable OPENIMPLANT_PROGRESS is set, which
the page's server does for the runs it starts. Nothing is printed in the terminal.
| # | criterion | result |
|---|---|---|
| 1 | without the variable nothing changes | PASS: unchanged.log: `run`, `crystal` (damage + oxide; second implant with --prior-damage; --no-damage), `amorphous` BF2: every file and the printed text identical to the output saved on 3ee1ead (summary.json but for the run times); four help texts identical |
| 2 | with the variable the results do not change | PASS (tests): the same four kinds of run, files and printed text equal with and without it |
| 3 | what is reported is true | PASS: crystal: exactly --steps lines, done = 1 .. N, total = N; amorphous BF2: pilot B, pilot F, species B, species F (the order of tcad.run); width given: no pilot line |
| 4 | a progress file that cannot be written does not stop a run | PASS: same results |
| 5 | the server | PASS: during a real run (64,000 ions, 400 steps) the step count was seen at 3 or more values, never falling, total 400; null after done, after cancel, after a refused run, and for a run of an earlier start of the page; half-written last line ignored |
| 6 | the time left is an estimate, not invented | PASS: (mean time per step after the first recorded) x (steps left); known answer with made-up files (30 s first step, 0.5 s per step, 300 steps left -> 150 s); nothing before 3 steps; amorphous: no fraction, no time; worded "about ... left (an estimate)" |
| 7 | earlier tests untouched | PASS: pytest 152 passed (141 + 11 new), no earlier test file changed; Gate 2 output byte-identical before and after the change of tcad.run (gate2_same.log) |
| 8 | seen in a browser during a run | PASS: page_crystal_run_in_progress.jpg (B 15 keV 5e14, 640,000 ions: "dose step 83 of 400, about 42 s left"), page_amorphous_run_in_progress.jpg (BF2: "main run, atom 1 of 2 (B); how far it is inside this step is not known") |
How good the estimate was in the one run watched (B 15 keV 5e14, 640,000 ions; one run, one machine: no error bar, it
describes this run only). Measured afterwards from the run's own step times (estimate_check.py, .log): the estimate at
step k against the true time from step k to the last step:
| at step | estimate (s) | true (s) | estimate / true |
|---|---|---|---|
| 3 | 52.2 | 53.0 | 0.99 |
| 40 | 46.7 | 48.2 | 0.97 |
| 160 | 31.8 | 32.1 | 0.99 |
| 315 | 11.3 | 11.5 | 0.98 |
So 1 to 4 % too short in this run. Neither number holds the work before the first step or after the last one (writing
the files). It will be worse when the steps change speed during a run. (A first version of this paragraph said "the run
ended near 55 s, right within about 1 s": the end had not been observed; replaced by the table.)
Not done / not looked at: progress inside one compiled call (an amorphous species, the oxide pass of a crystal run, the
map); the words "preparing (no step finished yet)" and the line of the pilot stage were not seen in the browser; with trajectory
splitting (Python only) the function was never passed in a test, though the call sits at the end of the same loop; dark colours and phone width; no
progress in the terminal. The file progress.log stays in the run's folder of a page run (step times), next to run.log.

## Phase 7e - a TRIM.IN file run from the page (2026-11-17, branch phase7e-trimin-page)
Criteria: validation/phase7e/METRIC.md (committed before building). No physics, no command and no engine file changed:
openimplant/webui.py only. The page gets a third choice under Target; the server writes the bytes of the chosen file
unchanged as TRIM.IN into the new run folder and starts the existing command `run` on it.
| # | criterion | result |
|---|---|---|
| 1 | nothing else changes | PASS: the commits touch webui.py, one new test file, documents and logs only; pytest 162 passed (152 + 10 new), no earlier test file changed |
| 2 | the file is the user's file | PASS: TRIM.IN in the run folder byte-identical to what was sent (reference files, Windows line ends); the browser's file name is not sent at all; in the browser a file named "my file (1).IN" arrived byte-identical to the reference file |
| 3 | page run = terminal run | PASS: ArSi (type 1) with 1,280 ions and with the file's own 300; ArSiFC (type 2) with 640: profiles.csv and ions.csv byte-identical, summary.json equal but for 'seconds' (both sides run with 2 threads, because the thread count is written into summary.json) |
| 4 | the curve is right | PASS: every value = range_ions x dose x 1e8 (to rounding of the product, 1e-12), depth = bin centre; integral of the curve = dose x stopped fraction from ions.csv to 1e-4; no dose -> no curve, numbers returned |
| 5 | errors are not invented | PASS: 50 ions (one group): the files hold "nan", the reply is valid JSON with null errors, the page says no error could be formed; 200 ions: "from 4 groups", and the page adds that this is fewer than the usual 20; 6,400 ions: 20 groups |
| 6 | three kinds | PASS: listed as kind 'trimin'; not offered as an earlier run of a second implant; in the map card it is marked "(TRIM.IN run)" and choosing it gives the sentence that maps are made from crystal runs only; the numbers card shows the 13 numbers with errors |
| 7 | refusals | PASS with one remark: no file, more than 50,000 bytes, ions 0 or not whole, dose not positive, options typed into a field: plain sentences, nothing started. A calculation type that is not ported: the engine's own sentence. A file that is not a TRIM.IN: the message is the parser's ("ValueError: could not convert string to float: ''"), which is not a plain sentence; the page now adds one line saying that such a message means the file is probably not a TRIM.IN (added after the browser check; this added line was not seen in the browser afterwards) |
| 8 | no stray files | PASS: a run of ArSi (all "Diskfiles" switches on) leaves the repository folder's listing unchanged |
| 9 | progress wording | PASS: "a TRIM.IN run is one piece of work: there are no steps to report" (seen in the browser during a run) |
| 10 | seen in a browser | PASS, with small pictures: the pane of the remote session was 335 pixels wide (page_trimin_over_amorphous_chart.jpg, page_trimin_over_amorphous_after_reload.png). So the agreement is also given in numbers (overlay_check.py, .log): |
| quantity | TRIM.IN run (ArSi file, 20,000 ions) | amorphous run of the same implant (20,000 ions) | difference in standard errors |
|---|---|---|---|
| mean depth (A) | 580.5 +- 1.5 | 582.6 +- 2.2 | -0.80 |
| straggling (A) | 222.1 +- 0.9 | 223.5 +- 0.9 | -1.12 |
(one pair of runs; the two use different random numbers and different binding energies, which do not move ions.)
Not done / not looked at: --sequential in the page (it gives no errors); other columns of profiles.csv (damage, energy
loss) are not drawn; the ion is shown by its atomic number, not its symbol; dark colours and phone width; a type 3
file was not run from the page (types 1 and 2 were); a TRIM.IN with several layers was not run from the page.
AFTER REVIEW (Phase 7e, same day): corrections and additions to the table above.
a. Criterion 4 was tested too weakly: the ArSi file stops 99.97 % of its ions, so "per incident ion" and "per stopped
   ion" could hardly be told apart. Added: HW (a quarter of the ions scattered back, full cascades), ArWLow (the same,
   type 3 = monolayer steps), C02backscatonly (nine tenths leave through the back), 6,400 ions each: the area under the
   curve = dose x stopped fraction to 1e-4 in all three. So the curve counts per incident ion, as the amorphous and
   crystal runs do. (This also runs a type 3 file from the page, listed as not done above.)
b. Found while checking: a TRIM.IN can set a plot window (Xmin, Xmax); TRIM's profiles then cover only that depth
   range. 2 of the 46 reference files do. The reply now carries the window and the numbers card says that the curve
   covers only this range. Tested on one of the two: first and last bin edges = the window; area under the curve =
   dose x (fraction of the ions stopped inside the window), to 2e-3 (ions.csv has 6 digits; ions at a bin edge).
c. Criterion 6 is NOT built as written: METRIC.md said a TRIM.IN run "is not offered for the map". It is listed in the
   map card, marked "(TRIM.IN run)", and choosing it gives the sentence that maps are made from crystal runs only (the
   same as for amorphous runs). Reported as: not built as written, no map can be started from it.
d. Criterion 1 promised the list of changed files in a log: validation/phase7e/changed_files.log.
e. README.md said "below 128 ions no error can be formed": wrong, corrected to "64 ions or fewer" (errors need two
   groups of 64 ions; 65 ions already make two).
f. The line of the page naming the files of a run now also names those of a TRIM.IN run; the hint for a file that is
   not a TRIM.IN is checked in the test of the page's words (it was not seen in the browser).
Still not looked at: the number of groups of a TRIM.IN run is shown only when it is the last run ticked (the hint under
the chart says where to find it); no picture of a TRIM.IN run drawn alone was kept (it was seen); a file with a plot
window was not looked at in the browser.
pytest 166 passed (152 + 14), run on the final code (pytest.log).

## Phase 8a - packaging, part 1: install script, pip package, small zip (2026-11-17, branch phase8a-packaging)
Criteria: validation/phase8a/METRIC.md (committed before building). No physics. The user asked for both kinds of
packaging: this phase is the install script and the pip package; the standalone program is Phase 8b. Not answered by
him: who it is for, and a licence. Nothing was published; the zip and the wheel are in dist/ on this PC only.
| # | criterion | result |
|---|---|---|
| 1 | the repository still gives the same | PASS: same_repository.log ALL IDENTICAL (run, crystal with damage, crystal with ion positions and a mask-edge map, amorphous BF2, a Python call with stopping='density'); the six data tables have the same sha256 after the move into the package; the four help texts are identical to those saved on 3ee1ead (no command was added) |
| 2 | pytest | 172 passed (166 + 6 new); no earlier test changed |
| 3 | the zip | PASS: 35 files, 165 kB, every file from git's list (the script refuses others); package without tests, two .bat files, README.md, INSTALL.txt, SCORECARD.md, requirements.txt, pyproject.toml; list in dist/OpenImplant2.zip.files.txt and in the first line of fresh_install.log |
| 4 | fresh install from the zip (folder "fresh zip" outside the repository, own new environment) | PASS with one remark: install_openimplant.bat finished with exit code 0; the same runs = the repository's (ALL IDENTICAL), made by the copy in that folder; a run started through the page's server = the terminal run, kept in that folder's ui_runs. Installed size 360 MB. REMARK: the page was started through its server function, not by double-clicking start_openimplant.bat (that opens a browser window on the user's PC; the file is unchanged since Phase 7) |
| 5 | fresh pip install of the wheel (new environment, used from an empty folder) | PASS: the wheel holds 28 files of the package incl. the data table, no tests; `openimplant --help` works; the same runs = the repository's (ALL IDENTICAL), made by the copy in site-packages; the page keeps its runs in "OpenImplant runs" in the (temporary) home folder, page run = terminal run; nothing left in the folder it was used from |
| 6 | lunasrim from PyPI is the frozen reference | NOT as written; a FINDING: 29 of the 32 listed files have the listed hash (all Python code and all SRIM data files); 3 files of lunasrim's own web page (web/static/app.js, index.html, style.css) differ between third_party/LunaSRIM-main and lunasrim 1.0.0 as PyPI delivers it (its sdist has the sha256 recorded in CLAUDE.md). This program does not use that web page (tested: no import of lunasrim.web). The self-check knows the PyPI hashes of the three files and says so on every run; any other difference counts |
| 7 | install script without Python 3.13 | PASS: plain sentence, exit code 1, no .venv made |
| 8 | self-check | PASS: both fresh installs: versions as validated, "everything as on the reference PC", exit code 0; with one kept number changed on purpose, or another version: "DIFFERS", exit code 1 (test) |
| 9 | nothing hidden | README.md and INSTALL.txt say: no licence chosen; SRIM's data files are for non-commercial use; "same numbers" shown on one PC only; the set-up needs the internet |
| 10 | nothing published | dist/, build/, *.egg-info are ignored by git; no upload was made |
What went wrong on the way (kept in the history of the log's script): the first fresh-install run did not start the
.bat at all (the test called it without its full name), and its "refusal" test passed for that wrong reason; found
by reading the log, fixed, run again. The first reading of the lunasrim result ("three files missing") was wrong:
they are there with another content; looked at with the sdist and corrected before anything was written here.
Not done / not known: another PC or another processor (never tried: "same numbers" is a statement about this PC);
the double-click on the two .bat files by a person; a PC without the `py` launcher (the script then tries `python`;
not tried); Windows 10; Linux / macOS (no script; the wheel is plain Python, untested there); an install without
internet; the name "openimplant" on PyPI was not looked up (nothing is published).
AFTER REVIEW (Phase 8a, same day): additions and corrections.
a. The self-check had only run with 16 threads, and another PC has another number of cores. Run in the fresh pip
   environment with 1 and with 4 threads: "everything as on the reference PC" both times (checks_after_review.log).
b. The command `openimplant` itself (not python -m) had only printed its help. Run on the crystal case: profile.csv and
   damage.csv identical to the repository's (same log). The comparison of the four help texts is now in
   same_repository.log.
c. One new test demanded the lunasrim of the project's own environment (all 32 files as in the frozen list). In an
   environment made with pip install -r requirements.txt it would have failed, because PyPI's three web-page files
   differ. It now accepts both cases and nothing else.
d. CORRECTION of a sentence in METRIC.md ("lunasrim in the project's environment was installed from a local copy of the
   PyPI sdist"): that cannot be right. All 32 files of the project's lunasrim have the hashes of the frozen list, and
   PyPI's sdist does not (3 web-page files). So the project's environment holds the frozen copy
   (third_party/LunaSRIM-main), not PyPI's. Both have identical Python code and SRIM data; results cannot differ, and
   the fresh installs (PyPI's) gave byte-identical outputs.
e. INSTALL.txt step 1 sent a beginner to python.org's front page, which offers a newer Python (3.15) that the program
   refuses. Looked at https://www.python.org/downloads/windows/ on 2026-11-17: "Python 3.13.17" with a "Windows
   installer (64-bit)" is offered there; the instructions and the install script's message now say exactly that.
f. tools/make_zip.py now removes a build/ folder left by an earlier wheel build. INSTALL.txt says that README.md names
   files that are not in the zip.
g. Because INSTALL.txt, install_openimplant.bat and one test changed after the fresh installs, the zip was rebuilt
   from the last commit: its files are byte-identical to the tested zip except INSTALL.txt and install_openimplant.bat
   (only the wording of the message for a missing Python; that branch was run again by hand: exit code 1, no .venv;
   same log). The wheel: same package files.

## Phase 8b - packaging, part 2: the portable folder (2026-11-17, branch phase8b-portable)
Criteria: validation/phase8b/METRIC.md (committed before building; it records the user's "Yes, portable folder" and the
one download he allowed: python-3.13.17-embed-amd64.zip from python.org, sha256 equal to the site's). No physics; no
file of the package changed. Built by tools/make_portable.py into dist/OpenImplant2-portable.zip (not in git; nothing
published): 3,486 files, 108 MB zipped, 313 MB unzipped.
| # | criterion | result |
|---|---|---|
| 1 | the repository is not changed in what it computes | PASS: no file under openimplant/ changed in this phase; pytest 172 passed |
| 2 | what is inside (read from the zip before anything ran) | PASS: packages exactly numpy 2.5.3, numba 0.68.1, llvmlite 0.50.0, scipy 1.18.1, lunasrim 1.0.0 (wheel names and sha256 in the log); the 32 program and text files byte-identical to the repository; no compiled cache, run, environment, test, third_party, pip launcher; no file holds this PC's user name or the project folder's name |
| 3 | same numbers (unzipped into "first place", a new folder outside the repository) | PASS: the same set of runs as in Phase 8a = the repository's (ALL IDENTICAL); self-check "everything as on the reference PC" (41 s on the first start, compiling; seconds afterwards); a run through the page's server = the terminal run, kept in the folder's ui_runs |
| 4 | the folder's own Python and program | PASS: python\python.exe of the folder and the folder's copies of openimplant, numpy, numba, scipy, lunasrim ran; the same with PATH cut down to Windows' own folders and PYTHONPATH pointing at the repository |
| 5 | it can be moved | PASS: moved to another folder after its first use: self-check and the set of runs the same again |
| 6 | Windows runtime files | A FINDING, not a pass: 174 program files were read. Three DLLs are named that are neither in the folder nor part of Windows itself: msvcp140.dll (by 5 files of numba), vcomp140.dll and tbb12.dll (by one optional threading part of numba each). msvcp140.dll and vcomp140.dll belong to Microsoft's Visual C++ Redistributable, which this PC has; tbb12.dll is not on this PC either and is not needed (numba uses its "omp" method here). So the Redistributable IS A REQUIREMENT of the portable folder (and of the install-script way of Phase 8a, which uses the same numba). Both start-up scripts now look for msvcp140.dll and say in a plain sentence what to install, with Microsoft's address; PORTABLE.txt and INSTALL.txt say it. A start WITHOUT the Redistributable was never seen: this PC has it |
| 7 | the start file | PASS: `start_openimplant.bat crystal ...` gives the repository's profile.csv and damage.csv; `start_openimplant.bat ui --no-browser --port 8791` answered with the page, the listening program was the folder's python.exe, after stopping it nothing answered and no process from the folder was left; alone in an empty folder it refuses (exit code 1); told that the Windows folder is an empty one it prints the sentence about the Redistributable (exit code 1) |
| 8 | nothing hidden | PORTABLE.txt: what is inside and under which terms (Python: PSF licence; the packages: their own; lunasrim MIT; SRIM's data non-commercial; this program: no licence chosen); one PC only; what was not tried |
| 9 | not known, and said so | a PC without Python or without the Redistributable; another processor; Windows 10; what Windows' protection says about a python.exe from a zip |
Also measured: the numbers do not depend on numba's threading method (self-check with "omp" and with "workqueue": the
same), which matters because a PC with another set of runtime files may use another method.
Because install_openimplant.bat changed (the check for the Redistributable), the small zip of Phase 8a was rebuilt and
its install script run again in a new folder: finished, self-check "everything as on the reference PC"
(small_zip_again.log; two "exit code" lines in that log are those of a text filter, the true ones are in its last lines).
What went wrong on the way: the first PORTABLE.txt said "nothing has to be installed": false, as criterion 6 showed;
corrected before any zip was handed over. A garbled paragraph in the same file was found on re-reading and removed.
AFTER REVIEW (Phase 8b, same day): additions and corrections.
a. Criterion 1 is NOT met as written: it allowed changes in tools/, validation/ and documents only, but
   install_openimplant.bat, INSTALL.txt and README.md changed too (the requirement found in criterion 6 had to be said
   there). Still true: no file under openimplant/ changed.
b. Two sentences of PORTABLE.txt were unchecked. Checked from the zip: each of the five packages has its licence text
   in its *.dist-info folder (numpy, numba, llvmlite, lunasrim under licenses/, scipy as LICENSE.txt), and
   python\LICENSE.txt is there. "Whole" was not exact: pip's launcher programs (folder bin) are left out; now said.
c. The builder's refusal had never been run: given another file it stops with "sha256 differs: refused", exit code 1,
   builds nothing and leaves the zip in dist/ untouched.
d. Unzipping was tested with Python, not the way a person does it. The longest path inside the zip has 127
   characters, so with Windows' limit of 260 the folder it is unzipped into may have at most about 130; PORTABLE.txt
   now tells to unzip into a short folder such as C:\OpenImplant. Unzipped once with Windows' own tool
   (Expand-Archive) into a short folder: the number of files is in after_review.log.
e. The portable start file was started with --no-browser only; the plain double-click, which opens the browser, was
   not done. Nor was any double-click by a person.
f. Both zips and the wheel were rebuilt from the last commit; what differs from the tested zips is in
   after_review.log (text files only), and inspect_portable.py was run again on the final portable zip.
g. Final zips (built from commit 6a5e1fa) against the tested ones: small zip: only README.md differs; portable zip: PORTABLE.txt,
   README.md and two RECORD files (pip's own lists of installed files, for numpy and lunasrim; they are written anew at every
   build and are not program code). The final portable zip, unzipped with Windows' own tool, passed the self-check.
h. SECOND PC (the user's report, 2026-11-17): he tried the portable zip on another PC and wrote: "it works on that PC".
   That is all that is known: his words. NOT known: whether that PC has Python or Microsoft's Visual C++ Redistributable,
   its Windows version and processor, and whether the self-check there says "everything as on the reference PC" (the
   lines of python\python.exe -m openimplant.selfcheck were asked for and are not in hand). So: the folder starts and
   runs on a second PC; "same numbers on another PC" is still not shown.

## Phase 9a - adaptive trajectory splitting: Schmidt's criterion on depth slabs (2026-11-17, branch phase9a-adaptive-splitting)
Criteria: validation/phase9a/METRIC.md (committed before building). Source: Schmidt, Posselt, Strecker, Feudel, FZR-212
(Annual Report 1997), pp. 26-29, read in full (eq. 1: weighted trajectory length per cell; eq. 2: split if
s_K / s_s < 2 w; weights 1 / 2^L; maximum level N the only input). Built: implant_si(split_adaptive=N), OFF by default,
Python only. It is NOT the rule as published: depth slabs for cells, the profile frozen per dose step, one depth per
level (METRIC.md lists the six choices). No physical parameter. One kernel addition: the ion's path length per depth
slab, tallied into a new array only when a switch is on.
| part | result |
|---|---|
| default path after the kernel change (regress.sh, run before anything was built on it) | pytest 172 passed; determinism, gate 3, gate 4: logs identical to the kept ones; cascades and kadm gates: every number identical, the differing lines are run times (read by hand; the kadm series file is byte-identical to Phase 6a's); four cached unsplit runs bit for bit; the Phase 6a split run bit for bit |
| the same after the change of implant_si (recheck.py) | four cached runs and the Phase 6a split run bit for bit; the Phase 8a set of outputs ALL IDENTICAL; pytest 177 (172 + 5 new) |
| rule function | known answers pass (halving profile, empty, empty surface slab, flat, twice the surface density, two non-monotone profiles worked by hand, a tail at the far edge, N = 0, N = 1) |
| UNBIASED (three cases, 102,400 primary ions, N = 10, against the cached references of 819,200 / 819,200 / 409,600 ions) | PASS: 25 quantities (stopped fraction, mean, standard deviation, half-decade levels), no \|z\| above 3 (largest 2.31); no repeat needed |
| e. damage (case 1, 8 seeds, 51,200 ions, adaptive against unsplit) | PASS: generated defects +0.059 %, t = +2.34; maximum of the Frenkel-pair profile +0.007 %, t = +1.61 |
| f. path length per slab, adaptive against unsplit (same runs) | PASS: chi-square 38.4 over 59 slabs, probability 0.98 |
| determinism (12,800 ions; 1, 4, 16 threads) | PASS: depths, weights, parents, damage, the depths chosen in every dose step, the path-length profile identical |
A number that was no criterion stood out and was followed up (addition.py; addition.log, addition64.log): the TOTAL path
length, adaptive against unsplit, was -0.084 % with t = -3.31 over the 8 seeds of the gate. 16 more seeds gave the same
sign (-0.066 %, t = -1.69). The number of seeds was then fixed at 64 BEFORE the last 40 were run; those 40 gave nothing
(+0.006 %, t = +0.26). All 64 seeds (mean +- its error): total path length -0.023 +- 0.019 %; generated defects
+0.011 +- 0.016 %; mean depth -0.022 +- 0.030 %. So: no difference is shown; one of up to about 0.06 % in the path
length (two errors) cannot be excluded by these runs. The
code was read for a cause before the last 40 seeds were in (random streams do not overlap; the restart carries the
flags of the last step); none was found, and none is needed.
GAIN (no pass mark; one run of each kind on this PC, the three kinds made one after the other; "gain" = how much less
computer time for the same error of a level depth; fixed = Phase 6a's three hand-chosen depths x 10 copies):
| case | time unsplit / fixed / adaptive (s) | gain of adaptive against unsplit, by level | against fixed depths |
|---|---|---|---|
| B 15 keV 8e15, on axis, damage | 11 / 21 / 41 | 0.5, 3.7, 2.0, 1.6, 1.9, 12.0 (levels 1-6) | 0.7, 1.3, 0.4, 0.2, 0.2, 1.7 |
| As 180 keV 1e14, 2 degrees | 16 / 44 / 89 | 0.3, 1.0, 0.8, 6.2, 0.1 (levels 1-5) | 3.2, 2.4, 1.2, 0.2, 0.0 |
| B 15 keV 1e13, 4 degrees | 11 / 21 / 88 | 1.1, 1.4, 1.8, 1.9, 3.1 (levels 1-5) | 5.4, 0.7, 0.8, 0.4, 1.0 |
Reading: the adaptive rule costs 4 to 8 times the time of an unsplit run at N = 10 (11 engine calls per dose step, and it
splits already in the second slab, as eq. 2 says when read as printed). Against an unsplit run it gains by a factor of
about 1 to 4 at most levels, with single values from 0.1 to 12 (the errors of these errors are large: 8 subsets). Against
depths chosen by hand with knowledge of the profile it is mostly NOT better (below 1 at 10 of 16 levels, counted from the
unrounded values; median 0.8; against unsplit: below 1 at 4 of 16, median 1.7). What it offers is
that no depths have to be chosen: one number, N. The factors 5-10 that the Crystal-TRIM manual names for its own
procedure are not reached here; that procedure tests every cell and is not what was built.
Not done / not known: other values of N (only 10 was run); the rule per cell as published; whether the full paper (ref. 8
of the article, Comp. Mat. Sci., not held) differs from the report; the command line, the page, tcad, kadm (Python only).
AFTER REVIEW (Phase 9a, same day):
a. NOT built as METRIC.md says, two points: (1) METRIC: "N >= 1". The code also takes N = 0 (nothing is split, only the
   path-length tally is switched on; needed for the comparison runs) and refuses N above 30. (2) Criterion f: METRIC:
   "an unsplit run of the same size, errors from 8 subsets". Done with the 8 pairs of runs of the damage test (51,200
   ions, case 1 only), the 8 seeds standing for the 8 subsets, because the tally is a total per run.
b. The sentence "the differing lines of the cascades and kadm logs are run times" rested on reading part of the lines.
   Checked: with every run time and the seconds column of the kadm table removed from both files, 0 differing lines
   (cascades: 14 lines, kadm: 24 lines).
c. The count of levels where fixed depths are better was 9 in the first text; from the unrounded values it is 10 of 16.
d. One more case tried (not a gate): damage=False, boron 15 keV on axis through 10 A oxide, 25,600 ions, N = 6: runs;
   mean depth 1223.6 +- 3.9 A against 1220.0 +- 3.6 A unsplit; splitting in 399 of 400 dose steps.
   NOT tried: adaptive splitting together with prior_damage, BF2, or another wafer orientation.
e. The zips in dist/ were built before this phase and do not hold this option (it is Python only); they were not rebuilt.

## Correction to Phase 8a (2026-11-17): the lunasrim / PyPI difference was not new
Found while the documents were put in order: Phase 8a called it a FINDING that lunasrim from PyPI
differs from third_party/LunaSRIM-main in three files of lunasrim's own web page. It was KNOWN: STATUS.md, in its section on
the first run on the user's PC (2026-11-14), already says "lunasrim installed from the frozen copy (the PyPI wheel differs in
3 web files)". Phase 8a found it again without having read that line, and its METRIC.md guessed the origin of the installed
copy wrongly for the same reason. The facts stand as stated; only "new" was wrong.
