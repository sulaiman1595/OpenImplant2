# PROVENANCE

Rule: nothing enters the code without a row here. "L:" = lunasrim 1.0.0 file:function.
"P" = lunasrim docs/physics.md equation number. Status "ported" = in openimplant/kernels/trim_kernel.py, checked ion by ion against the reference (VALIDATION.md A).

## Phase 1: SRIM-equivalent physics (source = the frozen reference)
| Item | Source | Status |
|---|---|---|
| Atomic density N = 0.6022 rho / mean mass; L0 = N^(-1/3) | L: trim_setup.TrimTarget; P 5.1 | ported |
| Layer mean Z as integer, rounded half-to-even after each element | L: trim_setup.TrimTarget | ported |
| Screening length 0.8853 x 0.5292 / (Z1^0.23 + Z2^0.23); e^2 = 14.4 (layer) and 14.41 (pair constants) | L: trim_setup.TrimTarget; P eq. 2 | ported |
| Maximum impact parameter and free flight path | L: trim.TrimEngine.flight_path; P eqs. 16-17 | ported |
| Path cuts at layer boundaries, surface and plot window; "next two paths randomised" counter | L: trim.TrimEngine._layer_boundary, _surface, cnt518 | ported |
| Path = L x random (min L0) in full-cascade mode; L in quick mode; L0 in monolayer mode | L: trim.TrimEngine.flight_path; P 5.2 | ported |
| Impact parameter p = sqrt(R / (pi L N)) | L: trim.TrimEngine._run_ion; P eq. 18 | ported |
| Scattering: MAGIC for eps <= 10 (Newton, max 14 iterations, 3e-4), closed form for eps > 10; universal potential coefficients | L: trim.TrimEngine.magic; P eqs. 19-21 | ported |
| Lab angles, recoil angle, energy transfer, direction update | L: trim.TrimEngine.magic, new_direction | ported |
| Electronic stopping of an element (H, He, Li fits; heavy-ion scaling; Bethe with shell, Barkas, Bloch terms) | L: stopping.electronic_stopping_element, bethe; P eqs. 3-8 | reuse lunasrim to build tables |
| Phase factor 0.92 and fade-out with velocity; Bragg rule; compound correction | L: stopping.phase_factor, fade_correction; P eqs. 9-10 | reuse lunasrim |
| Stopping table: 1000 log-spaced energies, 1 eV to E0 + 1 eV, linear interpolation | L: trim_setup.TrimTarget.build_stopping; trim.TrimEngine.eloss | ported |
| Energy-loss straggling: uniform, Bohr width 177 Z1 sqrt(Z2 N) with relativistic factor, low-energy branch | L: trim.TrimEngine.eloss; P eqs. 22-23 | ported |
| Ion and recoils followed down to 1 eV | L: trim.TrimEngine (ef = 1) | ported |
| Quick damage: partition function with 0.01 and 0.1334, modified Kinchin-Pease thresholds, phonon bookkeeping | L: trim.TrimEngine.on_kinchin_pease; P eqs. 24-25 | ported |
| Full cascades: displacement if T > Ed, recoil energy T - Eb (not within 2 L0 of the surface), recoil flight L0, near-surface impact-parameter changes for Z < 21, 9 L0 surface rule, replacement rule | L: trim.TrimEngine.full_cascade, on_recoil_stop, replacement; P 5.5 | ported |
| Sputtering: planar barrier E cos^2 >= Es, reflection otherwise | L: trim.TrimEngine.full_cascade, on_recoil_surface; P 5.6 | ported |
| Default Ed / Eb / Es when missing in TRIM.IN | L: trim_setup.TrimTarget; P 5.6 | ported |
| 100 depth bins, path split over bins, depth tallies | L: trim.TrimEngine.binfrac, tally_ion_path, on_* ; tally.py | ported (2-D depth x lateral arrays and the sputter-energy histogram are not accumulated) |
| Range moments | L: trim.TrimEngine.on_ion_stop, ion_stats; output.py | ported |
| Stopping and range tables (PRAL integration) | L: sr.StoppingTable | call lunasrim, no port planned |
| TRIM.IN parsing, output file layouts | L: trimin.py, output.py | reuse / mirror |

