# Phase 5i - metric for the screen-oxide test (fixed BEFORE any simulation of these cases)

Written 2026-11-15 on branch phase5i-screen-oxide and committed before any run.

Source: Park, Klein, Tasch, Simonton, Lux, IEDM 1991, pp. 67-70 (refs/, read in full; notes in
refs/IEEE_PAPERS_NOTES.md). Boron into (100) Si, 1e14 cm^-2, bare or through thermal SiO2; SIMS
(depth scale within 5 %). The figures are scans with four overlapping dashed curves each, so they are
NOT digitised. What is tested is what the paper states in words and shows in Figs. 2, 3, 6, 7, 8:
- T1 (Fig. 2, 80 keV, tilt 0 / rotation 0): thicker oxide gives SHALLOWER profiles:
  D(bare) > D(10 nm) > D(20 nm) > D(40 nm).
- T2 (Fig. 3, 80 keV, 7 / 30): thicker oxide gives DEEPER profiles:
  D(bare) < D(10 nm) < D(20 nm) < D(40 nm).
- T3 (Fig. 6, 35 keV): through 40 nm the 0/0 and 7/30 profiles are "almost identical"; bare they
  differ "significantly".
- T4 (Fig. 7, 80 keV): through 40 nm the profiles still depend on the angle (0/0 deeper than 7/30).
- T5 (Fig. 8, 35 keV): through 40 nm (fully randomised) the profile is still deeper than in
  preamorphised silicon (residual channeling).

Quantity: D = depth (A, from the top surface, oxide included, as the paper plots it) where the boron
concentration last falls below a level L, for L = 1e17 and 3e16 cm^-3 (levels where the curves of
Figs. 2, 3, 6-8 are separated and simulated tails still have >= 20 ions beyond them). Concentration
= counts per 100 A bin x dose / (ions started x bin width) (backscattered ions count in the
denominator). Error: jackknife over 20 groups (Phase 5a code, sim_levels on absolute levels).

Simulations: implant_si (defaults: damage=True, mcimpl dose model, divergence 0), 102,400 ions, crystal
depth 20,000 A (35 keV) / 34,000 A (80 keV), oxide 0 / 100 / 200 / 400 A. Preamorphised silicon:
the amorphous TRIM engine (openimplant.simulate) with a silicon layer, same ions and level rule.
Rotation 30 deg = twist 30 (as in Phases 5a-5h). Sensitivity rows (reported, decide nothing alone):
native oxide 16 A on "bare" silicon (not stated in the paper); divergence 0.5 deg ("typically
<= 0.5 deg").

Rules (choices of this code, stated here before any run):
- an ordering "A > B" is CONFIRMED if A - B > 2 sigma, VIOLATED if B - A > 2 sigma, otherwise TIED;
- T1, T2 pass at a level if bare vs 40 nm is confirmed and no adjacent pair is violated;
- T3 passes if |D(0/0) - D(7/30)| through 40 nm <= 1/3 of the same difference bare, and the bare
  difference is confirmed;
- T4 passes if D(0/0) - D(7/30) through 40 nm is confirmed and >= 1/3 of the bare difference;
- T5 passes if D(40 nm, 7/30) - D(amorphous) is confirmed and >= 10 % of D(amorphous);
- Gate 5i PASSES if T1-T5 pass at both levels in the nominal row. Magnitudes are not tested.

Disclosure: when this was written the paper's figures had been looked at (trends as above); no
simulation of these cases had been run. Expected outcome: not known.
