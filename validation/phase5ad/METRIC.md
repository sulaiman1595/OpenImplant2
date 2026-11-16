# Phase 5ad - boron 150 keV near <111>: the tilt series of Hobler et al. ESSDERC 90, Fig. 4 (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5ad-tilt-series and committed, with the read values, the reader
and the script, before any simulation of this project is compared with them.

## Why
Every on-axis comparison of this project carries an unstated beam divergence or small misalignment.
Hobler et al. implanted B 150 keV, 1e13 cm^-2, into <111> silicon at 0, 0.4, 0.8 and 1.2 deg from the
channel direction (incidence angle known to about 0.1 deg; tilt series on one wafer) and show the
SIMS profiles: the channeling peak fades and the shoulder grows as the tilt increases. This tests how
the engine's channelled fraction depends on a small angle, i.e. the critical angle, with known angles.

## Data
read_fig4.py: the SIMS line of each panel read at two depths, 0.50 um (shoulder) and 0.85 um (just
before the channeling peak; the edge is at 0.95 um), on the scan; frame lines give the axes; positions
picked by eye and refined on the pixels (log; overlay fig4_overlay.png; inspected enlarged AFTER the
run, all eight positions on the SIMS line: VALIDATION.md). Quantity
R = log10[C(0.85 um) / C(0.50 um)]: +0.58 (0 deg), +0.42 (0.4), +0.06 (0.8), -0.29 (1.2). Reading
uncertainty about 0.03 decades per value, 0.05 on R. The azimuth of the tilt is not stated.

## Simulation
(111) wafer emulated on the (100) crystal as in Phase 5ac: nominal beam along [111] (tilt 54.7356,
twist 90). Tilted beams in two azimuths, since the azimuth is not stated: row A, tilt 54.7356 + d at
twist 90 (towards the surface normal of the emulation crystal, i.e. in the (0 1 -1) plane); row B,
tilt 54.7356 at twist 90 + d / sin(54.7356) (perpendicular to A). Depth = projection of the stopping
position on [111] (exact depth below the (111) surface whatever the beam tilt). Oxide 20 A along the
beam (the paper's assumption), damage off, 300 K, 102,400 ions, divergence 0.
R from the ions stopped in the windows 0.475-0.525 um and 0.825-0.875 um (ratio of counts); jackknife
error over 20 groups. Candidates: K1 = preset 'boron_imsil'; H91 = hobler_table 'hobler1991'. (The
default srim stopping is not a candidate: its channelled range is 15-22 % short along <111>, Phase
5ac, so fixed depths would compare different parts of the profile.)
Statements fixed beforehand:
- per tilt: R AGREES if within +-0.15 of the SIMS value (a factor 1.4 in the ratio: three times the
  reading uncertainty; a choice of this code);
- the trend: R must fall monotonically with the tilt, and the tilt at which R passes through zero
  (linear interpolation between the simulated tilts) is compared with the SIMS (0.87 deg);
- a candidate PASSES if R agrees at all four tilts in at least one azimuth row.
Sensitivity row (reported): beam divergence 0.2 deg (Gaussian, this code's definition) at 0 deg and
0.4 deg, to show how much an unstated divergence would move R.
Nothing is adopted or changed.

## Disclosure
The figure was looked at closely, including the paper's MARLOWE histograms (the authors note "a
little too much channeling for the larger incidence angles" in their own simulation). Known: Phase
5ac (edges along <111> within 5 %; K1 edge 2-4 % short of the SIMS edge at 150 keV, so the 0.85 um
window sits 0.02-0.04 um nearer to the simulated edge than to the measured one). No simulation of
this project has been compared with these values. Expected outcome: not known.