## TRIM behaviours kept on purpose (they are what TRIM.exe does)
| Behaviour | Source |
|---|---|
| When the ion transfers less than Ed in a cascade mode, the cascade routine still runs with the first-recoil energy left over from the previous cascade (energy sums above 100 %) | L: trim.TrimEngine.full_cascade (re[1] only set if T > Ed) |
| Ion transfers below Ed are booked as ion phonons and again as recoil phonons when below 1 eV | L: tally_ion_path, on_phonon |
| `(d + N) / cx` path cut at the window edge (density added to a length) | L: trim.TrimEngine._surface |
| pi = 3.1415926; e^2 = 14.4 and 14.41 in different places | L: trim_setup |
| Random state restored after each cascade (types 1-3), so the ion path does not depend on its cascades | L: trim.TrimEngine.recoil |

## Deliberate differences of the fast engine from the reference
| Difference | Reason | Verified by |
|---|---|---|
| float64 everywhere instead of VB Single/Variant typing; standard math instead of x87 | speed; not needed for equivalence | VALIDATION A: same ions one by one |
| energy-grid powers tabulated instead of recomputed | speed | VALIDATION A |
| tallies accumulated un-normalised, per chunk of 64 ions | batch errors, thread independence | VALIDATION A, C |
| parallel mode: ion i starts 2^32 x i draws further along TRIM's own random sequence (jump-ahead by modular exponentiation, openimplant/rng.py); Phase 0 planned counter-based streams, this keeps TRIM's generator instead | thread-count independence; ion 0 = TRIM's first ion | VALIDATION B, C; tests |
| parallel mode: stale first-recoil energy reset at each chunk | chunks must be independent | VALIDATION B |
| EXYZ / COLLISON outputs, types 4-8 not ported | out of Phase 1 scope | refused / documented |

## Phase 2: TCAD outputs (openimplant/tcad.py, engine.beam_directions)
| Item | Source | Status |
|---|---|---|
| Concentration = dose x stopped ions per bin / (ions x bin width) | definition | done; error = scatter of 20 batches |
| Rp, straggling, skewness, kurtosis | Hoessinger diss. eqs. (3.3)-(3.7) | done; jackknife errors |
| Pearson differential equation and coefficients a, b0, b1, b2, A | Hoessinger diss. eqs. (3.16)-(3.22) | done; curve by direct integration of the equation |
| Tilt and twist | Hoessinger diss. sect. 2.2.4 | done; axes: x depth, y perpendicular to the primary flat, z parallel to it |
| Molecular ions: dissociation at the surface, E_atom = m_atom / m_molecule x E0 | Tian et al. 1998, sect. IV-C | done; masses = SRIM default ion masses |
| Beam divergence | none (input definition) | option, OFF by default |
| Implant sequences add linearly; no dose effects | consequence of every ion seeing the undamaged target | done; stated in outputs/docs |

## Phase 3a: perfect silicon crystal (openimplant/crystal.py, kernels/crystal_kernel.py)
| Item | Source | Status |
|---|---|---|
| Diamond lattice, a = 5.4307 A, 8 atoms per cell | Hoessinger sect. 2.3.1; basis positions: standard crystallography | done; density set to 8/a^3 for the stopping table too |
| (100) wafer, primary flat along [011], tilt/twist | Hoessinger sect. 2.2.4 | done |
| Thermal vibration: Gaussian, Debye amplitude, displaced perpendicular to the motion, 490 K | Hoessinger eqs. 3.139-3.142, sect. 4.4.1.2; Wittmann Table 3.1 | done; reproduces the table |
| Partner search, simultaneous collisions within 0.10 a, free flight = largest | Hoessinger sect. 4.4.1.2 | done |
| Extra thresholds (0.05 a, 0.15 a, 30 deg) | same | available, NOT default: fail the every-atom-once test as extracted |
| "Every atom ahead, previous partners excluded" rule | this code | default; justified by Gate 3 (collision rate 1.004 +- 0.003, depth within 1 % of the amorphous engine) |
| p_max = 2.35 A | Hobler et al. 1991 | default; results shift by a few % between 2.35 A and a (convergence parameter) |
| Simultaneous collisions: momentum transfers added, energy conserved | Hobler et al. 1991; Hoessinger sect. 4.4.2 | done |
| Binary collision, electronic stopping table, straggling | TRIM (Phase 1 functions reused unchanged) | done; stopping is the same in channels as elsewhere (known deficiency) |
| Damage estimate per recoil | TRIM's modified Kinchin-Pease (Phase 1) | tallied only; no accumulation |
| Hobler local / non-local stopping, Lindhard-Scharff k, Table 3.3 parameters | Wittmann eqs. 3.16-3.23, Table 3.3; Hoessinger eqs. 3.126-3.132, Table 4.1 | equations 3.17 / 3.20 read in full 2026-11-14 and match the code; parameters still UNVERIFIED (column a_U, unit of E, P/As/F tables); refuses to run unless the two unreadable choices are given explicitly |
| Stop energy 15 eV | none | this code's choice |

