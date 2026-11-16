# Phase 5bb - boron from BF2 at 1e13: concentration at a fixed depth against tilt and rotation (Gupta et al. 1992, Fig. 4) (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bb-gupta-contours; committed with the readings and the scripts before any run of this
phase. Continues the plan in CONTINUE.md (the user said to go on). Chosen instead of Fig. 1, whose six curves per panel
overlap under their label arrows.

## Source, conditions
Gupta et al., Mat. Res. Soc. Symp. Proc. 235, 203 (1992), read in full (text); conditions as in Phase 5ay: native oxide
about 1 nm, half-angle divergence about 0.5 deg, wafers at -20 C; concentration accuracy "better than 50 %", depth
"within 10 %". Fig. 4: "Contours of constant boron concentration ... in tilt and rotation angle space", BF2 at 1e13 cm^-2:
(a) 35 keV at a depth of 1500 A, (b) 65 keV at 2000 A; labels in 1e15 cm^-3.
The contours are the authors' interpolation over many profiles: the points read from them are NOT independent measurements.

## Data (read_fig4.py, read_fig4.log, data/gupta1992/fig4_contours.csv; overlays inspected before this commit)
Read: the tilt at which each labelled contour meets the rotation-0 axis and the 45-degree line (by eye on the enlarged
figure, supported by pixel scans; +-0.2 deg, +-0.3 where a contour meets a grid arc), and the label at tilt 0.
| panel | rotation 0 | rotation 45 |
|---|---|---|
| (a) 35 keV, 1500 A | 140 at 0; 100 at 2.33; 50 at 4.35; 20 at 7.53; 10 at 9.8 | 100 at 1.85; 50 at 3.82; 20 at 5.9; 10 at 7.84; 5 at 8.81 |
| (b) 65 keV, 2000 A | 200 at 0; 100 at 2.26; 60 at 4.30; 25 at 7.85 | 100 at 2.0; 60 at 4.0; 25 at 5.25; 15 at 5.95; 10 at 8.3 |
Correction made before any simulation: the first reading of panel (b) took the contours 15 and 10 on the 45-degree line for
25 and 15; found by following each contour from its label on an enlarged crop.
JUDGED: contours of 2e16 and above (seven points per panel). NOT judged, reported only: 10 and 5 (35 keV), 15 and 10
(65 keV): Phase 5ay left 1e16 out of the 1e13 off-axis curve of the same paper as SIMS noise.

## Runs (compare_contours.py; own runs/ folder)
implant_si('BF2', 35 or 65 keV, 1e13, tilt, twist = rotation, oxide 10 A, divergence 0.25 deg, 253 K, preset 'boron_imsil'),
409,600 ions (at the lowest judged contour about 800 ions in the window). Tilt 0 to 10 deg in steps of 0.5 deg at rotation 0
and 45. Simulated concentration at the depth: ions stopped within +-50 A, per cm^3; at a read tilt by linear interpolation
of log C between the neighbouring half degrees. Errors: 8 disjoint subsets / sqrt 8.
Settings: (V) model A, bf2_damage='bohmayr' = THE VERDICT SETTING; (B) boron alone (comparison row).
Tilt 0.5 on axis is part of the grid: the one alignment sensitivity, reported.

## Statements fixed beforehand
- Per judged point: R = C_sim / C_contour at the read tilt (and its range over the reading uncertainty of the tilt).
  CONSISTENT if R is within a factor 1.5 (the stated concentration accuracy); WITHIN THE DEPTH SCALE if not, but the contour
  value lies between the simulated concentrations at 0.9 and 1.1 times the depth; otherwise OUTSIDE. A single point has
  little power (the two classes together span about a factor 3): the count is reported, the verdict is the trend.
- THE VERDICT (trend; what this map adds to Phase 5ay's inconclusive orientation contrast): T = mean log10 R of the three
  points at tilt <= 2.5 deg (tilt 0; contour 100 at both rotations) minus mean log10 R of the two points at tilt >= 5 deg
  (the lowest judged contour at both rotations), per energy, setting V. "The simulation exaggerates the fall of the
  concentration with tilt" if T > 0.18 (a factor 1.5) at both energies; "it does not" if |T| <= 0.18 at both; otherwise mixed.
- Reported, not judged: the simulated tilt at which each contour value is reached (rotation 0 and 45) beside the read
  tilt; the unjudged contours; setting B.
- Nothing is adopted or changed; no other oxide, divergence, temperature, depth or tilt offset will be tried afterwards.

## Disclosure
This map is not independent of Phase 5ay (same paper, same implants). From the cached 1,638,400-ion runs of Phase 5ay at
35 keV, 1e13 (computed while writing this): on axis C(1500 A) = 1.73e17 with model A (2.14e17 boron alone) against the
label 140: R = 1.24; at 1350 / 1650 A 2.61e17 / 0.95e17. At 8 / 30: 4.8e15 (1.15e16 / 2.0e15 at 1350 / 1650 A), where the map
shows between 5 and 10. So: expected high on axis by about a quarter, low near 8 / 30 by up to a factor 2; T is expected
positive at 35 keV. Phase 5ay: 1e13 on axis 12-15 % too deep at 10^17.5, 8 / 30 5-7 % shallow. Phase 5ar (Tian, BF2 65 keV, 1e13,
1 / 0): concentration 26-33 % low at 600 A on a bare surface, 27-37 % high with 16 A oxide. No run on the tilt grid exists;
nothing at 65 keV with these conditions exists.
Limits known beforehand: the paper's errors (50 %, 10 %); SIMS beam mixing not modelled; fluorine not followed; the damage
numbers are a CALIBRATION fitted elsewhere (R5), though damage does little at 1e13.
