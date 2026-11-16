# Phase 5v - the added-interstitial mode on the Tian 1998 SIMS curves (fixed BEFORE the runs)

Written 2026-11-15 on branch phase5v-interstitial-tian and committed before any of these runs.

Question: Phase 5u tested implant_si(dechanneling='interstitial') on one phosphorus data set (25 keV,
the set its damage numbers were calibrated on). Does the mode, with vacancy_sites='remove', also
describe the dose-dependent boron, phosphorus and arsenic curves of Tian et al. 1998, and how does
it compare with the default de-channeling rule there? A report; nothing is adopted or changed.

Data and quantities: the 13 curves of Phase 5a (data/tian1998), depth d_k at C_max x 10^(-k/2),
relative depth error per level, RMS and mean over the levels, jackknife errors (20 groups), a level
used for a model if that model has at least 20 ions beyond it; 64,000 ions; 400 dose steps (200
against 400 was checked for the default rule in Phase 5s; for the new mode 400 against 800 is checked
here on the five near-axis curves, same criterion: 3 % or 2 sigma).

Stopping (the same for every model of a species, so that only the damage treatment differs):
boron: preset 'boron_imsil'; phosphorus: IMSIL set (stopping='hobler', hobler_table='imsil'; a 25 keV
calibration of Herzog et al., applied here at 50 and 80 keV, no pass in Phases 5m / 5n); arsenic: default
srim (no channel stopping held; known to be far too shallow near axis).

Models:
| name | de-channeling | f_rec, N_sat |
|---|---|---|
| REF | default rule (rho_a = 2e22) | this code's defaults (Wittmann Table 3.4): B 0.139, 4e21; P 1.0, 2e22; As 2.1, 5e22 |
| J1 | interstitial, vacant sites removed | the same defaults (they were calibrated for MCIMPL's rule, not for this mechanism) |
| J2 | interstitial, vacant sites removed | IMSIL numbers held: P 0.8, N_Si (Herzog 1995, 25 keV: CALIBRATION); B 0.3 (Current et al. IIT 2018, MeV implants) with 4e21 (Simionescu et al.: "boron damage saturation at 4e21"); As 2 (IIT 2018, MeV) with 5e22 (N_sat for As NOT held: Wittmann's value, labelled) |
REF for boron and arsenic comes from the Phase 5s runs (400 steps); REF for phosphorus with the IMSIL
stopping is run here.

Statements fixed beforehand, per curve and for J1 and J2 separately: BETTER than REF if the RMS
relative depth error over the levels common to both is smaller by at least 1 percentage point, WORSE
if larger by at least 1 point, otherwise EQUAL. Summary: counts of BETTER / EQUAL / WORSE per species,
and the mean depth error on the near-axis curves. No candidate is "chosen".

Disclosure: REF results are known (Phase 5s: boron with the preset within 2-5 % RMS; arsenic near
axis 32 % too shallow with srim; phosphorus with srim 6-8 %). Phase 5u is known. Expectation: with
boron's N_sat = 4e21 the interstitial density stays below 8 % of the atom density, so J1 / J2
de-channel less than REF and the 8e15 boron tails come out deeper; whether that fits is not known.
For arsenic the stopping deficit dominates whatever the damage treatment.