## Phase 3b / 4a: oxide on the crystal, dose effects (crystal.implant_si)
| Item | Source | Status |
|---|---|---|
| Amorphous oxide on top: Phase 1 (TRIM) engine through the oxide, ions handed to the crystal with energy, direction, lateral position | this code's construction from two validated engines | done; ions returning from the crystal to the oxide are not followed |
| Frenkel pairs per recoil: E_nu = E/(1 + k_d g), g = 3.4008 e^(1/6) + 0.40244 e^(3/4) + e, k_d = 0.1337 Z^(2/3)/M^(1/2), e = 0.0115 Z^(-7/3) E | Hoessinger eqs. 3.144-3.147 | done |
| N_d = 0 / 1 / 0.8 E_nu / (2 E_d), E_d = 15 eV | Hoessinger eq. 3.143 (middle cases cut off), Wittmann eqs. 3.28-3.30 as summarised (kappa = 0.8, E_d = 15 eV) | done |
| Stable pairs nu_gen f_rec (1 - N_V/N_sat); f_rec, N_sat for B, P, As | Wittmann eqs. 3.31-3.34, Table 3.4 | done; CALIBRATION values of another simulator, B/P/As in Si only |
| Partner placed at random with probability (rho_V + rho_I)/rho_a, 1 above; rho_a = 2e22 cm^-3 | Hoessinger eq. 3.174, sect. 4.4.4; Hoessinger and Selberherr 1999 eq. 2 | done; random placement = impact parameter pmax sqrt(R), random azimuth |
| Dose applied in steps, d C/d G = f_rec (1 - C/N_sat) integrated per step | this code (exact integral of the cited law) | done; 25/50/100 steps agree |
| Kinetic accumulative damage model (defect diffusion, clustering, pockets, windows) | Tian et al. 1998 | NOT coded; needs recoil cascades in the crystal first |

## Phase 4b: recoil cascades in the crystal (cascades=True)
| Item | Source | Status |
|---|---|---|
| Displacement above E_d = 15 eV creates a vacancy; the recoil is followed with the same transport as the ion; interstitial where it stops | Hoessinger eqs. 3.152-3.153, 3.162; E_d: Wittmann, Tian et al. 1998 Table I | done |
| Recoil direction = minus the momentum transfer of that binary collision | momentum conservation | done |
| Recoil stopping and scattering: SRIM Si-in-Si table, universal potential | TRIM (Phase 1 functions) | done |
| Replacement: stopping silicon recoil takes the site of the atom it has just displaced | TRIM's rule (lunasrim on_recoil_stop), adapted | done; a choice |
| No binding energy, stop at 15 eV, no surface binding | none | choices of this code |
| Scaling of all transfers when simultaneous collisions exceed the projectile energy | energy conservation ("by scaling", Hobler et al. 1991) | done |

