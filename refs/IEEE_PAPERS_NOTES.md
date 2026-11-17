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
   [2026-11-17, eqs. 1-2 read on the page image: s_J = (1 / A_J) sum_i w_i l_i (weighted trajectory length per cell area),
   w_i = 1 / 2^L_i; a splitting point is set when a particle enters a cell K with s_K / s_s < 2 w_m (s_s: the surface cell
   entered by the original projectile); stored state: position, energy, direction and the positions of the neighbouring
   target atoms, in particular the last collision partners; only input: the maximum splitting level. Not built (Phase 6a
   uses Yang's fixed depths).]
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

## Sixteen files supplied by the user on 2026-11-16 (refs/uploaded_2026-11-16, not in git; the user states they are legitimate copies)
Read on 2026-11-16 from the text layer of the PDFs. "In full" = every page of text; the figures were NOT read for numbers
(two figure pages were looked at only to see whether the curves can be read). All are from the University of Texas at
Austin group (Tasch) whose data and models are already used in this project.

### Read in full
1. **S. Yang, C. Park, K. Klein, P. Gupta, A. Tasch, R. Simonton, G. Lux, C. McGee, "Dependence of profiles of arsenic implanted
   into silicon on tilt and rotation angles", Mat. Res. Soc. Symp. Proc. 235, 197-202 (1992).** (Yang1992_MRS235_197...)
   - Arsenic 15, 50, 100, 180 keV, 1e13 to 8e15 cm^-2, (100) Si, 125 mm wafers, Eaton NV6200A (electrostatic scanning).
   - STATED: native oxide "estimated to be about 1.0 nm"; half-angle beam divergence "less than 0.5 deg"; crystal cut error
     generally below 0.5 deg (corrected with Therma-Wave maps); SIMS depth scale within 5 %; concentrations from the peak
     integral and the known dose; Cs+ 6 keV for the lower implant energies (the text layer reads "( < 50 keV)"; the sign may be damaged), 14.5 keV above.
   - Rotation reference: rotation 0 = the {110} planar channel, 45 deg = the {100} planar channel (p. 199). This is this
     code's twist (twist 0 tilts the beam towards y, the <011> direction perpendicular to the primary flat, so the beam stays in a {011} plane; openimplant/crystal.py, simulate_si).
   - Critical angle of the <100> axial channel for arsenic: about 2.8 deg at 50 keV, 2.2 deg at 180 keV (their calculation).
   - Figures with SIMS curves: Fig. 1 (15 / 50 / 180 keV, 1e14, tilt 0 / 2 / 10 deg, rotations 0 / 22 / 45 deg), Fig. 3 (15 and
     50 keV, 1e14, rotation 0, several tilts), Fig. 4 (180 keV, 1e14, tilt 8 deg, several rotations). Small figures, line
     curves that overlap; page 200 was looked at: readable for the depth at fixed levels, not attempted.
   - Scope: tilt 0-10 deg only. It does NOT address the open arsenic question of Phase 5ap (30 keV at 30 deg tilt).
2. **P. Gupta, C. Park, K. Klein, S. Yang, S. Morris, V. Do, A. Tasch, R. Simonton, G. Lux, "The detailed variation of boron
   and fluorine profiles with tilt and rotation angles for BF2+ ion implantation in (100) silicon", Mat. Res. Soc. Symp.
   Proc. 235, 203-209 (1992).** (Gupta1992_MRS235_203...)
   - BF2 15, 35, 65 keV; 1e13, 1e14, 8e15 cm^-2; tilt 0-10 deg; rotation 0-45 deg; 125 mm wafers, Eaton NV6200.
   - STATED: "bare (with a thin native oxide - 1 nm thick)"; half-angle beam divergence "approximately 0.5 deg"; wafer
     cooling temperature -20 C (NOT room temperature); SIMS O2+ at 3 keV per O atom; concentration accuracy "better than
     50 %"; depth within 10 %; amorphisation threshold dose for BF2 given as about 5e14 cm^-2; damage "more than three
     times" that of boron at the same boron energy (no number beyond that).
   - Boron energy in BF2 taken as about 22 % of the molecule's energy (as this code does, Phase 5ar).
   - Same rotation reference as Yang et al.
   - Figures: Fig. 1 (boron and fluorine, 1e13, rotation 0, tilt 0 / 2 / 4 / 6 / 8 / 10 deg at 15, 35, 65 keV), Fig. 2 (35 keV,
     tilt 2 and 10 deg, several rotations), Fig. 3 (35 keV, dose series at tilt 0 / rotation 0 and tilt 8 / rotation 30),
     Fig. 4 (contours). Page 206 was looked at: the boron curves at 1e13 can be read near 1e17; noisy below 1e16.
   - Use: Fig. 3 (dose series) would test the BF2 option of Phase 5ar on a third data set; Fig. 1 is boron at 3.4-14.6 keV
     at low dose and stated tilt (the question of Phase 5av). Fluorine profiles: this code has no fluorine.
3. **K. M. Klein, C. Park, A. F. Tasch, "Monte Carlo simulation of boron implantation into single-crystal silicon", IEEE
   Trans. Electron Devices 39, 1614-1621 (1992).** (Klein1992_IEEE_TED39_1614...)
   - The journal version of the IEDM 1990 paper used in Phase 5aw; its Figs. 4 and 5 are the IEDM Figs. 3 and 4 by their captions (the figure pages were not compared).
   - STATED for the boron wafers: Eaton NV6200; "The beam divergence of this implanter has been determined to be 0.5 deg";
     room temperature; SIMS (CAMECA IMS-3f, 10 keV O2+) errors within 10 % in concentration and 5 % in depth; lowest
     concentration resolved about 1e16 cm^-3.
   - NOT stated: the thickness of the native oxide (only that one is included, with "appropriate values"). Two divergence
     models exist in UT-MARLOWE (uniform within a cone; Gaussian with the divergence as the three-sigma angle); which
     was used for the figures is not said.
   - Damage model: displacement energy 15 eV; capture radius 0.43 a (nearest-neighbour distance) chosen from 0.22-0.85 a
     by comparison with profiles (a CALIBRATION of theirs).
   - Stopping model: eqs. (1)-(9) in the text layer are partly unreadable (equations are images); not transcribed.
4. **K. M. Klein, C. Park, A. F. Tasch, "Local electron concentration-dependent electronic stopping power model for Monte
   Carlo simulation of low-energy ion implantation in silicon", Appl. Phys. Lett. 57, 2701-2703 (1990).** (Klein1990_APL57...)
   - The stopping model in short form; says the native oxide and "a beam divergence matching that determined
     experimentally for the implanter" are in the simulation, without numbers. Tables I, II: mean electronic energy loss
     for 15 / 35 / 80 keV boron on axis and at 7 / 30 (new model 9.03 / 26.77 / 70.81 keV on axis; 7.29 / 21.21 / 58.89 keV at 7 / 30).
   - Figs. 1-3: SIMS at 15, 35, 80 keV, 1e13, on axis and at 7 / 30.
5. **K. M. Klein, C. Park, A. F. Tasch, "Modeling of cumulative damage effects on ion-implantation profiles", Nucl. Instr.
   Meth. B 59/60, 60-64 (1991).** (Klein1991_NIMB59_60...)
   - The damage model as in item 3; 5000 ions; room temperature. Saturation defect concentrations for capture radii
     0.22 / 0.43 / 0.50 / 0.85 a: about 7.0e22 / 9.4e21 / 6.0e21 / 1.2e21 cm^-3 (exponents read from a damaged text layer: check on the page before any use).
   - Figs. 2, 3: SIMS for boron 15 keV on axis at 1e13, 5e14, 2e15, 8e15 and 35 keV at 7 / 30 at the same doses (dose
     series on bare wafers of this implanter).
6. **C. Park, K. M. Klein, A. F. Tasch, R. B. Simonton, D. E. Kamenitsa, S. Novak, "Boron implant profile variation across a
   single wafer due to electrostatic scanning", Nucl. Instr. Meth. B 59/60, 159-163 (1991).** (Park1991_NIMB59_159...)
   - The actual tilt varies across a wafer by about +-2.5 deg (125 mm) or +-3.0 deg (150 mm) with this implanter; SIMS
     is therefore tied to a position on the wafer. Crystal cut errors below 0.5 deg for most wafers. SIMS depth within 5 %.
   - Bearing on Phases 5ag / 5aw: the stated tilt holds only at the wafer centre; where the SIMS crater was is not said
     in the papers held.

### Dissertations (sections read, as listed; the rest NOT read)
7. **Di Li, "Three-dimensional Monte Carlo Simulation of Ion Implantation", dissertation, Univ. of Texas at Austin, 2002**
   (DiLi2002...; 114 PDF pages). Read: contents, PDF pages 11-29 (end of ch. 1, ch. 2 "Ion Stopping Models and Damage Models",
   ch. 3 "Low Energy Consecutive Implants into SiO2-Capped Si"). Not read: ch. 4-6, appendices.
   - Ch. 2: modified Kinchin-Pease, n = kappa E / (2 E_d), kappa = 0.8, E_d about 15 eV; net increase n f_rec (1 - N / N_alpha):
     the same form as this code's statistical dose model. Stopping equations (2.2)-(2.5) are garbled in the text layer.
   - Ch. 3 data (figures, not read for numbers): Sb 10 / 15 keV on axis through 0 / 20 / 50 A CVD oxide; boron 3 keV, 2e14, on
     axis, through 2 nm oxide, with and without Sb preamorphisation (10 keV 6e13 / 1e14; 15 keV 3e13; 25 keV 9e13); BF2 5 keV
     1e14; RBS amorphisation fractions. Statement: 2 nm of oxide changes the junction depth by 10 nm even for Sb.
     This code's crystal engine does not implant Sb, so the sequences cannot be run as they stand.
8. **Yang Chen, "A Universal Species Ion Implantation Model for Implants into Topographically Complex Structures with Multiple
   Materials", dissertation, Univ. of Texas at Austin, 2001** (YangChen2001...; 103 PDF pages). Read: contents, PDF pages 60-74
   (ch. 5 to eq. 5.13). Not read: ch. 1-4, the end of ch. 5, ch. 6-8.
   - Ch. 5: UT-MARLOWE had separate, validated models for B, BF2, As, P, In, Sb, Ge; other species by scaling the scattering
     tables with the ZBL universal potential (reduced radius x, eqs. 5.6-5.13). Nothing used by this code.

### The three Klein 2-D papers: READ IN FULL 2026-11-17 (text layer; the file names still say NOT_READ) - Phase 6b
(They are listed again in the block below, which is kept as it was written.) Content: a semi-empirical 2-D model for
boron, N(x, z) = r f_d(z) f_l(x) + (1 - r) g_d(z) g_l(x) (dual Pearson in depth, two more Pearson functions sideways), the
lateral functions fitted to UT-MARLOWE 2-D maps at 1e13 cm^-2 "where the effect of cumulative damage may be neglected".
The maps: 50,000 ions into an area five lattice constants square, the positions repeated over the open window and
projected on the cross-section; mask impenetrable, vertical edge; shadow of a thick mask "easily accounted for" (IEDM) /
neglected in the examples (NIM B). All three say that no method existed to measure 2-D profiles at the needed
resolution (about 100 A). Figures: iso-concentration contours only (15 and 80 keV, tilt 0 / 7, rotation 0 / 30 / 180,
windows of 200-300 nm), no numbers printed. Used: the construction and the towards / away trend of IEDM Fig. 4.

### Held, NOT READ (first lines and a keyword search only; they are not sources until read)
- K. M. Klein, C. Park, S. Morris, S.-H. Yang, A. F. Tasch, "A two-dimensional B implantation model for semiconductor process
  simulation environments", Nucl. Instr. Meth. B 79, 651-654 (1993).
- K. M. Klein, C. Park, S. Yang, S. Morris, V. Do, A. F. Tasch, "A new computationally-efficient two-dimensional model for boron
  implantation into single-crystal silicon" (proceedings, p. 217).
- K. M. Klein, C. Park, S.-H. Yang, A. F. Tasch, "Accurate and efficient two-dimensional modeling of boron implantation into
  single-crystal silicon", IEDM 1991.
- C. Park, K. M. Klein, A. F. Tasch, "Efficient modeling parameter extraction for dual Pearson approach to simulation of
  implanted impurity profiles in silicon", Solid-State Electronics 33, 645-650 (1990).
  (Two-dimensional and dual-Pearson models: outside what this code does now.)

### Second copies and non-sources
- Second copies of papers already in refs/IEEE and read earlier (different scans, same papers; see the notes above): Morris et al., IEEE Trans. Semicond. Manuf. 8,
  408 (1995); Park et al., IEDM 1991 ("Paradoxical boron profile broadening..."); Klein, Park, Tasch, IEDM 1990.
- One 2-page file is a page of "World Abstracts on Microelectronics and Reliability": abstracts only, not a source.

### What this changes for Phase 5aw (nothing is re-judged here)
- Beam divergence 0.5 deg is now STATED for the boron wafers of Klein, Park, Tasch (journal version). The thickness of the
  native oxide is still not stated for the boron wafers; "about 1 nm" is stated for the arsenic and BF2 wafers of the
  same laboratory and implanter (other batches), so using it for the boron curves is an inference. Searched for it also in Morris et al. 1995 (oxidised wafers, 5-40 nm grown oxide; no native-oxide thickness) and in Park, Klein, Tasch 1990 (only: the SIMS surface peak is due to the native oxide).
- The rotation reference is now stated (rotation 0 = {110} planes) and agrees with this code's twist.
- Phase 5aw ran a 15 A oxide and a 0.5 deg divergence separately (as sensitivities), never 10 A and the divergence together.
  This code's `divergence` is the standard deviation of a Gaussian in each of two directions; the papers give a half angle
  (cone, or three sigma of a Gaussian): 0.5 deg half angle corresponds to a smaller spread than `divergence=0.5`.

## Six more files supplied by the user on 2026-11-16 (second batch; refs/uploaded_2026-11-16, not in git)
PROVENANCE AS KNOWN: the file names as supplied carry the tag of a download site (z-library); the user has stated that
the copies he uploads are legitimate. This project cannot check that; whether these six count as sources under the
project rule "paywalled papers are not taken from unauthorised copies" is the user's decision (put to him 2026-11-16).
DECIDED BY THE USER 2026-11-16: yes, they count as sources.
Read from the text layer; "in full" = every page of text; no figure was read for numbers. Equations are partly images.
The numbers marked CHECKED ON THE PAGE were read again from a rendered image of the page (the text layer is damaged there).

1. **G. Hobler, A. Simionescu, L. Palmetshofer, C. Tian, G. Stingeder, "Boron channeling implantations in silicon: Modeling of
   electronic stopping and damage accumulation", J. Appl. Phys. 77, 3697-3703 (1995).** READ IN FULL. THE PAPER THIS PROJECT WAS
   BLOCKED ON for independent <110> boron data.
   - DATA (Figs. 3-7, SIMS, continuous lines): boron 20 keV, 1e13 / 1e14 / 1e15 cm^-2 (and 1e16 along [110]), room temperature,
     dose rate below 0.1 uA/cm^2: along [110] on (110) wafers (tilt 0); along [100] on (100) wafers (tilt 0); parallel to a (111)
     plane ((110) wafer tilted 10 deg about an axis parallel to [111]); along [211] ((110) wafer tilted 30 deg about the same
     axis). Alignment 0.2 deg in tilt, about 1 deg in rotation; checked by backscattering. SIMS: O2+ 5.5 keV; "The inaccuracy of the depth
     scale is in the range of <= +-5 % rel."; reproducibility of the calibration within a day +-2 %; concentration
     "including systematic errors is +-5 % rel. for concentrations higher than 1e16" (all three CHECKED ON THE PAGE).
   - Native oxide: "An optimum value of 10 A has been found for the (110) wafers and a value of 15 A for the (100) wafers" (fitted
     by them, not measured). For [211] a misalignment of 1 deg was assumed in their simulations. "The difference in the shape
     of the simulated and the measured trailing edges of the [110] channeling profiles (Fig. 3) is not understood at present."
   - Electronic stopping (their eqs. 1-6): non-local part + impact-parameter part, x_nl = y_nl E^q, a = f a_I / 0.3, S_e = k sqrt(E)
     with k = 1.5 k_L; pmax = 2.35 A; Debye temperature 490 K; B-Si ZBL potential. PARAMETERS STATED: "q = 0.12, y_nl = 0.16 eV^-0.12,
     and f = 0.6" (CHECKED ON THE PAGE). Same form and units as this code's tables (x_nl = y E^q with E in eV; a = f a_12 / 0.3;
     crystal.py lines 62-70). NOTE: this is NOT the set in this code's hobler_table='imsil' for boron (f 0.8, y 0.15, q 0.11,
     the later values of Hobler and Murthy 2000 / the IMSIL manual) nor the two 1991 sets: it is a FOURTH published boron
     set (CALIBRATION, boron only). The paper itself tried x_nl = 0.4, f = 0.8 first (worse for [110]).
   - Range definition of their Fig. 1: depth where a low-dose profile falls to 0.3 of its peak (above 30 keV) or to
     0.01 x E[keV] of it (below 30 keV).
   - Damage model: modified Kinchin-Pease, displacement energy 15 eV; stable fraction f_rec = 1/8 (from tilted 35 keV data
     of Tasch et al. 1989); recombination with earlier damage p_rec = N_V / (2 N_sat), net factor (1 - 2 p_rec) [their eqs. 7, 9];
     saturation N_sat = 4e21 cm^-3; displaced atoms at RANDOM positions (tetrahedral sites fit worse); "room temperature
     values"; accuracy of the two numbers about 20 %. COMPARISON WITH THIS CODE: the code's boron numbers are 0.139 and 4e21, taken
     from Wittmann's thesis (MCIMPL, Table 3.4). N_sat agrees; f_rec does NOT (0.125 here; 0.125 also in Hoessinger's
     Table 3.5). That the MCIMPL numbers descend from this paper is this project's INFERENCE, not something read.
