# Papers supplied by the user in refs/IEEE/ on 2026-11-15 - first pass (2026-11-15)

29 PDFs (IEEE Xplore downloads under the user's institutional licence, as their footers say). The
PDFs are NOT in git (copyright / licence; refs/IEEE/ is in .gitignore). Status of this file: FIRST
PASS. "Read" below means the text layer was read (scans: OCR text, so numbers can be wrong);
equations were checked on page images only where it says so. Nothing from these papers is in the code.

## Files that are not the paper
Three files are print-outs of a PDF viewer window showing page 1 only (re-save the real PDFs):
- "Monte Carlo simulation of ion implantation into single-crystal silicon including new models for
  electronic stopping and cumulative damage" = Klein, Park, Tasch, IEDM 1990, p. 745 (page 1 of 4).
  SUPERSEDED: the complete paper was saved later as "monte carlo klien park et all .pdf" (section at
  the end of this file).
- "A compact model for the simulation of ion implantation" (page 1 of 3).
- "Monte Carlo simulation of ion implantation into two- and three-dimensional structures" (page 1 of
  10); the complete paper is also present under the underscore file name.
Five PDFs lying directly in refs/ (P3I..., Paradoxical..., Parallel..., Precise..., SIMS_modular...)
are duplicates of files in refs/IEEE/.

## UT-MARLOWE papers (University of Texas at Austin)
1. Klein, Park, Tasch, IEDM 1990 - page 1 only, read on the page image.
   Electronic stopping = (Brandt effective charge)^2 x Echenique proton stopping, evaluated continuously
   along the ion path with the local electron density; the electron distribution between the Si atoms
   is taken from a measured distribution (their ref. 5; Fig. 1). Native oxide, beam divergence and
   wafer temperature are model inputs; cumulative damage model. The formulas are on pages 2-4.
2. Morris, Obradovic, Yang, Tasch, IEDM 1996, "Modeling of boron, phosphorus, and arsenic implants ...
   over a wide energy range" (4 p.) - read; eqs. 2-4 read on page images.
   Two components: (a) loss between collisions from the polarisation of the valence electrons:
   dE/dx = 4 pi e^4 rho L / (eps0^2 m v^2), omega_p^2 = 4 pi rho e^2 / (eps0 m)  (eq. 2 as printed),
   L = k(chi) (v/v_F)^3 for v < 1.5 v_F; L = ln[2 m v^2 / (hbar (omega_p^2 + E_g^2)^(1/2))] - (3/5)(v_F/v)^2
   - (3/14 + chi/3)(v_F/v)^4 for v >= 1.5 v_F; chi^2 = 1/(pi k_F a0); E_g = 4.8 eV (gap at Gamma).
   Charge state: q = 1 - exp(-0.95 (y_r - 0.07)) for y_r < 0.6, 1 - exp(-2.0 (y_r - 0.3483)) above
   (eq. 3); ZBL screening. (b) Firsov-type loss during a collision, with the apsis R_min as the
   approach distance and damping above a critical velocity:
   dE = 5 (Z1 + Z2)^(5/3) / exp(5.25 R_min (Z1 + Z2)^(1/3)) x { v/v_B for v < v_crit; v_crit^2 / (v v_B) above }  (eq. 4).
   NOT given: k(chi), rho, v_crit, the units of eq. 4, the smoothing function (their ref. 7). Reports
   that on-axis <100> profiles have the peaks in the right place but too many channeled ions.
3. Yang, Morris, Tian, Parab, Obradovic, ... Tasch, "An accurate Monte Carlo binary collision model for
   BF2 implants into (100) single-crystal silicon" (4 p.) - read (text layer).
   Stopping as in Klein's model, improved; Debye temperature 500 K; displacement energy 15 eV; after each
   cascade a recombination step "with a capture radius of 0.33 silicon lattice constants"; point defects
   stored on depth grids; a critical defect concentration marks the crystalline-amorphous transition,
   after which the defect concentration in that region is no longer incremented. Experiment: more than
   180 wafers, native oxide about 1.5 nm, Eaton NV6200; SIMS with O2+ at 2.75 keV per oxygen atom.
4. Yang, Lim, Morris, Tasch, NUPAD V (1994), "A more efficient approach for Monte Carlo simulation of
   deeply-channeled implanted profiles" (4 p.) - read (text layer). The "rare event" method: staged
   simulation at depths d1, d2, d3 with the profiles of the stages combined by their doses; savings of
   66x and 212x with 4 stages (As 15 and 180 keV). Source for Phase 6 (trajectory splitting).
5. Park, Klein, Tasch, Simonton, IEDM 1991, "Paradoxical boron profile broadening ..." (4 p.), and
   Lim, Yang, Morris, Tasch, IEDM and IEEE Trans. Semicond. Manuf. 8, 408 (1995), boron through screen
   oxides - read (text layer). Data: about 450 boron SIMS profiles, 15-80 keV, 1e13-8e15 cm^-2, tilt
   0-10 deg, rotation 0-45 deg, oxide from native (about 15 A) to 50 nm; Eaton NV6200AV; CAMECA IMS-3f,
   O2+ 5.5 keV (2.75 keV per atom). Beam divergence is stated as at most 0.5 deg ("well collimated";
   OCR text, to be checked on the page image before use).
6. Obradovic et al. (topographically complex structures), Li et al. (3-D and defects), and "Monte
   Carlo simulation of ion implantation into two- and three-dimensional structures" (10 p.) - not read
   yet; sources for Phase 6 (2-D / 3-D).

## Bearing on the open problems
- Channel stopping: UT-MARLOWE's first model (Klein 1990) is of the kind Phase 5f calls for (local
  electron density along the path), but its formulas are on the pages we do not have. The 1996 model
  is described but not completely (k(chi), rho, v_crit missing).
