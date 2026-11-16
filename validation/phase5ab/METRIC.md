# Phase 5ab - the boron parameter sets of Hobler and Poetzl (IEDM 1991) against the boron data held (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5ab-hobler-poetzl and committed, with the code, its test and the
script, before any simulation with these sets is compared with measured data.

## Why
Two boron questions are open with the preset 'boron_imsil' (IMSIL's later default set, Hobler and
Murthy 2000): along <110> the channelled ions are 30-40 % too deep against Cai's SIMS (Phase 5l), and
at 15-17 keV the <100> tail is 6-14 % too shallow. Hobler and Poetzl, IEDM 1991 (read; eqs. 1-4 and the
parameters on the page image) give an EARLIER calibration of the same model, made on channeling
experiments in <100> AND <110> silicon at 17 and 150 keV, and say it reproduces 5 keV data without
adjustment. Same model form as the code already has (stopping='hobler'), S_e = k sqrt(E):
- H91c: k = 1.5 k_L, x_nl = 0.4, f = 0.8 (constant);
- H91: k = 1.5 k_L, x_nl = min(0.035 (E/eV)^0.25, 1), f = 1 + (0.5 - 1) x_nl (their eq. 4).
New in the code: hobler_table='hobler1991_const' / 'hobler1991' (boron only; CALIBRATION, R5; OFF by
default) and, for H91, a screening length that depends on x_nl (kernel argument f_var; 0 on every
earlier path, which stays bit for bit: validation/phase5ab/regress.sh).

## Data, quantities, rule: those of the earlier boron phases, unchanged
A. Cai et al. boron SIMS, 1e13, oxide 16 A, damage off, 102,400 ions (Phase 5f quantities: depth at
   C_max x 10^(-k/2), levels >= 1e16, 50 A bins, 10 %): fig1 <100> 0/0 at 15 / 35 / 80 keV (DECISION),
   fig3 7/30 (VETO), fig2 <110> (emulated on the (100) crystal as in Phase 5f: tilt 45 / twist 45,
   depth along the beam; DIAGNOSTIC), fig4 5 keV at 0/0 and 7/7 (reported; oxide of those samples not
   stated, 16 A used).
B. Hobler et al. ESSDERC 90, <100> edges at 17 / 45 / 100 / 150 keV (Phase 5o: depth where
   concentration / dose falls to 1e4 and 1e3 cm^-1; oxide 20 A nominal, 10 A sensitivity; 51,200 ions;
   each candidate judged on its own ion count).
Candidates: K1 = preset 'boron_imsil' (for reference; re-run with the same script), H91c, H91.
Rule (as Phase 5k): a candidate FITS a curve if every used level is within 10 %. PASSES part A if it
fits the three DECISION and the three VETO curves. Reported next to it: the <110> curves (the open
question), the 5 keV curves and part B. Nothing is adopted: the preset is the user's choice and
stays; if H91 or H91c does better somewhere, that is put to him.

## Disclosure
Known: K1 fits all six fig1 / fig3 curves; its <110> levels are 30-40 % too deep; at 17 keV (part B) it
is 12-14 % too shallow with 20 A oxide; at 5 keV it is within 7 %. At 15 keV the two parameter sets
are nearly the same (x_nl 0.39 against 0.43, f 0.81 against 0.80), so little change is expected
there; at 80-150 keV H91 has a larger non-local share (0.59-0.69 against 0.52-0.56) and a smaller f,
which should shorten the <110> range. One smoke run was made while coding (6400 ions, B 15 keV 0/0,
three tables): only the parameters and the energy balance were printed. No profile of the new sets
has been compared with data. Expected outcome: not known.
