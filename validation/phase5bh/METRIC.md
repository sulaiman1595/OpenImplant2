# Phase 5bh - wafer orientations other than (100) (opt-in), and how it is checked (fixed BEFORE the check runs)

Written 2026-11-16 on branch phase5bh-wafer-orientation; the user said "Start" to this option. Committed with the code,
the tests and the scripts before the regression and the check runs (a few smoke runs of 2,000 ions were made while
coding: default 1510 / rotated-(100) 1523 A mean depth, (110) 3046 A, (111) 1564 A for boron 15 keV on axis).

## The option (R6: off by default; the (100) path unchanged bit for bit)
`wafer=` and `flat=` in crystal.Setup, hence simulate_si and implant_si (and `--wafer`, `--flat` on the command line):
wafer '110', '111' or any normal (h, k, l); flat = the direction PARALLEL to the primary flat, in cubic axes, perpendicular
to the normal. The lattice is rotated in the kernel (run_crystal_ions: `rot`, `ROT`): lattice coordinates = ROT x wafer
coordinates; the crystal still fills 0 <= x <= thickness along the wafer normal, so oxide, dose model, damage grid and
back-scattering are those of the real wafer. Tilt and twist as for the (100) wafer: twist 0 tilts the beam in the plane
through the normal perpendicular to the flat.
No physics is added: the same diamond lattice, potentials and stopping. What is NOT taken from a source (R4): the flat of
(110) and (111) wafers; it must be given, the code refuses to run without it. implant_kadm refuses other wafers.
With a rotated lattice the ions enter over a window of 1024 lattice constants (the surface cell is no longer a x a).

## Checks (regress.sh, verify_wafer.py)
1. Default path: pytest; determinism; gate3, gate4, gate_cascades, gate_kadm against their latest reference logs (timings
   removed); cached runs of earlier phases reproduced exactly (with oxide and divergence; with damage; BF2).
2. Rotated (100): wafer=(1,0,0), flat=(0,1,1) goes through the NEW kernel path but describes the same wafer.
3. (111) wafer at normal incidence against the EMULATION of Phase 5ac (the (100) crystal with the beam along [111], depth
   along the beam).
4. (110) wafer, flat (0,0,1), tilt 7 / twist 0 against the emulation in the manner of Phase 5ah (the same beam direction
   in the (100) crystal, depth = projection on [110] from the entry point).
Each of 2-4: boron 45 keV, perfect crystal (no oxide, no damage), preset 'boron_imsil', 4 seeds x 51,200 ions for each of the
two ways; mean depth and the 50, 90, 99 % depths. The emulation differs from the real wafer only in the first few
angstroms (which face the ion enters), so the two must agree statistically.

## Statements fixed beforehand
- EQUIVALENT if every one of the four quantities differs by less than 3 standard errors of the difference (from the
  seed scatter) or by less than 0.5 % of its value; reported per check. A failure means the option is wrong and is not merged.
- Check 1 must show zero differing lines / identical arrays.
- No comparison with measurements here: the emulations were compared with data in Phases 5ac, 5ah (their verdicts stand).
- Not checked here: the dose model and oxide on a rotated wafer beyond a unit test that it runs and conserves ions.

## Addendum after the first check run (2026-11-16), fixed BEFORE the diagnosis is run
Results (regress.out, verify_wafer.log): check 1 clean (pytest 90; determinism, gate3, gate4 identical; gate_cascades and
gate_kadm differ in one timing figure each; four cached runs reproduced exactly). Check 2 EQUIVALENT (all within 2.5
standard errors and 0.72 %). Check 3 equivalent by the rule (mean -0.46 %, 4.2 standard errors: inside the 0.5 % clause).
Check 4 NOT EQUIVALENT: the (110) wafer at tilt 7 gives a mean depth 2.1 % and a median 1.7 % below the emulation (18 and 13
standard errors); the 90 % and 99 % depths agree (0.4 %, 0.1 %). By the rule fixed above the option is NOT merged as it is.
Hypothesis: the premise of checks 3 and 4 ("the emulation differs only in the first few angstroms") was wrong. The
emulated crystal ends at its (100) face; an ion that is scattered sideways across that face is counted as back-scattered
and lost, although in the real wafer that place is inside the silicon. The emulation therefore loses shallow, sideways-
scattered ions and its stopped ions are biased deep: the sign found in checks 3 and 4.
Diagnosis fixed now (diagnose.py; new runs with the same settings, positions kept):
- D1: the fraction of ions counted as back-scattered must be LARGER in the emulation than on the rotated wafer.
- D2: the number of ions stopping deeper than d per INCIDENT ion, for d = 1500, 2500, 3500 A ((110), tilt 7) and 3000, 4000,
  4500 A ((111)): ions that go deep are not the ones lost at the face, so the two ways must agree: within 3 standard errors
  (seed scatter) or 0.5 %.
- D3 (reported): the rotated-wafer sample with the ions removed whose resting place lies outside the emulated crystal
  (in front of the (100) face through their entry point), against the emulation.
If D1 has the predicted sign and D2 holds at every depth for both wafers, the failure of check 4 is attributed to the
emulation (and noted as a bias of the emulated results of Phases 5ac, 5ah), and the option is merged with the failure
reported. Otherwise it is not merged.

## Second addendum (2026-11-16), fixed BEFORE these runs: paths of the rotated kernel not exercised so far
The checks above ran the perfect crystal with the preset only. Fixed now (verify_more.py), same rule as checks 2-4 (every
quantity within 3 standard errors of the difference or 0.5 %; 4 seeds each way), the rotated path always describing the
SAME (100) wafer as the default path (no emulation, hence no surface artefact):
- E1: wafer=(0,1,0), flat=(1,0,1) (the default wafer with the cubic axes permuted, so that the surface cut runs along
  another lattice axis) against the default: boron 45 keV, perfect crystal, tilt 7 / twist 30 and tilt 0; 51,200 ions.
- E2: the dose model with oxide: implant_si As 50 keV, 5e14, tilt 7 / twist 30, oxide 10 A, preset arsenic_weak, 25,600 ions:
  wafer=(1,0,0), flat=(0,1,1) against the default: mean and 50 / 90 / 99 % depths, and the depth of the amorphous layer.
- E3: as E2 with dechanneling='interstitial', vacancy_sites='remove' (kernel dmode 1).
stopping='density' (the electron-density stopping; its rotated branch is not exercised by any check) is REFUSED with a
rotated wafer. Recoil cascades on a rotated wafer are used only by implant_kadm, which refuses other wafers.
If E1-E3 hold the option is merged; a failure is reported and blocks the merge.
