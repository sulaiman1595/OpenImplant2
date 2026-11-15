# Phase 5o - metric for the independent boron check (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5o-hobler90-boron and committed, with the digitised edges and the
digitiser, before any simulation of this project is compared with them.

Data: Hobler, Poetzl, Schork, Lorenz, Gara, Stingeder, ESSDERC 90, Fig. 6 (read in full): boron into
<100> Si in channeling direction (no tilt), 1e13 cm^-2 ("low enough to preclude any influence of
damage"), 150 / 100 / 45 / 17 keV; Varian 350 D; the point of 0 deg incidence found by SIMS at several
wafer positions, incidence angle known to about 0.1 deg; SIMS Cameca IMS 3f. Independent of the UT
Austin data used in Phases 5f / 5k. Digitised: the falling edge of the SIMS line behind the
channeling peak (validation/phase5o/digitise_hobler90.py; overlays inspected; depth axis checked on
the 0.1 um ticks within 0.009 um; reading uncertainty about 3 px = 0.009 um).
Quantity: depth D where concentration / dose last falls below 1e4 cm^-1 and below 1e3 cm^-1
(SIMS: median of the digitised edge within +-0.02 decades of the level; simulation: counts per 100 A
bin / (ions started x bin width in cm), deepest crossing, jackknife error over 20 groups; a level is
used only if every candidate has at least 20 ions beyond it).
SIMS values: 150 keV 0.9806 / 1.0582 um; 100 keV 0.8017 / 0.8707; 45 keV 0.5060 / 0.5538;
17 keV 0.3003 / 0.3393.
FITS an energy = both levels within +-10 % (the Phase 5f tolerance; at 17 keV the reading
uncertainty alone is 3 %).

Runs: implant_si(tilt 0, twist 0, damage off, 300 K), 51,200 ions, crystal depth 12,000 / 22,000 /
34,000 / 45,000 A at 17 / 45 / 100 / 150 keV. Nominal row: native oxide 20 A (the value the paper used
in its own simulation; not a measured value), divergence 0. Sensitivity rows (reported): oxide 10 A;
tilt 0.1 deg (the stated accuracy); divergence 0.5 deg (not stated in the paper).
Candidates: srim (default); K1 = preset 'boron_imsil'; K2 = stopping='hobler_srim', table 'imsil'.
Rule: a candidate PASSES if it fits all four energies in the nominal row. This is a check of the
boron preset on data it has not been compared with in this project; it does not change the preset
whatever the outcome (that would be the user's decision).

Disclosure: Hobler and Poetzl (IEDM 1991) say their boron calibration used channeling experiments
in <100> and <110> silicon at 17 and 150 keV (their ref. [7]); these may be the same measurements,
so for K1 this is partly a test of this engine against IMSIL's calibration data, and a real
extrapolation test only at 45 and 100 keV. Energies 100 and 150 keV are above the range validated in
Phase 5k (15-80 keV); the Bethe-Bloch term changes S_e by 0.4 % and 0.7 % there (not coded; below
the 1 % guard). Phase 5k is known (K1 and K2 fit Cai's boron curves at 15-80 keV). The figure and
the overlays were looked at, including the paper's MARLOWE histograms. No simulation of this project
has been compared with these edges. Expected outcome: not known.
