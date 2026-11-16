# Phase 5x - arsenic (and 5 keV boron) against the Cai et al. SIMS curves of Figs. 4-6 (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5x-cai-arsenic and committed, with the extracted curves and the
scripts, before any simulation of this project is compared with these curves.

## Why
Arsenic is the species with no channel stopping in this project: with the default srim stopping it
is 18-32 % too shallow on the Tian curves, and Phase 5v showed that a large part of the OFF-axis
deficit at 1e14 was the de-channeling rule, not the stopping. Cai et al. (arXiv physics/9901056, read
in full) show arsenic SIMS at 1e13 cm^-2, where damage is small, on axis (15, 50, 180 keV) and at
8 / 30 (15, 100 keV), with the oxide (16 A) and temperature (300 K) stated: the place to separate
stopping from damage for arsenic. The same page has boron at 5 keV (Fig. 4), below the 15-150 keV
range in which the boron preset has been checked.

## Data
extract_cai_p10.py (vector paths, as Phase 5f): fig5 As <100> 0/0 at 15, 50, 180 keV; fig6 As 8/30 at
15, 100 keV; fig4 B 5 keV at 0/0 and 7/7 (SIMS of Gaertner et al. 1993 as cited by Cai). Log-axis tick
check 0.0017 decades; the integral of every curve is 0.99-1.04e13 cm^-2 (dose 1e13 as stated).

## Quantities (Phase 5f, unchanged)
Depth d_k where a curve falls to C_max x 10^(-k/2) on its falling edge; levels at or above 1e16 cm^-3;
simulation: 50 A bins, own maximum, jackknife over 20 groups; a level is used for a candidate if that
candidate has at least 20 ions beyond it (a level it cannot reach counts as not fitted). FITS = every
used level within +-10 % in depth. implant_si, 102,400 ions, oxide 16 A, 300 K, divergence 0.

## Part 1 - arsenic stopping, damage off (as Cai et al. simulate)
Candidates: srim (default) and the eight unverified readings of the TU Wien "Hobler" parameter table
for arsenic already in the code (column f / a, unit eV / keV, table Wittmann / Hoessinger; names as in
Phase 5a, e.g. f_eV_W; which reading is right is the open question of MISSING.md). No IMSIL arsenic
set is held. Rule: a candidate PASSES if it fits all five arsenic curves. If exactly one passes it is
reported as such; nothing is adopted (a preset is the user's decision).

## Part 2 - does damage matter at 1e13? (srim stopping, and any candidate that passed Part 1)
The five arsenic curves with the default dose model (REF) and with the weak rule (W: rho_dechannel =
2 N_Si, default f_rec / N_sat), next to damage off. Reported: change of each level depth; no rule.

## Part 3 - boron 5 keV (fig4)
Candidates: srim and preset 'boron_imsil', damage off, oxide 16 A (Cai's general statement; the oxide
of the Gaertner samples is not stated: sensitivity row 3 A, the value Cai give for their low-energy
arsenic wafers). Reported: FITS per curve; no adoption.

## Disclosure
The page was looked at to identify the curves (the paper's own simulations are on it). Known: srim
is 18-32 % too shallow for As on the Tian curves at 1e14 (with damage); for boron srim is 20-27 % too
shallow on axis and the preset within 10 % at 15-150 keV, slightly shallow at 15-17 keV (Phases
5k, 5o); Hobler et al. (IEDM 1997) report IMSIL slightly too deep for boron at 0.25-2 keV. Phase 5a
ran the eight arsenic readings on the Tian curves (none chosen). No simulation of this project has
been compared with the curves of this phase. Expected outcome: not known.
