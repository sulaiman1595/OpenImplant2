# Phase 5t - the Phase 5e test of damage_model='tian1997' repeated with 400 dose steps (fixed BEFORE the runs)

Written 2026-11-15 on branch phase5t-tian1997-steps and committed before any of these runs.

Why: Phase 5e judged UT-MARLOWE's 1997 statistical damage model, as mapped onto this code
(implant_si(damage_model='tian1997')), "worse than the default dose model; near-axis high-dose
profiles far too deep". It was run with 50 dose steps, which Phase 5s showed to be too few exactly
for near-axis high-dose profiles (tails too deep). The verdict is therefore open.

What is run: validation/phase5e/tian1997_vs_data.py unchanged in everything except the number of dose
steps: the same 13 curves of Tian et al. 1998 (Phase 5a levels and z), default srim stopping, 64,000
ions, amorphous_at = 0.90 / 0.95 / 0.99 (not in the paper), and part (b), the As 50 keV amorphous
layer against the RBS edges (6400 ions, 5 seeds). Step numbers: 50 (re-run, to confirm the Phase 5e
log) and 400; 800 for one amorphous_at (0.95) on the near-axis curves as a convergence check.
The default dose model ('mcimpl') at 400 steps is taken from the Phase 5s runs.

Reported, as in Phase 5e: depth and z per level; median |z| and number of levels with |z| < 3 over
the levels compared with both models; layer thickness with z against the RBS.
Statement fixed beforehand, on the 400-step results: 'tian1997' is called WORSE than the default if
its median |z| is larger for all three amorphous_at values, BETTER if smaller for all three,
otherwise UNDECIDED. Separately for the near-axis curves (tilt 1/0 and 0/0): mean relative depth
error of each model. Nothing is adopted or changed in any case; 'tian1997' stays an option.

Disclosure: the 50-step results are known (Phase 5e: median |z| 6.6 / 10.4 / 6.0 against 3.4; near-axis
levels up to +92 sigma too deep; As layer 197 / 475 A against RBS 338 / 562). Phase 5s: the default
model at 400 steps is shallower near axis than at 50. Expectation: 'tian1997' becomes shallower near
axis too; whether enough is not known. Still open either way: this code maps "encountering a defect"
onto a randomised partner (Phase 5e's suspect), which more steps do not change.
