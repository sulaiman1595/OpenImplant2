# Phase 5am - arsenic table readings WITH the dose model against Cai's arsenic curves at absolute levels (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5am-arsenic-cai-damage and committed with the script before any run.

## Why
Phase 5al: one unverified reading of the TU Wien arsenic table (a_keV_H), with the weak de-channeling
rule, is within 10 % on four of the five single arsenic curves of Posselt 2005 (5 A oxide assumed).
Phase 5x had tested the readings against Cai's curves with damage OFF only and at levels relative to
the maximum. This phase is the independent check: other samples (Cai et al., arXiv physics/9901056,
Figs. 5, 6: As 1e13 cm^-2; 0/0 at 15, 50, 180 keV; 8/30 at 15, 100 keV), oxide 16 A as the paper states for
its simulations, 300 K; absolute levels (valid: the curves integrate to 0.99-1.04e13).

## Runs
implant_si('As', E, 1e13, tilt, twist, oxide 16 A), 102,400 ions, 50 A bins, deepest crossing of 3e17,
1e17, 3e16 cm^-3, jackknife over 20 groups, 20-ion rule (the functions of validation/phase5x/
absolute_levels.py). Stopping: srim, a_keV_H, f_eV_W, f_keV_W (the reading that passed Phase 5al and
the two with the best deep tail there). Damage: off, weak rule W (rho_dechannel = 2 N_Si), default
rule REF. The srim rows and the damage-off runs exist from Phase 5x and are re-used.

## Statements fixed beforehand
- a (stopping, damage) pair FITS a curve if every level the SIMS crosses is within 10 % (a level the
  simulation cannot reach counts as a miss); it PASSES if it fits all five curves;
- THE CHECK of Phase 5al: a_keV_H with W CONFIRMED if it passes; SUPPORTED if it fits at least four
  curves including As 50 keV 0/0 (the energy of the Posselt data); otherwise NOT CONFIRMED;
- reported per pair: curves fitted, and the largest absolute deviation.
Nothing is adopted.

## Disclosure
Known (Phase 5x addition, srim, absolute levels): As 50 keV 0/0: damage off +13, +6, -5 %; W +8, -12,
-17 %; REF -16, -44, -44 %. As 15 keV 0/0: off -7, -12, -26 %; W -15, -18, -29 %. As 180 keV 0/0 (two
levels): off +14, +18 %; W -10, -8 %. 8/30: 15 keV off +3, +1, -4 %, W -1, -4, -9 %; 100 keV off -4, -5,
-11 %, W -4, -7, -11 %. So for srim the weak rule is WORSE than no damage on Cai's 50 keV on-axis
curve, opposite to Posselt's samples at 1.2e13 (where no damage is 7-33 % too deep at 5 A): the two
data sets differ in the oxide assumed (16 against 5 A), and oxide and damage act in the same
direction. Phase 5x (damage off, relative levels): a_keV_H fitted none of the five curves.
Expected: a_keV_H with W probably too shallow on the 50 keV curve, as srim is; not known for the f
readings. No run of this phase exists.

## Additions after the result was seen (2026-11-16; addition.py)
Cai's on-axis curves with 5 and 10 A oxide (srim and a_keV_H; damage off, weak rule, default rule),
and the two measured 50 keV profiles compared at equal C / fluence. See VALIDATION.md. The pre-set
verdict (NOT CONFIRMED) is that of compare_cai_damage.log.