2. **S.-H. Yang, S. J. Morris, S. Tian, K. B. Parab, A. F. Tasch, "Monte Carlo simulation of arsenic ion implantation in (100)
   single-crystal silicon", IEEE Trans. Semicond. Manuf. 9, 49-58 (1996).** READ IN FULL.
   - Simulation conditions stated: 1.5 nm native oxide, Gaussian divergence with 0.5 deg as the THREE-SIGMA half angle, 300 K,
     Debye temperature 500 K. (Phase 5ba used Yang 1992. The 1996 paper does not say that its SIMS profiles are the 1992 ones: same group, same
     implanter type, same energies; NOT stated to be the same wafers. So this is the group's later choice, not a fact
     about the Phase 5ba wafers.)
   - Experiment: As 15 / 30 / 50 / 100 / 180 keV, 1e13 to 8e15, tilt 0-10, Eaton NV6200AV; beam current kept low (rise under 30 C);
     crystal cut error under 0.2 deg; SIMS: above 50 keV Cs+ 14.5 keV on a Cameca IMS-3f, depth within 10 %; at and below 50 keV
     Cs+ 6 keV at 60 deg on a Perkin Elmer 6600, "overall accuracy ... within 15 %". (In THIS paper the 50 keV profiles were
     measured with 6 keV; for the Phase 5ba data (Yang 1992) that is a hint, not a statement.) Tilt is about an axis parallel to the (110) wafer flat.
   - Stopping: density-functional arsenic stopping (Echenique, private communication) with an ab initio electron
     distribution (Joannopoulos, private communication): NOT reproducible from the paper (the fit constants A, B are given;
     the electron distribution is not).
   - Damage: point defects with recombination (capture radius 0.43 a), interstitials at tetrahedral sites, amorphous at
     10 % displaced, "amorphous pocket" probability P_a = (P_vac + P_int) / (2 k), k semi-empirical (value in a figure). The
     dose that shuts the channels is given as "as low as 3e13" for arsenic.
   - Figures with SIMS: Fig. 1 (8 deg tilt, rotations), Fig. 4 (15 keV, 0 / 0), Fig. 5 (15 and 180 keV, tilt / rotation), Fig. 7 (dose
     series at 15, 50, 180 keV on axis, 5e13 ... 8e15), Fig. 6 (180 keV, 1e13). The dose series are NEW data for this project.