## Phase 4c: kinetic accumulative damage model (crystal.implant_kadm, kernels/kadm.py)
| Item | Source | Status |
|---|---|---|
| Only single V and I mobile; nu = 1e13 exp(-Em/kT), Em 0.45 / 0.55 eV; D = d^2 nu / 6, d = sqrt(3)/4 a | Tian et al. 1998 eqs. (1)-(2), Table I | done; event-by-event random walk |
| dt = 1/(6.25e18 flux area) between cascades in a window | eq. (3) | done; flux is a user input, default 1e-3 A/cm^2 (reproduces the footnote's 0.5 ms; the footnote's own flux value is inconsistent with eq. 3) |
| Reaction radius n^(1/3) r0, r0 = 0.4 a; recombination, clustering rules, special cases | sect. II-C | done |
| Surface is a sink | sect. II-C 4) | done |
| Defect-dopant complexes | sect. II-C 3) | NOT done |
| Amorphous at 10 % of the atom density per cell; rules stop inside | sect. II-D, Table I | done; cell = cube of 2a (size not given in the paper) |
| Pa ("amorphous pocket probability") | sect. II-D, Table I values | values used; HOW it acts is my construction: opposite-type encounter freezes the mobile defect with probability Pa |
| Dechanneling: single interstitial = extra atom; cluster of n = n atoms at random in a sphere n^(1/3) r_c; amorphous region = random collisions | sect. II-E eq. (4), Table I r_c | done; "dumbbell configuration" simplified to one atom at the interstitial position |
| Implant windows 10a x 10a, periodic sideways, n = dose x area real ions | sect. III | done |
| Shadow ions | sect. III | NOT done |
| Random hop directions (paper: lattice sites / tetrahedral-hexagonal path) | none | simplification, same D |
| Vacancies are not removed from the lattice for later ions | none | simplification |
| Struck interstitials are not set in motion | none | simplification |

## Later phases
Rows are added only when a source is in ./refs and has been read (see SOURCES.md, MISSING.md).
No CALIBRATION parameters exist yet.

## Phase 5a additions
| Item | Source | Status |
|---|---|---|
| Hobler parameters, Hoessinger Table 4.1 (crystal.HOBLER_SI_HOE), hobler_table = 'wittmann' / 'hoessinger' | Hoessinger diss. node61.html, read 2026-11-14 | coded; stopping='hobler' refuses unless column, energy unit AND table are given (R4) |
| x_nl = y_nl E^q clamped at 1 (crystal_kernel) | this code's choice | inactive for the tabled ions below 260 keV (As, Hoessinger table, E in eV) and far above 1 MeV otherwise |
| Concentration with errors for simulate_si / implant_si / implant_kadm (crystal._concentration) | standard statistics | error groups: interleaved ions (independent given the damage profile) or KADM windows; also counts the ions in or beyond each bin |
| Measured SIMS profiles, Tian et al. 1998 Figs. 1a, 2a, 4a, 5a, 9a, 10a, 10b | refs/Tian1998 (full text), digitised by validation/phase5a/digitise.py | data/tian1998/; method and errors in VALIDATION.md (Phase 5a) |

## Phase 5b addition
| Item | Source | Status |
|---|---|---|
| implant_kadm(amorphous_is_si=True): ions in an amorphous cell see amorphous silicon only; interstitials there are not extra partners | Tian et al. 1998 sect. II-E (third dechanneling mechanism), read in full | coded, OFF by default (R6); default (as first coded) departs from the paper here |

## Phase 5e addition
| Item | Source | Status |
|---|---|---|
| implant_si(damage_model='tian1997'): n = 0.8 E/(2 E_d), delta n = n f_rec (1 - N/N_alpha), P = 0.1 N/N_alpha, N_alpha = 10 % of the lattice density, f_rec B 0.08, P 0.4, Si 0.4, As 0.6 | Tian et al., SISPAD 1997, eqs. 1-3, read in full | coded, OFF by default; CALIBRATION values of UT-MARLOWE |
| its mapping: encounter = lattice partner placed at random; N = displacements on 100 depth bins; amorphous when N >= amorphous_at N_alpha (required input) | this code | choices of this code; the first one is the suspected reason for too little dechanneling (VALIDATION, Phase 5e) |

