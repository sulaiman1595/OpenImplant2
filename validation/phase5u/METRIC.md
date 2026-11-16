# Phase 5u - defects as added random interstitials: metric (fixed BEFORE the comparison)

Written 2026-11-15 on branch phase5u-interstitials and committed, with the kernel change, its limit
checks and the scripts, before any simulation with the new mode is compared with measured data.

## What is new
implant_si(dechanneling='interstitial', vacancy_sites='keep' | 'remove'), OFF by default (kernel dmode 1):
the stable interstitials of the dose model (density N_I = N_V = Frenkel-pair density of the depth
bin, same accumulation equation as before) are ADDED collision partners at random positions, which
is how Herzog et al. (ESSDERC 95, read in full) describe IMSIL: "Interstitials are located at random
positions in the lattice." The rule used so far instead places a regular lattice partner at random
with probability (rho_V + rho_I) / rho_a and needs a density rho_a that no IMSIL paper states (Phase 5r).
Choices of this code (R4; nothing of this is in the paper):
- how they are met: over a free flight of length l the cylinder of radius pmax around the path holds
  on average N_I pi pmax^2 l interstitials; the number is Poisson distributed, each is placed
  uniformly in the cylinder and treated as one more partner of the simultaneous collisions of that
  step (nuclear scattering, damage tally and the local electronic loss as for a lattice atom);
- vacancy_sites is a REQUIRED input: 'keep' = the lattice stays complete; 'remove' = a lattice
  partner is absent with probability N_V / N_Si (atom density conserved). The paper says only that
  N_V "is assumed to be the same as the density of interstitials".
Checks without data (limits.log): no damage = default path ion for ion; N_I = N_Si without lattice =
the existing "every partner at random" limit within 0.2-0.9 % in mean depth (As, P, B); number of
interstitials met per path length = N_I pi pmax^2 within 1 %.

## Comparison: exactly Phase 5r
Data, quantities, levels, tolerance, rows and rule are those of validation/phase5r/METRIC.md with
its addendum: Herzog Fig. 1 panels c (decision) and a (veto), three doses; depth of each level
divided by the depth of the 1e17 level of the own lowest-dose curve; FITS = every used ratio within
10 %; a level with fewer than 20 ions beyond it counts as not fitted; oxide 0 and 10 A; 400 dose
steps; 204,800 ions; IMSIL phosphorus stopping. A candidate PASSES if in at least one oxide row it
fits panel c and panel a.
Candidates (both with Herzog's f_rec = 0.8, N_sat = N_Si, the CALIBRATION of this mechanism in IMSIL):
| name | dechanneling | vacancy_sites |
|---|---|---|
| I1 | interstitial | keep |
| I2 | interstitial | remove |
Shown next to them from Phase 5r (cached, not candidates): D0 (default) and D3 (rho_a = 2 N_Si).
Precondition: I1 and I2, panel c, 1.5e15, oxide 10 A: 400 against 800 dose steps (ratios within 3 %
or 2 sigma; otherwise 800 for all runs).
Nothing is adopted in any case: no default changes, no preset (the user's decision).

## Disclosure
Phase 5r is known (D0 / D1 15-27 % too shallow in the tail; D3 with 10 A oxide misses two ratios by
12 %, inside the uncertainties; the lowest-dose baseline of P1 is 8-17 % too deep without oxide and
-5 to +4 % with 10 A). One smoke test of the new mode was run while coding (6400 ions, [100],
1.5e15, no oxide; mean depth only: default 378 A, 'keep' 380 A, 'remove' 450 A); no profile of the
new mode has been compared with the SIMS. f_rec and N_sat were fitted by the authors on these same
curves with IMSIL, so this tests this engine's version of the mechanism, not the parameters.
Expected outcome: not known.
