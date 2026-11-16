# Phase 5y - amorphous-layer thickness of the dose model against stated values (fixed BEFORE the runs)

Written 2026-11-15 on branch phase5y-amorphous-layers and committed before any of these runs.

## Why, and why not Tian's RBS panels
Item (d) of CONTINUE.md asked for Tian's boron RBS panel 9(b) and Fig. 11. Two reasons not to start
there: (1) Tian's amorphisation percentage has an unstated normalisation that moves the thickness by
250-300 A (Phase 5d), and for boron the paper itself says the techniques disagree; (2) the weak
de-channeling rule of Phases 5r-5x has no usable amorphisation criterion of its own (with rho_a =
2 N_Si the criterion "rho_V + rho_I >= rho_a" asks for more pairs than N_sat allows for P and B).
What the dose model does provide, whatever the de-channeling rule, is the profile of stable Frenkel
pairs C(z). A thickness stated in plain words exists in the sources held:
- Posselt et al. 2003 (read in full): P 140 keV, about 5e15 cm^-2, RT: "an amorphous layer about
  280 nm thick formed", by RBS/C, in both the channeling and the tilted implantation (doses 4.8e15 on
  axis, 6.71e15 at 7 deg; their Crystal-TRIM: 278 nm).
- Tian et al. 1998 (text): As 50 keV, 5e14, 7/30: 650 A by differential reflectometry (their model:
  600 A); and, by Tian's edge-extrapolation measure on the digitised RBS profiles (Phase 5c): 338 +- 12 A
  at 1e14 and 562 +- 12 A at 5e14 (these two carry the unstated normalisation: secondary).

## Quantity
Thickness = depth of the deeper edge of the amorphous layer that starts at or near the surface, from
the dose model's C(z) on its 100 depth bins: the depth where C falls through the threshold, linear
interpolation between bin centres (plus the oxide thickness where there is one). Threshold = the
code's criterion, rho_V + rho_I >= rho_a = 2e22 cm^-3, i.e. C >= 1e22 cm^-3 (20 % of the atom
density): the NOMINAL test. Error: scatter of 5 seeds (one damage profile per run). 25,600 ions, 400
dose steps; crystal depth 6000 A (P 140 keV) and 2000 A (As 50 keV), so bins of 60 A and 20 A.

## Runs
P 140 keV: [001] 4.8e15 and 7 / 22.5 at 6.71e15, oxide 15 A, 300 K; stopping srim and IMSIL; damage
numbers REF (f_rec 1.0, N_sat 2e22) and H (Herzog: 0.8, N_Si); de-channeling rule: default for REF,
interstitial mode (vacant sites removed) for H. As 50 keV 7/30 at 1e14 and 5e14, no oxide (not
stated), srim, REF numbers (f_rec 2.1, N_sat 5e22) with the default rule and with W (rho_dechannel =
2 N_Si; the damage profile then differs only through where the ions go).
Statement fixed beforehand: a model FITS a stated thickness if within +-10 % (Posselt: 280 nm, both
orientations; Tian: 650 A). Also reported, no rule: the threshold (as a fraction of the atom
density) at which each model's C(z) would give exactly the stated thickness, to see whether ONE
criterion serves both data sets; and the secondary RBS-edge values.

## Disclosure
Known: gate4 (As 50 keV 7/30: layer 0-480 A at 1e14 and 0-640 A at 5e14 on 40 A bins with the default
criterion); Phase 5c / 5d (KADM, another model: As layer 14-45 % too thick unless the normalisation is
near 30 %). The Posselt case has not been run for its damage profile. With H (N_sat = N_Si) C can
exceed 2e22 where REF saturates at 2e22: the two can differ. Expected outcome: not known.