3. **S. Tian, "Accurate Monte Carlo simulation of fluorine and BF2 ion implantation into crystalline silicon", Nucl. Instr.
   Meth. B 215, 403-412 (2004).** READ IN FULL.
   - A BF2 model with BOTH atoms followed (the "model B" of this project's open decision): the molecule dissociates at the
     surface, energies by mass, one fluorine trajectory with doubled weight (dose and damage), the atoms interact only
     through the accumulated damage; the same parameters as for elemental B and F, no further fit.
   - Model (Taurus Monte Carlo): damage n = kappa E_D / (2 E_d), kappa 0.8, E_d 15 eV; net increase n c (1 - C / N) [eq. 2];
     switching to the amorphous model with probability C / N, full above x = 0.25 [eq. 3]; stopping: non-local + local with
     x_nl = b eps^q (reduced energy), f = 1.45 / Z1^(2/5), an extended Lindhard-Scharff S_e with parameters a, d [eqs. 4-7; partly
     garbled in the text layer]. Table 1: boron a 1.5, b 0.44, c 0.225; fluorine a 1.1, b 0.15, c 0.5; d = 1.425, q = 0.075.
     Debye temperature 519 K. CALIBRATION of another simulator (R5); the stopping form differs from this code's.
   - Table 2, measured amorphous-layer thickness for BF2 (XTEM / RBS, with references): 5 keV 5e14 (4 / 30): 7.8 nm; 10 keV
     5e14: 9.2 nm; 20 keV 1e15 (0 / 0): 30.0 nm; 35 keV 5e14 (0 / 0): 40.0 nm; 65 keV 5e14 (1 / 0): 75.0 nm. Against Phase 5as (points read from Tian 1998 Fig. 8): 35 keV 5e14 is the same point (40 nm);
     65 keV 5e14 is given here as 75.0 nm where 80 +- 3 nm was read from the figure; 5, 10 and 20 keV are conditions Phase 5as
     did not have. Quoted from other papers, not measured by Tian.
   - Figures: Gupta's BF2 data again (35 keV: tilt / rotation at 1e13; dose series), fluorine profiles; statement that fluorine
     channels much deeper than boron in BF2 implants.
4. **G. Hobler et al., "Modeling of ultra-low energy boron implantation in silicon", IEDM 1997, pp. 489-492.** READ IN FULL.
   - Boron 0.25-2 keV, 1e15 into (100) Si (HF dip), 2e15 into amorphous Si; SIMS with 1-2 keV O2+; tilt / twist 5 / 1.5 deg
     (CHECKED ON THE PAGE) and 7 / 22. IMSIL profiles "somewhat deeper than the measured ones in the upper concentration range";
     attributed to the ZBL potential. Low-energy channeling is dominated by <110>; critical angles quoted from Hobler 1996.
     Below this code's validated range (5 keV and up); not used.
5. **G. Otto, G. Hobler, P. Pongratz, L. Palmetshofer, "Is there an influence of ion-beam-induced interfacial amorphization on
   the a/c-interface depth in silicon at common implantation energies?", Nucl. Instr. Meth. B 253, 227-231 (2006).** READ IN FULL.
   - The growth of an existing amorphous layer under further implantation exists at room temperature for sub-MeV ions (one
     experiment: 60 keV Si, 4e14: 89 -> 96 nm) and not at liquid-nitrogen temperature. States that critical densities for
     amorphisation extracted from data "may vary by up to a factor of 10". Bears on the user's decision 3 (the amorphisation
     criterion is not one number); this code has no such mechanism.
