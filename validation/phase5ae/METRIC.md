# Phase 5ae - boron 80 keV on axis at 2e15 and 5e15 (Tian 1998, Fig. 10(b)) (fixed BEFORE the comparison)

Written 2026-11-16 on branch phase5ae-fig10b-hidose and committed, with the script, before any
simulation is compared with these two curves.

## Why
The pending question about the strength of the de-channeling rule (CONTINUE.md, decision 2) has
on-axis high-dose data for phosphorus (Herzog, Posselt) but for boron only the 1/0 curves of Tian
Fig. 9 at 8e15, whose surface oxide is not stated. Fig. 10(b) of the same paper has boron 80 keV at
0/0 for 1e13, 2e15 and 5e15. Its 1e13 curve is the same measurement as Cai's 80 keV <100> curve, for
which Cai et al. state the native oxide (16 A); the two high-dose curves were digitised in Phase 5a
(data/tian1998/fig10b_sims_hidose_upper / _lower) and never used, because the figure does not say
which tail belongs to which dose.

## Assignment of the two curves (argued, not read)
A profile can only grow with dose: every further ion adds concentration somewhere and removes none.
So at every depth the 5e15 profile lies on or above the 2e15 profile, and the upper digitised curve
is 5e15, the lower 2e15, wherever they are distinct. Check that involves no simulation: the
integrals of the digitised curves are 5.45e15 and 1.91e15 cm^-2 (trapezoid over sparse points).

## Data limits
The curves are sparse (25 and 18 points) with gaps where the dashed SIMS lines run inside the
UT-MARLOWE histograms. A level is USED only if the two digitised points that bracket its deepest
crossing are at most 0.05 um apart (lesson of Phase 5w). The curves end at 0.775 and 0.765 um.

## Quantities
Depth of the deepest crossing of absolute levels 1e19, 3e18, 1e18, 3e17, 1e17, 3e16 cm^-3 (simulation:
100 A bins, counts x dose / (ions x bin width), jackknife over 20 groups; a level with fewer than 20
ions beyond it counts as not fitted for that model). FITS a curve = every used level within 10 %.

## Simulations
implant_si('B', 80, dose, tilt 0, twist 0), preset 'boron_imsil', 204,800 ions, crystal 14,000 A, 400
dose steps (400 against 800 checked on the 5e15 curve for every damage setting), divergence 0.
Rows: oxide 16 A (Cai's statement for these UT Austin samples; nominal) and 0 A.
Damage settings: REF = default dose model and rule (f_rec 0.139, N_sat 4e21, rho_a 2e22); W = the same
numbers with rho_dechannel = 2 N_Si (the rule five times weaker); none = damage off (reference only).
Statement fixed beforehand: for each oxide row, which of REF and W fits both curves. If one fits both
in the nominal row and the other does not, that is reported as evidence on decision 2 for boron on
axis; nothing is adopted or changed either way.

## Disclosure
Known: Phase 5v (Tian Fig. 9, 8e15 at 1/0, bare: REF within 4 % in the mean, the weak rule 9-31 % too
deep; with 16 A oxide REF 4-12 % too shallow, the weak rule 7-11 % too deep); Phase 5k / 5s (the 1e13
curve of this figure: preset within 3 % RMS with 16 A oxide... the Phase 5a runs had no oxide). The
digitised points and their integrals have been looked at; no simulation has been compared with the
two high-dose curves. Expected outcome: not known.
