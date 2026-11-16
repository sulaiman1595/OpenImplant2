# SOURCES

Every equation and parameter in the code, where it is used, where it comes from, and how
much of the source was read. "Read (web extraction)" means the web page was read through a
text extraction: equation images were not seen and some equations came through cut off;
those cases are marked. Abbreviations used below:

- **[LUNA]** J. Skowronski, *lunasrim* 1.0.0 (Python port of SRIM-2013 TRIM.exe and SR Module,
  MIT licence; bundled SRIM data under SRIM terms), PyPI (year: UNKNOWN). Code and docs read
  in full in Phase 0; shown byte-identical to TRIM.exe on 8 cases (27,262 / 27,262 lines).
- **[SRIM]** J. F. Ziegler, SRIM-2013 (TRIM.exe, SRModule.exe), www.srim.org. Used only as an
  oracle (runs under wine); its source code was not available.
- **[TIAN]** S. Tian, M. F. Morris, S. J. Morris, B. Obradovic, G. Wang, A. F. Tasch, C. M. Snell,
  "A Detailed Physical Model for Ion Implant Induced Damage in Silicon", IEEE Trans. Electron
  Devices 45 (6), 1226-1238, 1998. Full text (refs/Tian1998_KADM_IEEE_TED45_1226.pdf), read.
- **[HOE]** A. Hoessinger, PhD dissertation, TU Wien (MCIMPL simulator),
  https://www.iue.tuwien.ac.at/phd/hoessinger/ . Title and year: UNKNOWN (not recorded in
  this project). Sections read (web extraction): 2.2.4, 2.3.1, 3.1.1, 3.3.3.3, 3.3.4,
  3.3.5.1, 3.3.5.3-3.3.5.5, 4.3, 4.4.1.2, 4.4.2, 4.4.3, 4.4.4.
- **[WIT]** R. Wittmann, PhD dissertation, TU Wien, https://www.iue.tuwien.ac.at/phd/wittmann/ .
  Title and year: UNKNOWN (not recorded). Read (web extraction): sect. 1.4 (node6),
  ch. 3 (node8) incl. Tables 3.1-3.4.
- **[HOB91]** G. Hobler, H. Poetzl, L. Gong, H. Ryssel, "Two-Dimensional Monte Carlo Simulation
  of Boron Implantation in Crystalline Silicon", SISDEP 4, 1991,
  https://in4.iue.tuwien.ac.at/pdfs/sisdep1991/pdfs/Hobler_41.pdf . Read (extraction; equations
  garbled).
- **[HS99]** A. Hoessinger, S. Selberherr, "Accurate Three-Dimensional Simulation of Damage
  Caused by Ion Implantation", Proc. MSM 1999,
  https://briefs.techconnect.org/wp-content/volumes/MSM99/pdf/T2203.pdf . Read (extraction).

## Table

