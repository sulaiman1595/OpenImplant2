# Phase 5at - junction depth against tilt angle, 0-60 deg: Claudio's tables against both engines (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5at-tilt-junction and committed with the script before any run.

## Why
Large-tilt implants are checked on one crystalline profile only (Phase 5ap, arsenic, 10-14 % off) and on
ranges in amorphised silicon (Phase 5aq). Claudio's thesis (Surrey 2004; SOURCES.md) also tabulates the
JUNCTION DEPTH, "depth position at the concentration 1e18 at/cm3" (p. 89, read on the page image), a
quantity with a stated definition, for amorphised AND crystalline wafers at tilt 0-60 deg. For boron
the crystalline rows test the crystal engine with the preset at large tilt.

## Data (Tables 6-7 and 6-11, read on the page images; as implanted)
| tilt | B 10 keV a-Si: X_j, peak, dose | B 10 keV c-Si: X_j, peak, dose | Sb 70 keV a-Si: X_j, peak, dose |
|---|---|---|---|
| 0 | 95 nm, 1.03e20, 5.0e14 | 216 nm, 5.1e19, 4.8e14 | 90 nm, 1.66e20, 5.0e14 |
| 15 | 94, 1.04e20, 5.0e14 | 177, 5.4e19, 4.6e14 | 86, 1.75e20, 5.0e14 |
| 30 | 90, 1.04e20, 4.7e14 | 157, 6.8e19, 4.2e14 | 79, 1.75e20, 5.1e14 |
| 45 | 84, 1.05e20, 4.5e14 | 122, 7.8e19, 4.1e14 | 70, 1.93e20, 4.9e14 |
| 60 | 76, 1.1e20, 3.7e14 | 109, 1.0e20, 4.0e14 | 59, 2.12e20, 4.8e14 |
Nominal dose 5e14 for all. The sentence defining X_j is printed with the antimony table; the boron
section's own wording has a garbled exponent in the text layer and is taken to be the same (stated as
an assumption). Not stated in the pages read: twist, surface oxide, beam divergence. Antimony in
crystalline silicon is not run (the dose model has no damage numbers for antimony).

## Runs (junction.py), 102,400 ions each, nominal dose 5e14, concentrations per incident ion
Part 1, amorphous engine (no oxide): B 10 keV and Sb 70 keV at the five tilts.
Part 2, crystal engine, B 10 keV: tilt 0, 15, 30, 45, 60; twist 0, 22.5, 45 (not stated: all three are run;
one twist at tilt 0); oxide 0 and 15 A (not stated: both); settings default and preset 'boron_imsil',
default dose model.
Quantities: X_j = deepest crossing of 1e18 cm^-3 (25 A bins; jackknife over 20 groups); the maximum
concentration (3-bin smoothing); the retained fraction (ions stopped in the target / incident).

## Statements fixed beforehand
- Part 1: X_j "agrees" if within 10 %; reported for each ion and tilt; no further verdict;
- Part 2, for the preset 'boron_imsil', tilt 15, 30, 45, 60: at a given oxide a tilt FITS if X_j is within
  10 % at all three twists, "DEPENDS ON TWIST" if at some, otherwise does not fit; the verdict is the
  count of tilts that fit, given for each oxide;
- tilt 0 (on axis) is reported without verdict: it depends on oxide and beam divergence more than on
  anything tested here;
- peak concentrations and retained fractions are reported next to the measured ones, no verdict;
- nothing is changed by this phase.

## Disclosure
Known: Phase 5aq (amorphous engine): simulated ranges at tilt are 2-8 % deeper than measured relative to
tilt 0, boron's absolute range at tilt 0 is +1.8 %, antimony's +6.5 %; the simulated stopped fraction for
boron is 0.95, 0.90, 0.81 at 30, 45, 60 deg. Phase 5ap: boron 5 and 10 keV at 7 / 22 on a bare surface was
13-30 % too deep against one of two SIMS curves. So X_j for boron is expected somewhat too deep; by how
much in the crystal at large tilt is not known. No run of this phase exists.

## Corrections and additions after the result was seen (2026-11-16)
- The sentence defining X_j (depth at 1e18) is printed with the antimony table only. The garbled second
  mention is also in the antimony section, so the boron section gives NO level in the text. Checked by
  eye on Fig. 6-64 (boron, amorphised, 0 deg, as implanted): the curve crosses 1e18 near 0.095 um, the
  table has 95 nm. So 1e18 is supported for boron by the figure, not by a statement; the boron rows of
  Part 1 are therefore partly a check of the level and not a clean validation.
- addition.py: tilt 15 and 30 deg without the dose model.
- The thesis's own figures were looked at (Figs. 6-63, 6-69 to 6-72, by eye): see VALIDATION.md.
