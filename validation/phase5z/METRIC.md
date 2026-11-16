# Phase 5z - arsenic amorphous-layer thickness against Tian's measured points (fixed BEFORE the runs)

Written 2026-11-15 on branch phase5z-thickness-points and committed, with the data file and the
scripts, before any simulation is compared with these points.

## Why
Phase 5y: far above the threshold dose the layer thickness does not test the amorphisation criterion
(0.1-0.3 of the atom density all fit). Tian et al. 1998, Fig. 3, has MEASURED thickness points for
arsenic from 1e14 (near threshold) to 8e15 and from 15 to 180 keV, by RBS and by differential
reflectometry: thicknesses stated as such, without the normalisation problem of the RBS profiles.

## Data
data/tian1998/fig3_thickness_points.csv: 13 measured points read by eye on the 300 dpi page image
(symbol centres; pixel positions and axis calibration in the file; reading uncertainty 2 nm, 5 nm
where symbols overlap). check_points.py re-finds each symbol by the centroid of the dark pixels
around the listed position and logs the difference. Not listed: points whose dose cannot be told.
The two techniques disagree with each other where both exist (50 keV 1e14: RBS 29, reflectometry
17 nm; 180 keV 5e14: 165 and 210 nm): that spread is part of the data.
Fig. 6 (phosphorus) is not used: its RBS triangles cannot be assigned to the four conditions.

## Simulation and quantity
implant_si('As', E, dose, tilt 7, twist 30; srim stopping; no oxide: not stated), default damage
numbers and default de-channeling rule, 25,600 ions, 400 dose steps, crystal depth 5 x the largest
measured thickness of that energy (so the 100 bins resolve the edge), 3 seeds. Thickness = deeper
edge of the surface layer where C(z) >= f N_Si, linear interpolation (Phase 5y), for f = 0.2 (the
code's criterion), 0.3 and 0.4.
Statements fixed beforehand, for each f: a point is FITTED if the model is within +-10 % or within
the reading uncertainty of it, whichever is larger; counts are given separately for the RBS points
(6) and the reflectometry points (7). "No layer" at a point with a measured layer counts as not
fitted. No criterion is adopted (that would be a fit on one species, and it is the user's call).

## Disclosure
Known from Phase 5y (same model, 20 A bins): As 50 keV 7/30: 1e14: 559 / 476 / 416 / 356 A at f = 0.1 /
0.2 / 0.3 / 0.4; 5e14: 699 / 643 / 597 / 563 A. So at 50 keV the outcome for 1e14 and 5e14 is known in
advance: f = 0.2 gives 48 nm against RBS 29 and reflectometry 17 nm at 1e14. Not known: 2e15 and 8e15
at 50 keV, and everything at 15, 100 and 180 keV.