- Beam divergence of the UT Austin implants (the source of the SIMS data in Tian 1998 and Cai 1999):
  at most 0.5 deg if the OCR reading holds. The Phase 5a / 5f sensitivity rows at 0.5 deg are then an
  upper bound and the 1.0 deg rows are outside it.
- Debye temperature: UT-MARLOWE and Crystal-TRIM both use 500 K (this code: 490 K, Wittmann).
- KADM: the recombination capture radius 0.33 a in the earlier UT-MARLOWE damage model.

## Other papers in the folder (titles only; not read)
Micron (Shu Qin): channeling, self-PAI and self-sputtering data versus species, energy, dose (two
papers); "Effects of ion channeling and co-implants ..." (2024); Hobler, Al channeling in 4H-SiC;
"Calculation of channeling effects during ion implantation using the Boltzmann transport equation"
(IEEE Trans. CAD, 1985); "Precise ion-implantation analysis including channelling effects" (IEEE
Trans. Electron Devices, 1986); plasma-immersion papers (P3I, PIII, PLAD); FinFET / 3-D Monte Carlo (Kubotera); GaN TCAD;
parallel algorithm paper; SIMS for ultra-low energy implants; the Crystal-TRIM manual (already held).

## Klein, Park, Tasch, IEDM 1990, pp. 745-748 - read in full on 2026-11-15
File: refs/IEEE/"monte carlo klien park et all .pdf" (4 pages; sha256
278607c8dd9da7e5e90121d800ac53af317b4d9d39d918539fa9cf5f12bb6059). Text layer read; eqs. 1-6 read on
the page image. (This replaces "page 1 only" above.)

Electronic stopping (boron in Si), evaluated continuously along the path with the LOCAL electron density:
- S_e = (Z1*)^2 S_0                                                              (1)
- (Z1*)^2 = Z1^2 [ q + C(r_s) (1 - q) ln(1 + (4 Lambda / r_s)^2) ],  C about 0.5   (2)  (as printed: the
  bracket is not squared; Cai et al. write Z1* = Z1 gamma with the same bracket as gamma and use
  gamma^2: the two papers differ here)
  Lambda = screening length of the electrons bound to the ion; r_s = (3 / (4 pi n))^(1/3), n = target
  electron concentration. Lambda and q are not given (Brandt 1982; Cai eqs. 5, 10, 11 give them).
- S_0 = (3 v / (k_F r_s^3)) sum_l (l + 1) sin^2[delta_l(E_F) - delta_(l+1)(E_F)]    (3)  (Echenique et al.)
  used through the approximation  S_0 = F(r_s) S_0R                                (4)
  S_0R = (2 v / (3 pi)) [ ln(1 + pi / (alpha r_s)) - 1 / (1 + alpha r_s / pi) ],  alpha = (4 / (9 pi))^(1/3)   (5)
  F(r_s) = 2.0 - 0.25 (r_s - 2.8)^2                                               (6)
  (Cai et al. use a different correction, G(r_s), because this F does not tend to 1 for small r_s.)
- Electron density: "a spherically symmetric, radially varying atomic charge distribution at each
  lattice site ... based on a solid-state Hartree-Fock atom with a muffin-tin structure" (their ref. 4:
  Ziegler, Biersack, Littmark 1985); the excess charge is spread evenly over the interstitial volume.
  Fig. 1 compares it with the measured distribution of Golovchenko, Cox, Goland, Phys. Rev. B 26, 2335
  (1982) as contour plots. The radial distribution and the muffin-tin radius are NOT in the paper.
