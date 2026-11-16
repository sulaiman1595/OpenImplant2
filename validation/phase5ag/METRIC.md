# Phase 5ag - boron 35 keV: bare, through 40 nm oxide, preamorphised (Park et al. 1991, Figs. 6, 8) (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5ag-park-35kev and committed, with the read values, the reader and
the script, before any simulation is compared with them.

## Data (read_park2.py; overlays overlay_fig6/7/8.png inspected before this file was written)
B, 1e14 cm^-2, (100) Si; depth from the top surface (oxide included) where the SIMS curve crosses a
level on its falling side.
- Fig. 6, 35 keV: through 40 nm thermal oxide at 0/0 and at 7/30: the two curves print as one line:
  0.341 um at 1e17, 0.385-0.395 um at 3e16 (the noisy line crosses twice; 0.390 is used). Bare at 7/30:
  0.372 um (a label arrow crosses there: +-0.008) and 0.413 um. Bare at 0/0: 0.476 and 0.495 um.
- Fig. 8, 35 keV: preamorphised silicon: 0.215 um at 1e18, 0.267 um at 1e17. Through 40 nm oxide (the
  angle is not said; the paper calls the oxide "completely randomizing"): 0.259 um at 1e18, 0.363 um at
  1e17, 0.415 um at 3e16.
- Consistency of the readings (no simulation involved): the 40 nm curve at 35 keV reads 0.341 / 0.390 um
  in Fig. 6 and 0.363 / 0.415 um in Fig. 8 (6 % apart); Fig. 7 repeats the 80 keV curves of Figs. 2 / 3:
  bare 7/30 0.430 / 0.484 against 0.427 / 0.487, 40 nm 7/30 0.489 / 0.568 against 0.491 / 0.567, bare 0/0
  0.697 / 0.726 against 0.694 / 0.724, 40 nm 0/0 at 3e17 0.544 against 0.529 um. So a depth read from
  these figures is good to about 1 % for some curves and 3-6 % for others (drafting of the figures).
  A first reading of Fig. 6 had the solid and dotted curves exchanged; it was corrected on the overlay.
  (Found AFTER the comparison: the 6 % is not drafting scatter. Fig. 8's "40 nm oxide" curve coincides
  with the curve Fig. 6 labels bare 7/30; the two figures contradict each other. VALIDATION.md gives
  both assignments; the pre-set result above uses the Fig. 6 labels.)

## Simulations and quantities
As Phase 5af: implant_si('B', 35, 1e14, tilt, twist, oxide 0 or 400 A, default damage model), 102,400
ions, crystal 20,000 A, 100 A bins, deepest crossing of the level, jackknife over 20 groups.
Preamorphised silicon: the amorphous engine (openimplant.simulate, silicon of SRIM's density, normal
incidence), 200,000 ions; it has the srim stopping only.
Candidates in the crystal: srim and the preset 'boron_imsil'. Rows: nominal (divergence 0, bare = no
oxide); sensitivity: bare with 16 A native oxide; divergence 0.5 deg.
Statements fixed beforehand:
- a candidate FITS a curve if every level read for it is within 10 %; for the 40 nm oxide, where the
  two figures disagree by 6 %, both readings are given and the Fig. 6 reading is the one judged;
- it PASSES if it fits the four cases of Fig. 6 (bare 0/0, bare 7/30, 40 nm 0/0, 40 nm 7/30);
- reported, no rule: the amorphous engine against the preamorphised curve; the difference between the
  simulated 0/0 and 7/30 profiles through 40 nm (the paper: "almost identical"); the residual channeling
  D(40 nm) - D(preamorphised) at 1e17 (SIMS: 0.363 - 0.267 = 0.096 um within Fig. 8).
Nothing is adopted or changed.

## Disclosure
Known: Phase 5af (80 keV: the preset fits all eight curves; srim one of eight); Phase 5i / 5p (trend
tests at 35 keV pass with both stoppings); Phase 5aa (the amorphous engine: As 180 keV within 5 %).
The figures and overlays were looked at closely. No simulation has been compared with these readings.
Expected outcome: not known.
