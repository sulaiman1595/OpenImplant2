# Papers supplied by the user in refs/IEEE/ on 2026-11-15 - first pass (2026-11-15)

29 PDFs (IEEE Xplore downloads under the user's institutional licence, as their footers say). The
PDFs are NOT in git (copyright / licence; refs/IEEE/ is in .gitignore). Status of this file: FIRST
PASS. "Read" below means the text layer was read (scans: OCR text, so numbers can be wrong);
equations were checked on page images only where it says so. Nothing from these papers is in the code.

## Files that are not the paper
Three files are print-outs of a PDF viewer window showing page 1 only (re-save the real PDFs):
- "Monte Carlo simulation of ion implantation into single-crystal silicon including new models for
  electronic stopping and cumulative damage" = Klein, Park, Tasch, IEDM 1990, p. 745 (page 1 of 4).
  This is the key UT-MARLOWE stopping / damage paper (MISSING.md section A).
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
