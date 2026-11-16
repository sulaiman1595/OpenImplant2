# Phase 5ba - arsenic 15 / 50 / 180 keV, 1e14, against tilt and rotation (Yang et al. 1992, Fig. 1) (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5ba-yang-arsenic-tilt; committed with the data, the digitiser and the comparison script
before the comparison runs. Continues the plan in CONTINUE.md (the user said to go on).

## Source and conditions
S. Yang et al., Mat. Res. Soc. Symp. Proc. 235, 197-202 (1992), read in full (text) on 2026-11-16; supplied by the user.
STATED: (100) Si, 125 mm wafers, Eaton NV6200A; native oxide "estimated to be about 1.0 nm"; half-angle beam divergence
"less than 0.5 deg"; crystal cut error "generally less than 0.5 deg" (determined and accounted for); SIMS depth scale
"accurate to within 5 %"; concentrations from the peak integral and the known dose; AsSi- with Cs+ primary ions.
Rotation 0 = {110} planes = this code's twist. "no dependence on rotation angle when the rotation angle exceeds 22 deg".
NOT STATED (R4; MISSING.md): the wafer temperature (the BF2 wafers of the same implanter were cooled to -20 C; here 300 K
is used: a choice of this comparison); the Cs+ energy for the 50 keV profiles (the text layer reads "( < 50 keV)" for the
6 keV beam; the sign may be damaged; 14.5 keV otherwise). SIMS beam mixing is not modelled; the steep tilt-10 curves at
15 keV are the most exposed to it.

## Data (digitise_yang.py, digitise_yang.log, data/yang1992/fig1_crossings.csv; overlays inspected before this commit)
Fig. 1 (a, b, c): 15, 50, 180 keV, 1e14 cm^-2. Read: the depth at which a curve falls through 1e18, 10^17.5, 1e17, 10^16.5,
1e16 (levels chosen from the figure alone; below 1e16 the SIMS is noisy): 56 readings. Curves:
- t0: tilt 0 (dashed). At 15 keV it lies under the tilt-2 band at 1e18 and 10^17.5: those two levels are NOT counted for t0.
- t2: tilt 2 (solid): rotations 0 / 22 / 45 are drawn on top of each other: ONE band (half width = half the band).
- t10r0 and t10r: tilt 10 (dotted) has two branches. By the leader arrows the deeper, sparse one is rotation 0 and the
  shallower, dense one is rotations 22 and 45 together. Cross-check with Fig. 3 (rotation 0 only, read at 1e17 for this
  purpose only): at 15 keV the shallowest curves there (tilt 4-10) lie at 0.064-0.077 um; the sparse branch (0.067) is
  inside, the dense one (0.059) is not: supports the assignment. At 180 keV it rests on the arrows only.
Things the reading itself showed:
- Fig. 3 against Fig. 1 for the SAME nominal implants (tilt 0 and tilt 2 at rotation 0, depth at 1e17): 15 keV 0.104 / 0.097
  against 0.103 / 0.096 um (within 2 %); 50 keV 0.240 / 0.180 against 0.262 / 0.200 um: Fig. 3 is 9-10 % shallower. Whether
  these are other samples or other SIMS conditions is not said. So at 50 keV the data reproduce themselves to about 10 % only.
- One reading (50 keV, tilt 0, 1e16) touches the tick mark of the right axis: a bracket (+-0.009 um).
- Depth origin: tick fit against frame edge differ by 0.0011 um at 15 keV (3 % of the shallowest reading), less elsewhere.
- The scan is rotated by up to 0.9 deg (corrected). Figs. 3 and 4 are NOT digitised.

## Runs (compare_yang.py; own runs/ folder)
implant_si('As', E, 1e14, tilt, twist = rotation, oxide = 10 A (stated), divergence = 0.25 deg (the conversion of Phase 5ax
applied to the stated upper limit 0.5 deg), 300 K), 819,200 ions; bins 50 / 100 / 200 A at 15 / 50 / 180 keV (41 / 82 / 164 ions
per bin at 1e16). Per energy and setting: tilt 0; tilt 2 at rotations 0, 22, 45; tilt 10 at rotations 0, 22, 45.
The simulated t2 depth is the mean of the three rotations; t10r the mean of rotations 22 and 45.
Errors (Phase 5az): standard deviation of 8 disjoint subsets / sqrt 8 per run, combined for means.
Settings: (P) preset 'arsenic_weak' = THE VERDICT SETTING; (H) the optional arsenic channel stopping, stopping='hobler',
hobler_table='imsil' with rho_dechannel = 2 N_Si (Phase 5ao; in no preset); (D) the default.
Sensitivity rows fixed now (preset only), because tilt 2 sits at the critical angle and the cut error is up to 0.5 deg:
tilt 0.5 instead of 0; tilt 1.5 and 2.5 instead of 2 (rotation 0); divergence 0 at tilt 0.

## Statements fixed beforehand
- A level is inside if |sim - SIMS| <= max(10 % of SIMS, half width); borderline if within two honest errors of that line.
  Curve: FITTED / UNDECIDED / MISSED (a level not reached is a miss). A missed curve with every level within 20 % is
  "missed, within 20 %" (the data's own spread at 50 keV is about 10 %; the depth scale 5 %).
- THE VERDICT: setting P, the twelve curves (three energies x t0, t2, t10r0, t10r), reported by tilt group.
- H and D: reported the same way, no verdict. H "helps" on a curve it fits and P does not; "harms" on the reverse.
- Rotation effect at tilt 10: ratio depth(rotation 0) / depth(rotations 22, 45) at the shared levels (measured 1.08-1.14 at
  15 keV, 1.10-1.24 at 50 keV, 1.15-1.30 at 180 keV). Two craters at 5 % each give about 7 % on a ratio. Reproduced at an
  energy if every ratio is within 10 % of the measured one. Also reported: do the simulated rotations 22 and 45 coincide
  (within 5 %), as measured.
- Nothing is adopted or changed. No oxide, divergence, tilt, temperature or damage value beyond the rows above will be tried.

## Disclosure
Known: preset 'arsenic_weak' against Posselt 2005 (50 keV on axis, 1.2e13-1.3e14, 5 A oxide assumed): 3 of 5 curves within
10 %; Cai 1999 (1e13): 180 keV on axis fits with 10 A, 50 keV on axis does not; the deepest channeled ions stop too early
without a channel stopping (Phase 5ao: with the 'imsil' set the tail is repaired, the top comes out 11-13 % shallow);
arsenic 30 keV at 30 deg tilt 10-14 % too shallow (Phase 5ap). The default rule over-de-channels arsenic (Phases 5x, 5aj).
Runs that exist: three timing runs with the preset at tilt 0 (25,600 ions): the deepest stopped ion at 1666 / 4291 / 10028 A,
while the measured tilt-0 curves cross 1e16 at 1924 / 4802 / 10889 A: so the on-axis curves are expected to come out too
shallow at the lowest levels. Nothing else has been run.
