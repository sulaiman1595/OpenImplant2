# Phase 6a - trajectory splitting ("rare event" approach): fixed BEFORE any run

Written 2026-11-17 on branch phase6a-splitting, committed before the code is run. The user said: "Let's move to phase 6
and 7". Phase 6a is the first part of Phase 6 of the original plan (rare-event enhancement).

## Source (R2, R3)
S.-H. Yang, D. Lim, S. J. Morris, A. F. Tasch, "Improved efficiency in Monte Carlo simulation of ion implanted impurity
profiles in single-crystal materials", Nucl. Instr. Meth. B 102, 242-246 (1995): READ IN FULL on 2026-11-17 (text layer,
5 pages; refs/uploaded_2026-11-16, supplied by the user). What it states: the ions that pass a depth d1 are recorded
(position, energy, direction) and each is started again "several times" from there; the same at d2, d3; "the entire
profile is then reconstructed simply by combining the N simulated profiles from the N simulation stages according to the
corresponding doses of the stages". It says the approach "can be also used" at heavy dose and in two dimensions.
What it does NOT state: how the depths are chosen, how many times an ion is restarted, how the damage of the restarted
ions is counted. Also read: the Crystal-TRIM manual (refs/Manual_Crystal-TRIM.pdf), which only says that it has a
splitting procedure (by B. Schmidt) and that it gains a factor 5-10; no algorithm.
This is a way of spending computer time, not physics: no physical parameter is added.

## What is built (option, OFF by default)
implant_si(..., split_depths=(d1, d2, ...), split_factor=m): depths in A from the top surface, inside the crystal and
increasing; m >= 2 an integer. Both are inputs of the user: there is NO default and no automatic choice (the paper gives
none; R4). An ion whose position at the end of a collision step is at or beyond the next depth is ended there and
started again m times from the same state (position, direction, energy, the lattice sites it has just collided with),
each copy with its own random stream and with 1/m of the weight; a copy is split again at the next depth.
Choices of this code (labelled in the code): (i) the state is taken at the end of a collision step, so the copies start
exactly where the ion was; (ii) the damage a copy produces is counted with the copy's weight, and all copies belong to
the dose step of their ion (within a dose step every ion sees the same damage, so the copies are independent given the
state: the weighted result has the same expectation as the unsplit one); (iii) the random streams of the copies follow
those of the n ions (stream index n, n + 1, ... in the order ion, copy), so that the result does not depend on the
number of threads; (iv) the result of a split run does not offer the unit-weight list FIN: reading it raises an error,
and depths come with weights (so that no script can read a split run as if every entry were one ion); (v) errors are
formed over groups of PRIMARY ions (copies of one ion are correlated).
Not offered: implant_kadm, simulate_si (use implant_si with damage=False), tcad, the command line (this phase: API only).

## Gate (script validation/phase6a/gate6a.py), all criteria fixed here
Three cases with an unsplit reference that is ALREADY cached (and reproduced bit for bit by the regression scripts):
 1. B 15 keV 8e15, on axis, oxide 10 A, divergence 0.25, preset boron_imsil, damage: 819,200 ions (Phase 5bd).
 2. As 180 keV 1e14, tilt 2 / rotation 22, oxide 10 A, divergence 0.25, preset arsenic_weak: 819,200 ions (Phase 5ba).
 3. B 15 keV 1e13, tilt 4 / rotation 30, oxide 10 A, divergence 0.25, preset boron_imsil: 409,600 ions (Phase 5ax).
Split run of each: 102,400 primary ions, same settings, m = 10, three depths = the depths beyond which 10 %, 1 % and
0.1 % of the stopped ions of the reference lie (rounded to 10 A). These settings are a choice made here for the test.
Unsplit run of each for the timing and the damage comparison: 102,400 ions, same seed as the reference.

UNBIASED (the result must not change): for each case, split against the cached reference,
 a. stopped fraction; b. mean depth; c. standard deviation of the depth;
 d. the depths at which the profile falls k half-decades below its own maximum (50 A bins, as in Phase 5a), for every
    k from 1 for which the REFERENCE has at least 40 ions in the bin of the crossing;
 each difference divided by its error (errors of both runs combined; 8 subsets of primary ions each; for the split run
 the subsets are by primary ion). PASS if no |z| exceeds 3. If exactly one of all quantities of the three cases lies
 between 3 and 4, that case is repeated once with seed (1, 2) and must then pass on its own; anything above 4, or two
 above 3, is FAIL. The differences are also printed in per cent.
 e. damage (case 1): 8 pairs of runs (seeds (j, j + 1), j = 1..8), split and unsplit, 51,200 ions each: the total of
    generated defects and the maximum of the final Frenkel-pair profile, split minus unsplit, t over the 8 seeds;
    PASS if |t| < 3.
GAIN (reported, no pass mark): at each level of d, (error unsplit / error split)^2 x (time unsplit / time split) at
 equal primaries, with the unsplit error from the 102,400-ion unsplit run; also the number of levels that have at least
 40 entries in the crossing bin, split against unsplit. Yang's 66x / 212x are for another code and are not a target.
 If the gain at the deepest common level is below 1 in a case, that is reported as "no use here".
DETERMINISM: case 3 with 12,800 ions on 1, 4 and 16 threads: depths and weights identical.
DEFAULT PATH (R6): validation/phase6a/regress.sh: pytest (91 tests + the new ones), the gates of Phases 1, 3, 4, and the
 four cached runs of the Phase 5bh script, bit for bit.

## Amendment before the gate was run (2026-11-17, after a first 12,800-ion trial that only showed that the code runs)
The split runs of the gate use seed (3, 4), not the default seed: with the default seed their primary ions would share
the random streams of the first 102,400 ions of the cached reference, so the two would not be independent and the z values
would be too small. The unsplit 102,400-ion runs keep the default seed (they serve the timing and the gain only).
Subsets of the cached reference: every 8th stopped ion, as in the earlier phases.

## Not claimed
No comparison with measurements (nothing physical changes). Energy balance of a split run is not reported. Speed
numbers are for this PC (Ryzen 7 7700, 16 threads).
