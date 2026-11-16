# Phase 5av - diagnosis: why boron 10 keV at 15-30 deg tilt comes out too shallow in the crystal (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5av-tilt-diagnosis and committed with the script before any run.

## Why
Phase 5at: Claudio's crystalline wafers (B 10 keV, 5e14) have junction depths (depth at 1e18) of 177 nm at 15 deg
and 157 nm at 30 deg tilt and maxima of 5.4e19 and 6.8e19; this code gives 123-140 nm and 113-137 nm with maxima of
8-9e19, with or without the dose model, while the thesis's own Monte Carlo simulator follows the
measurement. On axis this code is within 2 %. The cause is not known.

## What is done: a DIAGNOSIS, no verdict
One change at a time around the base case (B 10 keV, 5e14, preset 'boron_imsil', bare surface, default dose
model, 51,200 ions), reported as X_j at 1e18 (25 A bins, jackknife over 20 groups) and the maximum
concentration, next to the measured 177 nm / 5.4e19 (15 deg) and 157 nm / 6.8e19 (30 deg):
- A. tilt scanned near low-index directions: twist 0 (the plane containing [100] and [011]; <n11> axes:
  [511] at 15.8, [411] at 19.5, [311] at 25.2 deg) and twist 45 (<n10> axes: [510] at 11.3, [410] at 14.0, [310] at 18.4,
  [210] at 26.6 deg);
- B. twist scanned at tilt 15: 0, 2, 5, 10, 22.5, 35, 40, 43, 45;
- C. beam divergence 0.5, 1 and 2 deg (standard deviation) at 15 / 0 and 15 / 22.5;
- D. no dose model; the weak de-channeling rule (rho_dechannel = 2 N_Si);
- E. lattice vibration: 77 K instead of 300 K;
- F. transport options of the kernel: pmax 2.715 A (a / 2) instead of 2.35 A; rules 'mcimpl-as-read';
- G. the randomised lattice (the amorphous limit of the same kernel), for reference.
Nothing is adopted. A setting that happens to reach the measured value is a lead to examine, not a fit:
twist, divergence and oxide of the wafers are not stated, so agreement at some setting cannot be told from
a coincidence with one table value. The thing looked for is a MECHANISM: which change moves X_j by the
missing 30-50 nm at all.

## Disclosure
Known (Phase 5at): 15 deg: twist 0: 140 nm, 22.5: 127, 45: 123; without damage 154, 120, 120; 30 deg: 132, 121, 126;
without damage 137, 113, 114. 45 deg at twist 45 (the [110] axis): 281 nm. Amorphous engine at 15 deg: 97 nm.
No run of this phase exists.

## Addition after the result was seen (2026-11-16)
The measured data sets for boron near 10 keV compared with EACH OTHER at equal concentration per dose
(Claudio's X_j is C = 1e18 at 5e14, i.e. C / dose = 2000 per cm; in Bohmayr's 5e13 curves that is the 1e17
level, already in validation/phase5ap/compare_bohmayr.log and phase5ar/compare_bf2.log). Scope of the scan:
changes C to F were run at tilt 15 only; the oxide was not varied here (0 and 15 A in Phase 5at).
