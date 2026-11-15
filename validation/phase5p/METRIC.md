# Phase 5p - what is compared in the dose-dependent re-runs with the boron preset (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5p-dose-reruns and committed before any run with the preset on
these cases. No option is chosen or changed in this phase; the question is what the better channel
stopping (preset 'boron_imsil', Phase 5k) does to the dose-dependent comparisons made earlier with
the default stopping, i.e. whether conclusions about the DAMAGE models were distorted by the
channel-stopping deficit.

A. Tian et al. 1998 boron SIMS (data/tian1998, digitised in Phase 5a), quantities and errors exactly
as in validation/phase5a/METRIC.md sections 2-3 (depth d_k at C_max x 10^(-k/2), half-decade levels,
digitisation + jackknife errors, z = (d_sim - d_data) / sigma), with ONE change learnt in Phase 5o: a
level is used for a candidate if THAT candidate has at least 20 ions beyond it (not all jointly).
Curves: fig10b 1e13 (B 80 keV, 0/0); fig10a 5e14 / 2e15 / 8e15 (B 15 keV, 7/30; digitised to 0.125 um);
fig9a 15 / 35 / 80 keV (B 8e15, tilt 1 / twist 0).
Damage models, as in the earlier phases: (i) statistical dose model implant_si (defaults; 64,000 ions),
(ii) implant_kadm with amorphous_is_si=True (32 windows; Phase 5b setting).
Stopping: default srim (the cached runs of Phases 5a / 5b are re-evaluated, not re-run) and preset
'boron_imsil' (new runs, same ion numbers / windows, same seeds as the defaults of those calls).
Reported per curve and model: depth error per level for both stoppings, mean relative depth error,
RMS z. Summary statement fixed beforehand: for a curve and model the preset is called BETTER if its
RMS relative depth error over the levels common to both stoppings is smaller, WORSE if larger; a
difference below 1 percentage point is called EQUAL.

B. Screen-oxide trends of Park et al. 1991 (Phase 5i, validation/phase5i/METRIC.md unchanged: tests
T1-T5, levels 1e17 and 3e16 cm^-3, 102,400 ions, nominal row only), run with the preset. Reported:
PASS / FAIL per test and level next to the default result of Phase 5i (all PASS).

Disclosure: the default results are known (Phase 5a / 5b: statistical model within about 1 sigma on
fig9a at 15 and 35 keV, 4-10 sigma too shallow at 80 keV; KADM with amorphous_is_si 2-16 sigma too
shallow on fig9a; fig10a within about 3 sigma; fig10b 1e13 is 19-24 % too shallow with srim and the
same measurement as Cai's 80 keV curve, where the preset is within 3 %). Expectation: the preset
makes every channelled tail deeper; whether that helps or overshoots at 8e15 is not known.
