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
