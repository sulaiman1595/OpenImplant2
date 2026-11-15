# Phase 5k - metric for the Hobler-Murthy channel stopping (fixed BEFORE the comparison with SIMS)

Written 2026-11-16 on branch phase5k-hobler-murthy and committed, together with the code of both
candidates and validation/phase5k/predisclosure.log, before any of these candidates is compared with
SIMS data.

Data, quantity, levels, tolerance and decision rule: those of validation/phase5f/METRIC.md, unchanged
(data/cai1999: boron 1e13 cm^-2 at 15 / 35 / 80 keV; DECISION = Fig. 1, <100> on axis; VETO = Fig. 3,
7/30; depth where the profile falls to C_max x 10^(-k/2); a candidate FITS a curve if every used
level is within +-10 % in depth; it is chosen only if it alone fits all six curves and survives the
sensitivity rows). Runs: implant_si(oxide 16 A, no damage, 300 K), 51,200 ions (as Phase 5g).
Sensitivity rows (divergence 0.5 and 1.0 deg; tilt 0.5 deg on axis) for candidates that fit all six
curves in the nominal row. Fig. 2 (<110>, an emulation that was never verified and failed for every
Hobler reading in Phase 5f) is REPORTED ONLY and decides nothing.

Candidates:
- K1: stopping='hobler', hobler_table='imsil'. Hobler and Murthy, Proc. IIT 2000, pp. 209-212, eqs. 1-6
  (read in full, equations on the page image) with IMSIL's default parameters for boron in silicon
  printed in its ref. [55]: k/k_L = 1.5, c = 0.9, x_nl(1 eV) = 0.15, q = 0.11, f = 0.8. A CALIBRATION of
  IMSIL, boron only (R5). Coded with S_e = S_L = k sqrt(E): the Bethe-Bloch interpolation of eq. 1
  (S_B as printed by Hoessinger, diss. TU Wien, eqs. 3.135-3.137) changes S_e by 0.02 / 0.07 / 0.26 %
  at 15 / 35 / 80 keV (predisclosure.log); the setup refuses energies where it exceeds 1 %.
  x_nl(E) = x_nl(1 eV) (E / 1 eV)^q (the low-energy form of eq. 5). No straggling of the electronic
  loss (as the existing 'hobler' mode).
- K2: stopping='hobler_srim', hobler_table='imsil'. The same partition (eq. 3: non-local share x_nl
  along the path, local share exp(-p/a) / (2 pi a^2) per collision, a = f a_ZBL / 0.3) applied to the
  SRIM-2013 stopping instead of k sqrt(E); SRIM straggling on the non-local share. This is a
  CONSTRUCTION OF THIS CODE, built after seeing the residuals of Phases 5f-5j; x_nl and f were fitted
  by Hobler with his own S_e, and his Fig. 1 says SRIM-2000 is lower than his data for light ions.
  It cannot become a default without the user.
- References, re-run with the same ion number: srim (default); the theses' table read as "f, eV"
  (Phase 5f candidate "hobler f, eV", table 'wittmann').

Disclosure - known when this was written (validation/phase5k/predisclosure.log; no SIMS comparison of
K1 or K2 yet):
- random stopping of K1 against SRIM-2013: 1.07 / 0.96 / 1.01 at 15 / 35 / 80 keV (K2: 1 by
  construction); Phase 5f showed SRIM's random stopping fits off axis, so K1 may come out a few
  per cent shallow at 15 keV and deep at 35 keV off axis;
- non-local stopping (k/k_L) x_nl: 0.65 / 0.71 / 0.78 (theses "f, eV": 0.80 / 0.97 / 1.17);
- stopping on the <100> axis relative to random: 0.70 / 0.72 / 0.75 (theses "f, eV": 0.51 / 0.60 /
  0.70; Phase 5g SRIM-normalised density variants: 0.88 / 0.94). Phase 5f results for the bracketing
  cases: srim -11 to -22 % on axis (too shallow); theses "f, eV" -11 to +18 % on axis and -1 to -15 %
  off axis. K1 and K2 lie between them on axis, so an improvement on axis is expected; whether all
  levels come within 10 % is not known;
- the kernel conserves the random stopping under the partition: K2 / srim mean depth 1.0065 +- 0.0067
  with randomised lattice positions;
- the Crystal-TRIM manual lists C_el = 1.25 for boron at 15 keV, numerically 1/f; C_el varies with
  energy (2.2 to 1.1) while f is constant and the Oen-Robinson formula of Crystal-TRIM is not held:
  recorded as a coincidence, not as agreement.
How a miss would be read (stated beforehand): K1 has no missing term of any size at these energies,
so its result stands as the IMSIL boron calibration run in this code's crystal engine; differences
from IMSIL's own results would point to the engine (partner search, vibrations, pmax average), not
to the parameters. Expected outcome: not known.