| Model or equation | Used in code (file : function) | Source | Read | Parameter values used, and where from |
|---|---|---|---|---|
| Whole TRIM transport loop: free flight path rules, layer/surface handling, ion start | kernels/trim_kernel.py : run_ions, flight_path | [LUNA] trim.TrimEngine (_run_ion, flight_path, _layer_boundary, _surface), port of [SRIM] | full | pi = 3.1415926, L0 = N^(-1/3), all as in [LUNA] trim_setup.TrimTarget |
| Nuclear scattering: ZBL universal screening, MAGIC formula, lab angles, energy transfer | trim_kernel : magic, new_direction; also crystal_kernel | [LUNA] trim.TrimEngine.magic / new_direction | full | screening 0.18175/3.1998, 0.50986/0.94229, 0.28022/0.4029, 0.02817/0.20162; MAGIC constants 0.99229, 0.011615, 0.0071222, 9.3066, 14.813; a = 0.8853 x 0.5292 / (Z1^0.23 + Z2^0.23) - all [LUNA] |
| Electronic stopping tables (SRIM-2013) and straggling (Bohr / low-energy form) | trim_kernel : eloss; tables built by lunasrim.trim_setup.TrimTarget (engine.Target, crystal.Setup) | [LUNA] (SRIM-2013 data and SR Module algorithm) | full | 1000-point log grid, tables, Bohr 177 Z1 sqrt(Z2 N) as in [LUNA] |
| Kinchin-Pease (TRIM quick mode), full cascades, monolayer mode, tallies, replacement rule | trim_kernel : run_ions (KP block), full_cascade, tally_ion_path | [LUNA] trim.TrimEngine.on_kinchin_pease, full_cascade, on_* hooks | full | Ed default 20 eV (or input), Eb 2-3 eV, Es per element, 1 eV cut-off, as in [LUNA] |
| Random numbers: L'Ecuyer combined generator | trim_kernel : rnd ; rng.py | [LUNA] rng.TrimRandom | full | 40014 / 2147483563, 40692 / 2147483399, seeds 16381 / 12345 [LUNA] |
| Jump-ahead (one stream per ion) | rng.py : stream_start, jump_multipliers | modular exponentiation of the same generator (mathematics) | n/a | 2^32 draws per ion: this code's choice |
| Statistical comparison tests (z, permutation chi2, KS) | validation/compare.py | standard statistics (scipy.stats) | n/a | thresholds 3 / 4 sigma, p < 0.001: from the project prompt |
| Range moments Rp, sigma, skewness, kurtosis | tcad.py : Component.moments, _moments4 | [HOE] eqs. 3.3-3.7 | web extraction | none |
| Pearson differential equation and coefficients a, b0, b1, b2, A | tcad.py : pearson | [HOE] sect. 3.1.1 eqs. 3.16, 3.18-3.22 | web extraction; b0 showed gamma^2 where sigma^2 is needed (settled by dimensions + numerical check); type conditions 3.23-3.29 and closed forms 3.30-3.32 cut off, NOT used | none |
| Tilt and twist; primary flat along [011] for (100) | engine.py : beam_directions; crystal.py : Setup.run (frame) | [HOE] sect. 2.2.4 | web extraction (figure not seen) | sign of the twist rotation: this code's choice |
| Beam divergence (Gaussian, two angles) | engine.py : beam_directions | NONE (input definition) | - | default 0 (OFF). [HOE] eqs. 4.1-4.2 give a different, sourced model: NOT coded |
| Molecular ions: dissociation at the surface, E_atom = m_atom/m_molecule x E0 | tcad.py : molecule_energies | [TIAN] sect. IV-C | full | masses: SRIM default ion masses via lunasrim.resolve_ion |
| Silicon: diamond lattice, a = 5.4307 A, 8 atoms per cubic cell | crystal.py : A_SI, BASIS_DIAMOND | [HOE] sect. 2.3.1 (a); basis positions: standard crystallography | web extraction | a = 5.4307 A [HOE]; N = 8/a^3 = 4.995e22 cm^-3 (Hoessinger Table 2.2 prints 5.02e22) |
| Thermal vibration: Gaussian, Debye amplitude, displacement perpendicular to the motion | crystal.py : debye_amplitude; crystal_kernel : run_crystal_ions | [HOE] eqs. 3.139-3.142 (garbled in extraction), sect. 4.4.1.2; [WIT] Table 3.1 | web extraction | Theta_D = 490 K [WIT] Table 3.1; constant 12.1 = sqrt(3 hbar^2/(amu k_B)) in A K^1/2 amu^1/2 (standard Debye form); reproduces [WIT] amplitudes 0.065 / 0.083 / 0.090 A |
| Lattice collision-partner search, simultaneous collisions, free flight = largest accepted | crystal_kernel : run_crystal_ions | [HOE] sect. 4.4.1.2 | web extraction | simultaneous interval 0.10 a [HOE]; lmax 0.95 a [HOE]; thresholds 0.05 a / 0.15 a / 30 deg [HOE] available as rules='mcimpl-as-read' but NOT default (see STATUS) |
| Maximum impact parameter | crystal.py : Setup (pmax) | [HOB91] | extraction | 2.35 A (boron in Si in [HOB91]; used for all ions) |
| Asymptotic collisions; momentum transfers of simultaneous collisions added; energy conserved by scaling | crystal_kernel : run_crystal_ions | [HOB91]; [HOE] sect. 4.4.2 | extraction | none |
| Electronic stopping in the crystal | crystal_kernel (emode 0) | [LUNA] SRIM table, same as amorphous | full | KNOWN DEFICIENCY: no reduction in channels |
| Hobler local / non-local electronic stopping (UNVERIFIED, off) | crystal.py : hobler_setup, lindhard_k; crystal_kernel (emode 1) | [WIT] eqs. 3.16-3.23, Table 3.3; [HOE] sect. 3.3.3.3, 4.4.3, Table 4.1 | web extraction; eqs. 3.17 and 3.20 (and 3.127, 3.128) cut off | Table 3.3 [WIT]: B (1.75, 0.450, 0.050, 0.230), N, O, F, Si, P (1.2674, 0.4212, 0.1447, 0.0253), Ge, As (1.1316, 0.3056, 0.2991, 0.0243), In, Sb, Xe; Lindhard-Scharff k: textbook form (Lindhard and Scharff paper NOT read). [HOE] Table 4.1 contradicts for P, As, F. a_U = 0.8854 x 0.529 / (Z1^0.23 + Z2^0.23) [WIT] eq. 3.14 |
| Damage per recoil, modified Kinchin-Pease: E_nu = E/(1 + k_d g(eps)), g, k_d, eps; N_d | crystal_kernel (KP block, damage_constants='mcimpl') | [HOE] eqs. 3.143-3.147 (3.143 middle cases cut off) ; [WIT] eqs. 3.28-3.30 | web extraction | g = 3.4008 eps^(1/6) + 0.40244 eps^(3/4) + eps; k_d = 0.1337 Z^(2/3)/M^(1/2); eps = 0.0115 Z^(-7/3) E [HOE]; kappa 0.8, E_d 15 eV [WIT] |
| Statistical recombination: stable = generated x f_rec x (1 - N_V/N_sat) | crystal.py : implant_si, RECOMB_SI | [WIT] eqs. 3.31-3.34, Table 3.4 | web extraction | f_rec / N_sat (cm^-3): B 0.139 / 4e21, P 1.0 / 2e22, As 2.1 / 5e22 [WIT] Table 3.4 (CALIBRATION, other simulator). [HOE] Table 3.5 differs (0.125 / 1.0 / 2.0, and unit cm^-2 printed) |
| De-channeling: partner placed at random with probability (rho_V + rho_I)/rho_a, 1 above | crystal_kernel (PD); crystal.py : implant_si | [HOE] eq. 3.174 (first branch cut off, reconstructed), sect. 4.4.4; [HS99] eq. 2 | web extraction | rho_a = 2e22 cm^-3 [HOE] sect. 3.3.5.4 and 4.4.4 |
| Follow-each-recoil cascades in the crystal: displacement above E_d leaves a vacancy; recoil followed; interstitial where it stops | crystal_kernel (fer = 1) | [HOE] eqs. 3.152-3.153, 3.162 | web extraction | E_d = 15 eV [TIAN] Table I, [WIT]. No binding energy, stop at 15 eV, replacement rule (adapted from [LUNA]): this code's choices |
| Kinetic accumulative damage model: hopping nu = nu0 exp(-Em/kT), D = d^2 nu/6, d = sqrt(3)/4 a | kernels/kadm.py : geometry, k_diffuse | [TIAN] eqs. 1-2, Table I | full | nu0 = 1e13 /s; Em_V 0.45 eV, Em_I 0.55 eV [TIAN] |
| Time between cascades in an implant window | crystal.py : implant_kadm | [TIAN] eq. 3 | full | 6.25e18 charges/C [TIAN]; flux = user input, default 1e-3 A/cm^2 (reproduces the 0.5 ms of [TIAN] footnote 1, whose own flux value is inconsistent with eq. 3) |
| Reaction radius n^(1/3) r0; recombination, clustering, special cases; surface sink | kadm.py : k_react, k_diffuse | [TIAN] sect. II-C | full | r0 = 0.4 a [TIAN] Table I |
| Amorphisation at 10 % of the atom density | kadm.py : k_amorphize; geometry | [TIAN] sect. II-D, Table I | full | 10 % [TIAN]; cell = cube of 2a: this code's choice (not given) |
| Amorphous-pocket probability Pa | kadm.py : k_react | [TIAN] sect. II-D, Table I (values only) | full | As 0.52, BF2 0.52, P 0.4, Si 0.4, B 0 [TIAN] (CALIBRATION). How Pa acts: this code's construction |
| De-channeling by interstitials and clusters (sphere radius n^(1/3) r_c), amorphous regions random | crystal_kernel (kadm block) | [TIAN] sect. II-E eq. 4, Table I | full | r_c = 0.24 a (B: 0.20 a) [TIAN] (CALIBRATION) |
| Implant windows, periodic sideways, n = dose x area | crystal.py : implant_kadm | [TIAN] sect. III | full | 10a x 10a [TIAN] |
| Oxide on the crystal (amorphous engine then hand-off to the crystal engine) | crystal.py : implant_si | this code's construction from the two validated engines | - | SiO2 density 2.32 g/cm^3 from SRIM's compound dictionary entry "SiO2 - quartz (ICRU-245)" via lunasrim |
| Target materials, displacement energies for the test matrix | validation/cases.py | [LUNA] material(), api._DISPLACEMENT, _LATTICE | full | as in [LUNA] (25 eV where none listed) |
| Measured SIMS profiles (digitised) | data/tian1998/*.csv; validation/phase5a/digitise.py | [TIAN] Figs. 1a, 2a, 4a, 5a, 9a, 10a, 10b (inventory: refs/TIAN1998_FIGURES.md) | figures read from the full text, rendered at 300 dpi | axis calibration from tick marks (check residuals <= 0.32 % of the depth range, concentration factor <= 1.048); per-point errors in the CSV |
| UT-MARLOWE Kinchin-Pease damage model (statistical; eqs. 1-3, gamma = 0.1, f_rec B 0.08, P 0.4, Si 0.4, As 0.6, BF2 0.6) | crystal.py : implant_si(damage_model='tian1997'), OFF by default | Tian et al., SISPAD 1997, pp. 309-312 (refs/TIAN1997_SISPAD_NOTES.md) | full text, open TU Wien archive, 2026-11-15; eqs. 2-3 checked on the page images | CALIBRATION values of UT-MARLOWE |

## Sources held but not used in the code
| Source | Status |
|---|---|
| Crystal-TRIM manual, refs/Cms.pdf | read in Phase 0; names models and recommended values but gives no equations; nothing used |
| K. Mori, H. Koike, "Three-Dimensional Monte Carlo ion implantation for new material development", JSAP Spring Meeting 2013, 28p-G7-2 (refs/) | one-page abstract; nothing usable |
| mytrim (Idaho National Laboratory, LGPL 2.1), third_party/mytrim | downloaded, NOT read, nothing used |
| J. Cai, C. M. Snell, K. M. Beardmore, N. Groenbech-Jensen, arXiv physics/9901057 (P implantation, single-parameter electronic stopping) | read (extraction), eqs. 1-11 complete, r_s0 = 1.148 A; NOT coded (needs the crystal electron density, not given) |
| [HOE] sect. 4.3 eqs. 4.1-4.2 (beam divergence) | read; NOT coded |
| W. Bohmayr, PhD dissertation, TU Wien (1996) | abstract only |
| arXiv physics/9901056, physics/9901054 | NOT opened |
| SRIM-2013 Pro documents (help files, manuals) | read in Phase 0; contradictions noted in refs/SRIM_DOC_CONTRADICTIONS.md (settled by [LUNA]) |
| UT-MARLOWE and Crystal-TRIM journal papers | NOT available (paywalled); list in MISSING.md section A |
| Cai, Groenbech-Jensen, Snell, Beardmore, arXiv physics/9901056 (B and As; the same single-parameter stopping model, r_s0 = 1.109 A) | read in full 2026-11-15 (refs/, notes in refs/CAI1999_POSSELT2003_NOTES.md); eqs. 1-16 complete; eqs. 3-16 coded in Phase 5g (stopping='density', density_correction='cai_G', density_charge='mean', density_rs0 = 1.109 A CALIBRATION), OFF by default, not chosen. Low-dose SIMS for B along <100>, <110>, 7/30 and As: not digitised |
| Posselt, Maeder, Groetzschel, Behar, Appl. Phys. Lett. 83, 545 (2003) (Crystal-TRIM, P 140 keV, temperature and dose) | read in full 2026-11-15 (supplied by the user; notes as above); Debye amplitude formula complete (constant 12.06 A, T_D 500 K): confirms crystal.debye_amplitude; SIMS depth accuracy 5-10 % stated; data not digitised |
| Papers supplied in refs/IEEE/ (29 PDFs, IEEE Xplore, not in git) | first pass 2026-11-15, notes in refs/IEEE_PAPERS_NOTES.md: Morris et al. IEDM 1996 (stopping model, eqs. 2-4 read on page images, incomplete); Klein, Park, Tasch IEDM 1990 (page 1 only); Yang et al. BF2; Yang et al. rare event; Park / Lim screen-oxide papers. Nothing used in the code |
| Klein, Park, Tasch, IEDM 1990, pp. 745-748 (UT-MARLOWE: local electron-density stopping, eqs. 1-6; first cumulative damage model) | read in full 2026-11-15, equations on the page image (refs/IEEE_PAPERS_NOTES.md); coded in Phase 5g as stopping='density' (crystal.density_setup, crystal_kernel), OFF by default, with the silicon density computed in Phase 5g step 1; not chosen against SIMS |
| SRIM textbook (Ziegler, Biersack, Ziegler), pp. 3-28 to 3-38 (heavy-ion effective charge: Brandt-Kitagawa Eqs. 3-19 to 3-40, empirical q Eq. 3-41, fitted Lambda Figs. 3-24 / 3-25, slow-ion rule and summary pp. 3-37 / 3-38) | pp. 3-28 to 3-34 read 2026-11-15 (Phase 5h), pp. 3-35 to 3-38 read 2026-11-16 (Phase 5j), page images; Figs. 3-24 / 3-25 read by pixel analysis (validation/phase5j); used only in diagnosis scripts; not in the model |
| Cai et al. physics/9901056 Figs. 1-3, thin lines (the paper's own UT-MARLOWE simulations) | read from the PDF vector paths (validation/phase5h/extract_cai_sim.py), data/cai1999/figN_sim_EkeV.csv; used to check the replication |
| Five PDFs added to refs/ on 2026-11-15 (Takeda 1986; Park et al. IEDM 1991 screen oxide; Chia 1999 SIMS; Qi 2023; Yousaf 2021) | read in full 2026-11-15, notes in refs/IEEE_PAPERS_NOTES.md; nothing used in the code. Park 1991: beam divergence "typically <= 0.5 deg" (page image), SIMS through 10-40 nm oxide (not digitised); its stated trends are the Phase 5i gate |
| Ziegler, Handbook of Stopping Cross-Sections for Energetic Ions in All Elements (1980), Volume 5 of The Stopping and Ranges of Ions in Matter (file in refs/ named after the series) | pp. 17-23 and Table 1 read 2026-11-15 (charge distributions); heavy-ion effective charge Eqs. 8-14 read 2026-11-16: valid above 0.2 MeV/amu for Z1 = 6-92, so not for boron at implant energies; not the ZBL 1985 book (Volume 1) |
| refs/IEEE second pass (Hobler-Selberherr 1989; Obradovic; Li et al. IEDM 2001; Qin 2016 x2; Current et al. 2024) | read 2026-11-16 (text layer), notes in refs/IEEE_PAPERS_NOTES.md; nothing used in the code; Current 2024 points to Hobler and Murthy, Proc. IIT, pp. 209-212 (channel stopping, not held) |
| G. Hobler, C. S. Murthy, "Towards a comprehensive model of electronic stopping in amorphous and crystalline silicon", Proc. IIT 2000 (IEEE), pp. 209-212 | crystal.py (HOBLER_IMSIL, hobler_setup, Setup), crystal_kernel.py (emode 1, 3) | read in full 2026-11-16, eqs. 1-6 on the page images | boron: k/k_L = 1.5, c = 0.9, x_nl(1 eV) = 0.15, q = 0.11, f = 0.8 (CALIBRATION of IMSIL); f = 1.37 / Z1^(1/3) |
| A. Hoessinger, dissertation TU Wien, sect. 3.3.3.3 (node44.html), eqs. 3.126-3.138 | crystal.bethe_bloch_hobler | LaTeX source of the page read 2026-11-16 | Bethe-Bloch form and I0 (eqs. 3.135-3.137) |
| Crystal-TRIM manual 04/1D (Posselt 2004); FZR-448 pp. 29-32 (Posselt et al., multiple implantations); FZR-212 pp. 26-29 (Schmidt et al.); Current, Hobler et al., Proc. IIT 2018, pp. 251-254 | - | read 2026-11-16 (manual in full; the two reports only those articles); notes in refs/IEEE_PAPERS_NOTES.md | C_el tables, damage-model parameters; nothing used in the code |
| refs/IEEE, 14 files added 2026-11-15 late: Hobler et al. ESSDERC 90 (boron channeling data, <100> / <111>; Fig. 6 edges digitised in Phase 5o, data/hobler1990); Hobler and Poetzl IEDM 1991 (boron set k = 1.5 k_L, y_nl = 0.035, q = 0.25, f = 1 -> 0.5); Herzog et al. ESSDERC 95 (phosphorus set k = 1.3 k_L, f = 0.55, y_nl = 0.26, q = 0.05; f_rec = 0.8, N_sat = N_Si; Fig. 1 digitised in Phase 5n, data/herzog1995); Hobler et al. IEDM 1997 (ULE boron); others | - | read 2026-11-16 (text layer; the two parameter sets on the page images); notes in refs/IEEE_PAPERS_NOTES.md | nothing used in the code yet; the phosphorus set is a candidate for hobler_table='imsil' |
| Cai, Snell, Beardmore, Groenbech-Jensen, arXiv physics/9901057 (phosphorus; Int. J. Mod. Phys. C) | data/cai1999p; validation/phase5m | read in full 2026-11-16 (open preprint, downloaded to refs/, not in git); SIMS curves from the vector paths | r_s0 = 1.148 A (their model, not coded for P); SIMS second-hand (Wilson 1986; Schreutelkamp 1991); assumed 1 deg, 16 A, 300 K |
| Electron density of crystalline silicon (HFS atoms, superposition, muffin-tin + uniform background) | data/silicon_density; validation/phase5g | construction: Ziegler handbook and SRIM textbook (read 2026-11-15), Klein 1990, Cai 1999; numbers: computed here | checks: NIST atomic reference data (solver); Ziegler Table 1 (111.4 / 123.5 eV); Cai (0.119 e/A^3) | muffin-tin radius 1.1758 A = half the nearest-neighbour distance (this code's reading; reproduces Cai's density) |
| implant_si(f_rec, n_sat, rho_dechannel) for phosphorus as in IMSIL | crystal.implant_si (inputs; no default changed) | Herzog, Simionescu, Hobler et al., ESSDERC 95, p. 189: E_d = 15 eV, f_rec = 0.8, N_sat = N_Si, interstitials at random positions | read in full (text layer; parameters on the page image) | f_rec 0.8, N_sat = N_Si: CALIBRATION of IMSIL (R5). rho_dechannel: NOT in the paper (user input; Phase 5r rows D1-D3 are this code's readings) |
| dechanneling='interstitial' (added random interstitials) | crystal_kernel.run_crystal_ions (dmode 1); crystal.implant_si | Herzog et al., ESSDERC 95, sect. 3 (mechanism in one sentence; f_rec = 0.8, N_sat = N_Si for P) | read in full | mechanism as stated; partner selection and vacancy sites are this code's choices / inputs (Phase 5u) |
| SIMS data P 140 keV, [001] and 7 deg, two doses, RT and 300 / 350 C | data/posselt2003; validation/phase5w | Posselt, Maeder, Groetzschel, Behar, Appl. Phys. Lett. 83, 545 (2003), Figs. 1, 2 | read in full; figures digitised (Phase 5w) | data only; conditions as stated (doses in the figures; oxide 1.5 nm = their simulation setting) |
| stopping='hobler', hobler_table='hobler1991' / 'hobler1991_const' | crystal.HOBLER_1991*, crystal_kernel (f_var) | Hobler and Poetzl, IEDM 1991, pp. 693-696 | read (text layer; eqs. 1-4 and parameters on the page image) | k/k_L 1.5; x_nl 0.4, f 0.8; y_nl 0.035 eV^-0.25, q 0.25, f1 1, f2 0.5 (CALIBRATION, boron) |