## Phase 5g addition
| Item | Source | Status |
|---|---|---|
| Silicon electron density: HFS atoms (Latter tail) superposed, touching muffin-tin spheres 1.1758 A, uniform background 0.1193 e/A^3 | construction: Ziegler handbook, SRIM textbook, Klein 1990, Cai 1999; numbers computed here (validation/phase5g) | done; checked against NIST, Ziegler Table 1, Cai |
| stopping='density': S_e = (Z1*)^2 S_p(v, r_s(x)), Ritchie x G(r_s) (Cai eq. 15) or x F(r_s) (Klein eq. 6); charge state from mean r_s0 or local r_s; bracket squared or linear | Klein, Park, Tasch IEDM 1990 eqs. 1-6; Cai et al. physics/9901056 eqs. 3-16, both read in full | coded, OFF by default; the three choices are required inputs (R4); r_s0 = 1.109 A is a CALIBRATION of UT-MARLOWE (Cai) |
| density_charge='srim': SRIM stopping over each free flight times (mean local proton-stopping shape along the flight / its cell average) | this code's construction | coded, OFF by default; no fitted parameter; not chosen (VALIDATION, Phase 5g step 2) |
| density follows ideal lattice sites; Si recoils keep SRIM stopping; 0.1 A midpoint integration | this code | choices of this code |

