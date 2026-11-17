# Phase 5bj - boron along <110> (Cai et al., Fig. 2) on a real (110) wafer (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bj-cai-110, committed with the script before any run. Announced to the user after
Phase 5bi. The open item: with every published boron set the simulated <110> profiles are 31-66 % too deep against Cai's
Fig. 2, by a factor close to sqrt 2 (Phases 5k / 5l / 5ab / 5ac). Until now this was run by EMULATION (the (100) crystal with
the beam at tilt 45 / twist 45, oxide 16 A scaled by cos 45, depth taken as x / cos 45: checked in validation/phase5k/
report_110.py), which Phases 5bh / 5bi showed to be biased by up to about 2-3 %.

## Runs (cai_110.py)
implant_si('B', 15 / 35 / 80 keV, 1e13, tilt 0, twist 0, wafer='110', flat=(0,0,1) (irrelevant at normal incidence), oxide 16 A
(the value stated by Cai for the Fig. 1 / 3 samples; as then), damage=False, 102,400 ions; settings srim and the preset
'boron_imsil'. Quantity as then (Phase 5f / 5k): the depth where the profile falls k half-decades below its own maximum
(50 A bins), for the levels the SIMS curve has above 1e16; deviation from SIMS. Errors: 8 disjoint subsets / sqrt 8.
Also printed, as in Phase 5ac: the same depths multiplied by cos 45 (the reading "as if (100) wafers had been tilted 45 deg").

## Statements fixed beforehand
- THE EXCESS STAYS if with the preset every level at all three energies is more than 25 % too deep; IT IS REMOVED if every
  level is within 10 %; otherwise mixed. (srim is reported beside it.)
- Then against now for each level (the logged values of validation/phase5k/report_110.log).
- Nothing is adopted or changed.

## Disclosure
Then (emulation, preset = K1_imsil, levels 1 and 2): 15 keV +57.9 / +44.2 %; 35 keV +55.9 / +50.4 %; 80 keV +39.9 / +32.2 %;
srim -12.6 to -24.7 % at 35 and 80 keV. Phases 5bh / 5bi bound the effect of the emulation at a few per cent, so the excess
is EXPECTED TO STAY. No run on a real (110) wafer exists for boron at these energies with oxide.