6. **S.-H. Yang, D. Lim, S. J. Morris, A. F. Tasch, "Improved efficiency in Monte Carlo simulation of ion implanted impurity
   profiles in single-crystal materials", Nucl. Instr. Meth. B 102, 242-246 (1995).** READ IN PART (abstract, introduction):
   trajectory splitting at preset depths ("rare event"); a speed technique, not physics. Not used.
   [UPDATE 2026-11-17: READ IN FULL (5 pages, text layer; the file name still says READ_IN_PART). Ions passing d1 are
   recorded (position, energy, direction) and started again "several times"; same at d2, d3; the profiles of the N stages
   are combined "according to the corresponding doses of the stages". Not stated: how the depths are chosen, the number
   of restarts, how damage of the restarted ions is counted. Fig. 5: time savings against the number of stages (As 15 and
   180 keV, 8 / 30). Used in Phase 6a (opt-in).]

### What this second batch changes
- The <110> question is no longer blocked on a paper: Hobler 1995 has boron 20 keV on REAL (110) wafers along [110], plus
  [100], a (111) plane and [211], at 1e13-1e16. With the wafer option of Phase 5bh these can be run as they were implanted.
  The figures have to be digitised first (not attempted).
- A fourth published boron stopping set (q 0.12, y 0.16, f 0.6) exists; this code does not have it.
- Boron damage numbers: the paper has f_rec = 1/8 and N_sat = 4e21 (room temperature, +-20 %); this code has 0.139 and
  4e21 (from Wittmann). A small DISCREPANCY in f_rec, recorded, nothing changed.
