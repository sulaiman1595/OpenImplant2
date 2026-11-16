# Phase 5aq - range against tilt angle: the SIMS tables of Claudio's thesis against the amorphous engine (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5aq-tilt-range and committed with the script before any run.

## Why
Phase 5ap: As 30 keV at 30 deg tilt (Bohmayr Fig. 6.24) is 10-13 % too shallow with every setting and with
the amorphous engine, a shortfall of the size of cos 30 deg; the dissertation's own simulation is not
short. Open: figure geometry, simulator difference, SIMS depth scale. An independent measurement of how
the range changes with tilt tests the one thing all our runs share: the tilt handling.

## Data
G. Claudio, "The effect of tilt angle on ion implanted profiles in silicon", PhD thesis, University of
Surrey 2004 (open access, CC BY-NC-SA; PDF fetched with the user's permission, not in git). Read: sect.
6.3.2, 6.3.3, 6.4, 6.4.2, 6.4.3 (text) and Tables 6-7 and 6-11 (on the page images, the text layer garbles
digits). SIMS with crater depths by stylus profilometer, stated accuracy 5 %; profiles "reliable after
7 nm". Wafers pre-amorphised with Ge 160 keV, 5e14 (the a-Si rows), implanted on an Applied Materials
SWIFT implanter at tilt 0, 15, 30, 45, 60 deg. "Projected range" R_p from SIMS (its definition, peak or
mean, is not stated):
| tilt | Sb 70 keV, 5e14, a-Si | B 10 keV, 5e14, a-Si |
|---|---|---|
| 0 | 38.0 nm | 41.7 nm |
| 15 | 35.8 | 39.8 |
| 30 | 31.9 | 33.5 |
| 45 | 25.3 | 28.0 |
| 60 | 16.6 | 17.5 |
(The crystalline rows, the annealed rows and the other columns are not used; the straggle column of
the boron table is larger than R_p, so its definition is unclear.) Surface oxide: not stated.

## Runs (tilt_range.py)
openimplant.simulate (amorphous engine = SRIM-2013 physics), Sb 70 keV and B 10 keV into silicon, no oxide,
tilt 0, 15, 30, 45, 60, 102,400 ions each. Reported: mean depth of the stopped ions and position of the
profile maximum (centre of the region above 70 % of the maximum, 10 A bins, 3-bin smoothing), with
errors from 20 groups; the fraction of ions reflected.

## Statements fixed beforehand
- TILT SCALING: for each ion and each tilt the ratio R_p(tilt) / R_p(0), simulated against measured;
  "agrees" if within 5 % (the stated SIMS accuracy) with either definition of R_p, for 15, 30 and 45 deg;
  60 deg is reported but not judged (the profile maximum is within 2-3 SIMS transient depths);
- ABSOLUTE: R_p at 0 deg, simulated against measured, reported for both definitions (no verdict: the
  definition is not stated);
- consequence for Phase 5ap, stated either way: if the tilt scaling agrees, the tilt handling of this
  code is supported by an independent measurement, and the As 30 keV / 30 deg discrepancy lies in that
  figure (its geometry, its SIMS depth scale, or the dissertation's simulator); if it does not agree,
  the tilt handling here is in question.
Nothing is changed by this phase.

## Disclosure
Known before the run: the measured ratios (Sb 0.94, 0.84, 0.67, 0.44; B 0.95, 0.80, 0.67, 0.42) are close
to or below cos(tilt) (0.97, 0.87, 0.71, 0.50). Phase 5ap: the amorphous engine's As 30 keV maximum moves by
0.85 between tilt 0 and 30 (through 10 nm oxide). So agreement is expected for 15 and 30 deg; not known
for 45. No run of this phase exists.

## Corrections and additions after the result was seen (2026-11-16)
- What was read, exactly: the 148 pages were searched in the text layer for oxide, projected range, twist /
  rotation, pre-amorphisation and straggle; sect. 2 (definitions near eq. 2-4 and Fig. 2-3), 3.2, 6.3 (start),
  6.3.2, 6.3.3, 6.4, 6.4.2, 6.4.3 and the lines around the formulas of p. 117 were read; Tables 6-7 and 6-11 on
  the page images. Found: the antimony wafers were pre-amorphised with Ge 160 keV like the boron ones
  (sect. 6.3; the dose is garbled in the text layer); R_p is DEFINED in chapter 2 as the normalised first
  moment (how the table values were obtained from the SIMS curves is not said); the "sigma_p" of the
  tables carries a factor 2.4 (p. 117), i.e. it is a full width: the cached runs give 2.355 sigma = 44.7,
  44.3, 43.1, 40.7, 37.1 nm for boron (table: 48.0, 48.0, 47.6, 42.0, 36.7) and 29.8 ... 24.0 nm for antimony
  (table: 33 ... 23); a surface oxide on these samples is mentioned nowhere in the text layer; the twist
  is given only for the arsenic set (0 deg), not for antimony and boron.
- Sect. 3.2 of the thesis reports from the literature (NOT read by us): J. M. Antony and J. A. Keenan, J. Vac.
  Sci. Technol. A 13, 1321 (1995), arsenic against tilt angle, SIMS against TRIM: "the TRIM code
  underestimated the projected range and the peak location"; and L. De Cata et al., Nucl. Instr. Meth. B 4,
  368 (1984), arsenic and antimony at 0-86 deg.
