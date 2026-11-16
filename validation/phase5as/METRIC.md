# Phase 5as - BF2 amorphous-layer thickness against Tian's measured points (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5as-bf2-thickness and committed, with the data file and the script,
before any simulation is compared with these points.

## Why
Phase 5ar added BF2 (model A: the boron atom with the damage numbers of the molecule). The code prints
an amorphous layer for such a run, and that output has not been compared with anything. Tian et al.
1998, Fig. 8, has measured BF2 layer thicknesses (RBS and differential reflectometry) at 15, 35, 65 keV
and 5e14-8e15 cm^-2.

## Data
data/tian1998/fig8_bf2_thickness_points.csv: 11 measured points read by eye on the 300 dpi page image of
Fig. 8(b); positions re-found by the centroid check (check_points.log: offsets 0-2 nm; the largest where
a filled model symbol or a second symbol touches). Reading uncertainty 2 nm (3 nm for overlapping
symbols). Panel (a) of the figure shows nine of these points against energy at the same heights (by eye;
it has no 2e15 points). The two
techniques differ where both exist at 65 keV: 2e15: RBS 90, reflectometry 103 nm; 8e15: 100 and 120 nm.
Tilt / rotation: 8e15 is labelled 7/30, 5e14 "1/0 and 7/30", 2e15 not stated. Oxide: not stated.

## Simulation and quantity (as Phase 5z, for comparability)
implant_si('BF2', E, dose, tilt 7, twist 30, bf2_damage='bohmayr', preset 'boron_imsil'; no oxide), 25,600
ions, 400 dose steps, crystal depth 5 x the largest measured thickness of that energy (6000, 3500, 2250 A),
3 seeds. Thickness = deeper edge of the first region from the surface where C(z) >= f N_Si, for f = 0.2
(the code's criterion), 0.3 and 0.4. Also reported: the same for "boron alone" (plain boron at the
reduced energy, boron's own damage numbers) at f = 0.2; and 5e14 at 1/0 as a sensitivity row.

## Statements fixed beforehand
- for each f: a point is FITTED if the model is within +-10 % or within the reading uncertainty,
  whichever is larger; counts separately for the RBS points (5) and the reflectometry points (6);
  "no layer" where a layer was measured counts as not fitted;
- no criterion is adopted and nothing is changed: the amorphisation criterion is the user's open
  decision, and the damage numbers of model A were fitted in another simulator for profiles, not
  for layer thickness.

## Disclosure
Known: one trial run of the command line during Phase 5ar (BF2 65 keV, 2e15, 1/0, 6,400 ions) printed a
layer of 0-84 nm (measured: RBS 90, reflectometry 103 nm). Phase 5z: for arsenic the same criterion
(f = 0.2) gave layers 11-17 % too thick against RBS. N_sat of model A equals the atom density, so the
defect density can reach any of the three thresholds. Nothing else of this phase has been run.

## Addition after the result was seen (2026-11-16; addition.py)
The grid 0.2 / 0.3 / 0.4 was taken over from Phase 5z and only explores the direction that makes thin
layers thinner. Added: the maximum of C / N_Si per condition and the thickness at 0.10 and 0.15 N_Si (0.10
is the amorphisation level of Tian's own Table I). Not a pre-set verdict. Also noted: the "boron alone"
row cannot give a layer by construction (N_sat 4e21 is below every threshold).