- For arsenic: the same group's 1996 simulations used 15 A oxide and a Gaussian with sigma = 0.167 deg, and measured 50 keV
  profiles with 6 keV Cs+ ("overall accuracy within 15 %"); not stated to be the wafers of Phase 5ba.
- Data not yet used: arsenic dose series on axis (Yang 1996 Fig. 7); BF2 amorphous thicknesses at 5, 10, 20 keV (Tian 2004
  Table 2, quoted values). [UPDATE 2026-11-16: Fig. 7 turned out not to be digitisable (Phase 5bm); the table was used in
  Phase 5bn; Hobler's Figs. 3-7 in Phase 5bk.]

## IMSIL manual 2021-09, sent again by the user on 2026-11-16 (file "index.php.pdf", 151 pages; no download-site tag)
The same document as SOURCES.md already lists (G. Hobler, TU Wien, "printed November 2, 2021"; open PDF of the author's
institute). Kept as refs/uploaded_2026-11-16/IMSIL_manual_2021-09_Hobler.pdf (not in git). Read this time: chapter 3
(physical models, pp. 15-25) IN FULL; the entries DIVERG, DAMAMO, DAMSAT, ED, FRACRG, FREC, RIBIIA and all of sect. 5.9
(&SEPAR); the rest NOT read. What is new against the earlier reading:
- Sect. 3.3, boron: "investigation of ultra-low energy B implants led to the conclusion that a higher value of frec and no
  damage saturation is preferable at low energies [IEDM 1997]. These values are also consistent with the dose dependence of
  higher-energy implantations in (100)-Si. The default values in IMSIL have been adjusted accordingly. It should be noted,
  however, that one should revert to the values given in [Hobler et al. 1995] if the dose dependence of [110] channeling
  is investigated." Defaults: FREC 0.3 for boron, DAMSAT infinite, DAMAMO 2.7e22 cm^-3 in Si, ED 15 eV.
  So IMSIL itself has TWO boron damage sets: (0.3, no saturation) by default and (1/8, 4e21) for [110] dose dependence.
  This code's boron set (0.139, 4e21) is the second kind. Bears on the open boron questions (Phase 5bg: damage capped at
  N_sat; Phase 5bd) and on the user's decision 3 (the amorphisation threshold 2.7e22 = 54 % of the atomic density is
  IMSIL's default for its own damage model; CALIBRATION of another simulator, R5).
- Sect. 3.1: Debye temperature 490 K recommended; simultaneous collisions "eliminated from IMSIL" (no benefit found).
  This code has simultaneous collisions (after Crystal-TRIM); a difference of method, recorded.
- DIVERG: MODDIV=1 isotropic within a cone of half angle DIVERG ("exact"), MODDIV=2 Gaussian with standard deviation
  DIVERG; for small angles the rms of the cone model is DIVERG / sqrt(2). Agrees with this code's two models (Phase 5be).
- Sect. 5.9 defaults as already recorded (FACSCR 1.37 / Z1^(1/3) = 0.80 for boron; XNL 0.15, 0.32 at 1 eV, 1 keV, i.e.
  q = 0.110): the code's 'imsil' boron set is today's IMSIL default; the 1995 set (0.6, 0.16, 0.12) is the older one.
- An interfacial-amorphisation model (IBIIA, Otto 2006) exists in IMSIL, off unless activated (RIBIIA default 100).