- Unlike Cai et al., both the effective charge and the proton stopping use the local r_s here.
Cumulative damage model (homogeneous type, for light ions):
- interstitials and vacancies recorded per cascade; after each cascade, pairs within a capture radius
  r_cap annihilate; r_cap varied from 0.22 a to 0.85 a, best 0.43 a (the nearest-neighbour distance).
  (So "0.33" in the BF2 paper's OCR text above is probably 0.43: to be checked on its page image.)
- statistical recombination with the damage of earlier cascades (form not given), which keeps the
  defect concentration from unphysical values;
- surviving defects, weighted by the dose each simulated ion stands for, give depth profiles that set
  the rate of statistically creating interstitials "on one of the eight interstitial sites in the
  diamond lattice unit cell" and vacancies on lattice sites for later ions. This preserves the density.
  No defect diffusion, no complex defects, no amorphisation criterion in this paper.
Other: native oxide, beam divergence and wafer temperature are inputs ("appropriate values ... have
been determined": values not given); Si-B specific interatomic potential (ZBL); SIMS at 1e13 cm^-2.

What it settles for this project:
- With Cai et al. (charge-state formulas) the local electron-density stopping model is now fully
  specified by sources we have read, EXCEPT the silicon charge distribution rho(r) and the muffin-tin
  radius, which both papers take from the ZBL 1985 book. That is the one missing ingredient.
- The statistical damage model inserts interstitials on the interstitial sites and removes lattice
  atoms (vacancies) at rates set by the defect profiles, preserving the density: a sourced description
  of the "defect encounter" that Phase 5e could only approximate, and of vacancies as missing atoms.

## SRIM textbook (Ziegler, Biersack, Ziegler), pages 2-16 to 2-25 and 3-7 to 3-8 - read 2026-11-15
File supplied by the user in refs/ (405-page scan without text layer; sha256
e85c81ce09ee5a3c9938503a84789b67b864327428c625087427aa1a91cb0116). The user confirmed that he holds
the book legitimately. NOT in git. Only these pages were read (page images); summary in my words.

How the solid-state charge distributions were built (p. 2-16, 2-17):
- For most elements: "first-order solids" made from Hartree-Fock-Slater ATOMIC distributions (the
  book's ref. 63d, Herman and Skillman) by the method of its ref. 67d.
- More accurate solid-state distributions (Moruzzi, Janak, Williams; local-density exchange and
  correlation) only for atomic numbers 2-5, 11-13, 19-31 and 27-29. Silicon (Z = 14) is NOT in that
  list: its distribution is of the first kind (Hartree-Fock-Slater atom placed in the crystal).
- Interstitial charge: with spherical atoms on the lattice sites about one electron per atom is left
  over. Three ways of placing it were tried; the preferred one spreads it uniformly: (electrons not
  inside the muffin-tin radius) / (crystal volume not filled by the muffin-tin spheres). The result is
  usually discontinuous at the muffin-tin radius.
- Figures: Fig. 2-5 (nickel) and Fig. 3-3 (copper) compare Thomas-Fermi, isolated Hartree-Fock and
  solid-state densities. There is NO figure or table of the silicon distribution, and the muffin-tin
  radius for silicon is not given on these pages.
- p. 3-7: local-density approximation: the stopping is the integral over the target's electron
  density of the interaction of the particle with a free electron gas of that density.

What this settles:
- The ingredient is not a special data set: for silicon it is the Hartree-Fock-Slater free-atom
  density (Herman and Skillman 1963), cut at a muffin-tin radius, plus a uniform interstitial
  background holding the remaining electrons. Cai et al. state the remainder for Si: 0.798 electrons.
  With an HFS silicon density, that number fixes the muffin-tin radius (check: half the
  nearest-neighbour distance is 1.176 A).
- Still not in any source read: the tabulated HFS density of silicon itself, and the muffin-tin
  radius. Cai's printed background, 0.119 e/A^3, is about twice 0.798 e divided by the interstitial
  volume per atom for touching spheres (0.060 e/A^3): unresolved.
- Ways to obtain the HFS silicon density: (a) Herman and Skillman's tables; (b) compute it (a
  self-consistent Hartree-Fock-Slater atom is a standard, fully specified calculation) and validate it
  against published HFS eigenvalues / total energy for silicon and against the 0.798-electron check;
  (c) analytic Hartree-Fock wavefunctions (Clementi-Roetti tables), which use exact exchange and so
  differ slightly: would be this code's choice.

Also in refs/, not relevant: StoppingPowerandRangeofHeavyIonsinSolids.docx = scan of Randhawa and
Virk, Radiat. Meas. 26, 541 (1996) (stopping formulas for track detectors).

## Ziegler, Handbook of Stopping Cross-Sections of Energetic Ions in All Elements - read 2026-11-15
File supplied by the user in refs/ ("The Stopping and Ranges of Ions in Matter _ Handbook of ...", 444
pages with a text layer; sha256 starts c1a4a34131d1c72c). The user states the books he supplied are
legitimate copies. NOT in git. Read: the section on charge distributions of elemental targets (PDF
pages 17-23) and Table 1 (PDF page 29); summary in my words.
- Same construction as in the SRIM textbook: Hartree-Fock-Slater atoms (Herman-Skillman) made into
  first-order solids; Moruzzi-Janak-Williams solid-state densities only for some elements (the list
  does not include silicon). Interstitial charge either uniform between the spheres ("discontinuous")
  or continued at the last muffin-tin density ("continuous"). Worked examples: Al (0.72 electrons
  outside) and Cu (0.64; discontinuity at 1.22 A).
- Table 1: mean ionisation potential from the local plasma approximation with lambda = 1 for each
  kind of density. Silicon: isolated atom 111.4 eV; first-order solid 123.5 eV (both interstitial
  treatments); experimental 159 eV; fitted lambda 1.331. Used as check values in Phase 5g.
- No table or figure of the silicon density itself; no muffin-tin radius for silicon.

## SRIM textbook, pages 3-28 to 3-34 (PDF pages 115-121) - read 2026-11-15 (Phase 5h)
Heavy-ion effective charge, summary in my words:
- Eq. 3-19: gamma^2 = S_HI / (Z1^2 S_H) (so the bracket enters squared, as in Cai).
- V_rel Eqs. 3-34 / 3-35 (as Cai eqs. 8, 9); Lambda Eq. 3-31 (as Cai eq. 5, a = 0.24005 in Bohr units);
  gamma Eq. 3-33 = q + c (1 - q) ln[1 + (2 Lambda V_F / (a0 V0))^2] with c = (V0 / V_F)^2 / 2
  (Cai uses c = 0.5 and 4 Lambda / r_s, i.e. 2 / alpha taken as 4).
- q: Eq. 3-38 (Bohr / Northcliffe, c = 0.92), Eq. 3-40 = 1 - exp[-0.95 (y_r - 0.07)] (Cai's), and the
  final empirical fit Eq. 3-41: q = 1 - exp[0.803 y_r^0.3 - 1.3167 y_r^0.6 - 0.38157 y_r - 0.008983 y_r^2],
  valid for y_r >= 0.13.
- The book states that SRIM's heavy-ion stopping solves for q AND Lambda numerically against >10,000
  measurements; Lambda is simplified into four straight-line segments with a per-ion amplitude factor
  (Figs. 3-24, 3-25: no numbers printed); BK theory deviates for q < 0.5; Fig. 3-21 covers Ne to U.

## Five PDFs added by the user to refs/ (2026-11-15), read in full (text layer; one line checked on the image)
Not in git (IEEE Xplore downloads). sha256 prefixes in brackets.
1. Takeda, Tazawa, Yoshii, IEEE TED 33, 1278 (1986), "Precise ion-implantation analysis including
   channeling effects" [e55f2ccb3aa009e5]. 2-D Boltzmann-transport model with ions split into channel
   and random by the critical angle; channel ions: Onderdelinden nuclear cross-section, electronic
   stopping of Krimmel (Phys. Lett. 53A, 231 (1975): cited, NOT given); dechanneling by defects via a
   channeling ratio Rc = 1 - N_r/2N_c (or N_c / 2N_r), N_c = f_c N_s with f_c = 4e-6 fitted
   (CALIBRATION; N_c about 2e17 cm^-3), As and B, 5-130 keV, (111) and (100) at 8 / 15 deg off.
   Use here: none for channel stopping (formula not printed); a historical dose-dechanneling model.
2. Park, Klein, Tasch, Simonton, Lux, IEDM 1991, pp. 67-70, "Paradoxical boron profile broadening
   caused by implantation through a screen oxide layer" [be5711a212c74055]. B into (100) Si, bare and
   through thermal oxide 10-40 nm, 15-80 keV, 1e14-2e15 (as printed, partly unreadable in the text
   layer), tilt 0-10 deg, rotation 0 / 30 deg; Eaton NV6200AV; SIMS CAMECA IMS-3f, O2+ 2.75 keV/atom,
   depth scale by stylus profilometer "accurate to within 5 %". Beam divergence "typically <= 0.5 deg"
   (checked on the page image). Findings: at 0/0 a thicker oxide gives shallower profiles; at 7/30 and
   80 keV a thicker oxide gives DEEPER profiles (ions scattered into <100>); 35 keV through 40 nm is
   fully randomised, 80 keV is not; residual channeling remains after full randomisation (vs
   preamorphised Si). UT-MARLOWE angular distributions at the interface (Fig. 5). Figures 1-3, 6-8 hold
   SIMS curves: a test of the oxide hand-off and of channeling after randomisation (not digitised).
3. Chia, Edgell, Biswas, IEEE 1999 (IIT), "SIMS modular approach to ultra-low energy implants"
   [b23903e264101492]. SIMS method paper: quadrupole vs magnetic-sector instruments; B standards
   traceable to NIST SRM 2137 (+-6 %), As / P +-15 %; B 0.5-5 keV 5e14 into preamorphised Si (Fig. 3,
   energy and dose partly unreadable). Use: background on SIMS accuracy only.
4. Qi et al., ICPADS 2023, "Parallel algorithm design ... ion implantation in silicon"
   [fd6ecf52a2381cbd]. MPI / OpenMP parallelisation of a molecular-dynamics cascade code (ZBL-type
   pair potential, eq. 8). No transport or stopping model of use here.
5. Yousaf, Bradley, ICOPS 2021, "P3I: a simulation code for PIII dose prediction" [585c5a566ed02a14].
   One-page abstract on plasma-immersion sheath dynamics. Not relevant.

## SRIM textbook, pages 3-35 to 3-38 (PDF pages 122-125) - read 2026-11-16 (Phase 5j)
- Figs. 3-22 / 3-23: empirical q versus y_r for Ne-U and for Be-F (light ions use the same formalism).
- Fig. 3-24: empirical screening length Lambda Z1^(1/3) versus q for nitrogen (factor 1.04): a straight
  line from about 0.84 at q = 0 down to 0.28 at q = 0.65, up to 0.32, flat to 0.82, down to 0 at 1.
- Fig. 3-25: per-ion correction factor versus Z1 (about 1.1 for Li, 1.0 for B, 1.04 for N, dip to
  0.8 near Z = 11-12, about 0.9 for heavy ions); Xe anomalous.
- p. 3-37: slow ions: velocity-proportional stopping below about V0 / Z1^(2/3), three criteria
  listed (a) y_r < 0.13 (b), (c) partly unreadable; for 3 < Z1 < 19 in Z2 = 6, 14, 32: S ~ V^0.75.
- p. 3-38, summary: H from fitted coefficients; He from H via its effective charge; heavy ions from
  H by Brandt-Kitagawa with q (Eq. 3-41), Lambda (fitted), gamma (Eq. 3-33); step 4: below
  V1 = VF / Z1^(2/3) velocity-proportional (S ~ V^0.75 for 3 < Z1 < 19 in C, Si, Ge).
## Ziegler 1980 handbook (Volume 5), heavy-ion effective charge (pp. 9-12) - read 2026-11-16
- Eq. 13: Z_HI / Z_H = 1 - exp(-A) [1.034 - 0.1777 exp(-0.08114 Z1)], A = B + 0.0378 sin(pi B / 2),
  B = 0.886 (E / 25 M1)^(1/2) / Z1^(2/3) (E keV, M1 amu); stated accurate to 5 % for Z1 = 6-92,
  above 0.2 MeV/amu. Not applicable to boron at implant energies. The book covers 0.2 MeV/amu to
  2 GeV/amu.

## Second pass, 2026-11-16: the six papers left from item 3 of CONTINUE (text layer)
1. Hobler, Selberherr, IEEE Trans. CAD 8, 450 (1989), "Monte Carlo simulation of ion implantation into
   two- and three-dimensional structures" (10 p., scan; OCR text). Amorphous targets; electronic
   stopping "as a dragging force along the free flight paths", from a table computed with the
   modified Brandt-Kitagawa theory (ZBL 1985 cited); geometry handling for 2-D / 3-D. Nothing for
   channel stopping. Source for Phase 6 (geometry).
2. Obradovic, Balamurugan, Wang, Chen, Tasch (UT-MARLOWE), "Monte Carlo simulation of ion implantation
   into topographically complex structures" (4 p.). 2-D / 3-D geometry in UT-MARLOWE, efficiency.
   No stopping or damage formulas. Phase 6.
3. Li, Lin, Wang, Chen, Shrivastav, Oak, Tasch, Banerjee, IEDM 2001, pp. 851-854, "... (3-dimensional)
   and defect modeling during implantation process" (4 p.). Octree 3-D simulator (TOMCAT); modified
   Kinchin-Pease and KADM (Tian) incorporated; user-set diffusion coefficients; cluster output; at
   high dose most dopant clusters are dopant-vacancy type. No new KADM equations or parameters.
4. Qin (Micron), IIT 2016, "Channeling, self-PAI, and self-sputtering effects of ion implantation
   versus ion species, energy, and dose - data and modeling" (5 p.), and
5. Qin (Micron), "Study of channeling and self-sputtering effects ... data and modeling" (4 p.).
   (100) Si, 0 deg tilt, AMAT VSE Trident; SIMS Cs+ 1 keV normal incidence; native oxide ~1 nm not
   modelled; HR-TEM amorphous thickness. Table 1 (as printed in the text layer): 10 keV, 5e15 cm^-2:
   B: retained dose 4.75e15, xj at 2e18 cm^-3 190.6 nm (SIMS), SRIM 107.5 nm, a-Si 39.4 nm;
   P: 4.55e15, 72.6 nm, SRIM 52.6, a-Si 35.4; As: 4.99e15, 38.6 nm, SRIM 34.5, a-Si 24.7;
   In: 29.0 nm, a-Si 19.7. Further rows (7, 4, 1 keV at 5e15; 10 keV at 4e15 ... 5e14) belong to one
   species that the text layer does not name (check on the page image before use). Empirical fits
   ("channeling effect factor" = SIMS xj / SRIM xj, logarithmic in mass, energy, dose). Use: possible
   high-dose 0-deg test data for the dose / KADM models (xj at 2e18 and a-Si thickness); not used yet.
6. Current, Sakaguchi, Kawasaki, Samu, Pongracz, Sinko, Kerekes, Durko, IEEE J. Electron Devices Soc.
   12, 399 (2024), "Effects of ion channeling and co-implants on ion ranges and damage in Si" (8 p.).
   MeV (7.5 MeV B, 10 MeV P, As) channeled and random, SIMS vs IMSIL (Hobler's code), divergence 0.1
   deg; random agrees, channeled only qualitatively. Cites for IMSIL's channel stopping:
   G. Hobler and B. Murthy, "Towards a comprehensive model of electronic stopping in amorphous and
   crystalline silicon", Proc. IIT 2000/2001, pp. 209-212 (IEEE), and Current, Hobler, Kawasaki,
   Sugitani, "Channeled MeV B, P and As profiles in Si(100): Monte-Carlo models and SIMS", Proc. IIT
   2019, pp. 251-254. Both are candidate sources for the channel stopping (not held).

## Five files added by the user on 2026-11-15 evening (read 2026-11-16); not in git
1. G. Hobler, C. S. Murthy, "Towards a comprehensive model of electronic stopping in amorphous and
   crystalline silicon", Proc. IIT 2000 (IEEE), pp. 209-212 [sha256 0787f2a3fc0bf707]. READ IN FULL
   (text layer; eqs. 1-6 on the page images). Model:
   (1) S_e = (S_L^-c + S_B^-c)^(-1/c); (2) S_L = k sqrt(E); S_B = modified Bethe-Bloch of Biersack and
   Haggmark, NIM 174, 257 (1980) (not printed); k given as k/k_L (Lindhard-Scharff);
   (3) dE_e = S_e [x_nl N dR + x_loc / (2 pi a^2) exp(-p/a)]; (4) x_loc = 1 - x_nl, a = f a_ZBL / 0.3;
   impact parameters above pmax neglected and their average added to the first term;
   (5) x_nl(E) = x_nl1 (S_e(E) / S_e1)^(2q), at low energy x_nl1 (E/E1)^q;
   (6) f = 1.37 / Z1^(1/3) (fit through B, P, As; applied to all 3 <= Z1 <= 33).
   Ref. [55]: "Default electronic stopping parameters in IMSIL for B in Si: k/k_L = 1.5, c = 0.9,
   x_nl(1 eV) = 0.15, q = 0.11, f = 0.8" (the only complete numerical set in the paper; other ions:
   Figs. 1-3 only). Statements: the [110] channel is dominated by the non-local part; f constant in
   energy for B and P; Li, Be fitted with x_nl = 0.35; SRIM-2000 stopping "has lessened considerably
   for silicon targets and Z1 < 20" relative to ZBL-85 and to their data; the power law (5) "not
   strictly true"; Eisen's transmission data of limited accuracy. Sources named for the earlier
   calibrations: Hobler and Poetzl MRS 279 (1993) 165; Simionescu et al. NIM B 106 (1995) 47; Hobler
   et al. J. Appl. Phys. 77 (1995) 3697; Herzog et al. ESSDERC 95; Simionescu et al. NIM B 100 (1995)
   483 (As). Used: Phase 5k (stopping='hobler' / 'hobler_srim', hobler_table='imsil').
   Note: the theses' table (Wittmann 3.3 / Hoessinger 4.1: B 0.45, P 0.42, As 0.31 in the "a_U"
   column) does NOT follow eq. 6 (0.80, 0.56, 0.43): a different calibration; its two readings stay
   open (MISSING.md).
2. Current, Hobler, Kawasaki, Sugitani, "Channeled MeV B, P and As profiles in Si(100): Monte-Carlo
   models and SIMS", Proc. IIT 2018 (IEEE), pp. 251-254 [0abc72ac59661525]. Read (text layer).
   B 1.5 / 3 MeV, P 0.8 / 2.2 MeV, As 1.4 / 3.1 MeV, 0 deg tilt, 300 K and 723 K, doses 1e12-1e13;
   IMSIL: modified Kinchin-Pease, E_d = 15 eV, recombination factors 0.3 (B), 0.8 (P), 2 (As);
   Debye temperature 490 K, rms amplitude 0.083 A at 300 K and 0.125 A at 723 K; <100> channel
   diameter 2.716 A; Gaussian beam divergence. MeV range: outside our validated energies; data
   not digitised.
3. Crystal-TRIM manual, version 04/1D (Posselt, 2004; 12 p.) [85baa35b44641777]. READ IN FULL (text
   layer; table columns checked on the page image). Local electronic loss by a "modified
   Oen-Robinson model" with parameters C_el and C_el110 (default 1; formula NOT printed).
   Recommended C_el for boron: 2.2-2.0 (0.2-0.5 keV), 1.8 (1), 1.6 (2-4), 1.5 (5), 1.35 (8), 1.32
   (10), 1.25 (15), 1.2 (20), 1.1 (30), 0.9 (600, with C_el110 0.77), 0.9 (700 keV); F in BF2: 1.8 /
   1.5 / 1.4 / 1.3 at 6 / 14 / 25 / 52 keV; P: 1.5 (30), 1.45 (100; C_el110 0.97), 1.37 (200; 0.93),
   1.12 (500; 0.84), 1.05 (1000; 0.77); As: 2.0 (15), 1.57 (50), 1.46 (80), 1.3 (180 keV).
   Damage models 1-6; model 6 (amorphous pockets, c_acc and c_crit) recommended: B 0.1 / >= 0.5,
   BF2 0.17 / 0.1, P 0.2 / 0.1, As, In, Sb 0.3 / 0.05. Reference list of the Crystal-TRIM papers
   (Posselt and Biersack NIM B 64 (1992) 706; Posselt, Rad. Eff. Def. Sol. 130/131 (1994) 87: the
   places to look for the Oen-Robinson formula). Not used in the code.
4. HZDR-Publications-1013 = FZR-448, Annual Report 2005, Institute of Ion Beam Physics (140 p.)
   [1b48ae61a878eb83]. Read: only Posselt et al., "Multiple implantations into Si" (pp. 29-32,
   text layer). B 35 keV and As 50 keV sequences; SIMS (PHI quadrupole, depth calibration 5 %);
   Crystal-TRIM: native oxide 0.5 nm (HF clean; default 1.5 nm), C_lambda = 1.01, C_el = 1.1 (B),
   C_lambda = 0.9, C_el = 1.57 (As): C_lambda scales the ZBL stopping averaged over impact
   parameters, C_el the impact-parameter dependence; damage: As buildup C_a = 10.67 meV^-1,
   p_t = 0.12; B dynamic annealing C_a = 1.6 meV^-1, p_S = 0.01. Rest of the report not read.
5. HZDR-Publications-1795 = FZR-212, Annual Report 1997 (111 p.) [235d7849e886d227]. Read: only
   Schmidt, Posselt, Strecker, Feudel, "A new approach to full atomistic simulation of ion
   implantation within a commercial process simulator" (pp. 26-29): Crystal-TRIM inside DIOS,
   trajectory splitting criterion, lateral duplication. Phase 6 material. Rest not read.
## Hoessinger dissertation, sect. 3.3.3.3 (node44.html) - LaTeX source of the page read 2026-11-16
Eqs. 3.126-3.138, complete in the HTML comments: dE = dE_nl + dE_loc; (3.127), (3.129) as coded;
(3.134) S_e = (S_ep^-c + S_eb^-c)^c [exponent printed as c; Hobler and Murthy: -1/c];
(3.135) S_eb = 8 pi Z1^2 e^4 / (I0 eps_b) ln(eps_b + 1 + 5 / eps_b);
(3.136) eps_b = 4 E (m_e / (M1 m_0)) / (Z2 I0);
(3.137) I0 = 12 + 7 / Z2 for Z2 < 13, 9.76 + 58.5 Z2^-1.19 for Z2 >= 13 (eV);
(3.138) x_nl = y_nl (S_e / k)^(2q). Table 3.3 there: velocity-proportional limit, boron 2.2 MeV.
Used: crystal.bethe_bloch_hobler (Phase 5k), only to show the term is < 1 % at 15-80 keV.

## Fourteen files added to refs/IEEE on 2026-11-15 late (read 2026-11-16, text layer; not in git)
Relevant to the channel stopping (parameters checked on the page images where it says so):
1. Hobler, Poetzl, Schork, Lorenz, Gara, Stingeder, "Channeling of boron in silicon: experiments and
   simulation", ESSDERC 90, pp. 217-220 [70b3065f1c06d8f2]. READ IN FULL (scan, OCR text).
   Boron 17-150 keV, 1e13 cm^-2, into <111> and <100> Si in channeling direction (NO <110>); Varian
   350 D, electrostatic scan, incidence angle known to about 0.1 deg (point of 0 deg found by SIMS at
   several wafer positions; tilt series 0-1 deg on one wafer); SIMS Cameca IMS 3f, O2+ 5.5 keV; MARLOWE
   12 with 2 nm native oxide, Debye vibrations, Lindhard x 1.59 (Eisen), Oen-Robinson exp(-0.3 p/a),
   ZBL potential, crystal described to 1.5 lattice constants. Findings: non-local Lindhard stopping
   gives channelled ions "much too low" a penetration; impact-parameter dependence needed;
   simultaneous collisions make no difference; dechanneling underestimated (channeling peak too
   pronounced). Figs. 4-6: tilt series (<111>, 150 keV) and energy series (<111>, <100>): scans with
   histograms; an INDEPENDENT on-axis boron data set (not digitised).
2. Hobler, Poetzl, "Simulation of two-dimensional implantation profiles with a large concentration
   range in crystalline silicon using an advanced Monte Carlo method", IEDM 1991, pp. 693-696
   [909f2b4f9ba2aa1f]. Read; eqs. 1-4 and the parameters on the page images.
   (1) dE_nl = N S_e dR [x_nl + x_loc (1 + pmax/a) exp(-pmax/a)]; (2) dE_loc = x_loc S_e / (2 pi a^2)
   exp(-p/a); (3) S_e = k sqrt(E), x_nl + x_loc = 1, a = f a_12 / 0.3; pmax = 2.35 A.
   Boron, from channeling experiments in <100> AND <110> silicon at 17 and 150 keV (their ref. [7]):
   k = 1.5 k_L, x_nl = 0.4, f = 0.8; refined (4): x_nl = min(y_nl E^q, 1), f = f1 + (f2 - f1) x_nl with
   y_nl = 0.035 eV^-0.25, q = 0.25, f1 = 1, f2 = 0.5. An earlier boron CALIBRATION than the IMSIL
   default of Hobler and Murthy (0.15, 0.11, f = 0.8); at 15 keV the two agree closely (x_nl 0.39 vs
   0.43, f 0.81 vs 0.80). Partner search: cubes of a quarter lattice constant. 5 keV boron data of
   Michel 1984 fitted. Lateral <110> channeling at mask edges (Phase 6 material).
3. Herzog, Simionescu, Hobler, Palmetshofer, Piplits, Grasserbauer, "Monte Carlo simulation of
   channeled phosphorus implantations in silicon", ESSDERC 95, pp. 187-190 [6c7dfc9385f6706c]. READ
   IN FULL; eqs. 1-2 and parameters on the page image. P 25 keV, 1e13-1e15 cm^-2, along [110], [100],
   [211] and a (111) plane, and (100) at 7 deg, (110) at 38 deg; dose rate < 0.1 uA/cm^2; SIMS Cameca
   IMS 3f, Cs+ 14.5 keV. IMSIL phosphorus parameters: k = 1.3 k_L, a = 0.55 a_OR, y_nl = 0.25 eV^-0.05
   (from Hobler and Poetzl 1993), changed here to 0.26 eV^-0.05, q = 0.05; damage: E_d = 15 eV,
   modified Kinchin-Pease, nu_stable = nu_gen f_rec (1 - N_V / N_sat) with f_rec = 0.8, N_sat = N_Si.
   (0.55 agrees with f = 1.37 / 15^(1/3) = 0.556 of Hobler and Murthy.) A complete phosphorus
   CALIBRATION. Fig. 1 (six panels, scans): not digitised.
4. Hobler, Vuong, Bevk, Agarwal, Gossmann, Jacobson, Foad, Murrell, ..., "Modeling of ultra-low energy
   boron implantation in silicon", IEDM 1997, pp. 489-492 [4146fda09732f58d]. Read. IMSIL vs MD at
   0.25 keV (agree over 4 decades; BCA adequate); 0.25-2 keV boron into a-Si and (100) Si, 1e15-2e15,
   HF dip, SIMS with O2+ 1-2 keV; IMSIL slightly too deep (about 30 A), attributed to the ZBL
   potential; states that IMSIL's models were verified for random and channeling implants in [100]
   and [110] with varying dose (Hobler et al., J. Appl. Phys. 77, 3697) from keV to MeV. No new
   stopping numbers.
5. Simionescu, Hobler, ..., "Monte Carlo simulation of ion implantation into two-dimensional
   structures and its application to the prediction of lateral SIMS results" (ESSDERC, 4 p.)
   [b6c4c2286941d0db]. Read. IMSIL 2-D; Debye temperature 490 K; boron damage saturation at
   4e21 cm^-3; As: recoil cascades + modified Kinchin-Pease. No stopping numbers.
6. File named "An_accurate_and_efficient_model_for_boron_implants_through_thin_oxide_layers..."
   [e023d81531bb94a2] actually contains Current, Hobler, Kawasaki, Sugitani (?), "Aspects of
   highly-channeled MeV implants of dopants in Si(100)", IWJT 2019 (6 p.). Read (text layer). MeV
   channeling, divergence 0-0.5 deg effects, same IMSIL settings as the IIT 2018 paper (f_rec 0.3 /
   0.8 / 2 for B / P / As; 490 K; 0.083 A). The Lim / Tasch thin-oxide paper is therefore NOT held
   under that name.
7. Hobler, "Simulation study of Al channeling in 4H-SiC" (4 p.) [5aa4185e863399e3]. Read (model
   section). Same partition written as dE_e = S_e [x_nl N dR + (1 - x_nl) / (2 pi a^2) exp(-p/a)],
   a = f_scr a_ZBL / 0.3; SiC parameters. Not our material.
Not relevant to implantation transport (read: title / abstract only): Hobler and Rafferty, {311}
defect evolution [85d8a986d2ac8b9d]; oxygen precipitation [e195ad0a47d8b01a]; Hobler, plus-factor
for TED [6a04b4ff42ca5c91]; Vuong et al., TED and boron out-diffusion [36b26cc0aac2a633]; Hobler and
Selberherr, IEEE Trans. CAD 7, 174 (1988), 2-D point defects (analytical) [38786403a5e8857c];
"Adaptive grid for Monte Carlo simulation of ion implantation" [09bd69a2f081dab0]: scan WITHOUT a
text layer, not read. Duplicate: the 10-page Hobler-Selberherr 1989 paper [d35ad8946307114d].
What this changes for the <110> question (Phase 5l): Hobler's boron calibrations (1991 and the IMSIL
default) both rest on <110> AND <100> channeling data at 17 and 150 keV (their ref. [7]; J. Appl.
Phys. 77, 3697), and both give (k/k_L) x_nl of about 0.6 at 15-17 keV. So with Hobler's data the
<110> range must be long, as this engine finds with K1, and Cai's <110> SIMS (about 30-40 % shorter)
disagrees with Hobler's <110> data, not only with this engine. Which data set is right for a
well-aligned (110) wafer cannot be decided from the papers held.
