# STATUS (2026-11-14)

> HOW TO READ THIS FILE (added 2026-11-17)
> This is a LOG in the order of time. The date in the title and the first sections are from 2026-11-14 (the first
> run on the user's PC); the section "Next milestone" in the middle is from that time and is HISTORY. Each later
> phase added a short "### Phase ..." block; the newest is at the END. For where the work stands now read
> CONTINUE.md; for the numbers behind a phase read its section in VALIDATION.md.
> Sections, in the order they stand in the file (97):
> - Run on the user's PC (AMD Ryzen 7 7700, Windows 11) - 2026-11-14
> - Done
> - Phase 0 - reference (lunasrim) verified
> - Phase 1 - fast amorphous engine (TRIM physics, numba, multi-core)
> - Phase 2 - TCAD outputs (amorphous)
> - Phase 3a - perfect (100) silicon crystal, channeling
> - Phase 3b / 4a - oxide on the crystal, statistical dose model (TU Wien MCIMPL style)
> - Phase 4b - recoil cascades in the crystal
> - Phase 4c - kinetic accumulative damage model (Tian et al. 1998)
> - Phase 5a - SIMS comparison with Tian 1998 (branch phase5a-sims), Gate 5a PASSED
> - Phase 5b - KADM profiles too shallow at high dose (branch phase5b-kadm)
> - Phase 5c - amorphisation by Tian's own measure against RBS (branch phase5c-rbs)
> - Phase 5d - sensitivity of the arsenic amorphous layer (branch phase5d-retention)
> - Source search, 2026-11-15
> - Phase 5e - UT-MARLOWE's 1997 statistical damage model as an option (branch phase5e-tian1997)
> - Two papers supplied by the user, 2026-11-15 (read in full; notes refs/CAI1999_POSSELT2003_NOTES.md)
> - Phase 5f - channel stopping against the Cai et al. boron SIMS curves (branch phase5f-cai-sims)
> - Papers supplied in refs/IEEE, first pass 2026-11-15 (notes refs/IEEE_PAPERS_NOTES.md)
> - Klein, Park, Tasch, IEDM 1990 read in full (2026-11-15)
> - SRIM textbook pages read (2026-11-15)
> - Phase 5g step 1 - electron density of crystalline silicon (branch phase5g-density-stopping)
> - Not done (in the order it should be tackled)
> - Known bugs, approximations, shortcuts, unverified items
> - Open questions
> - Next milestone
> - Phase 5g step 2 - local electron-density stopping (branch phase5g-density-stopping)
> - Phase 5h - diagnosis of the boron effective charge (branch phase5h-charge-diagnosis)
> - Phase 5i - screen-oxide trends (Park et al. IEDM 1991), Gate 5i PASSED
> - Phase 5j - SRIM textbook heavy-ion recipe for boron (branch phase5j-book-charge)
> - Phase 5k - Hobler-Murthy channel stopping (branch phase5k-hobler-murthy)
> - Phase 5l - <110> diagnosis (branch phase5l-110-diagnosis)
> - Phase 5m - phosphorus with the IMSIL set (branch phase5m-phosphorus)
> - Phase 5n - phosphorus 25 keV against Herzog et al. (branch phase5n-herzog-phosphorus)
> - Phase 5o - independent boron check (Hobler et al. ESSDERC 90), branch phase5o-hobler90-boron
> - Phase 5p - dose-dependent re-runs with the boron preset (branch phase5p-dose-reruns)
> - Phase 5q - KADM boron diagnosis (branch phase5q-kadm-dechanneling)
> - Phase 5r - phosphorus dose dependence, IMSIL damage numbers (branch phase5r-imsil-damage)
> - Phase 5s - dose-step convergence of the earlier results (branch phase5s-dose-steps)
> - Phase 5t - 'tian1997' damage model with 400 dose steps (branch phase5t-tian1997-steps)
> - Phase 5u - defects as added random interstitials (branch phase5u-interstitials)
> - Phase 5v - the interstitial mode on the Tian 1998 curves (branch phase5v-interstitial-tian)
> - Phase 5w - phosphorus 140 keV against Posselt et al. 2003 (branch phase5w-posselt2003)
> - Phase 5x - arsenic and 5 keV boron against Cai et al. Figs. 4-6 (branch phase5x-cai-arsenic)
> - Phase 5y - amorphous-layer thickness of the dose model (branch phase5y-amorphous-layers)
> - Phase 5z - arsenic amorphous-layer thickness against Tian's measured points (branch phase5z-thickness-points)
> - Phase 5aa - arsenic into amorphous Si and arsenic 5 keV against Cai Figs. 7, 8 (branch phase5aa-cai-p11)
> - amorphous_density input (branch amorphous-criterion)
> - Command line for the crystal engine (branch cli-crystal)
> - Phase 5ab - the Hobler-Poetzl 1991 boron sets (branch phase5ab-hobler-poetzl)
> - Phase 5ac - boron along <111> (Hobler et al. ESSDERC 90, Fig. 5) (branch phase5ac-hobler90-111)
> - Phase 5ad - tilt series near <111> (Hobler et al. ESSDERC 90, Fig. 4) (branch phase5ad-tilt-series)
> - Phase 5ae - boron 80 keV on axis at 2e15 / 5e15, Tian Fig. 10(b) (branch phase5ae-fig10b-hidose)
> - Phase 5af - boron through screen oxides, magnitudes (Park et al. 1991) (branch phase5af-park-magnitudes)
> - Phase 5ag - boron 35 keV: bare, 40 nm oxide, preamorphised (Park et al. 1991, Figs. 6, 8) (branch phase5ag-park-35kev)
> - Phase 5ah - phosphorus 25 keV, (110) wafers off axis (Herzog et al. 1995, panels b, e, f) (branch phase5ah-herzog-p...
> - Phase 5ai - Herzog 1995: wafer rotation of the 7 deg panel; SIMS scale against the dose (branch phase5ai-herzog-twi...
> - Phase 5aj - B 35 keV and As 50 keV along [001], HF-cleaned (Posselt et al., FZR-448, 2005) (branch phase5aj-fzr448)
> - Phase 5ak - implant sequences in the crystal (branch phase5ak-implant-sequence)
> - Phase 5al - arsenic table readings against Posselt's low-dose arsenic (branch phase5al-arsenic-tables)
> - Phase 5am - arsenic candidates with the dose model against Cai's curves (branch phase5am-arsenic-cai-damage)
> - Phase 5an - presets for phosphorus and arsenic (branch phase5an-presets)
> - Phase 5ao - arsenic channel stopping (branch phase5ao-arsenic-hobler-murthy)
> - Phase 5ap - Bohmayr's SIMS profiles with stated 10 nm oxide (branch phase5ap-bohmayr-sims)
> - Phase 5aq - range against tilt angle (branch phase5aq-tilt-range)
> - Phase 5ar - BF2, model A (branch phase5ar-bf2)
> - Phase 5as - BF2 amorphous-layer thickness (branch phase5as-bf2-thickness)
> - Phase 5at - junction depth against tilt angle, 0-60 deg (branch phase5at-tilt-junction)
> - Phase 5au - amorphous layers from deposited energy (branch phase5au-energy-criterion)
> - Phase 5av - diagnosis: boron 10 keV at 15-30 deg tilt (branch phase5av-tilt-diagnosis)
> - Phase 5aw - boron at tilt 0, 4, 9 deg with stated rotation (branch phase5aw-klein-tilt)
> - Sources read on 2026-11-16 (sixteen files supplied by the user)
> - Phase 5ax - the Klein boron curves with the stated divergence and an inferred 10 A oxide (branch phase5ax-klein-con...
> - Phase 5ay - BF2 35 keV dose series (Gupta et al. 1992, Fig. 3a; branch phase5ay-gupta-bf2-dose)
> - Phase 5az - errors of level depths; screening of earlier verdicts (branch phase5az-error-check)
> - Phase 5ba - arsenic against tilt and rotation (Yang et al. 1992, Fig. 1; branch phase5ba-yang-arsenic-tilt)
> - Phase 5bb - boron from BF2 at 1e13: concentration at fixed depth against tilt (Gupta 1992, Fig. 4; branch phase5bb-...
> - VALIDATION PHASE CLOSED (2026-11-16, after Phase 5bb; branch phase5bc-close-validation)
> - Phase 5bd - boron 15 keV on axis, dose series (Klein 1991, Fig. 3a; branch phase5bd-klein91-boron-dose; after the c...
> - Correction (2026-11-16): package error estimates
> - Phase 5be - cone model for the beam divergence (opt-in; branch phase5be-cone-divergence)
> - Phase 5bf - command line: seed and implant sequences (branch phase5bf-cli-sequence)
> - Phase 5bg - damage profile against RBS (Tian 1998; branch phase5bg-damage-rbs)
> - Phase 5bh - wafer orientations other than (100) (opt-in; branch phase5bh-wafer-orientation)
> - Phase 5bi - Phases 5ac and 5ah re-run with the real wafer option (branch phase5bi-rerun-wafers)
> - Phase 5bj - boron along <110> on a real (110) wafer (branch phase5bj-cai-110)
> - Phase 5bk - boron 20 keV on real (110) and (100) wafers, Hobler et al. 1995 (branch phase5bk-hobler95)
> - Phases 5bl, 5bm, 5bn (branch phase5bl-boron-rule; the plan after Phase 5bk, steps 2-4)
> - Phase 6a - trajectory splitting (branch phase6a-splitting, 2026-11-17; the user: "Let's move to phase 6 and 7")
> - Phase 6b - two-dimensional profile at a mask edge (branch phase6b-mask-edge, 2026-11-17; the user: "Ok do as you re...
> - Phase 7 - a local page in the browser (branch phase7-browser-page, 2026-11-17; the user: "Ok do as you recommend")
> - Phase 7b - mask-edge map from the command line and in the page (branch phase7b-mask-edge-cli, 2026-11-17; the user:...
> - Phase 7c - amorphous implants from the command line and in the page (branch phase7c-amorphous-page, 2026-11-17)
> - Phase 7d - progress of a run in the page (branch phase7d-progress, 2026-11-17)
> - Phase 7e - a TRIM.IN file run from the page (branch phase7e-trimin-page, 2026-11-17)
> - Phase 8a - packaging, part 1 (branch phase8a-packaging, 2026-11-17)
> - Phase 8b - packaging, part 2: the portable folder (branch phase8b-portable, 2026-11-17)
> - Phase 9a - adaptive trajectory splitting (branch phase9a-adaptive-splitting, 2026-11-17)


All numbers below come from the gate logs in validation/ (details in VALIDATION.md).
Machine: 2-core Linux cloud container. Re-run on the user's PC on 2026-11-14 (next section).

### Run on the user's PC (AMD Ryzen 7 7700, Windows 11) - 2026-11-14
- Python 3.13 venv `.venv`, same package versions as the cloud machine; lunasrim installed
  from the frozen copy (the PyPI wheel differs in 3 web files). Logs: validation/pc_run/.
- pytest 65 passed; lunasrim suite 117 passed, 8 skipped (7 need fastapi, 1 = native x87 math
  off on AMD, as lunasrim documents); lunasrim re-run on the 8 TRIM.exe cases: 27,262 / 27,262
  lines identical; ion-by-ion check 46 / 46; Gate 1 1430 tests, 0 beyond 4 sigma, 4 beyond
  3 sigma; Gates 2, 3a, 3b/4a, 4b, 4c PASSED; 1/4/16 threads identical.
- Not bit-identical to the cloud machine: amorphous numbers agree to all printed digits,
  crystal numbers agree within the seed-to-seed spread (VALIDATION.md, PC section). Bit-for-bit
  checks (R6) must compare runs on the same machine; the PC logs are the new baseline.
- Speed: x520-x804 lunasrim on 16 threads; 8.9-10.5x the fast engine's 1-thread speed
  (BENCHMARKS.md).
- Errors (R7) added to gate3 / gate4 / gate_kadm output (jackknife over ion groups or KADM
  windows; order statistics for percentiles, with the count of ions beyond each; values
  unchanged), checked against 10 independent seeds. They show that the B 80 keV 99.9 % depths
  used for the Hobler / Tian comparison rest on 4 ions, and the KADM As 1e13 / 3e13 99 %
  depths on 1 and 3 ions.

## Done

### Phase 0 - reference (lunasrim) verified
- lunasrim 1.0.0 test suite: 125 passed (validation/phase0/lunasrim_tests.log).
- lunasrim vs TRIM.exe (SRIM-2013 under wine), 8 cases (B, P, As into Si and SiO2,
  5-1000 keV, quick and full cascades): 27,262 / 27,262 output lines byte-identical
  (validation/phase0/trimexe_vs_lunasrim*.txt). SR Module tables: 4 identical.

### Phase 1 - fast amorphous engine (TRIM physics, numba, multi-core)
- Ion by ion (same random numbers): all 46 lunasrim test inputs and all 8 TRIM.exe cases
  give the same ions (fate identical, positions within 1e-3 relative; 1e-6 for most).
  5 of the 46 only after switching off EXYZ output in both (EXYZ draws extra random numbers
  in TRIM; not ported).
- Statistical gate vs lunasrim, 47 cases (11 ions, 0.5 keV-2 MeV, Si, Ge, SiO2, Si3N4, W,
  stacks; 0/7/45 deg; types 1, 2, 3), 478,848 reference ions vs 4.79 M fast ions:
  1430 tests, 0 beyond 4 sigma, 4 beyond 3 sigma (3.9 expected), 0 profiles with p < 0.001.
  P 300 keV range checked with 2.4 M ions per sample: 0.4 +- 0.9 A difference.
- Results identical on 1, 4 and 16 threads (sha256).
- Speed (2 cores): x100-x111 lunasrim per thread, x195-x213 on 2 threads.
- Ion 0 of parallel mode is exactly TRIM's first ion.

### Phase 2 - TCAD outputs (amorphous)
- Concentration in cm^-3 for a dose; moments with jackknife errors; Pearson curves;
  moment tables; tilt/twist; screen oxide; implant sequences; molecular ions (BF2).
- Gate 2 (18 checks) passed: dose integral exact; Pearson curves return their 4 input
  moments; twist leaves all depth tallies unchanged and rotates the lateral distribution;
  BF2 65 keV -> B 14.60 keV, F 25.20 keV, B from BF2 Rp 598.1 +- 2.2 A vs B at 14.60 keV
  596.0 +- 1.5 A; sequence = sum of steps exactly.
- Finding: TRIM amorphous profiles are Pearson type I (kurtosis 2.5-3.2), not type IV.

### Phase 3a - perfect (100) silicon crystal, channeling
- Gate 3 passed: Debye amplitudes 0.0650 / 0.0836 / 0.0905 A vs table 0.065 / 0.083 /
  0.090; energy balance exact; with the lattice randomised every atom is met once
  (1.004 +- 0.003) and mean depths equal the amorphous engine within 1.1 % (B, P, As);
  [100] channeling dip (B 15 keV: 1384 A on axis, 577 A at 10 deg); <110> deeper;
  temperature dependence (1676 / 1384 / 971 A at 77 / 300 / 900 K); thread independence.

### Phase 3b / 4a - oxide on the crystal, statistical dose model (TU Wien MCIMPL style)
- Gate passed: identical to Phase 3a without oxide and damage; dose 1e8 = no damage
  (KS p 0.87); fully damaged = amorphous engine (-1.5 %); dose steps 25/50/100 agree;
  every ion accounted for with oxide.
- As 50 keV 5e14: amorphous layer 640 A (Tian 1998: 600 A simulated, 650 A measured);
  As onset between 1e13 and 5e13 (Tian ~1e14); P onset 1e14-3e14 (Tian ~3e14);
  B never amorphises (Tian ~7e15).

### Phase 4b - recoil cascades in the crystal
- Gate passed: ion trajectories identical with / without cascades; energy balance exact;
  vacancies = interstitials + recoils that left, exactly; randomised lattice: vacancies
  per ion equal the Kinchin-Pease estimate within 4 % (B 168.8 vs 161.9, P 466.4 vs 468.3,
  As 859.2 vs 880.3) but are 25 % below TRIM's own full cascades (224.5 / 627.8 / 1161.1);
  channeled boron makes fewer vacancies (83 vs 186 per ion).

### Phase 4c - kinetic accumulative damage model (Tian et al. 1998)
- Defect engine: D_V 2.5e-11, D_I 5.3e-13 cm^2/s (paper ~2e-11, 5.5e-13); random walk
  <r^2> 3053 +- 141 vs 3048 A^2 theory; reaction rules checked one by one.
- Gate passed: defect bookkeeping exact; thread independence; one ion per window = perfect
  crystal (KS p 0.32); As 5e14 layer 570 A independent of window size and flux.
- Against Tian 1998 text: As 5e14 layer 570 A (600 / 650 A). Onset too early:
  As buried layer at 3e13 (Tian ~1e14), P at 1e14 (~3e14), B at 1e15 (~7e15).
- 65 unit tests pass (python -m pytest openimplant/tests -q).

### Phase 5a - SIMS comparison with Tian 1998 (branch phase5a-sims), Gate 5a PASSED
- 19 SIMS curves digitised from 7 figures (calibration checks pass); metric fixed and committed
  before any comparison; 282 runs; every compared level has >= 20 ions beyond it.
- Result: no Hobler reading chosen (none fits within 3 sigma; unstated broadening dominates).
  Established: default SRIM stopping ends the on-axis B 80 keV profile 19-24 % too shallow;
  readings "f, keV" and "a, eV" are excluded; the surviving two ("a, keV", "f, eV") make off-axis
  boron 7-9 % too shallow, so neither can replace SRIM stopping outright. As 50 keV tails too
  short for every candidate. Defaults unchanged.
- New finding: implant_kadm profiles are 16-32 % too shallow at 8e15 (B) and 5e14 (As), where the
  statistical dose model fits boron within errors. Candidate cause (not verified): interstitials
  add scattering atoms while vacancies stay lattice atoms.
- Not done: amorphisation against the RBS data (not digitised); Q3, Q4.

### Phase 5b - KADM profiles too shallow at high dose (branch phase5b-kadm)
- Cause found: interstitials inside amorphous cells were still offered to the ions as extra atoms and
  accumulate without limit (1.84 x the atom density at B 15 keV 8e15; 37 % of collisions).
- Option implant_kadm(amorphous_is_si=True), from Tian sect. II-E, OFF by default; off = previous
  results bit for bit. With it the median depth error against SIMS goes from -17 % to -7 % (21 of 24
  levels better); off-axis boron at 8e15 now matches (1019 +- 5 vs 1015 +- 14 A).
- Not repaired: amorphisation onset still 2-7x too early; As 5e14 layer now 750 A (Tian 600 / 650 A);
  near-axis B at 8e15 still 8-15 % too shallow in the tail.

### Phase 5c - amorphisation by Tian's own measure against RBS (branch phase5c-rbs)
- RBS edges of Fig. 2(b) digitised (As 50 keV 7/30): layer 338 +- 12 A at 1e14, 562 +- 12 A at 5e14 by
  Tian's extrapolation method. The "3-7x too early" onset was a comparison of unlike quantities; for
  arsenic the like-for-like gap is about a factor 2 in dose.
- With amorphous_is_si the As layer is 14-45 % too thick at both doses (depending on the measure):
  damage is retained too readily. Cause open. P, B and the other RBS panels not compared.

### Phase 5d - sensitivity of the arsenic amorphous layer (branch phase5d-retention)
- Kinetic choices (collision radius, cell size, flux, window, temperature) do not move the layer; only
  Pa does, and not enough. They are not the cause of the excess at 5e14.
- The normalisation of Tian's amorphisation percentage, which the paper does not state, moves the
  thickness by 250-300 A; near 30 % of the atom density the model agrees with RBS at both doses. So
  "damage retained too readily" (Phase 5c) is NOT established; nothing was adopted or changed.

### Source search, 2026-11-15
- Found in the open TU Wien archive and read in full: Tian et al., SISPAD 1997, UT-MARLOWE's own
  statistical ("Kinchin-Pease") damage model with all its parameters (refs/TIAN1997_SISPAD_NOTES.md).
  Candidate for a sourced second option of implant_si; not coded.

### Phase 5e - UT-MARLOWE's 1997 statistical damage model as an option (branch phase5e-tian1997)
- implant_si(damage_model='tian1997', amorphous_at=...), OFF by default; default path bit for bit.
- Against the data, nothing fitted: worse than the default dose model on SIMS (median |z| 6-10 against
  3.4); near-axis high-dose profiles far too deep (too little dechanneling); As layer too thin against
  RBS (197 / 475 A against 338 / 562). Not adopted. Suspect: this code's mapping of "encountering a
  defect" (partner randomised instead of an interstitial added).

### Two papers supplied by the user, 2026-11-15 (read in full; notes refs/CAI1999_POSSELT2003_NOTES.md)
- Cai et al. arXiv physics/9901056: full equations of the single-parameter stopping model (r_s0 =
  1.109 A for B and As); still not codable (needs the ZBL silicon charge distribution). Brings low-dose
  boron SIMS at 15 / 35 / 80 keV along <100>, <110> and 7/30 with oxide and temperature stated.
- Posselt et al. APL 2003: P 140 keV channeling data at two temperatures and doses with full
  conditions; SIMS depth accuracy 5-10 %; Debye formula in full (confirms ours).
- Neither data set is digitised yet.

### Phase 5f - channel stopping against the Cai et al. boron SIMS curves (branch phase5f-cai-sims)
- Nine curves read exactly from vector paths (B 1e13; 15 / 35 / 80 keV; <100>, <110>, 7/30); metric fixed
  first; 120 runs. No Hobler reading chosen; defaults unchanged.
- Established at three energies: SRIM stopping is right off axis and 11-22 % too shallow on axis; every
  Hobler reading that helps on axis makes off-axis profiles 6-16 % too shallow. Needed: an
  impact-parameter dependence normalised to SRIM's stopping (Crystal-TRIM / Cai construction).

### Papers supplied in refs/IEEE, first pass 2026-11-15 (notes refs/IEEE_PAPERS_NOTES.md)
- UT-MARLOWE papers read in text: Morris 1996 stopping model (incomplete), BF2 model, rare-event
  method, screen-oxide data papers. The key 1990 paper (Klein, Park, Tasch) is present as page 1 only.
- Useful facts: UT Austin beam divergence at most 0.5 deg (OCR, to be checked); Debye temperature 500 K
  in UT-MARLOWE and Crystal-TRIM; recombination capture radius 0.33 a in the earlier damage model.
- PDFs are not in git (licence); nothing is used in the code yet.

### Klein, Park, Tasch, IEDM 1990 read in full (2026-11-15)
- UT-MARLOWE's local electron-density stopping model: all six equations read. Together with Cai et al.
  the model is fully specified except for the silicon charge distribution (ZBL 1985 book).
- Its damage model inserts interstitials on interstitial sites and removes lattice atoms at rates set
  by the defect profiles (density preserved); capture radius 0.43 a.

### SRIM textbook pages read (2026-11-15)
- Silicon's "solid-state" charge distribution is a Hartree-Fock-Slater free atom inside a muffin-tin
  sphere with the leftover electrons spread uniformly between the spheres; the book has no table or
  figure for silicon. So the local electron-density stopping model can be built once an HFS silicon
  density is available (tables, or computed and validated here).

### Phase 5g step 1 - electron density of crystalline silicon (branch phase5g-density-stopping)
- Atom solver validated against NIST (silicon, LDA: total energy within 4e-4 Ha, valence eigenvalues
  within 3e-6 Ha). Hartree-Fock-Slater silicon atoms superposed on the diamond lattice give an
  interstitial density of 0.1193 e/A^3 (Cai et al.: 0.119) and I = 112.0 eV (Ziegler: 111.4).
- The density table is in data/silicon_density. The stopping model itself: step 2 below.

## Not done (in the order it should be tackled)
1. Electronic stopping inside channels (the largest accuracy gap; channel tails too short,
   e.g. B 80 keV on axis ends at ~5600 A vs ~7000-7500 A in the SIMS of Tian Fig. 10(b),
   read by eye). The equation images were read on 2026-11-14 (Wittmann eqs. 3.17, 3.20;
   Hoessinger eqs. 3.127, 3.128): the coded forms are confirmed. Still blocked on three
   parameter details that neither thesis states (Open questions); Hobler et al., J. Appl.
   Phys. 77 (1995) 3697 would settle them.
2. (Done 2026-11-14: run on the user's PC, and errors (R7) added to the crystal gates; see
   above and VALIDATION.md.) Open: the deep-tail percentiles marked FEW (B 80 keV 99.9 %,
   KADM As 1e13 / 3e13 99 %) need more ions per run to be meaningful.
3. KADM onset gap: digitise Tian et al. Figs. 1-11 (SIMS and RBS) and compare point by
   point; obtain the UT report cited as [30] in Tian for the unstated model details.
4. Remaining KADM pieces: defect-dopant complexes, shadow ions, mobile struck
   interstitials, vacancies as missing lattice atoms, oxide on top for implant_kadm.
5. Germanium crystal, (110)/(111) wafers, compound crystals (need sourced lattice data).
6. Dual-Pearson fit of crystalline profiles; Hoessinger beam-divergence model (eqs. 4.1-4.2).
7. Later phases of the original plan, NOT started: Phase 5 (UT-MARLOWE / Hobler / Cai
   stopping models), Phase 6 (rare-event enhancement / trajectory splitting, 2-D / 3-D
   structures), Phase 7 (user interface).
8. TRIM types 4-8, EXYZ / COLLISON / LATERAL outputs and TRIM-format text files in the
   fast engine.
9. Full-size Gate 1 matrix and 2000+ reference ions for the 10 thin full-cascade cases.
10. Read mytrim (third_party/mytrim) as an independent cross-check.

## Known bugs, approximations, shortcuts, unverified items
Bugs: none known open. (Fixed: energy balance off by 0.8 eV in 15000 when simultaneous
collisions over-asked energy; transfers are now scaled together.)

Approximations and shortcuts (choices of this code, not from a source):
- Crystal partner search: rule "every atom ahead, previous partners excluded" instead of
  Hoessinger's 0.05a / 0.15a / 30 deg thresholds, which as extracted lose 62 % of close
  collisions in this implementation.
- Crystal: SRIM stopping everywhere (no channel reduction); stop energy 15 eV; pmax 2.35 A
  for all ions (Hobler 1991 value for boron).
- Cascades in the crystal: no binding energy; stop at 15 eV; replacement rule adapted from
  TRIM; no surface binding (atoms leaving are not a sputtering yield).
- Oxide on the crystal: ions scattered back into the oxide are not followed; no oxide damage.
- Statistical dose model: 1-D damage on 100 bins; parameters calibrated in another simulator;
  B, P, As only.
- KADM: random hop directions; how Pa acts is my construction; amorphisation cell 2a;
  struck interstitials do not move; vacancies remain lattice atoms for later ions; a single
  interstitial is one atom at its position (paper: dumbbell); defects leaving the depth are
  removed; default flux 1e-3 A/cm^2.
- Fast amorphous engine: float64 (TRIM uses float32 / x87); in parallel mode the stale
  first-recoil energy of TRIM is reset every 64 ions.
- Beam divergence: Gaussian, not sourced; OFF by default. Twist sign: my choice.
- Ions start in the crystal at x = -0.5 a at a random lateral position in one unit cell
  (in KADM: in the whole window).

Unverified:
- Hobler local / non-local stopping (coded, locked; 4 readings give 5700-17800 A for the
  same case).
- Partner-search thresholds of Hoessinger 4.4.1.2 as actually applied by MCIMPL.
- Whether TRIM's vacancy count or this engine's (25 % lower) is closer to reality.
- Lindhard-Scharff coefficient: form now read in Wittmann eq. 3.20 / Hoessinger eq. 3.128
  (2026-11-14) and matches the code; Lindhard's original paper not read.
- Why the fast engines differ in the last bits between Intel/Linux and AMD/Windows (likely
  the math library; not investigated).

## Open questions
- What the Table 3.3 / 4.1 column "a_U" is (pre-factor f or the length a). Both theses
  name the column a_U and define a = f a_U / 0.3 with a_U from the potential. Evidence, not
  decisive: read as a length in A the column is close to a_U/0.3 for P (0.998), B, N, Si
  (0.94-0.95) but not for O (0.22) and F (1.47).
- The unit of E in x_nl = y_nl E^q (not stated in either thesis).
- Which table is right for P, As, F (Wittmann 3.3 vs Hoessinger 4.1: y_nl and q exchanged
  for P and As; F differs).
- Multiple collisions: Wittmann applies the non-local part once and the local part per
  collision; Hoessinger sect. 4.4.3 says the opposite.
- Why KADM amorphises 3-7x too early in dose (candidates in VALIDATION.md Phase 4c).
- Licensing notice for distributing SRIM-derived data (user stated he is a SRIM.org
  developer; the notice itself is UNKNOWN / not decided).

## Next milestone
(HISTORY: written on 2026-11-14 / 15. The work has moved on; see the phase blocks below and CONTINUE.md.)
After Phase 5a: (1) find why implant_kadm profiles are too shallow at high dose; (2) channel
stopping needs Hobler 1995 or SIMS data with stated beam conditions.  Earlier text:
Channel electronic stopping from a source that can be read in full (item 1), then re-run
Gates 3a, 3b/4a, 4c and compare B / As channel tails with the SIMS in Tian et al.
If the source cannot be obtained: item 3 (digitise Tian's figures) is the alternative.

### Phase 5g step 2 - local electron-density stopping (branch phase5g-density-stopping)
- Coded as stopping='density' (OFF by default; the open choices must be given: density_correction,
  density_charge, density_bracket, density_rs0). Compared with the Cai boron SIMS (Phase 5f metric,
  fixed before the run): no candidate fits; defaults unchanged. The printed charge-state formulas give
  the wrong boron stopping for random motion (factor 0.45 or 1.7); the SRIM-normalised variants keep
  the off-axis fits and reduce the on-axis deficit from 17 % to 11 % (mean), not enough.
- Default path re-checked bit for bit; pytest 70 passed.

### Phase 5h - diagnosis of the boron effective charge (branch phase5h-charge-diagnosis)
- No code change. The printed charge-state formulas (Cai; SRIM textbook) give gamma = 0.25-0.29 for
  boron where SRIM implies 0.39-0.42; the SRIM textbook says SRIM's own values come from a fitted
  screening length that is not printed. Cai's own simulated curves (now extracted) are 11-17 % too
  deep off axis, so their model is not SRIM-normalised either. The electron-count puzzle (0.798 vs
  1.577) is not the cause. Details: VALIDATION.md "Phase 5h".

### Phase 5i - screen-oxide trends (Park et al. IEDM 1991), Gate 5i PASSED
- With the default code, all five trends stated in the paper are reproduced at both levels: thinner
  vs thicker oxide at 0/0 (shallower) and 7/30 (deeper, the "paradox"), randomisation by 40 nm at
  35 keV but not 80 keV, residual channeling vs amorphous silicon. Magnitudes not tested.

### Phase 5j - SRIM textbook heavy-ion recipe for boron (branch phase5j-book-charge)
- No code change. The fitted screening length of the SRIM textbook (Figs. 3-24, 3-25, read by pixel
  analysis, checked on the printed nitrogen factor) gives boron gamma = 0.36 (Cai's formulas 0.26,
  SRIM-2013 0.40); the book reproduces SRIM-2013 at 200-300 keV but is 20-25 % low at 30-80 keV
  (different algorithms there). A local Fermi velocity changes gamma by < 2 %: the charge-state
  route gives no channel contrast. The 1980 handbook in refs/ is Volume 5, not the ZBL 1985 book.

### Phase 5k - Hobler-Murthy channel stopping (branch phase5k-hobler-murthy)
- Hobler and Murthy (Proc. IIT 2000) read in full: the IMSIL model with its boron defaults. Coded as
  stopping='hobler', hobler_table='imsil' (K1, published CALIBRATION, boron only) and
  stopping='hobler_srim', hobler_table='imsil' (K2, the same partition on the SRIM stopping, this
  code's construction). Both OFF by default.
- Against the Cai boron SIMS (15 / 35 / 80 keV, on axis and 7/30): both fit every level of all six
  curves within 10 % in the nominal row (srim: 11-22 % too shallow on axis); both pass the 0.5-deg
  sensitivity rows by clause 3 and fail at 1.0 deg. By the rule fixed beforehand none is "chosen"
  because two fit; the user decides about presets / defaults (K1 is the published calibration; K2
  uses its parameters outside the stopping they were fitted with). Scope: boron, 1e13, 15-80 keV,
  <100> and 7/30 only.
- Open: <110> (emulated) comes out 32-66 % too deep; the emulation was never verified.
- Default path bit for bit; pytest 71 passed.
- 2026-11-16: the user chose K1 as the recommended boron setting. Added as the named preset
  `preset='boron_imsil'` (= stopping='hobler', hobler_table='imsil'; boron only). Defaults unchanged.

### Phase 5l - <110> diagnosis (branch phase5l-110-diagnosis)
- Not a metric artefact and not beam divergence: with the IMSIL boron set this engine's <110>
  channelled ions go 30-40 % deeper than in Cai's SIMS; <100> and 7/30 fit. Open; needs independent
  <110> data (MISSING.md). The preset 'boron_imsil' carries this caveat.

### Phase 5m - phosphorus with the IMSIL set (branch phase5m-phosphorus)
- IMSIL's phosphorus parameters (Herzog et al. 1995) added to hobler_table='imsil' (OFF by default).
  Against the Cai phosphorus SIMS (digitised second-hand; divergence unknown) no candidate passes
  the pre-set rule. P1 gets the channelled tail right (deepest level -14 / -6 / -1 % at 15 / 50 /
  100 keV; default -18 / -18 / -27 %) and the off-axis profile within 4 %, but misses the first
  level at 15 and 50 keV. Not a preset; phosphorus stays unvalidated.

### Phase 5n - phosphorus 25 keV against Herzog et al. (branch phase5n-herzog-phosphorus)
- Three lowest-dose SIMS curves digitised from the scan (data/herzog1995). No candidate passes the
  pre-set rule: the IMSIL set (P1) fits the 7-deg profile and the [110] profile without oxide but
  misses one level of the [100] profile (+13 %); with 10 A oxide it is 15-23 % too shallow there.
  25 keV phosphorus is very sensitive to the unstated oxide and to damage at 1.5e13.
- <110>: with P1 the end of the [110] channelled plateau is within 3 % of the SIMS (default srim:
  40-45 % too shallow). The engine's <110> range is therefore right for the model's calibration data.

### Phase 5o - independent boron check (Hobler et al. ESSDERC 90), branch phase5o-hobler90-boron
- Falling edges of the <100> channeling profiles at 17 / 45 / 100 / 150 keV digitised (data/hobler1990).
  By the pre-set rule no candidate passes (17 keV: preset 12-14 % too shallow with the assumed 20 A
  oxide; plus a rule artefact, see VALIDATION). In numbers: default srim 21-27 % too shallow
  everywhere; preset 'boron_imsil' within 8 % at 45, 100 and 150 keV, within 10 % at 17 keV only
  with a 10 A oxide. Preset unchanged.

### Phase 5p - dose-dependent re-runs with the boron preset (branch phase5p-dose-reruns)
- (statistical-model numbers CORRECTED in Phase 5s below: 50 dose steps were too few near axis)
- Tian boron curves: low-dose channel profile 22 % -> 3 %; statistical dose model within 5 % RMS on
  all curves with either stopping (its 80 keV / 8e15 deficit was channel stopping); KADM still 7-13 %
  too shallow at 8e15 near axis (its excess dechanneling is real, only partly channel stopping).
- Park screen-oxide tests with the preset: four of five pass; T4 fails its one-third threshold
  although the angle dependence through 40 nm oxide is still significant (the threshold was this
  code's choice and depends on the stopping).

### Phase 5q - KADM boron diagnosis (branch phase5q-kadm-dechanneling)
- Not the dechanneling rules: this KADM keeps 29-39 % of boron's defect pairs (UT-MARLOWE's factor:
  8 %), so boron is amorphous at 1-3e15 instead of about 7e15 and the 8e15 profiles come out 7-13 %
  too shallow; delaying amorphisation (diagnostic) moves the tails through the SIMS. The stated beam
  current (5-20 uA/cm^2) hardly matters here. Missing: the paper's quench step (Tian's thesis).

### Phase 5r - phosphorus dose dependence, IMSIL damage numbers (branch phase5r-imsil-damage)
- New input implant_si(rho_dechannel=...), default unchanged (bit for bit; pytest 74).
- Herzog 1995 Fig. 1 a, c: SIMS curves of the two higher doses digitised (data/herzog1995).
- No candidate passes the pre-set rule. Default rule (rho_a = 2e22) 15-27 % too shallow in the
  channeling tail at 1.5e14 and 1.5e15, with the default or with Herzog's f_rec / N_sat; with rho_a =
  2 N_Si and 10 A oxide all but two ratios fit (+12 %, inside the uncertainties of the digitised
  common tail and of the run). Nothing adopted.
- Found here (fixed after Phase 5s, default now 400): implant_si's default of 50 dose steps is not converged for phosphorus at
  1.5e15 on axis (needs about 400). Every earlier implant_si comparison used 50 steps (phase5a
  compare.py, 5e, 5i, 5m, 5n, 5o, 5p scripts) and is not yet re-checked. The default is unchanged (R6).

### Phase 5s - dose-step convergence of the earlier results (branch phase5s-dose-steps)
- 50 dose steps (implant_si default) were enough off axis and at low dose; for high doses near a
  channel (1/0, 0/0) the deep levels were 5-18 % too deep. 200 and 400 steps agree.
- Corrected numbers in VALIDATION.md (Phase 5s): statistical model on the 8e15 boron near-axis curves:
  srim 4-8 % RMS (too shallow), preset 2-5 % RMS. Gate 5a and the KADM results are unaffected.
- RESOLVED 2026-11-15 (the user's decision): default n_batches raised from 50 to 400; gate4 passes,
  changes within errors (VALIDATION.md, last section); earlier phase scripts pinned to 50 so their
  logs reproduce; pytest 75. Phase 5e's verdict on 'tian1997' was re-checked with 400 steps in Phase 5t: it stands.

### Phase 5t - 'tian1997' damage model with 400 dose steps (branch phase5t-tian1997-steps)
- The Phase 5e verdict stands: worse than the default dose model (median |z| 5.8-7.5 against 2.9);
  near-axis profiles 37 % too deep with 50 or 400 steps; As amorphous layer too thin. Not adopted.

### Phase 5u - defects as added random interstitials (branch phase5u-interstitials)
- Kernel option implant_si(dechanneling='interstitial', vacancy_sites=...), OFF by default; all
  earlier gates identical with it off; pytest 77. Limits check (no damage; fully damaged) within 2 %.
- Herzog phosphorus dose series: no candidate passes the pre-set rule; with vacant sites removed and
  10 A oxide 15 of 18 ratios fit and the three misses are 10.0-12.8 %, inside the uncertainties: about
  as good as Phase 5r's best row (2 misses) but without the unstated density rho_a. Keeping the lattice complete
  is clearly worse at 1e15 (P 25 keV, IMSIL stopping, one data set). Nothing adopted (the user's decision).
- Not yet run with this mode: boron, arsenic, the Tian curves.

### Phase 5v - the interstitial mode on the Tian 1998 curves (branch phase5v-interstitial-tian)
- Off axis (7/30) the mode is as good as or better than the default rule on every curve (As 1e14:
  25 / 18 % -> 4 %; P 5e14: 10 -> 2 %; B 8e15: 5 -> 0.5 %). Near axis at high dose it is 9-37 % too
  deep on a bare surface (-8 to +13 % with a 16 A oxide, which the paper does not state), where the
  default rule is within 0-11 % for B and P (As -32 %) bare, or 4-41 % too shallow with that oxide.
- The old rule with rho_a = 2 N_Si gives the same results as the mode on all 13 curves (within about
  1 point): the mode is the old rule made five times weaker, with the density fixed by atom
  conservation; no new behaviour. Not adopted.

### Phase 5w - phosphorus 140 keV against Posselt et al. 2003 (branch phase5w-posselt2003)
- Eight SIMS curves digitised (data/posselt2003): on axis and 7 deg, 5e13 and 5e15, RT and 300 / 350 C.
- Hot curves (no damage model): the IMSIL P stopping with 15 A oxide PASSES (all four curves within
  10 %, after a digitising gap was closed; first version: 3 of 4); srim 11-22 % too shallow on axis.
  RT curves: no pair passes. RT curves: default de-channeling
  rule 20-33 % too shallow on axis at both doses and gives the wrong sign of the temperature effect
  at low dose; the weak rule (interstitial mode, or the old rule with rho_a = 2 N_Si) with IMSIL
  stopping and 15 A oxide has all 12 levels within 10.3 % and the right sign; without oxide it is up
  to 29 % too deep. Neither oxide (Herzog, Posselt) was measured.
- PENDING USER DECISION: a named phosphorus setting (IMSIL stopping + interstitial mode, vacant
  sites removed, f_rec 0.8, N_sat = N_Si)? Evidence: Phases 5n, 5r, 5u, 5w (no complete pass anywhere).

### Phase 5x - arsenic and 5 keV boron against Cai et al. Figs. 4-6 (branch phase5x-cai-arsenic)
- Arsenic, 1e13, damage off: srim fits both off-axis curves (15, 100 keV at 8/30); on axis nothing
  fits (15 keV 15-36 % too shallow; 50 / 180 keV wrong shape). None of the eight unverified Hobler-table
  readings for arsenic is singled out.
- Arsenic with the DEFAULT dose model at 1e13: off axis at 15 keV, where srim is right without damage,
  12-22 % too shallow (absolute levels); on axis 34-47 % too shallow (contains srim's own stopping
  error): the default rule de-channels arsenic far too strongly already at 1e13. The right strength
  for arsenic is not determined.
- Boron 5 keV: the preset fits both curves if the oxide was about 16 A (not stated for those
  samples; with 3 A both stoppings are far too deep at the maximum); srim 16-19 % too shallow in the
  on-axis tail.
- PENDING USER DECISION (evidence from 5r, 5u, 5v, 5w, 5x): the default strength of the de-channeling
  rule (rho_a = 2e22 cm^-3, from the MCIMPL theses; ONE number for all species) is too high for
  phosphorus by about a factor five (with a thin oxide assumed) and too high for arsenic by an
  undetermined factor. Counter-evidence: for boron near axis at 8e15 the default is within 4 % and
  the five times weaker rule is 15-31 % too deep on a bare surface (Phase 5v; oxide unstated).
  A per-species strength, a new default, or the interstitial mode: the user's call; NOT done.

### Phase 5y - amorphous-layer thickness of the dose model (branch phase5y-amorphous-layers)
- With its existing criterion (20 % of the atom density) the default dose model gives P 140 keV,
  5e15: 284-304 nm against 280 nm stated (Posselt, RBS/C; both orientations, either stopping) and
  As 50 keV, 5e14: 641 A against 650 A (Tian, differential reflectometry): all within 10 %.
- That test is insensitive to the criterion (0.1-0.3 of the atom density all pass): it confirms the
  depth extent of the damage. Near threshold the default criterion (0.2) amorphises arsenic too
  early (layer at 2e13; Tian: threshold near 1e14); 0.4 would match Tian's RBS edges. Boron never
  reaches the criterion in this model (max 0.08 N_Si at 8e15; Tian: amorphous near 7e15).
- The de-channeling rule changes the thickness by under 1 % off axis and by 6 % on axis.
- Against Tian's RBS edges by his extrapolation measure (unstated normalisation) the model is 14-41 %
  too thick, as found for KADM in Phases 5c / 5d.

### Phase 5z - arsenic amorphous-layer thickness against Tian's measured points (branch phase5z-thickness-points)
- 13 measured points of Tian Fig. 3 (RBS, differential reflectometry; 15-180 keV, 1e14-8e15).
- Code criterion (0.2 of the atom density): 11-17 % too thick against RBS at 5e14-8e15, 65 % at 1e14
  (0 of 6 RBS points within 10 %); a criterion of 0.4 fits 5 of 6 RBS points (and none of the
  7 reflectometry points). In this model criterion and retained damage are one knob (0.4 at f_rec 2.1
  = 0.2 at f_rec 0.92): the RBS points ask for about 2.3 times more generated damage at the edge.
  Reflectometry and RBS disagree with each other; growth with dose is right against RBS at 180 keV
  and too slow against reflectometry at 15 / 50 keV. UT-MARLOWE's own points are 9-14 % above RBS at
  180 keV. Nothing adopted.

### Phase 5aa - arsenic into amorphous Si and arsenic 5 keV against Cai Figs. 7, 8 (branch phase5aa-cai-p11)
- Amorphous engine against a measured profile for the first time (As 180 keV into amorphous Si; one
  curve): the simulated profile sits about 60 A deeper around its maximum (Rp +4.9 %) and is 3-4 %
  narrower; everything within 5 % of the depth except the two rising-side levels (60 A = 12-21 %).
  SIMS depth origin, tilt and the density of the amorphous layer are not stated.
- As 5 keV in the crystal (oxide 3 A stated), absolute levels: srim fits off axis (10/22) within 4 %;
  on axis the tail is 16 % too shallow (40-47 % with a 16 A oxide); none of the eight table readings
  passes. On-axis error of srim for arsenic by energy: 5 and 15 keV too shallow (to -26 %), 50 keV
  +13 to -5 %, 180 keV +14 to +18 %: it changes sign with energy.

### amorphous_density input (branch amorphous-criterion)
- implant_si(amorphous_density=...): the criterion of amorphous_layers() separate from the
  de-channeling density; default unchanged (gate4 identical; pytest 78). Reads the damage profile only.

### Command line for the crystal engine (branch cli-crystal)
- `python -m openimplant crystal ION KEV DOSE --depth A [...]` runs crystal.implant_si and writes
  summary.json, profile.csv (atoms/cm^3 with standard error) and damage.csv; all options of the dose
  model are reachable; warnings for transmitted ions and for un-adopted options. No physics change.

### Phase 5ab - the Hobler-Poetzl 1991 boron sets (branch phase5ab-hobler-poetzl)
- hobler_table='hobler1991' / 'hobler1991_const' (boron; OFF by default; kernel f_var, earlier paths
  bit for bit; pytest 80). All three boron calibrations (preset, the two 1991 sets) pass the Cai
  <100> / 7/30 rule, fit the 5 keV curves and agree within about 4 points with each other from 5 to
  150 keV (simulation errors 0.1-0.8 %).
- None changes the two open boron items: 17 keV is 11-14 % too shallow with all three; <110> is
  31-66 % too deep against Cai's SIMS with all three, although the 1991 sets were calibrated on <110>
  data (ref. [7]: Hobler et al., NASECODE VII Proc., 85 (1991), not held). Choosing among the three sets
  does not help; they share k and have similar non-local shares. Preset unchanged.

### Phase 5ac - boron along <111> (Hobler et al. ESSDERC 90, Fig. 5) (branch phase5ac-hobler90-111)
- (111) wafer emulated on the (100) crystal. The preset (and the 1991 set) fit the SIMS edges within
  5 % at 17, 45, 100 and 150 keV with 10 or 20 A oxide; srim is 15-22 % too shallow.
- So the engine and the emulation work for boron along <111> (two edge levels; same source as the
  <100> edges, so a test of the engine, not of the parameters). The 17 keV shortfall seen along <100>
  does not appear along <111>.
- The <110> excess against Cai's Fig. 2 is one factor sqrt 2 (ratios 1.31-1.66): with depth normal
  to a (100) surface instead of along the beam the same runs are within about 10 % (K1: -7 to +12 %).
  Cai's caption says zero tilt (a (110) wafer), so either a coincidence or the sample geometry is
  not as captioned. Open (MISSING.md).

### Phase 5ad - tilt series near <111> (Hobler et al. ESSDERC 90, Fig. 4) (branch phase5ad-tilt-series)
- B 150 keV at 0 / 0.4 / 0.8 / 1.2 deg from <111>: the peak-to-shoulder ratio agrees within 0.1 decade up
  to 0.8 deg and passes through 1 at 0.78-0.80 deg (SIMS 0.87 deg; inside reading + angle accuracy). At
  1.2 deg it is 0.16-0.25 decades low at fixed depths (no candidate passes the four-tilt rule), but
  only 0.08-0.15 once the windows follow the 3 % range deficit of Phase 5ac: a depth-scale effect.

### Phase 5ae - boron 80 keV on axis at 2e15 / 5e15, Tian Fig. 10(b) (branch phase5ae-fig10b-hidose)
- With the preset and a 16 A oxide (Cai's simulation setting, assumed for these samples): default
  de-channeling rule within 7 % at every level of both curves, weak rule within 10 % (deep side at the
  upper levels), no damage 5-15 % too deep (1.6 million ions; with 204,800 the deepest levels had too
  few ions for the rule). Boron on axis is compatible with both strengths, slightly nearer the
  default; the lever is short.

### Phase 5af - boron through screen oxides, magnitudes (Park et al. 1991) (branch phase5af-park-magnitudes)
- B 80 keV, 1e14, bare and through 10 / 20 / 40 nm of thermal oxide, at 0/0 and 7/30: with the preset
  every level of all eight curves is within 5.6 % of the SIMS readings (PASSES the pre-set rule; also
  with 16 A native oxide on the bare wafers and with 0.5 deg divergence); the oxide-induced shifts
  come out at -1354 A (SIMS -1135) and +687 A (SIMS +802), i.e. 119 % and 86 % of the measured size (98 %
  and 70 % with divergence). srim fits one curve of eight. The Fig. 3 oxide curves are close together
  (their fit is weak evidence; the shift is the informative number); the preset's error drifts from
  +2 % bare to -3 to -6 % through 40 nm.

### Phase 5ag - boron 35 keV: bare, 40 nm oxide, preamorphised (Park et al. 1991, Figs. 6, 8) (branch phase5ag-park-35kev)
- Preset: bare 0/0 within 5 %; through 40 nm within 3-9 %; bare 7/30 11-18 % too shallow two decades
  below the maximum: no pass (3 of 4). The two ranges exist because Figs. 6 and 8 of the paper label
  the same pair of curves in opposite ways (MISSING.md); both assignments are given. srim: 0 of 4
  (9-24 % too shallow).
- Amorphous engine against the preamorphised profile: +1.4 % at 1e18, -7.3 % at 1e17. Residual
  channeling behind the randomising oxide: preset 87-93 % of the measured size.
- Open: the bare 7/30 tail at 35 keV (11-18 % short here; Cai's 7/30 curves at 15-35 keV are -5 to -10 %,
  inside the tolerance); at 80 keV it fits.

### Phase 5ah - phosphorus 25 keV, (110) wafers off axis (Herzog et al. 1995, panels b, e, f) (branch phase5ah-herzog-panels)
- Lowest-dose curves of panels b (7 deg from [100]), e ({111} plane), f ([211]) digitised; the (110)
  wafer emulated on the (100) crystal (depth = projection on [110]).
- Pre-set rule (every level within 10 %): nothing fits all three panels. b fits with 10 A oxide (weak
  rule, no damage, srim); e and f fit with nothing.
- e and f: the IMSIL P set gives the measured shape (peak plus long shoulder); concentration on the
  shoulder, simulation / SIMS: default rule 0.9-1.1 (e, no oxide), 1.0-1.7 (f, no oxide), 0.3-1.15 (10 A);
  weak rule with 10 A 0.8-1.3. srim: shoulder 30 % too short along [211].
- WITHDRAWN (Phase 5ai): a 30 % deficit of the SIMS curves against the stated dose reported here was
  an artefact (the digitised curves lack their maxima); with the maxima read in they agree.
- Emulation error found and corrected after the first result (damage dose must be scaled like the
  oxide); verdicts unchanged.
- CAVEAT ADDED TO PHASES 5n, 5r, 5u: panel a (tilt 7) was run at twist 0 (beam in a {110} plane) and
  fits there; at twist 45 it is 22-33 % too shallow; other twists not run; the paper does not give
  the rotation reference. Panel c (on axis) does not depend on twist.
- Not done: mid and high dose of b, e, f; beam divergence rows.

### Phase 5ai - Herzog 1995: wafer rotation of the 7 deg panel; SIMS scale against the dose (branch phase5ai-herzog-twist-scale)
- SIMS integral against the stated dose, maxima read by eye: panels a and c at all three doses
  0.92-1.04 of the dose; b, e, f (added) 0.87-0.98. All agree with the simulation's content within
  0.90-1.06. The Phase 5ah "30 % deficit" is withdrawn (digitising artefact).
- Panel a at twist 0 / 22.5 / 45: the default de-channeling rule is too shallow at 1.2e14 and 1.2e15
  at every twist (1-2 of 10 levels within 10 %), the weak rule closer at every twist (3-9 of 10):
  the Phase 5r conclusion does not depend on the unstated rotation.
- The lowest dose fits only at twist 0 (beam in a {110} plane); 18-32 % too shallow at 22.5 and 45
  with any damage setting.
- None of the 12 combinations run fits all three doses of panel a; nearest: twist 0, weak rule, 10 A
  oxide, 11 of 13 levels within 10 % (misses +12.6, +12.9 % at the middle dose).
- e and f hold 0.90-0.91 of the simulated content: inside the pre-set rule, about 10 % low.
- Known weakness of the data files: data/herzog1995/*_sims_lowdose.csv do not contain the maxima and
  (b, e, a) hold a few stray points near the surface; use them for level depths behind the maximum
  only; peak_points.csv has the maxima as read by eye. Panel d and the higher doses of b, e, f were
  not checked.

### Phase 5aj - B 35 keV and As 50 keV along [001], HF-cleaned (Posselt et al., FZR-448, 2005) (branch phase5aj-fzr448)
- SIMS curves read exactly from the vector figures (data/posselt2005; integrals 0.96-1.05 of the
  fluences). Nominal oxide 5 A = the authors' assumption.
- Boron 2.3e13: preset fits (+1, -2, -3 %), srim 16-23 % too shallow. Boron 5.6e15: default rule 13-21 %
  too shallow near the top in every row; weak rule 12-21 % too deep with 0-5 A oxide and no
  divergence, within 8 % with 15 A or 0.5 deg. (Tension with Phase 5ae, where the default was within
  7 % at 80 keV.)
- Arsenic: data show the dose effect starting between 1.2e12 and 1.2e13. srim stopping: fits 8.1e10,
  not 1.2e12 with the default dose model (which already de-channels there); without damage four of
  five levels are within 10 % and the deepest is 18 % short: simulated profiles end near 450 nm,
  SIMS (and the paper's Crystal-TRIM) run beyond 500 nm.
  Default de-channeling rule 18-45 % too shallow at 1.2e13-1.3e14 (17-51 % in every oxide row); weak
  rule fits 7.6e13 and 1.3e14 and misses 1.2e13 by one level (-12 %) at 5 A; too weak at 0 A (up to
  +22 %), too strong at 15 A (-10 to -23 %).
- Arsenic is very sensitive to the oxide (0 / 5 / 15 A: +35 / +3 / -16 % at the top level of 8.1e10); the
  verdict on the rule does not depend on it.
- Not done: the two implant sequences of the report (B then As, As then B): no sequence of crystal
  implants in this code.

### Phase 5ak - implant sequences in the crystal (branch phase5ak-implant-sequence)
- New option, OFF by default: implant_si(prior_damage=earlier result, prior_rule='continue' | 'sum').
  Same depth, oxide and damage model required. Default path bit for bit (82 tests, gate4, cached runs).
- Against Posselt 2005 Figs. 1(b), 2(b) (ratio of depths with / without the pre-implant): weak
  de-channeling rule reproduces 5 of 6 curves at 5 A oxide (mean deviation 4-5 %); default rule 0 of 6
  (13-28 %). The two hand-over rules are not distinguished by these data.
- That is the CHANGE caused by the first implant. In absolute depth (weak rule, 5 A): boron after
  arsenic within 9 % at every level; arsenic after boron has misses of 11-22 % on every curve.
- Same report and assumed oxide as Phase 5aj: not independent of it.
- Not done: sequences with dechanneling='interstitial' or damage_model='tian1997' against data (they
  are only tested for consistency: zero prior, split dose); a
  command-line form; Tian 1997 Figs. 5, 6 (As + B, Si + B: scan too poor to digitise).

### Phase 5al - arsenic table readings against Posselt's low-dose arsenic (branch phase5al-arsenic-tables)
- After a web search (2026-11-16) found no open arsenic channel stopping (MISSING.md), the eight
  readings of the TU Wien table already in the code were tested on the exact Posselt curves.
- One reading of nine candidates passes the pre-set rule (damage off at 8.1e10 and 1.2e12),
  marginally (a_keV_H; deepest level -9.9 +- 0.6 %), at the assumed 5 A oxide only. With the weak
  de-channeling rule at every fluence it is within 10 % on four of the five single arsenic curves
  and -10.4 % at one level of the fifth (srim: three of five). It failed Cai's curves in Phase 5x,
  but that phase ran with damage off, which on axis at 1e13 is not a safe premise (Phase 5aj): the
  readings with the weak rule against Cai is the open check. Not verified, not adopted.
- CAVEAT ADDED TO PHASE 5x (2026-11-16): its Part 1 (arsenic stopping judged with damage off at 1e13)
  assumed damage is small there; Posselt's data show a 23 % dose effect on axis between 1.2e12 and
  1.2e13. Its on-axis verdicts ('no reading fits') were re-examined with the dose model in Phase 5am
  (below): still no reading fits all curves.
- Web search also found Hoessinger sect. 4.5.1: MCIMPL uses stored damage as the initial damage of
  the next implant step (= prior_rule='continue'); recorded in SOURCES.md.

### Phase 5am - arsenic candidates with the dose model against Cai's curves (branch phase5am-arsenic-cai-damage)
- Independent check of Phase 5al: NOT CONFIRMED. a_keV_H with the weak rule fits none of Cai's five
  arsenic curves (16 A oxide); without damage it fits the 50 keV on-axis one.
- Default de-channeling rule: fails every curve with every stopping (on axis 16-47 % too shallow), as
  on Posselt's samples: too strong for arsenic at 1e13 on both data sets.
- Default rule also fails Cai's on-axis curves at 5 and 10 A (additions): too strong for arsenic at
  1e13 on both data sets, whatever the oxide tried.
- Weak rule: Cai's 180 keV curve agrees with Posselt (brackets the SIMS between 5 and 16 A, fits at
  10 A; no damage 14-64 % too deep). Cai's 50 keV curve does not fit with the weak rule at 5, 10 or
  16 A (profile too steep); without damage the table readings fit it at 16 A. The two measured
  50 keV profiles differ in shape (Posselt 24 % deeper near the top, 7 % in the tail).

### Phase 5an - presets for phosphorus and arsenic (branch phase5an-presets)
- By the user's decision (2026-11-16): preset='phosphorus_imsil' and preset='arsenic_weak', opt-in,
  defaults unchanged (83 tests; gate4 and cached runs identical; the presets reproduce the validated
  runs bit for bit). README.md has the table of recommended settings and their limits.
- Sequences with the presets as they are: 1 of 6 measured curves (boron_imsil keeps the default
  rule); with the weak rule in the boron step too, 5 of 6 (Phase 5ak). README says so.
- Not compared with any measurement: amorphous_layers() with the two new presets; arsenic above
  5e14 off axis / 1.3e14 on axis.
- Decisions 1 and 2 of CONTINUE.md are closed by this (no default was changed). Decision 3
  (amorphisation criterion) is unchanged and still the user's.

### Phase 5ao - arsenic channel stopping (branch phase5ao-arsenic-hobler-murthy)
- The figures of Hobler and Murthy alone do not give a complete arsenic set (no q, no reference energy).
- A web search found it printed: Bohmayr, dissertation TU Wien 1995, Table 2.5 (As: 1.00, 0.40, q = 0,
  0.30), in agreement with the figure readings. Now in the 'imsil' table, opt-in; 84 tests; default
  path bit for bit. The conditions of the fit (energies, doses) are not known.
- Against the data: deep tail repaired (1-3 % instead of 12-18 % short); top of the low-dose on-axis
  profiles 11-13 % too shallow. With the weak rule on Posselt's five fluences: 3 of 5 with either
  stopping, the misses in different places.
- Open for the user: whether preset 'arsenic_weak' should use this stopping (CONTINUE.md).
- Also read: the IMSIL manual 2021 (confirms the boron and phosphorus stopping sets; gives f_rec
  defaults B 0.3, P 0.8, As 2.0) and Bohmayr's Table 2.6 (As: N_sat 5e22, f_rec 2.0).

### Phase 5ap - Bohmayr's SIMS profiles with stated 10 nm oxide (branch phase5ap-bohmayr-sims)
- Seven profiles digitised from the dissertation's figures (data/bohmayr1995).
- Depth origin checked on the profile maxima: the SIMS depth starts at the oxide surface.
- boron_imsil fits B 40 keV (within 6 %, with the twist read as 0 = 180; with 45 one level is at
  -13 %); arsenic_weak fits As 50 keV (within 8 %; against the default the gain is only 2-5 points); phosphorus_imsil
  is within 4 % at five of six levels of P 50 keV (one level +14 +- 7 %); the default is 9-24 % too
  shallow in all three tails.
- Phosphorus: the gain comes from the weak rule, not from the stopping or f_rec / N_sat (additions).
- As 30 keV at 30 deg tilt: every setting 10-14 % too shallow, the maximum itself by 13 %. Investigated:
  the amorphous engine shows the same, and at 7 deg tilt both engines match the measurement; but the
  dissertation's own simulation at 30 deg is within 3-6 % of the SIMS. Not specific to the crystal
  model; open between figure geometry, a simulator difference at 30 keV through thick oxide, and
  the SIMS depth scale.
- B 5 / 10 keV, bare: 13-30 % too deep against one SIMS curve; a second SIMS of the same implant lies
  deeper; no verdict.
- No code change.

### Phase 5aq - range against tilt angle (branch phase5aq-tilt-range)
- Claudio's thesis (Surrey 2004): SIMS R_p at tilt 0-60 deg, Sb 70 keV and B 10 keV in pre-amorphised Si.
- Amorphous engine: antimony ratios R_p(tilt) / R_p(0) within 2-5 % at 15, 30, 45 deg; boron within 1 % at
  15 deg, 5-8 % off at 30 and 45 deg (measured falls faster than cos(tilt)).
- Pre-set verdict MIXED (four of six ratios agree; boron at 30, 45 deg does not, measured shallower).
- Antimony shows that the measured range follows cos(tilt): a true 30 deg implant is at about 0.84 of
  the untilted depth.
- The As 30 keV / 30 deg question of Phase 5ap stays OPEN: these wafers have no arsenic and no thick
  oxide. The thesis cites Antony and Keenan (JVST A 13, 1321 (1995); not read): TRIM underestimated
  range and peak location for tilted arsenic. No code change.

### Phase 5ar - BF2, model A (branch phase5ar-bf2)
- implant_si('BF2', E0, dose, bf2_damage='bohmayr'): boron at 0.2247 E0 with f_rec 1.2, N_sat 5e22; opt-in,
  refused without the source name; fluorine not followed, no fluorine profile. 85 tests; default path
  bit for bit. Command line: `crystal BF2 KEV DOSE --bf2-damage bohmayr`.
- Verdict (with boron_imsil): fits 2 of 4 curves, one of them marginally (+9.6 % against a 10 % rule and
  about 1 % reading error). The robust result: at 5e14-2e15 near the axis boron alone is 28-41 % too
  deep, model A 3-10 %. Too strong at 5e13 through 10 nm oxide (Bohmayr: 12-15 % too shallow, boron
  alone fits); whether model B would change that is untested. Tian's 1e13 curve fits with nothing (unknown oxide).
- Not done: model B (fluorine followed), amorphous layers for BF2 (Tian Figs. 7b, 8), a preset.

### Phase 5as - BF2 amorphous-layer thickness (branch phase5as-bf2-thickness)
- Model A against Tian's eleven measured points: fitted 2 of 5 RBS points and 0 of 6 reflectometry
  points with the code's criterion. Layers too thin: 25-49 % at 5e14, 10-28 % at 15 and 35 keV; right
  only at 65 keV, 2e15-8e15, against RBS.
- Addition: at 5e14 the damage reaches only 0.24-0.26 N_Si; with the criterion 0.1 N_Si (Tian's own) nine of
  eleven points fit (15 keV stays 21 % too thin). So mostly the amount of damage against the threshold.
- One pre-set count turns on 0.2 nm of rounding (35 keV, 8e15: 69.8 read, 70 listed).
- "Boron alone gives no layer" is forced (its N_sat 4e21 is below every threshold); it shows nothing.
- Arsenic wanted about 0.4, BF2 about 0.1: a single criterion cannot serve both (the user's decision 3).

### Phase 5at - junction depth against tilt angle, 0-60 deg (branch phase5at-tilt-junction)
- Amorphous engine against Claudio's pre-amorphised wafers: X_j (depth at 1e18) within 7 % for B 10 keV and
  3 % for Sb 70 keV at all five tilts; boron dose loss at tilt reproduced.
- Crystal engine, B 10 keV, boron_imsil: on axis -2 % (bare); 45 and 60 deg within 7 % (except along <110>);
  15 and 30 deg 11-31 % too shallow at every twist and oxide, also without the dose model. Pre-set
  verdict: 1 of 4 tilts fits.
- The thesis's own simulator (SSUPREM4 Monte Carlo) follows the measured tails at 15-60 deg (its figures,
  by eye). So the 15-30 deg miss leans towards this code (too little channeling at intermediate tilts
  for 10 keV boron), not towards the data. Cause unknown: OPEN, a candidate for a diagnosis phase.
- The level 1e18 for boron's X_j is supported by a figure, not by a statement.

### Phase 5au - amorphous layers from deposited energy (branch phase5au-energy-criterion)
- Opt-in: result.amorphous_layers(criterion='energy') (Bohmayr chapter 5; B, Si, P, As); 86 tests; default
  path bit for bit; no kernel change.
- Corrected after review (the first run used the raw nuclear transfer and a perfect-crystal reference;
  now the damage energy and a randomised-lattice reference, which reproduce the dissertation's Fig. 5.3:
  21.9 against 21.8 eV per A for 300 keV silicon). The verdict did not change.
- Against the measured thicknesses it does WORSE than the default: arsenic 0 of 13 points (default 2 of 13),
  10-54 % too thin, no layer at 1e14; phosphorus 140 keV 24-29 % too thin (default fits).
- Reason from the equations: the published position dependence stops the layer growing with dose.
  Conjecture, not tested: recoil energy is left at the collision site in this code.
- Not recommended for use; decision 3 unchanged.

### Phase 5av - diagnosis: boron 10 keV at 15-30 deg tilt (branch phase5av-tilt-diagnosis)
- 45 runs, one change each: no setting reaches the measured junction depth (177 nm at 15 deg; this code
  119-164 nm). Tilt, twist (beyond the planar channel at twist 0), beam divergence, pmax and the collision
  rules do almost nothing; damage and lattice vibration move it by a third of the gap.
- Addition: at equal concentration per dose Bohmayr's crystalline 10 keV profile at 7 deg (128 nm, which this
  code matches within 6 %) and Claudio's at 15-30 deg (177, 157 nm) disagree with each other by the size of
  the gap, against what tilt and dose should do. Not shown to be a general low-energy weakness of the
  code; Claudio's 15-30 deg junction depths are not reproduced and no option closes the gap.

### Phase 5aw - boron at tilt 0, 4, 9 deg with stated rotation (branch phase5aw-klein-tilt)
- Klein, Park, Tasch (IEDM 1990), Figs. 3, 4: boron 15 and 35 keV, 1e13; 36 crossing depths read from the figure.
- Preset, bare, off axis: 4 of 8 curves fitted; misses of 10.6-14 %. With a 15 A oxide (sensitivity): 8 of 8
  within 8 %. On axis: 15 keV within 7 %, 35 keV 3-10 % too deep; default 11-21 % too shallow.
- No 20-30 % shortfall as against the Surrey wafers: those remain the odd data set (Phase 5av).
- Phase 5aw additions: with a 15 A oxide the on-axis curves fit too (within 5 %): all twelve within 8 %, one cell
  uncertain; with 0.5 deg divergence 6 of 8 bare; the oxide is not stated, so this is a sensitivity, not a verdict.
  The overlay of the crossings was not inspected (context limit of the session): do it first in a new session.

### Sources read on 2026-11-16 (sixteen files supplied by the user)
- Six papers read in full, two dissertations in part, four held unread, three second copies, one abstracts page:
  refs/IEEE_PAPERS_NOTES.md (last section), SOURCES.md.
- New for Phase 5aw: divergence 0.5 deg stated; rotation reference agrees with twist; oxide of the boron wafers still open.
- Phase 5aw overlays inspected: all 36 points on the curves.
- New validation data, not yet used: arsenic against tilt 0-10 deg (Yang 1992); BF2 against tilt, rotation and dose (Gupta 1992).

### Phase 5ax - the Klein boron curves with the stated divergence and an inferred 10 A oxide (branch phase5ax-klein-conditions)
- Preset, 10 A oxide (inferred, not stated for these wafers), divergence 0.25 deg (= cone of half angle 0.5 deg, stated):
  7 of 8 off-axis curves fitted, 1 undecided (15 keV at 30 / 4: 9-10 % too shallow at all levels), none missed; both on-axis
  curves within 6 %. With the other reading of the divergence (0.167 deg): 6 fitted, 1 undecided, 1 missed.
- By the plain rule of Phase 5aw (no borderline class): 7 of 8 at either reading (bare 4, 15 A oxide 8).
- By the rule fixed beforehand: this code is not too shallow off axis at low energy on this data set (15 keV, tilt 4-9 deg),
  at the verdict setting only; with the 0.167 deg reading, and bare, the same rule says "undecided".
  The Surrey wafers (Phase 5av) remain the odd data set.
- Correction: Phase 5aw's "all twelve" curves were ten distinct curves (the on-axis curve is drawn in both panels).
- No code change; nothing adopted.

### Phase 5ay - BF2 35 keV dose series (Gupta et al. 1992, Fig. 3a; branch phase5ay-gupta-bf2-dose)
- First BF2 data with stated oxide (1 nm), divergence (0.5 deg half angle) and wafer temperature (-20 C). 19 depths read.
- By the rule as fixed (102,400 ions): model A fits 0 of 4 dose-affected curves; two of those misses are lack of ions at
  8e15 (level 1e18 = 3 ions per bin).
- Addition with 1,638,400 ions (all curves): model A: 8e15 on axis FITTED (six levels within 6 %), both 8 / 30 curves inside
  10 % but borderline (undecided), 1e14 on axis 9-15 % too deep. Boron alone: 1e14 at 8 / 30 fitted, the other three 14-59 %
  too deep. Model A needed on one curve, formally "harm" on one (undecided at -8 % where boron alone fits).
- 1e13: 8 / 30 fitted; on axis 12-15 % too deep. The simulation separates the two orientations 5-17 % more than measured,
  same sign at every level, but within the combined depth error of two SIMS craters (10 % each).
- At 8e15 the two orientations coincide above 1e19 as measured (only with model A).
- R7 finding: jackknife errors of 102,400-ion runs understate the scatter of level depths (up to 8 errors against the
  16-times-larger run; two seeds of the large run agree within 2.5). Choose the ion number from the lowest level
  (dose / (ions x bin) well below it); earlier phases with few ions per bin at their lowest levels were not re-examined.
  (Explained and corrected in Phase 5az, below.)
- No code change; nothing adopted.

### Phase 5az - errors of level depths; screening of earlier verdicts (branch phase5az-error-check)
- No dependence of the simulation on the ion number was found (bounded at about 2 % of the depth: eight seeds at 102,400
  ions agree in the mean with 1,638,400; that run agrees within 0.3 % with 6,553,600); the level reading is not biased.
- The jackknife error logged for a single run is right on average but erratic (2.5 to 63 A for a true 18 A): single
  logged errors can be several times too small. True scatter at 102,400 ions: 0.6-2.3 % of the depth.
- Screening of Phases 5k, 5aw, 5ax, 5ar from their cached runs: no verdict changes; exposed are the levels already
  recorded as marginal and the two 7 / 30 curves of Phase 5k (fit by about one honest error).
- The exposed levels re-run with 16 times the ions (5k 7 / 30 at 15 and 35 keV; 5ar Tian 5e14; three 5aw curves): every
  state unchanged, depths moved by at most 1.1 %. Phase 5ay with honest errors: model A fits 1e14 at 8 / 30 too (no harm).
- Generic screen of 5af, 5ag, 5p, 5s, 5n, 5r, 5w, 5aj, 5am: statistical errors 0.3-1.3 % typically, under 3 % for nine levels
  in ten; the phosphorus and arsenic phases have many logged deviations within that distance of a 10 % line (not re-run).
- KNOWN ISSUE (R7): logged jackknife errors of level depths in all
  phases are unreliable one by one; use disjoint subsets or seeds in later phases.

### Phase 5ba - arsenic against tilt and rotation (Yang et al. 1992, Fig. 1; branch phase5ba-yang-arsenic-tilt)
- First arsenic data with stated oxide (1 nm) and divergence; 56 depths read from three panels; 819,200 ions per run.
- Verdict as fixed, preset 'arsenic_weak': 5 of 12 curves fitted, 1 undecided, 3 missed within 20 %, 3 missed (tilt 0: 0 of
  3; tilt 2: 1 fitted, 1 undecided; tilt 10: 4 of 6).
- Read by energy (after the result): off axis at 50 and 180 keV the preset holds (five of six fitted; rotation effect
  reproduced); on axis there it is 9-20 % too shallow below 1e17 (no channel stopping); at 15 keV nothing fits.
- Optional channel stopping + weak rule: repairs both on-axis curves at 50 and 180 keV (within 8 %); WORSE at 15 keV off axis.
- Default: none of twelve (up to 46 % too shallow).
- OPEN: arsenic at 15 keV, 1e14 (15-23 % too deep at the upper levels off axis): damage-rule strength, oxide (only
  "estimated", no oxide row run) or the data: the drawn 15 keV curves hold at most 75 % of the stated dose and their
  maximum is 2.4 times below the simulated one, so the level comparison there is not clean.
- No code change; nothing adopted.

### Phase 5bb - boron from BF2 at 1e13: concentration at fixed depth against tilt (Gupta 1992, Fig. 4; branch phase5bb-gupta-contours)
- 19 contour readings; simulation on a half-degree tilt grid at rotations 0 and 45; 409,600 ions per run.
- 35 keV (boron at 7.9 keV): on axis 1.2 times the map, beyond 4 deg 0.37-0.55 times: the simulated concentration falls
  faster with tilt (factor 2.2 end to end). Every such miss is within the paper's 10 % depth scale.
- 65 keV (14.6 keV): six of seven judged points within a factor 1.5 (one at 0.56); along rotation 45 the fall is also about
  twice too fast, along rotation 0 not (planar plateau beyond 6 deg, consistent with the map).
- A 10 % change of the depth moves the trend by 0.1-0.4 in log10: the map cannot decide the question.
- Verdict by the rule fixed beforehand: mixed. Same sign as Phase 5ay. No code change; nothing adopted.

### VALIDATION PHASE CLOSED (2026-11-16, after Phase 5bb; branch phase5bc-close-validation)
- All planned comparisons done; SCORECARD.md and the README settings page carry the state at the close.
- pytest: 86 passed at the close. No package code changed since Phase 5au.
- NEXT MILESTONE: not set. It is the user's choice (CONTINUE.md lists the candidates).

### Phase 5bd - boron 15 keV on axis, dose series (Klein 1991, Fig. 3a; branch phase5bd-klein91-boron-dose; after the close)
- 11 depths from four SIMS chains (1e13, 5e14, 2e15, 8e15; normalised profiles). New: 5e14 and 2e15 on axis.
- Preset + default rule, 10 A oxide (inferred): 3 of 4 fitted (both new curves); 8e15 9-13 % too shallow; bare: all four fit.
- The weak rule (10 A oxide) is 8-27 % too deep at 2e15 and 8e15: at 15 keV the default rule is far closer; at 8e15 it is
  slightly too strong if the oxide is the 10 A that Phase 5ax favoured. Posselt's 35 keV on-axis curve goes the other way.
- The 1e13 and 8e15 curves are not independent of Klein 1990 (5aw / 5ax) and Tian Fig. 9a (5p / 5s; there bare, 2-5 % RMS).
- No code change; nothing adopted.

### Correction (2026-11-16): package error estimates
- The errors of percentiles and of the KADM amorphous-layer depth were examined when the gates were first run on the PC
  (validation/pc_run/error_check_orderstat.log, the estimators the gates use: median ratio 0.99, range 0.45-1.54;
  error_check_amorph.log: single values of the amorphous-depth error off by up to a factor of about 3).
  Earlier statements here and in VALIDATION.md that they were "not examined" were wrong.

### Phase 5be - cone model for the beam divergence (opt-in; branch phase5be-cone-divergence)
- New option divergence_model='cone' (half angle; uniform in solid angle), default unchanged; pytest 87; gate4 and four
  cached runs reproduced exactly.
- Cone 0.5 deg against the Gaussian stand-in (sd 0.25 deg): about 1 % apart at most on the ten Klein boron curves (no state
  changes) and under 2 % on arsenic 180 keV at tilt 0 and 2 (addition): adequate where tested (not tested: BF2, high-dose boron).

### Phase 5bf - command line: seed and implant sequences (branch phase5bf-cli-sequence)
- `crystal ... --seed A B` and `--prior-damage DIR --prior-rule continue|sum`; damage.npz written by every run with damage.
- pytest 88; the command-line sequence equals the Python calls exactly. No physics touched.

### Phase 5bg - damage profile against RBS (Tian 1998; branch phase5bg-damage-rbs)
- Verdict (presets, the code's criterion 0.20 N): 2 of 7 RBS edges fitted (As and P at 5e14 off axis, about 3 %); default 3 of 7.
- As at 1e14: 34 % too deep (too early in dose). P near axis: preset 13 % too deep, default 1 %.
- KNOWN ISSUE made more precise: boron damage cannot exceed N_sat = 0.08 N in the dose model (40 % of the criterion); the
  RBS at 8e15 reads 85-90 % raw and 48-67 % above its background tail (how the background enters is not stated): too
  low in sign, size open. Kinetic model (single runs, cell fraction): 100 %, edges 21-61 % deeper.
- The METRIC and script were committed after the run had started (a slip; files unchanged from before the run).

### Phase 5bh - wafer orientations other than (100) (opt-in; branch phase5bh-wafer-orientation)
- `wafer='110' | '111' | (h, k, l)` with `flat=(u, v, w)` (required); the lattice is rotated in the kernel; default unchanged
  (pytest 91; determinism, gate3, gate4, gate_cascades, gate_kadm and four cached runs reproduced).
- The rotated path agrees with the default path for the same (100) wafer and with the (111) emulation; against the (110)
  emulation the fixed check FAILED (mean -2.1 %), and the diagnosis showed the emulation loses 4 % of the ions through
  its wrong (100) face; with those ions removed the two agree within 0.2 %. Merged with the failure reported.
- KNOWN ISSUE: the emulated results of Phases 5ac and 5ah are biased deep by up to about 2 % in mean / median (not re-run).
- Further checks (same (100) wafer through the rotated path): permuted axes, the dose model with oxide, the interstitial mode: all
  equivalent. stopping='density' refused on rotated wafers. The sign of `flat` matters (twist 0 tilts towards flat x normal).
- Not done: comparison with measurements on other wafers; speed of the default path not re-measured; kinetic model (100) only.

### Phase 5bi - Phases 5ac and 5ah re-run with the real wafer option (branch phase5bi-rerun-wafers)
- 54 rows, then (emulation) against now: no row changes between fits and not fits; the verdicts of both phases stand.
- Shifts: boron along [111] 0.1-2.7 points shallower (cause: Phase 5ac measured depth along the beam's (100) plane, not by
  projection; shown at 17 keV); phosphorus on (110) mostly under 2 points, up to 10 points at single shoulder levels
  (not separated from noise).

### Phase 5bj - boron along <110> on a real (110) wafer (branch phase5bj-cai-110)
- The excess against Cai's Fig. 2 stays: preset +32 to +56 % (the emulation's numbers within 0.1-3.4 points); times cos 45
  it is -7 to +10 %. Cause still open (sample geometry or a real <110> excess); needs independent <110> boron data.
- Run as a (100) wafer tilted 45 deg (a real geometry): within 10 % at six of seven levels.
- Speed of the default path after the Phase 5bh kernel change: 1-3 % slower (old and new kernel measured the same day).

### Phase 5bk - boron 20 keV on real (110) and (100) wafers, Hobler et al. 1995 (branch phase5bk-hobler95)
- Independent <110> boron data at last. Low dose: the preset fits in all four directions ([110] +1.2 / -3.4 %; [100];
  a (111) plane; [211]: every level within 6.3 %); srim is 8-46 % too shallow. The <110> excess of Phases 5k-5bj is NOT
  confirmed: it is a disagreement with Cai's Fig. 2 only (cause unknown; hypothesis: those samples were tilted (100) wafers).
- 1e14: within 8.5 % at every level (819,200 ions).
- 1e15 / 1e16 on axis: NOT fitted with the default rule (channeled part 2.4-3 times too small). The paper's mechanism
  (dechanneling='interstitial', f_rec 1/8, N_sat 4e21) fits 16 of 17 levels within 10 %, the weak rule 7 of 8 on the two
  curves it was run on; with both the channeled share at 1e15 is then 1.2-1.7 times too large. Klein's 15 keV series
  (Phase 5bd) sits mildly shallow with the default and 8-27 % too deep with the weak rule: one rule does not fit both
  sets within 10 %. Open; nothing changed.
- One digitisation error found after the result and corrected openly (Fig. 4, 1e15).

### Phases 5bl, 5bm, 5bn (branch phase5bl-boron-rule; the plan after Phase 5bk, steps 2-4)
- 5bl, boron at high dose on axis: NO single strength of the de-channeling rule fits both Klein 1991 (only 4e22 fits
  both of its curves; the default misses 8e15 by 10-13 %) and Hobler 1995 (4e22 and below fail; 7e22 fits 1e15 but not
  1e16; the weak rule 1e23 comes closest, one level at +11.8 %); the paper's mechanism is 8-29 % too deep for Klein. The
  two sets do not overlap (Klein at most 4e22, Hobler at least 7e22). Not in the model: dose rate, implanter, wafer
  temperature. Nothing changed; a preset for "Hobler-like" implants would be a fit to one data set.
  USER DECISION 2026-11-17: the rule stays as it is; no high-dose boron preset.
- 5bm, arsenic on axis at high dose (Yang 1996 Fig. 7): the SIMS curves cannot be read; no comparison.
- 5bn, BF2 layers at 5-20 keV: 1 of 3 new points fitted with the code's criterion (20 keV 1e15: -8 %). At 5e14 the
  simulated damage inside the measured layer lies at the threshold (median 0.17-0.23 N_Si at 5, 10, 35, 65 keV), so the
  thickness read from it depends strongly on the threshold; shown on one seed.
- pytest after Phase 5bk: 91 passed.

### Phase 6a - trajectory splitting (branch phase6a-splitting, 2026-11-17; the user: "Let's move to phase 6 and 7")
- New option, OFF by default: implant_si(split_depths=..., split_factor=...) (Yang et al. 1995, read in full; depths and
  number of copies are required inputs, no default). Result: SplitImplantResult with weighted entries; FIN refused.
- Default path bit for bit (gates of Phases 1, 3, 4, four cached runs); tests 91 -> 101.
- Gate: unbiased on three cases against cached runs of 409,600-819,200 ions (25 quantities, largest |z| 2.5; the first
  run failed formally on a 0 / 0, see VALIDATION.md); damage unchanged (8 seeds); 1 / 4 / 16 threads identical.
- Gain (addition, on the share of ions beyond a depth, where the unsplit error is exact): cost 2-3.5 times the run time;
  a LOSS for the part holding 99 % of the ions (0.3-0.9), 1.3-3 at the 0.1 % share, 4-17 at 1e-4, 10-37 at 3e-5. The
  first figures ("3-30 from two decades down", from level-depth errors of 8 subsets) are withdrawn. Other settings tried
  on one case are not clearly better.
- Sideways positions of split runs: tested (also wafer='110'). Run but NOT validated with splitting: interstitial mode,
  tian1997, cascades, prior_damage, BF2. Default-path speed 1-3 % lower after the kernel change.
- Not done: command line, tcad, implant_kadm; Schmidt's adaptive splitting rule (FZR-212, read) is not built; with
  Yang's rule the choice of depths is left to the user.
- Phase 6b (2-D / 3-D structures) and Phase 7 (user interface): NOT started; the user's scope answers are awaited.
- pytest after Phase 6a: 101 passed.

### Phase 6b - two-dimensional profile at a mask edge (branch phase6b-mask-edge, 2026-11-17; the user: "Ok do as you recommend")
- New module openimplant/mask2d.py: mask_edge(result, opening, edge_angle, mask_thickness, lateral_edges, depth_edges)
  -> 2-D concentration map with errors, lateral dose, reach of a contour. Post-processing of a finished run (implant_si,
  simulate_si, amorphous simulate); method of Hobler and Poetzl 1991 (sum of point responses, ideal mask). No existing
  module changed. edge_angle and mask_thickness are required inputs; a run with damage is refused unless
  lateral_damage='uniform' is named (R4).
- Gate: identities exact (1e-15), known answer |z| <= 2.3, directions and the towards / away trend PASS, SRIM cross-check
  PASS only under a 40-ion rule added after a formal FAIL on an empty bin (VALIDATION.md, all three logs kept).
- Against Hobler and Poetzl's figures (code against code, B 5 keV, their own stopping set): 1-D depth of the outermost
  contour within 1-2 nm; sideways reach under the mask from about 30 % shorter to 7 % longer depending on the bin size (mostly shorter; not resolved better than +- 10-20 nm); their three trends reproduced.
- No measured 2-D profile exists for an ideal mask (three Klein papers read in full): nothing here is checked against
  an experiment in the sideways direction.
- Not done: full 2-D shapes (trenches, steps), real mask edges, 2-D damage; splitting / KADM results; command line.
- pytest after Phase 6b: 110 passed.

### Phase 7 - a local page in the browser (branch phase7-browser-page, 2026-11-17; the user: "Ok do as you recommend")
- New: openimplant/webui.py, `python -m openimplant ui`, start_openimplant.bat (double-click). Standard library only,
  127.0.0.1 only, token + Host check, argument list (no shell). The page fills in a crystal implant, runs it as the
  command-line program, draws the profile with error bars, shows numbers, notes and refusals of the program as they are,
  keeps every run as an ordinary output folder in ui_runs/, and can draw several runs together.
- Command line unchanged (byte-identical outputs before / after); a run from the page gives the same files as the same
  command from a terminal; the form's defaults are the parser's defaults. pytest 117.
- Found and corrected on the way: a run name ".." passed the name check; a broken string in the page's script; after
  review: negative values (flat -1,1,0; a negative tilt) were refused by the parser; a run in progress outlived the
  page's server (now tied to it by a Windows job object, tested); the cancel test could not fail (rewritten).
- Not in the page: amorphous runs, the 2-D mask-edge map, splitting, KADM, tcad; no progress bar. Not verified: the .bat
  by double-click, other browsers.

### Phase 7b - mask-edge map from the command line and in the page (branch phase7b-mask-edge-cli, 2026-11-17; the user: "Keep working on something else")
- `crystal --save-ions` (ions.npz, OFF by default), sub-command `mask-edge`, and in the page a box to keep the ion
  positions and a card that draws the map. No physics added (mask2d.py unchanged). Default command line unchanged
  (cli_unchanged.log); command = Python bit for bit on (100) and (110) wafers; the damage refusal survives the file;
  nothing assumed (opening, edge angle, mask thickness, both grids required; tilt, twist, dose from the run). pytest 128.
- Not done: the map for amorphous (TRIM.IN) runs, for splitting and KADM runs; full 2-D shapes; dark colours and phone
  width of the new card not looked at.

### Phase 7c - amorphous implants from the command line and in the page (branch phase7c-amorphous-page, 2026-11-17)
- `python -m openimplant amorphous ION KEV DOSE --substrate M [--layer M,A ...]`: a wrapper around tcad.run (no new
  physics); command = Python exactly; `run` and `crystal` unchanged. The page: choice of target, amorphous fields, both
  kinds of run in one chart. pytest 141.
- Finding: binding energies of validation/cases.py differ from SRIM's example file (Si lattice 3 against 2 eV, O surface
  4 in effect against 2 eV): ion profiles identical; in the test case full-cascade vacancies 2.4 %, sputtering 45 %
  (VALIDATION.md, with a correction after review). Not changed.
- Not done: implant sequences and Pearson fits from the command line; `run TRIM.IN` in the page; per-layer densities.

### Phase 7d - progress of a run in the page (branch phase7d-progress, 2026-11-17)
- The user decided: the binding energies of the amorphous targets stay ("Do as recommended").
- The page shows, during a run: crystal: a bar, "dose step k of N" and an estimate of the time left; amorphous: the
  stage (pilot run / atom k of m), no percentage (not known). Engine: named argument progress=None in
  crystal.implant_si and tcad.run, used only when the page's server sets OPENIMPLANT_PROGRESS. Without it every command
  gives the same files and text as before; Gate 2 output identical. pytest 152.

### Phase 7e - a TRIM.IN file run from the page (branch phase7e-trimin-page, 2026-11-17)
- Third choice under Target: a TRIM.IN file made by SRIM. The file goes unchanged into the run folder and the existing
  command `run` is started on it (webui.py only; no command or engine file changed). Page run = terminal run.
- The dose asked in the page only scales the curve (range_ions x dose x 1e8 at bin centres); it is kept in page.json,
  not in the run's files. Errors: from the run's own number of groups; none shown when the run is too small. The curve
  counts per incident ion (checked on files where a quarter to nine tenths of the ions do not stop); a plot window set
  in the file is reported. pytest 166.

### Phase 8a - packaging, part 1 (branch phase8a-packaging, 2026-11-17)
- install_openimplant.bat + start_openimplant.bat with the small zip (tools/make_zip.py; 165 kB), pyproject.toml (command
  `openimplant`, wheel), requirements.txt, INSTALL.txt, `python -m openimplant.selfcheck`. The silicon density tables are
  now inside the package (openimplant/data/silicon_density; files unchanged).
- Both a fresh install of the zip and a fresh pip install of the wheel, in new folders outside the repository, give
  byte-identical outputs to the repository on this PC. pytest 172. Nothing published; no licence chosen (his decision).
- Finding: lunasrim 1.0.0 from PyPI differs from third_party/LunaSRIM-main in three files of lunasrim's own web page
  (not used); all 29 code and data files are identical.
- Next: Phase 8b, the standalone Windows program (a short trial first).

### Phase 8b - packaging, part 2: the portable folder (branch phase8b-portable, 2026-11-17)
- dist/OpenImplant2-portable.zip (108 MB; 313 MB unzipped): Python's official embeddable package 3.13.17 + the pinned
  packages + the program + start_openimplant.bat + PORTABLE.txt. Unzip and double-click; no Python install, no internet.
- On this PC: byte-identical outputs to the repository, also after moving the folder and with the PC's own Python hidden.
- Requirement found: Microsoft's Visual C++ Redistributable (numba names msvcp140.dll); both start-up scripts check it.
- Not tried: any other PC. Nothing published. Licence and audience: still the user's to decide.

### Phase 9a - adaptive trajectory splitting (branch phase9a-adaptive-splitting, 2026-11-17)
- implant_si(split_adaptive=N): Schmidt's criterion (FZR-212 pp. 26-29, read) applied to depth slabs and frozen per dose
  step; opt-in, Python only; openimplant/splitting.py holds the rule. One kernel addition (path-length tally behind a
  switch); default path and Phase 6a splitting bit for bit; all earlier gates unchanged. pytest 177.
- Gate: unbiased (25 quantities, largest |z| 2.31), damage and path length pass, same on 1 / 4 / 16 threads.
- Gain at N = 10: about 1-4 against unsplit at most levels (0.1 to 12; median 1.7), mostly not better than hand-chosen fixed
  depths (median 0.8).
  Its use is that only N has to be given. Not the rule as published (per cell): see METRIC.md.