## Phase 5k addition
| Item | Source | Status |
|---|---|---|
| dE_e = S_e [x_nl N dR + x_loc / (2 pi a^2) exp(-p/a)], x_loc = 1 - x_nl, a = f a_ZBL / 0.3, x_nl = x_nl(1 eV) (E / 1 eV)^q, average over p > pmax added to the non-local term | Hobler and Murthy, Proc. IIT 2000, eqs. 3-5 (read in full, page images); Hoessinger eqs. 3.127-3.132 | coded (kernel emode 1, existing) |
| boron in Si: k/k_L = 1.5, c = 0.9, x_nl(1 eV) = 0.15, q = 0.11, f = 0.8 | Hobler and Murthy 2000, ref. [55] (IMSIL defaults) | crystal.HOBLER_IMSIL, hobler_table='imsil'; CALIBRATION, boron only (R5); OFF by default |
| S_e = (S_L^-c + S_B^-c)^(-1/c); S_B = 8 pi Z1^2 e^4 / (I0 eps_b) ln(eps_b + 1 + 5/eps_b), eps_b = 4 E (m_e / (M1 m_0)) / (Z2 I0), I0 = 9.76 + 58.5 Z2^-1.19 eV (Z2 >= 13) | Hobler and Murthy eq. 1; Hoessinger eqs. 3.135-3.137 (LaTeX source of the page) | crystal.bethe_bloch_hobler / hobler_se_ratio: used only as a guard (kernel has S_e = S_L; refused where the difference exceeds 1 %) |
| stopping='hobler_srim': the same partition applied to the SRIM-2013 stopping (table and straggling on the non-local share; local share from the table value at the collision energy) | this code's construction (Phase 5k), in the manner Crystal-TRIM is described (ZBL stopping averaged over impact parameters plus an impact-parameter term) | kernel emode 3; OFF by default; with x_nl = 1 identical to the default path (unit test) |
| preset='boron_imsil' = stopping='hobler', hobler_table='imsil' | the user's choice (2026-11-16) after Phase 5k | crystal.PRESETS; a name for K1, boron only; not a default |
| phosphorus in Si: k/k_L = 1.3, f = 0.55, x_nl = 0.26 (E / 1 eV)^0.05 | Herzog, Simionescu, Hobler et al., ESSDERC 95, p. 188 (page image) | crystal.HOBLER_IMSIL[15]; CALIBRATION of IMSIL; OFF by default; did not pass the Phase 5m rule (second-hand data) |
| phosphorus damage numbers of IMSIL: E_d = 15 eV, f_rec = 0.8, N_sat = N_Si; "interstitials at random positions" | Herzog, Simionescu, Hobler et al., ESSDERC 95, p. 189 (read in full) | NOT a default; usable as implant_si(f_rec=0.8, n_sat=N_Si, rho_dechannel=...); CALIBRATION of IMSIL with its own de-channeling mechanism, which this code does not have (Phase 5r: no candidate passed) |
| implant_si(rho_dechannel=...): density rho_a in P = (rho_V + rho_I) / rho_a | rule: Hoessinger eq. 3.174 (rho_a = 2e22, default); other values: explicit user input (Phase 5r) | crystal.implant_si; default None = RHO_AMORPH, bit for bit |
| implant_si: dose applied in n_batches = 400 steps (default; 50 until 2026-11-15) | numerical parameter of this code, no source; convergence shown in Phases 5r / 5s | crystal.implant_si; default raised by the user's decision |
| implant_si(dechanneling='interstitial'): stable interstitials as added collision partners at random positions, density N_I = N_V from nu_stable = nu_gen f_rec (1 - N_V / N_sat) | Herzog, Simionescu, Hobler et al., ESSDERC 95, p. 189 ("Interstitials are located at random positions in the lattice") | kernel dmode 1 (Phase 5u), OFF by default. This code's construction: Poisson number N_I pi pmax^2 l in the cylinder of a free flight. vacancy_sites ('keep' / 'remove'): NOT in the paper, required input |
| implant_si(amorphous_density=...): criterion rho_V + rho_I >= density for amorphous_layers() | default: the MCIMPL density rho_a = 2e22 (Hoessinger eq. 3.174, sect. 4.4.4); other values: explicit user input | crystal.implant_si; reading of the damage profile only; Phases 5y / 5z show what the data say about it (nothing adopted) |
| boron in Si, earlier calibration: k = 1.5 k_L; x_nl = 0.4, f = 0.8; refined: x_nl = min(0.035 (E/eV)^0.25, 1), f = 1 + (0.5 - 1) x_nl; a = f a_12 / 0.3; pmax = 2.35 A | Hobler and Poetzl, IEDM 1991, pp. 693-694, eqs. 1-4 (read; page image) | crystal.HOBLER_1991 / HOBLER_1991_CONST, hobler_table='hobler1991' / 'hobler1991_const'; kernel f_var; CALIBRATION, boron only (R5); OFF by default; Phase 5ab: equivalent to the preset on the data held |
| Crystal-TRIM parameters of Posselt et al. FZR-448 (2005) (C_lambda, C_el for B and As; C_a, p_t, p_S) | read (pp. 29-31); they parametrise the Crystal-TRIM stopping and damage models (Posselt 1994; Posselt et al. 2001 / 2003), which this code does not implement | NOT used anywhere; recorded so that they are not mistaken for inputs of implant_si |
| implant_si(prior_damage=..., prior_rule='continue' / 'sum') (Phase 5ak, OFF by default) | starting damage from an earlier implant: Tian et al. 1997 sect. III. Combination with the new damage when N_sat differs between species: NOT in any source read; 'continue' (law on the total, no removal) and 'sum' (Posselt 2005's rule transferred to a defect density) are labelled choices, one of which must be given | crystal.implant_si; validation/phase5ak: both give the same within 3 % on Posselt's sequences |
| note of 2026-11-16 on implant_si(prior_rule='continue') | Hoessinger, dissertation, sect. 4.5.1: the stored damage of a step is used "to set an initial damage distribution" of the next; 'continue' is this code's reading of that; unsourced only where the earlier damage exceeds the new ion's N_sat (nothing added, nothing removed: this code's choice) | crystal.implant_si docstring |
| presets 'phosphorus_imsil', 'arsenic_weak' (Phase 5an; the user's decision) | stopping: Herzog et al. 1995 (IMSIL phosphorus set) / default; f_rec = 0.8, N_sat = N_Si: Herzog et al. 1995; rho_dechannel = 2 N_Si: NOT from a source, the value compared in Phases 5r-5am (five times weaker than Hoessinger's 2e22) and chosen by the user as a named calibration | crystal.PRESETS, crystal.implant_si; CALIBRATION, valid for P / As in (100) Si at the conditions listed in README.md |
| arsenic channel stopping, hobler_table='imsil' (Phase 5ao) | Bohmayr, dissertation TU Wien 1995, Table 2.5 (secondary source for Simionescu et al. 1995, not held); the same three values plotted in Hobler and Murthy 2000, Figs. 1, 3 | crystal.HOBLER_IMSIL[33]; opt-in, CALIBRATION of IMSIL; S_e = S_L only (1 % Bethe-Bloch guard with c = 0.8, c not measured for arsenic) |
| BF2 in the crystal engine, model A (Phase 5ar) | energy split by mass: Tian et al. 1998, Bohmayr 1995; f_rec 1.2, N_sat 5e22: Bohmayr Table 2.6 (IMSIL calibration, secondary source) | crystal.implant_si(ion='BF2', bf2_damage='bohmayr'); opt-in, refused without the source name; choice of this code: the numbers act on the boron cascade through the statistical dose model as for a single ion |
| amorphous layers by deposited energy (Phase 5au), opt-in | Bohmayr, dissertation TU Wien 1995, chapter 5 (after Maszara and Rozgonyi; Morehead and Crowder) | crystal.amorphous_layers(criterion='energy'); choices of this code: damage energy from the Kinchin-Pease tally, placed where the ion transfers it (no recoil transport); e_d,max at the reference energies computed here in a randomised lattice; NOT recommended (Phase 5au: worse than the default) |

Phase 5be (2026-11-16): beam divergence, cone model (opt-in, divergence_model='cone'): Klein, Park, Tasch, IEEE TED 39, 1614 (1992); the default Gaussian spread remains a definition of this code's input, not taken from a source.

Phase 5bh (2026-11-16): wafer orientation (opt-in, wafer= / flat=): a rotation of the same diamond lattice in the kernel; no new physics and no new parameter. The primary flat of non-(100) wafers is a required user input (no source).

Phase 9a (2026-11-17): adaptive trajectory splitting (opt-in, split_adaptive=N): the criterion of Schmidt, Posselt, Strecker, Feudel, FZR-212 (1997), pp. 26-29, read in full: eq. 1 (weighted trajectory length per cell), eq. 2 (split if s_K / s_s < 2 w), weights 1 / 2^L, N the only input. Deliberate differences, all labelled: depth slabs instead of 2-D cells, the profile frozen per dose step (thread independence), one depth per level instead of a test in every cell, two daughters, damage by weight. No physical parameter. Code: openimplant/splitting.py, crystal.implant_si.
Phase 6a (2026-11-17): trajectory splitting (opt-in, split_depths= / split_factor=): the "rare event" approach of Yang, Lim, Morris, Tasch, Nucl. Instr. Meth. B 102, 242 (1995), read in full: ions recorded at preset depths and restarted several times, the stages combined by their weights. No physical parameter. The depths and the number of copies are required user inputs (the paper gives neither). Choices of this code: state taken at the end of a collision step (with the list of the last collision partners); damage of a copy counted with its weight inside the dose step of its ion; random streams of the copies after those of the primaries. That the stored state includes the last collision partners is also how Schmidt, Posselt, Strecker, Feudel (FZR-212, 1997, pp. 26-29, read) describe Crystal-TRIM's splitting; their adaptive criterion is not built.

Phase 6b (2026-11-17): two-dimensional profile at a mask edge (openimplant/mask2d.py, post-processing): "convolution of point responses assuming an impenetrable mask", Hobler and Poetzl, IEDM 1991, pp. 693-696 (read in full); the same construction in UT-MARLOWE (Klein, Park, Yang, Tasch, IEDM 1991, pp. 697-700, read in full: ion positions of a small entry area repeated over the window and projected on the cross-section; impenetrable mask with a vertical edge; shadow of a thick mask "easily accounted for"). No physical parameter. Choices of this code: exact sum over entry positions (overlap lengths); ideal mask; shadow of the beam axis only; wafer surface and oxide continue under the mask; a run with damage refused unless lateral_damage='uniform' is named (the limit Hobler and Poetzl state: the crystal is less damaged below the mask).

Phase 7c (2026-11-17): the `amorphous` command and the amorphous form of the page contain no physics and no parameter: they call tcad.run (Phase 2) and write out the values it used. Deliberate difference from SRIM that this phase made visible (it dates from Gate 1): the target atom energies are lunasrim.api's (lattice binding 3 eV for all atoms, surface binding = heat of sublimation; 0 for oxygen, replaced by 4 eV in the engine by TRIM's rule for a missing value), not SRIM's per-element values (example file: Si lattice 2 eV, O surface 2 eV); effect measured in VALIDATION.md, Phase 7c.
Phase 7b (2026-11-17): `crystal --save-ions`, the `mask-edge` command and the map in the page contain no physics and no parameter: they store the ion list of a run and call mask2d.mask_edge (Phase 6b) with values that are all given by the user or read from the run; the two cell limits (400,000 for the command, 20,000 for the picture) are limits of the tools.
Phase 7 (2026-11-17): the browser page (openimplant/webui.py) contains no physics and no parameter: it starts the crystal command with the values of the form and reads the files the command writes. The defaults it shows are read from the command-line parser.
