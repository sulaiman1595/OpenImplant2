# Notes on two papers supplied by the user on 2026-11-15 (both read in full, text layer)

## 1. Cai, Groenbech-Jensen, Snell, Beardmore, arXiv physics/9901056 (28 Jan 1999), 12 pages
"A phenomenological electronic stopping power model for molecular dynamics and Monte Carlo
simulation of ion implantation into silicon". File: refs/Phenomenological electronic stopping power
model.pdf (sha256 a19334aace98fdc340dac7d8f3c5fc903f3c7d46ef36ef5e0cd63d7370c7a563). Open preprint.
Companion of physics/9901057 (phosphorus, already in SOURCES.md).

Model (atomic units), all equations readable:
- dE_e = [Z1 gamma(v1, r_s0)]^2 x integral of S_p(v1, r_s(x)) dx along the path          (eq. 16)
- effective charge fraction gamma = q + C (1 - q) ln[1 + (4 Lambda / r_s)^2], C = 0.5      (6)
  Lambda = 2 a0 (1 - q)^(2/3) / (Z1^(1/3) [1 - (1 - q)/7]), a0 = 0.24005                   (5)
  q = 1 - exp[-0.95 (y_r - 0.07)], y_r = v_r / (v_B Z1^(2/3))                              (10, 11)
  v_r = v1 (1 + v_F^2 / (5 v1^2)) for v1 >= v_F; = (3 v_F / 4)(1 + 2 v1^2/(3 v_F^2) - v1^4/(15 v_F^4)) otherwise   (8, 9)
  v_F = 1 / (alpha r_s0), alpha = [4 / (9 pi)]^(1/3)                                       (3)
- proton stopping S_p = (dE/dx)_R G(r_s);  (dE/dx)_R = (2 v / (3 pi)) [ln(1 + pi/(alpha r_s)) - 1/(1 + alpha r_s/pi)]   (12, 14)
  G(r_s) = 1.00 + 0.717 r_s - 0.125 r_s^2 - 0.0124 r_s^3 + 0.00212 r_s^4 for r_s < 6       (15)
- local r_s = [3 / (4 pi rho(x))]^(1/3) from the silicon charge density rho(x).
- One free parameter: r_s0 = 1.109 A for both boron and arsenic, all energies and directions
  (CALIBRATION with UT-MARLOWE; the phosphorus paper 9901057 has 1.148 A). Valence-only value: 1.061 A.
Charge density: "the solid-state Hartree-Fock atomic charge distribution" of their ref. 27 (Ziegler,
Biersack, Littmark, The Stopping and Range of Ions in Solids, 1985), spherical (muffin-tin); 0.798
electrons per Si atom lie outside the muffin-tin and are spread either over the interstitial volume
(background 0.119 e/A^3 as printed) or between the maximum collision distance and the muffin-tin radius.
NOT in the paper: the radial charge distribution itself and the muffin-tin radius. So the model still
cannot be coded from the papers we hold: it needs the Si solid-state charge distribution of the ZBL
book (not found in lunasrim's data files).
Simulation conditions stated: UT-MARLOWE, damage model off, dose 1e13 cm^-2, native oxide 16 A, 300 K,
maximum distance for a collision partner 0.35 lattice constants; low-energy As cases: oxide 3 A.
Not stated: beam divergence, SIMS depth accuracy.
Data shown (SIMS, thick lines; figures are vector graphics in the PDF):
- Fig. 1: B 15, 35, 80 keV, <100>, tilt/rotation 0/0;  Fig. 2: same along <110>;  Fig. 3: same at 7/30.
- Fig. 4: B 5 keV, <100> 0/0 and 7/7 (SIMS from Gaertner et al., NIM B 83, 87 (1993)).
- Fig. 5: As 15, 50, 180 keV <100>;  Fig. 6: As 15, 100 keV at 8/30;  Fig. 7: As 180 keV into amorphous Si.
- Fig. 8: As 5 keV 0/0 and 10/22;  Figs. 9-11: MD results (B, As 5 keV).
Use for this project: nine boron curves at 1e13 (three energies x three directions) with the oxide and
temperature stated: a far better data set for deciding the channel stopping than Tian Fig. 10(b)
alone (Phase 5a), and the first <110> data. Not digitised yet.

## 2. Posselt, Maeder, Groetzschel, Behar, Appl. Phys. Lett. 83, 545 (2003), 3 pages + cover
"Competing influence of damage buildup and lattice vibrations on ion range profiles in Si".
File: refs/crystal-trim results for P channeling.pdf (sha256
60483b19d50ef4bea61d2403d20e8ce45894ed763d1f6550aa17f75a881bedcd). AIP copyright; supplied by the
user (cover page: institutional download, 2016). Keep the repository private.

Experiment, as stated: P 140 keV into p-type (001) Si; [001] channel direction (aligned by the RBS/C
procedure) and 7 deg tilt with 22.5 deg rotation relative to [110]; doses about 5e13 and 5e15 cm^-2
(exact values in the figures); dose rate about 5e11 cm^-2 s^-1; room temperature and 350 C (300 C);
SIMS at Evans East, P detection limit 1e15 cm^-3, "accuracy of the depth calibration 5 %-10 %";
RBS/C: amorphous layer 280 nm at 5e15, RT, for both orientations (Crystal-TRIM: 278 nm).
Findings: at low dose the channeled profile is deeper at RT than at 350 C (thermal vibrations
dechannel); at high dose the opposite (damage dechannels at RT; no damage buildup at 300-350 C).
Crystal-TRIM settings, as stated: native oxide 1.5 nm; electronic loss parameters C_lambda = 1.0
(average over impact parameters, ZBL stopping) and C_el = 1.38 (impact-parameter dependence, modified
Oen-Robinson; the formulas are in their refs. 13, 14, NOT here); damage model parameters
C_a = 5.33 meV^-1, p_t = 0.1 (formula in their ref. 20, NOT here).
Thermal vibrations, eq. (2), complete:  Gaussian with
  <u^2>^(1/2) = 12.06 A / ((T_D/K)(M_t/amu))^(1/2) x (1/4 + (1/y^2) integral_0^y z dz / (exp z - 1))^(1/2),  y = T_D / T,
Debye temperature 500 K in Crystal-TRIM.
Use for this project:
- The Debye amplitude formula is now read in full from a second source. crystal.debye_amplitude has
  the same form with the constant 12.1 (from Hoessinger, where the page text was garbled) and
  T_D = 490 K (Wittmann): constant confirmed to 0.3 %; T_D 500 K is Crystal-TRIM's value.
- A stated SIMS depth accuracy (5-10 %) from a commercial laboratory of that period: a measure of the
  depth-scale systematics that Tian et al. do not state (Phase 5a found the default stopping 19-24 %
  short on axis: larger than this).
- A second data set with complete conditions including the temperature dependence (tests the
  vibration model) and an RBS amorphous thickness. Figures not digitised yet (they are raster images
  in this PDF; the Cai figures are vector paths, checked with pypdfium2).
