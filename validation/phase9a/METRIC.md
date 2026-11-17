# Phase 9a - adaptive trajectory splitting (Schmidt's criterion, on depth slabs): fixed BEFORE building

Written 2026-11-17 on branch phase9a-adaptive-splitting. The user (2026-11-17), asked whether to start Schmidt's
splitting rule, the last candidate that needs no decision of his: "Yes, start it".
State when this file is written: nothing of this phase is written. This is a way of spending computer time, not
physics: no physical parameter is added, and the result must not change.

## Source (R2, R3)
B. Schmidt, M. Posselt, N. Strecker, T. Feudel, "A new approach to full atomistic simulation of ion implantation
within a commercial process simulator", in FZR-212 (Annual Report 1997, Institute of Ion Beam Physics and Materials
Research), pp. 26-29 (refs/HZDR-Publications-1795.pdf, pdf pages 26-29). READ: the article in full (text layer; its
two equations on the page image), again on 2026-11-17. The rest of the report: not read.
What it states:
- For each registration cell J (area A_J): s_J = (1 / A_J) sum_i w_i l_i  (eq. 1), w_i = 1 / 2^L_i the weight of
  particle i at splitting level L_i, l_i the length of its trajectory inside the cell; "the sum is over all particles
  previously registered in this cell".
- When a particle enters a new cell K, with s_s the value "for the first cell at the target surface entered by the
  original projectile" and w_m the particle's weight now: a splitting point is set if  s_K / s_s < 2 w_m  (eq. 2).
- At a splitting point the state (position, energy, direction, positions of the neighbouring target atoms, "in
  particular those of the last collision partners") is stored and "used several times" to start daughters.
- "The only user input required is the maximum splitting level N per particle."
What it does NOT state (each is a labelled choice of this code or an input; MISSING.md):
- the number of daughters per splitting point (only implied by the weights 1 / 2^L: two);
- the size of the cells (theirs: triangles of 10 nm edge in a 2-D simulator, chosen for that example);
- what is done before any trajectory is registered (s_s = 0);
- how the damage made by daughters is counted.
Its reference 8 (Schmidt, Posselt, Feudel, Strecker, Comp. Mat. Sci., "to be published") is the full paper: NOT held.
It would settle these points. Reported to the user.
Eq. 2 worked through as printed: an unsplit particle (w = 1) splits wherever s_K < 2 s_s, which holds in nearly every
cell, so it splits on entering its second cell; a daughter (w = 1/2) splits where s_K < s_s, and so on. The factor 2
is built as printed and is NOT tuned. If the gain comes out below 1, that is the result.

## What is built (option, OFF by default; Python only)
implant_si(..., split_adaptive=N): N >= 1 an integer, the maximum splitting level; no default (the paper: the user's
input). Not together with split_depths / split_factor (Phase 6a). Not in the command line, the page, tcad, kadm.
It is NOT Schmidt's rule as published, and is named "Schmidt's criterion on depth slabs":
 (i)   cells = the 100 depth slabs of the damage grid of the run (width = crystal depth / 100); "area" = that width;
       s_s = the first slab of the crystal (with an oxide on top the ions pass it in the other engine: its slab is not
       in the sum);
 (ii)  the path length of a free-flight step is added whole to the slab the step starts in (steps are a few A);
 (iii) s is frozen at the start of every dose step: it holds the weighted path lengths of all EARLIER dose steps. The
       paper sums over all particles before the present one; that depends on the order of the ions and would break
       the rule that results do not depend on the number of threads. In the first dose step (s_s = 0) nothing is
       split;
 (iv)  for a particle of level k the splitting point is a DEPTH: the upper edge of the first slab (not the surface
       slab) from which on eq. 2 holds for a weight 1 / 2^k in that slab and in every deeper one; the paper tests
       every cell entered, which differs where s does not fall steadily; and two splitting points of one particle
       are at least one slab apart ("enters a new cell");
 (v)   two daughters per splitting point; (vi) damage of a daughter counted with its weight, as in Phase 6a.
The rule itself (the s profile and N -> the depths of this dose step) is one pure function, tested with made-up
profiles. Everything else is the machinery of Phase 6a (state at the end of a collision step, random streams after
those of the primary ions, weighted result without the unit-weight list, errors over groups of primary ions).
Kernel change: one added tally (path length of the ion per depth slab), written only when an added switch is on; a
new array, so that every existing array keeps its shape.

## Gate (validation/phase9a/gate9a.py; the cases, tests and pass marks of Phase 6a, unchanged)
Cases 1-3 of validation/phase6a/METRIC.md with their cached unsplit references (B 15 keV 8e15 on axis with damage,
819,200 ions; As 180 keV 1e14 at 2 degrees, 819,200; B 15 keV 1e13 at 4 degrees, 409,600).
Adaptive run of each: 102,400 primary ions, seed (3, 4), split_adaptive = N. N is fixed here as 10 (a choice for the
test: 2^10 = 1024, about the three decades below the peak that the Phase 6a test covered with three depths x 10).
UNBIASED: quantities a-d of Phase 6a (stopped fraction, mean depth, standard deviation, depths of the half-decade
 levels with at least 40 reference ions), split against the cached reference, each difference over its error; PASS
 if no |z| exceeds 3; exactly one between 3 and 4 in all three cases: that case repeated once with seed (1, 2) and it
 must pass alone; anything above 4, or two above 3: FAIL.
 e. damage (case 1): 8 pairs of runs (seeds (j, j + 1)), adaptive and unsplit, 51,200 ions each: total of generated
    defects and maximum of the final Frenkel-pair profile, t over the 8 seeds; PASS if |t| < 3.
 f. NEW: the weighted path-length profile s of the adaptive run against that of an unsplit run of the same size (the
    unsplit run made with the tally switched on): chi-square over the slabs with errors from 8 subsets; PASS if the
    probability is above 0.001. (The quantity the rule steers by must itself be unbiased.)
GAIN (reported, no pass mark): as in Phase 6a at equal primaries, per level; AND, new, at EQUAL COMPUTER TIME against
 (1) unsplit and (2) the fixed depths of Phase 6a (its cached split runs: three depths x 10): (error of the other /
 error adaptive)^2 x (time of the other / time adaptive). The number of engine calls per dose step is printed.
 "No use here" is written where the gain at the deepest common level is below 1.
DETERMINISM: case 3 with 12,800 ions on 1, 4 and 16 threads: depths, weights AND the depths chosen in every dose
 step identical.
RULE FUNCTION (tests): known answers for a profile that halves from slab to slab, an empty profile, s_s = 0, a
 profile that is not monotone, N = 1, and depths beyond the crystal.
DEFAULT PATH (R6), run RIGHT AFTER the kernel edit and before anything is built on it: the self-check, then
 validation/phase9a/regress.sh = Phase 6a's regress.sh (pytest; determinism; gates 3, 4, cascades, kadm against their
 kept logs; four cached runs bit for bit) plus the Phase 6a split run of case 3 reproduced bit for bit (the old
 splitting must not move either).
