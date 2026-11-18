# CONTINUE_HISTORY - the running notes up to 2026-11-17 (formerly CONTINUE.md)

NOTE (2026-11-17): this file is HISTORY and is no longer updated. Read CONTINUE.md first; come here for the details of a phase
or for the user's own words. Everything below this note is unchanged.

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next. SCORECARD.md is the
one-page table of what fits what (for the user): keep it in step with VALIDATION.md.

Last updated: 2026-11-17 (git commit dates are the reference), after Phase 9a; before that Phases 8b, 8a, 7e, 7d, 7c, 7b, 7; before that Phases 6b, 6a; before that Phases 5bl-5bn (the validation phase was closed before Phase 5bd).

## DECISIONS (1 and 2 answered on 2026-11-16; 3 still the user's, not urgent; the "plan for what is left" in this block is DONE)
- Decisions 1 and 2 (phosphorus setting; strength of the de-channeling rule): the user chose named,
  opt-in presets and unchanged defaults. Done in Phase 5an: preset='phosphorus_imsil' (IMSIL stopping,
  f_rec 0.8, N_sat = N_Si, rho_dechannel = 2 N_Si) and preset='arsenic_weak' (default stopping,
  rho_dechannel = 2 N_Si); 'boron_imsil' as before. README.md: table of what each was checked against.
- Decision 3 (amorphisation criterion 0.2 N_Si; Tian's arsenic RBS thicknesses want about 0.4, or
  f_rec about 0.9; Phases 5y / 5z): NOT decided by the user. Recommendation given to him: leave it,
  because RBS and reflectometry disagree. Unchanged until he says otherwise.
- The unverified arsenic table reading of Phase 5al is NOT in any preset (not confirmed in 5am).
- Plan for what is left: (i) arsenic values from the Hobler-Murthy figures: DONE in Phase 5ao (the user said go); (ii) the
  question below, then close the validation phase with the settings page (README.md has it).
The evidence table behind decision 2, kept for reference:
   What each data set says (default rule against the five times weaker one, rho_dechannel = 2 N_Si):
   | species, data | default rule | weak rule | note |
   |---|---|---|---|
   | P 25 keV, 7 deg and on axis, 1e14-1e15 (Herzog; 5r, 5u, 5ai) | 6-35 % too shallow | closer; near-fit with 10 A | oxide assumed |
   | P 140 keV, on axis and 7 deg (Posselt 2003; 5w) | too shallow | within 10-13 % with 15 A | oxide assumed |
   | As 50 keV on axis, 1.2e13-1.3e14 (Posselt 2005; 5aj) | 17-51 % too shallow, any oxide | fits 2 of 3 at 5 A; too weak at 0 A, too strong at 15 A | factor tied to the oxide |
   | As 50 and 180 keV on axis, 1e13 (Cai 1999; 5am) | 5-47 % too shallow at 5, 10, 16 A | 180 keV: fits at 10 A, brackets between 5 and 16 A; 50 keV: no fit at any of the three (too steep; table readings without damage fit at 16 A) | oxide not measured |
   | B 35 keV on axis, 5.6e15 (Posselt 2005; 5aj) | 13-21 % too shallow, any oxide | 12-21 % too deep at 0-5 A; within 8 % at 15 A | between the two |
   | B then As, As then B (Posselt 2005; 5ak): change of depth | 0 of 6 curves | 5 of 6 curves | same samples as 5aj: not independent |
   | B 80 keV on axis, 2e15 / 5e15 (Tian; 5ae) | within 7 % | within 10 %, deep side | 16 A oxide assumed; short lever |
   | B, P, As off axis and near axis, bare (Tian curves; 5v) | about right for boron | better off axis, too deep near axis | - |

## Arsenic preset (answered by the user on 2026-11-16)
'arsenic_weak' stays as it is (default stopping + weak rule). The arsenic channel stopping of Phase 5ao
(hobler_table='imsil') stays a documented option (README.md), in no preset. Do not ask again.

## New source held (2026-11-16)
refs/Ion_implantation_of_semiconductors_Carter_Grant.pdf (Carter and Grant 1976; the user supplied it and states he
holds the book). Read so far: the amorphisation passage (chapter 6): threshold as energy density, about 20 eV per atom at
low temperature; defect fraction 0.04-0.4. Bears on decision 3 (MISSING.md). The rest is searched, not read.

## HAL (2026-11-16)
The user accepts HAL (hal.science) as a source. Search it through api.archives-ouvertes.fr; the pages and PDF links
are bot-protected (do not work around): the user has to download a PDF and put it in refs/. Candidates noted in
SOURCES_SEARCH_LOG.md (Julliard et al. SISPAD 2020 on amorphous-layer formation is the relevant one).

## Energy criterion for amorphous layers (Phase 5au, the user's go; scope B, Si, P, As; option only)
Built (amorphous_layers(criterion='energy'), Bohmayr chapter 5) and tested: WORSE than the default (arsenic 0 of 13
points against 2 of 13; 10-54 % too thin; phosphorus 24-29 % too thin). Kept as an opt-in option, advised against.
A first run had two wrong choices (raw nuclear transfer; perfect-crystal reference), corrected after review; the
code now reproduces the dissertation's damage-energy figure for silicon. The published position dependence stops
the layer growing with dose. Conjecture only: recoil energy left at the collision site. LESSON: open a source's
own figures of the quantity being coded BEFORE fixing the metric. Decision 3 (default criterion) is unchanged.

## Papers to get, with full references (looked up through Crossref on 2026-11-16; none of them is held)
1. J. M. Anthony and J. A. Keenan, "The effect of tilt angle on As implants in Si", J. Vac. Sci. Technol. A 13, 1321-1324 (1995),
   doi 10.1116/1.579558 (Claudio's thesis spells the first author "Antony"). For the tilted-arsenic question (Phases 5ap, 5aq).
2. A. Simionescu, S. Herzog, G. Hobler, R. Schork, J. Lorenz, C. Tian, G. Stingeder, "Modeling of electronic stopping and damage
   accumulation during arsenic implantation in silicon", Nucl. Instr. Meth. B 100, 483-489 (1995), doi 10.1016/0168-583X(95)00345-2.
3. For boron at stated tilt and rotation (the disagreement of Phase 5av; 15-80 keV, tilt 0-10 deg, so not exactly 10 keV):
   K. M. Klein, C. Park, A. F. Tasch, R. B. Simonton, S. Novak, "Analysis of the Tilt and Rotation Angle Dependence of Boron
   Distributions Implanted into <100> Silicon", J. Electrochem. Soc. 138, 2102-2107 (1991), doi 10.1149/1.2085933; and
   C. Park, K. M. Klein, A. F. Tasch, J. F. Ziegler, "Critical Angles for Channeling of Boron Ions Implanted into Single-Crystal
   Silicon", J. Electrochem. Soc. 138, 2107-2115 (1991), doi 10.1149/1.2085934.
4. (NOW HELD AND READ, 2026-11-16) Same group, arsenic and BF2 against tilt and rotation: S. Yang et al., "Dependence of Profiles of Arsenic Implanted into Silicon
   on Tilt and Rotation Angles", MRS Proc. 235, 197 (1991), doi 10.1557/PROC-235-197; P. Gupta et al., "The Detailed Variation of
   Boron and Fluorine Profiles with Tilt and Rotation Angles for BF2+ Ion Implantation in (100) Silicon", MRS Proc. 235, 203 (1991),
   doi 10.1557/PROC-235-203.
No measurement of boron at exactly 10 keV and 10-15 deg tilt with stated geometry was found.

## Phase 5aw and the sixteen files supplied on 2026-11-16 (READ and filed)
Klein, Park, Tasch (IEDM 1990) Figs. 3, 4 compared: preset fits 4 of 8 off-axis boron curves bare, 8 of 8 with a 15 A oxide
(sensitivity); no shortfall like the Surrey thesis's. The overlays were inspected afterwards: all 36 points on the curves.
The sixteen files (the user: legitimate copies) are in refs/uploaded_2026-11-16 under clear names, not in git; notes in
refs/IEEE_PAPERS_NOTES.md (last section) say what was read: six papers in full, the two dissertations in part (Li 2002: PDF
pages 11-29; Chen 2001: pages 60-74), four papers held unread, three second copies, one abstracts page.
What they give:
- Stated for the boron wafers (IEEE TED 39, 1614): beam divergence 0.5 deg, room temperature. Stated for the arsenic and BF2
  wafers of the same implanter: native oxide about 1 nm, half-angle divergence about 0.5 deg. Rotation 0 = {110} planes = twist.
  The oxide of the boron wafers themselves is still not stated.
- Two new data sets, figures readable but NOT yet digitised: Yang et al. 1992 (arsenic 15 / 50 / 180 keV, 1e14, tilt 0-10 deg;
  does not reach the 30 deg question of Phase 5ap) and Gupta et al. 1992 (BF2 15 / 35 / 65 keV: tilt series at 1e13, dose series
  at 35 keV; wafers at -20 C; depth within 10 %).
Phase 5ax (DONE 2026-11-16): the Klein curves with a 10 A oxide (INFERRED from the sister wafers, not stated for the boron
wafers) and the stated divergence (0.5 deg half angle -> Gaussian sigma 0.25 deg, cone of equal variance): 7 of 8 off-axis
curves fitted, 1 undecided (15 keV at 30 / 4, 9-10 % too shallow), 0 missed; both on-axis curves within 6 %. With sigma
0.167 deg (three-sigma reading): 6 / 1 / 1. By the plain rule of Phase 5aw: 7 of 8 at either reading. The "not too shallow
at 15 keV off axis" answer holds at the verdict setting only (undecided with 0.167 deg and bare). No code change. The outcome was bracketed in advance; it is a confirmation.
Possible next phases (each with METRIC.md first; none started). The stronger tests are 3 and 4 and 2: oxide (about 1 nm)
and divergence are STATED for those very wafers. Use the conversion of Phase 5ax (sigma 0.25 deg) and say so.
1. DONE (Phase 5ax).
2. DONE (Phase 5ay): Gupta Fig. 3(a), BF2 35 keV at 1e13 / 1e14 / 8e15, 0 / 0 and 8 / 30. By the rule as fixed (102,400 ions)
   model A fits 0 of 4 dose-affected curves, two for lack of ions. Addition with 1,638,400 ions: 8e15 on axis fitted (within
   6 %), both 8 / 30 curves inside 10 % but borderline, 1e14 on axis 9-15 % too deep; boron alone 14-59 % too deep except at
   1e14, 8 / 30 (fits). 1e13: 8 / 30 fitted, on axis 12-15 % too deep. The simulation separates the orientations 5-17 % more
   than measured, but that is within the depth error of two SIMS craters (10 % each): no conclusion.
   R7 FINDING, explained in Phase 5az (the user asked for the re-check): no dependence of the simulation on the ion number
   was found (bounded at about 2 % of depth) and the reading is not biased; the delete-one-group jackknife error of a level depth is right on average but ERRATIC
   for a single run (2.5 to 63 A for a true 18 A). True scatter at 102,400 ions: 0.6-2.3 % of the depth.
   FOR EVERY LATER PHASE: error of a level depth from 8 disjoint subsets (sd / sqrt 8) or from seeds, as in
   validation/phase5az/screen.py; ion number chosen from the lowest level BEFORE the METRIC.
   Screened from cached runs (5k, 5aw, 5ax, 5ar): no verdict changes; exposed only what was already marginal, plus the two
   7 / 30 curves of Phase 5k. Those exposed levels were RE-RUN with 16 times the ions (rerun.py): every state unchanged; the
   basis of the boron preset holds. Phase 5ay with honest errors: model A also fits 1e14 at 8 / 30 (harm on no curve).
   Generic screen of 5af, 5ag, 5p, 5s, 5n, 5r, 5w, 5aj, 5am (screen_generic.py): errors 0.3-1.3 % typically, under 3 % for nine
   levels in ten; the phosphorus and arsenic phases (5n, 5r, 5am) have about 40 % of their logged deviations within that
   distance of a 10 % line: individual levels NOT re-run (their verdicts were already mixed). The subset estimate itself
   tends to come out low (0.62-1.45 of the true scatter): use two honest errors, or seeds, for anything close.
3. DONE through Fig. 4 (Phase 5bb): boron concentration at 1500 A (35 keV) / 2000 A (65 keV) against tilt 0-10 deg at rotations
   0 and 45, 1e13. 35 keV: on axis 1.2 times the map, beyond 4 deg 0.37-0.55 times. 65 keV: six of seven points within a factor
   1.5. Verdict by the fixed rule: mixed. At the nominal depth the fall with tilt is about twice too fast along rotation 45
   at both energies (along rotation 0 only at 35 keV), but a 10 % change of the depth (the paper's accuracy) removes it:
   the map cannot decide. Leans the same way as the Surrey wafers (Phase 5av): the question of boron below about 15 keV
   off axis stays OPEN.
   ALL FOUR planned comparisons are done: NEXT = close the validation phase (README settings page; see DECISIONS).
   For the closing page: the package's own error estimates (openimplant/tcad.py, openimplant/validation/compare.py) use
   the delete-one-group jackknife for moments, means and standard deviations (smooth statistics: not the case found
   erratic in Phase 5az), and for percentiles and the amorphous-layer depth of the KADM gate (order statistics / a
   crossing depth: the same kind of statistic as the level depths; NOT examined). The erratic level-depth errors live in the validation scripts
   (validation/phase5a/compare.py and the per-phase scripts), not in the package.
4. DONE for Fig. 1 (Phase 5ba): arsenic 15 / 50 / 180 keV, 1e14, tilt 0 / 2 / 10 at rotations 0 / 22 / 45. Verdict as fixed, preset
   arsenic_weak: 5 of 12 fitted, 1 undecided, 3 missed within 20 %, 3 missed. Read by energy: off axis at 50 and 180 keV it
   holds and reproduces the rotation effect; on axis there 9-20 % too shallow below 1e17, repaired by the optional channel
   stopping (within 8 %); at 15 keV nothing fits (15-23 % too deep at the top off axis; channel stopping worse there), but
   the 15 keV panel holds at most 75 % of the stated dose (maximum 2.4 times below the simulation): not a clean test.
   Default: up to 46 % too shallow. Figs. 3, 4 not digitised.
   The arsenic preset: the user's answer of 2026-11-16 STANDS (channel stopping stays an option, in no preset; do not ask
   again). New evidence for the record only: it repairs the on-axis tails at 50 and 180 keV, costs two off-axis curves a
   move from fitted to +8-9 % at 50 keV, and is worse than the preset off axis at 15 keV (and Phase 5ao found a cost at
   the top of low-dose profiles).
Notes for 2 and 3: the Gupta wafers were at -20 C: implant_si passes `temperature=` to the crystal setup (checked with a
small run: info['temperature_K'] = 253, vibration amplitude 0.0778 A), so run at 253 K; nothing else in implant_si depends on
temperature (search of crystal.py and crystal_kernel.py, Phase 5ay). The depth scale of that
paper is only good to 10 % (concentration to 50 %): fix a criterion that respects this before digitising.
For 3: Fig. 1 has six overlapping solid curves per panel with label arrows across them (hard to separate); Fig. 4 gives the
same information as contours of the boron concentration at 1500 A (35 keV) and 2000 A (65 keV) in tilt / rotation space:
consider comparing the simulated concentration at that depth against the contour values instead of digitising Fig. 1.
Lesson of 5ay: choose the ion number from the lowest level (dose / (ions x bin width) well below it) BEFORE the METRIC.
After these: close the validation phase (README settings page), as planned in DECISIONS above.

## VALIDATION PHASE CLOSED (2026-11-16)
Everything planned is done (Phases 5aw-5bb in the block above). README.md ("Recommended settings": state at the close),
SCORECARD.md ("What this adds up to") and VALIDATION.md ("Close of the validation phase") hold the result. pytest 86 passed (87 since Phase 5be).
THE USER'S ANSWER (2026-11-16): "pick what makes more sense". Chosen and DONE: the boron dose series (Phase 5bd): boron
15 keV on axis at 1e13 / 5e14 / 2e15 / 8e15 (Klein 1991 Fig. 3a): preset + default rule with 10 A oxide (inferred) fits three of
four (both new curves, 5e14 and 2e15); 8e15 is 9-13 % too shallow (fits bare); the weak rule is 8-27 % too deep at 2e15 / 8e15:
at 15 keV the default rule is far closer (consistent with his decision 2), though Posselt's 35 keV on-axis curve goes the
other way. The 1e13 and 8e15 curves are the data of Klein 1990 and Tian Fig. 9a again; the oxide is not stated. With the same freedom, the order that makes
sense next: d turned out to be ALREADY DONE (validation/pc_run/error_check_orderstat.log, the estimators the gates use: estimate / seed
scatter median 0.99, range 0.45-1.54; percentiles use an order-statistic error, not the jackknife); see the correction at the end of VALIDATION.md.
Phase 5be (DONE, chosen with the same freedom; the user also said "speed it up"): opt-in cone model of the beam divergence
(divergence_model='cone'; default unchanged, pytest 87, regression exact). Cone 0.5 deg against the Gaussian stand-in of
Phases 5ax-5bd: about 1 % apart at most on the ten Klein boron curves (no state changes), under 2 % on arsenic 180 keV at
tilt 0 and 2: adequate where tested (not tested: BF2, high-dose boron). The option is in the crystal functions,
engine.simulate and the crystal command line (summary.json records it); tcad.Implant / tcad.run do not take it.
Phase 5bf (DONE): command line `--seed A B`, `--prior-damage DIR --prior-rule continue|sum`, damage.npz; pytest 88.
Phase 5bg (DONE; the user chose it: "1."): damage profile against RBS amorphisation edges (Tian 1998): presets with the code's
criterion fit 2 of 7 edges (As, P at 5e14 off axis within 3 %); As 1e14 34 % too deep; BORON not reproducible: the dose model
caps boron damage at N_sat = 0.08 N = 40 % of the criterion; RBS at 8e15 reads 85-90 % raw, 48-67 % above its background tail
(treatment of the background not stated): too low in sign, size open; KADM (single runs) gives 100 % and deeper edges.
For decision 3 (numbers only, do not re-ask): below 0.20 N every As / P edge gets worse; 0.4 N would help As at 1e14; for
boron the limit is N_sat (a published MCIMPL value), not the criterion.
LESSON: never chain a run after a patch step in one command: the patch failed and the run started before the commit.
Phase 5bh (DONE; the user said "Start"): wafer orientations other than (100): `wafer=`, `flat=` (flat REQUIRED: R4), lattice
rotated in the kernel; default unchanged (pytest 91, all gates, four cached runs). Sign of flat: twist 0 tilts towards flat x normal. Equivalence with the default path and the
(111) emulation holds; the fixed check against the (110) emulation FAILED (mean -2.1 %): diagnosed: the emulation loses
4 % of the ions through its wrong (100) face (with them removed: within 0.2 %). So the emulated Phases 5ac, 5ah are biased
deep by up to about 2 % in mean / median: NOT re-run. Natural follow-up (not started): re-run Phase 5ah (Herzog (110) panels)
and 5ac with the real option and the dose model; the flat of those wafers is not stated (two choices to run).
Phase 5bi (DONE): Phases 5ac and 5ah re-run with the real wafer option: 54 rows, none changes between fits and not fits; the
verdicts stand. Boron along [111]: edges -5.6 to +3.2 % with the preset (0.1-2.7 points shallower than the emulation, because
Phase 5ac measured depth as x / cos 54.7 deg, not by projection: shown at 17 keV). Phosphorus on (110): mostly under 2
points, up to 10 at single shoulder levels (not separated from noise).
Phase 5bj (DONE): Cai's <110> boron figure on a real (110) wafer: THE EXCESS STAYS (preset +32 to +56 %; the emulation's numbers
within 0.1-3.4 points; times cos 45: -7 to +10 %). SETTLED AS FAR AS IT CAN BE by Phase 5bk (below): the independent <110>
data fit the preset, so the excess is a disagreement with Cai's Fig. 2 alone.
The wafer option's follow-ups are finished. What is left needs data, papers or the user's decisions (list in "VALIDATION
PHASE CLOSED" below and in SCORECARD "What this adds up to"); ask him before starting anything larger.
SECOND BATCH OF PAPERS (2026-11-16, after the stop): six files supplied by the user, read and filed (refs/IEEE_PAPERS_NOTES.md,
last section; SOURCES.md). The one that matters: Hobler et al., J. Appl. Phys. 77, 3697 (1995): boron 20 keV on REAL (110)
wafers along [110], and [100], (111), [211], 1e13-1e16: the independent <110> data this project was blocked on, and the
conditions the boron damage numbers were fitted for. NOT digitised, nothing run. Natural next phase IF HE SAYS SO:
digitise its Figs. 3-7 and run them with the wafer option (oxide 10 A / 15 A are the authors' fitted values); a fourth
published boron stopping set (q 0.12, y 0.16 eV^-0.12, f 0.6; checked on the page) could be added as an opt-in table. The
IMSIL manual (sent again by him; chapter 3 now read in full) says IMSIL has TWO boron damage sets: default f_rec 0.3 with no
saturation, and the 1995 values (1/8, 4e21) "if the dose dependence of [110] channeling is investigated". PROVENANCE
QUESTION PUT TO HIM (the six files carried a download-site tag): HE ANSWERED YES, they count as sources (2026-11-16). Since used: Yang 1996 Fig. 7 (not
digitisable, Phase 5bm), Tian 2004 Table 2 (Phase 5bn). Still unused: a published BF2 model with both atoms followed
(Tian 2004: bears on his open decision "BF2 model B").
Phase 5bk (DONE, at the user's word): Hobler 1995 Figs. 3-7 digitised and run on real wafers. LOW DOSE: the preset fits the
independent data in all four directions ([110] +1.2 / -3.4 %): the <110> excess is NOT confirmed; it is a disagreement
with Cai's Fig. 2 only (cause unknown). 1e14: within 8.5 %. 1e15 / 1e16 on axis: NOT fitted with the default rule
(channeled part 2.4-3 times too small); dechanneling='interstitial' (f_rec 1/8, N_sat 4e21) fits 16 of 17 level depths, the weak rule 7 of 8 on two curves (the
channeled share is then 1.2-1.7 times too large); Klein's 15 keV series (Phase 5bd) is mildly shallow with the default and
8-27 % too deep with the weak rule: one rule does not fit both sets. Nothing adopted. Lessons: check every digitised curve on a
close-up, not on a contact sheet (one curve had followed a dotted histogram; corrected openly after the result).
Phases 5bl, 5bm, 5bn (DONE; the user said "start everything that's recommended without stopping"): 5bl: NO single
de-channeling strength fits both Klein 1991 (at most 4e22) and Hobler 1995 (at least 7e22; the weak rule comes closest);
the paper's mechanism is 8-29 % too deep for Klein: so a "high-dose boron preset" would be a fit to ONE data set
(tell him; recommendation: do not add it). 5bm: Yang 1996 Fig. 7 (arsenic on axis, high dose) cannot be digitised: no
comparison. 5bn: BF2 layers at 5-20 keV: 1 of 3 new points fitted (20 keV 1e15); at 5e14 the simulated damage lies at the
amorphisation threshold, so the thickness depends strongly on the threshold. pytest 91 passed. Nothing adopted. NEXT: nothing recommended is left that needs no decision or
paper; ask him (decisions: BF2 model B; amorphisation criterion; papers: MISSING.md).
DECIDED BY THE USER 2026-11-17 ("Do as recommended"): (b) the high-dose boron rule STAYS AS IT IS: no new preset, default
rho_dechannel unchanged (reason: Phase 5bl, a preset would be a fit to one data set). Do not raise it again without new data.
(a) ALSO DECIDED 2026-11-17 ("Skip it"): the stopping set of Hobler et al. 1995 is NOT added as a table. Both questions closed.
ALSO 2026-11-17 ("Let's leave as it is now"): decision 3 (amorphisation criterion stays 0.2 N_Si) and BF2 model B (not built)
are LEFT AS THEY ARE for now. Not urgent; do not re-ask unless new data or a new need comes up. NOTHING is waiting on him.
NEW INSTRUCTION 2026-11-17: "Let's move to phase 6 and 7." Phase 6 of the original plan = (6a) rare-event enhancement /
trajectory splitting, (6b) 2-D / 3-D structures; Phase 7 = user interface. 6a DONE (branch phase6a-splitting; source:
Yang, Lim, Morris, Tasch, NIM B 102, 242 (1995), read in full 2026-11-17; validation/phase6a/METRIC.md): opt-in
implant_si(split_depths=, split_factor=), SplitImplantResult (weighted, FIN refused); default bit for bit;
gate: unbiased (25 quantities, |z| <= 2.5; first run failed formally on a 0 / 0, VALIDATION.md), damage and threads
PASS; GAIN (corrected in an addition; the first "3-30x" is withdrawn): costs 2-3.5x time, a loss for 99 % of the profile,
1.3-3x at the 0.1 % share, 4-17x at 1e-4, 10-37x at 3e-5: useful for the very deep tail only. pytest 101. Sideways
positions tested. Not done: command line, tcad, kadm; Schmidt's adaptive rule (FZR-212, read) not built. 6b and 7 need his
scope answers first (which structure / which engine; what kind of interface): asked, build nothing of them before he answers.
ANSWERED 2026-11-17 ("Ok do as you recommend"): Phase 6b = a mask edge on a flat wafer in 2-D (not full shapes);
Phase 7 = a local page in his browser (fill in the implant, run, see the profile). 6b DONE (branch phase6b-mask-edge;
validation/phase6b/METRIC.md): new module openimplant/mask2d.py, mask_edge(...) = 2-D map at a mask edge from the ion list
of a finished run (sum of point responses, ideal mask; Hobler and Poetzl 1991), no existing module changed, pytest 110.
Gate: identities exact, known answer, directions PASS; SRIM cross-check PASS only under a 40-ion rule added after a formal
FAIL on an empty bin (three logs kept, VALIDATION.md). Code against code (Hobler-Poetzl Figs. 2, 3, 4, 6, B 5 keV): 1-D
depth of the outermost contour within 1-2 nm, sideways reach about 30 % shorter to 7 % longer than theirs depending on bin size (mostly shorter, +- 10-20 nm), their three trends reproduced.
No measured 2-D profile exists for an ideal mask. Not done: full shapes (trenches), real masks, 2-D damage, command line.
Phase 7 DONE (branch phase7-browser-page; validation/phase7/METRIC.md fixed before the first run): openimplant/webui.py,
`python -m openimplant ui`, start_openimplant.bat. Standard library, 127.0.0.1, token + Host check, no shell; starts the
crystal command as a process and draws its profile.csv; refusals shown as they are; runs kept in ui_runs/. Command line
byte-identical before / after; page run = terminal run; pytest 117. Found and corrected: negative values refused; a run outliving the server (now a Windows job object, stop_server.ps1); run name ".." accepted; a broken
string in the page's script. Not in the page: amorphous runs, 2-D map, splitting, KADM, tcad; no progress bar. Not
verified: the .bat by double-click (ask him to try it), other browsers.
THE USER 2026-11-17, following remotely (he cannot open the page on the PC from there): "I am controlling remotely. So cannot
open up. Keep working on something else". Read as: go on with work that needs no decision of his. DONE since: Phase 7b
(branch phase7b-mask-edge-cli; validation/phase7b/METRIC.md): `crystal --save-ions` (ions.npz, off by default), sub-command
`mask-edge RUN_DIR --opening=A,B --edge-angle D --mask-thickness T --lateral=LO,HI,STEP --depth=LO,HI,STEP`, and the map in
the page (box "Keep the ion positions", card "Two-dimensional map at a mask edge"). No physics added; default command line
unchanged; command = Python bit for bit; pytest 128. start_openimplant.bat was started from a command prompt (works); the
double-click is still for him to try. Candidates left that need no decision: amorphous (TRIM.IN) runs in the page; a
progress display; Schmidt's adaptive splitting rule; packaging. Full 2-D shapes: he chose against them for now.
THE USER 2026-11-17 (after Phase 7b): "Let's make [sure] we update continue md as we go. Do whatever is recommended by you".
So: update THIS FILE after every commit of a phase, not only at its end; and take the recommended candidate without asking.
DONE: Phase 7c (branch phase7c-amorphous-page; validation/phase7c/METRIC.md): command `amorphous ION KEV DOSE --substrate M
[--layer M,A ...]` = a thin wrapper around tcad.run (openimplant/cli_amorphous.py; no new physics; command = Python exactly;
`run` and `crystal` unchanged), and amorphous runs in the page (choice Target; both kinds drawn in one chart). pytest 141.
FINDING to remember: validation/cases.py targets use lattice binding 3 eV for all atoms and surface binding 0 for oxygen
(lunasrim.api's values; the engine turns 0 into 4 eV), SRIM's example file has Si 2 / O 2: no effect on ion profiles; one test
case: 2.4 % on full-cascade vacancies, 45 % on sputtering (MISSING.md; VALIDATION.md has a correction after review). NOT changed:
changing it alters Gate 1 / Phase 2 numbers, so it is HIS decision; put to him in the report of 2026-11-17 with the recommendation to leave them.
DECIDED by the user 2026-11-17: "Do as recommended" = the binding energies STAY as they are (MISSING.md entry stays open: the
per-element table is not held; sputtering yields from the amorphous command are not to be used).
DONE: Phase 7d (branch phase7d-progress; validation/phase7d/METRIC.md committed first): progress of a run in the page
(crystal: dose step k of N and an estimate of the time left; amorphous: the stage only). Design: named argument progress=None in
crystal.implant_si and tcad.run; the page's server sets the environment variable OPENIMPLANT_PROGRESS; command line unchanged.
Saved 'before' outputs are in the session's scratch folder (lost with it: re-make them on 3ee1ead if needed).
BUILT AND TESTED (commit 'Phase 7d: progress of a run'): openimplant/progress.py, the two arguments, the server's `progress` key, the bar
in the page; unchanged.log ALL IDENTICAL, Gate 2 output identical, pytest 152. Seen in a browser during a crystal and an amorphous run (two screenshots); documents written; the estimate measured on one run
(1-4 % too short; validation/phase7d/estimate_check.log).
THE USER 2026-11-17 (after the report of Phase 7d): "Ok". DONE: Phase 7e (branch phase7e-trimin-page; validation/phase7e/METRIC.md
committed first): a TRIM.IN file run from the page (third choice under Target; webui.py only; the dose is asked for the chart only).
BUILT AND TESTED (commit 'Phase 7e: a TRIM.IN file run from the page'): webui.py only (trimin_request, trimin_curve, _kind, _no_nan; third
choice under Target; trimin_window); test_phase7e_page.py (14); pytest 166. Seen in a browser (alone, over an amorphous run, after a reload; the
pane was only 335 pixels wide, so the agreement is also in numbers: validation/phase7e/overlay_check.log); documents written.
THE USER 2026-11-17 (after Phase 7e, asked which of the two candidates): "Packaging"; then, to the options A install script, B pip
package, C standalone Windows program: "can i have both" = A and B now (Phase 8a), C after it (Phase 8b). NOT answered by him: who it
is for; a licence for his code. So: instructions for someone who never used Python; no licence file; NOTHING published (no PyPI, no
GitHub release; zip and wheel stay in dist/ on this PC).
DONE: Phase 8a (branch phase8a-packaging; validation/phase8a/METRIC.md committed first; outputs.py + same.py compare a
copy of the program against outputs saved from master ccd0c9a in the session's scratch folder: re-make them there if lost).
RESULT of 8a: zip (install_openimplant.bat) and wheel, each installed into a fresh folder, give byte-identical outputs to the
repository on this PC; pytest 172; data tables now in openimplant/data/silicon_density. FINDING: lunasrim from PyPI differs from
third_party/LunaSRIM-main in 3 files of its own web page (not used; MISSING.md). To rebuild: python tools/make_zip.py --wheel.
NEXT: Phase 8b, the standalone Windows program (PyInstaller or similar, in a SEPARATE environment, never the project's .venv):
FIRST a short trial (does a frozen program compile the numba kernels and finish a crystal run, on a first and a second start?);
if it does not, tell him instead of pushing on. It will contain SRIM's data files: its README must carry the non-commercial
terms; build locally only. STILL HIS: who it is for; a licence; any publishing.
8a is merged and pushed (master 7e69862 + this note); the zip and INSTALL.txt were handed to him in the chat (not published).
ASKED HIM 2026-11-17 before starting 8b (it needs a download, which is his to allow): (1, recommended) a PORTABLE FOLDER = python.org's
official 'Windows embeddable package' python-3.13.17-embed-amd64.zip + the pinned packages + the program + a start .bat: real Python,
so 'same numbers' can be proven as in 8a and numba's compile cache works; or (2) PyInstaller (pip install pyinstaller): one .exe folder,
but numba's cache needs the .py files on disk and may not work frozen (not tried).
HIS ANSWER 2026-11-17: "Yes, portable folder". DONE: Phase 8b (branch phase8b-portable; validation/phase8b/METRIC.md committed
first). The embeddable zip was downloaded once (sha256 = python.org's; in METRIC.md) into the session's scratch folder: if it is
lost, that same file may be fetched again (his yes covers this one file), nothing else.
RESULT of 8b: dist/OpenImplant2-portable.zip (108 MB) gives the repository's outputs byte for byte on this PC, also moved and with
the PC's Python hidden. FINDING: numba needs Microsoft's Visual C++ Redistributable (msvcp140.dll is not in the folder): a
requirement of ALL install ways; both .bat files check it. Never tried on another PC. PACKAGING IS DONE in the scope he asked for.
STILL HIS: who it is for; a licence; any publishing.
THE USER 2026-11-17: tried the portable zip on a second PC: "it works on that PC" (his words; nothing more known). Asked him for
the lines of the self-check from that PC and what it has installed; not needed to go on. All deliverables and the test steps are in
dist/ (TRY_ON_SECOND_PC.txt; not in git). PACKAGING IS DONE. Nothing is waiting on him.
THE USER 2026-11-17, asked whether to start Schmidt's splitting rule: "Yes, start it". DONE: Phase 9a (branch
phase9a-adaptive-splitting; validation/phase9a/METRIC.md committed first): implant_si(split_adaptive=N), Schmidt's criterion
(FZR-212 pp. 26-29, read) on depth slabs, frozen per dose step; needs ONE kernel addition (path-length tally behind a switch), so
the self-check and the regression of the default path come first. The zips in dist/ are from before this phase.
BUILT (commit 'Phase 9a: the build'): kernel tally behind a switch (regress.out: every earlier gate and four cached runs unchanged,
old splitting bit for bit), openimplant/splitting.py (the rule, pure), implant_si(split_adaptive=N), test_phase9a.py; pytest 177.
GATE: unbiased PASS (25 quantities, largest |z| 2.31), damage and path length PASS, threads PASS. A number outside the criteria
(total path length, t = -3.31 over 8 seeds) was followed up over 64 seeds: chance (t = -1.24). GAIN at N = 10: about 1-4 against
unsplit (median 1.7), mostly NOT better than hand-chosen fixed depths (median 0.8); its use is that only N is given. Not the rule as published (per cell).
THE USER 2026-11-17, after the report of Phase 9a: "Stop here". So: STOPPED. In a new session do NOT start work on your own: ask him
what he wants. Everything is merged and pushed (master = origin/master); nothing is running; nothing is waiting on him.
THE LIST OF CANDIDATES THAT NEED NO DECISION IS NOW EMPTY. In a new session: ask him what he wants. Open on his side: licence and
audience; the self-check lines from the second PC; the full Schmidt paper (Comp. Mat. Sci., not held) if he wants the rule per cell.
Candidate left after packaging that needs no decision: Schmidt's adaptive splitting rule (larger, own gate). Not looked at for the new page parts: dark colours, phone width.
PHASES 6 AND 7 OF THE ORIGINAL PLAN ARE DONE in the scope he chose. Nothing is waiting on him. In a new session: his last
word (above) was to keep working, so take the next candidate of the list above that needs no decision of his, one
short phase at a time; anything that is his to decide (defaults, presets, sources, scope such as full 2-D shapes): ask.
EARLIER: the user said "stop here" (2026-11-16, after Phase 5bj); that stop was lifted for Phase 5bk only. In a new session: do not start
work on your own; ask him what he wants. Nothing is waiting on him (see above); earlier text: decision 3
(amorphisation criterion), BF2 model B.
NEXT, in the order that makes sense: (i) DONE (Phase 5bf); (ii) Yang
Figs. 3, 4 and Gupta Figs. 1, 2 only if a question needs them; (iii) a (111) / (110) wafer option is a larger piece: ask
him before starting it. Keep phases short.
The candidates as put to him:
 a. speed / usability: speeds are measured for both engines (BENCHMARKS.md). BUILT SINCE: the cone model of the beam
    divergence (Phase 5be), command-line seed and sequences (5bf), the (111) / (110) wafer option (5bh). Not built: packaging;
 b. the open physics items, each blocked on data or papers: arsenic on axis and at 15 keV; boron below 15 keV off axis;
    boron along <110> (Hobler, J. Appl. Phys. 77, 3697 (1995) or the NASECODE VII paper); KADM for boron (Tian's thesis:
    the user could not find it, do not ask again);
 c. data held and not compared: (Klein 1991 Fig. 3(a): DONE, Phase 5bd; its Fig. 3(b), 35 keV at 7 / 30, has four chains on
    top of each other); Klein, Park, Tasch, APL 57, 2701 (1990), Figs. 1-3 (check against Cai's Figs. 1, 3); Di Li ch. 3
    (boron 3 keV, BF2 5 keV); Gupta Figs. 1, 2; Yang Figs. 3, 4; four unread papers (two-dimensional and dual-Pearson models:
    outside what the code does); the rest of the two dissertations;
 d. (ALREADY DONE earlier, see above) the error estimates of the package: the KADM amorphous-layer depth and the
    percentiles used by the Phase 3-4 crystal gates (order statistics with the same 20-group jackknife).
His two open decisions (not urgent, do not block): decision 3 (amorphisation criterion) and BF2 model B.

## How to resume
Open a new session in `C:\work\claude code handoff\OpenImplant2-handoff\OpenImplant2` and say:
"read CONTINUE.md and continue". Do not resume the old conversation (it is very long).
Environment: `.venv` (Python 3.13; numpy, numba, scipy, lunasrim, pytest, pypdfium2, pillow).
Run things with `.venv/Scripts/python.exe` from the repository root (this PC: Windows, Ryzen 7 7700).

## Git
- GitHub (private): sulaiman1595/OpenImplant2. `master` = through Phase 5bj, pushed with its phase
  branches (latest: `phase5bj-cai-110`). Start the next phase on a new branch from master.
- Standing instructions from the user (2026-11-15): work fully autonomously, phase after phase,
  without asking "go" / "start X?"; at the end of each phase fast-forward master, push master and the
  phase branch, UPDATE THIS FILE, then go on. Decisions that are his (new defaults, presets, sources
  he must supply) are recorded in the block above and NOT made for him.

## State of work (short; details in STATUS.md / VALIDATION.md)
- Amorphous targets: same physics as SRIM-2013, proven statistically (Phase 1); against a measured
  profile (As 180 keV into amorphous Si, Cai Fig. 7, Phase 5aa): range +4.9 %, straggling -4.2 %,
  the profile sits about 60 A deeper around the maximum (one curve; SIMS depth origin unstated).
- Boron through screen oxides (Park 1991, 80 keV, 1e14, 0-40 nm thermal oxide, 0/0 and 7/30; Phase 5af):
  with the preset all eight curves within 5.6 %: the one complete pass on data with a STATED surface
  layer; srim fits one of eight.
  At 35 keV (Phase 5ag): bare 0/0 within 5 %, through 40 nm within 3-9 %, bare 7/30 11-18 % too shallow
  low in the tail (no pass; ranges because two figures of the paper label two curves in opposite
  ways). Amorphous engine against preamorphised Si at 35 keV: +1 %, -7 %.
- Boron in crystalline Si: preset='boron_imsil' (the user's choice) fits low-dose profiles within
  about 10 % at 15-150 keV on and off axis (Cai, Hobler 1990, Tian), and at 5 keV if the oxide was
  16 A (Phase 5x); slightly shallow at 15-17 keV (-6 to -14 %). High dose: the statistical dose model
  with the preset is within 2-5 % RMS on the Tian curves (Phase 5s, 400 dose steps). SINCE PHASE 5bk: the independent <110>
  data of Hobler 1995 (20 keV, real (110) wafer) fit the preset within 3.4 %; what follows is about Cai's Fig. 2 only: <110> is
  30-66 % too deep against Cai Fig. 2 with ALL THREE published boron sets (preset and the two
  Hobler-Poetzl 1991 sets, which were calibrated on <110> data; Phase 5ab), so it is not the
  choice among these sets (blocked on independent <110> boron data: Hobler et al., NASECODE VII
  Proc., 85 (1991), or Hobler, J. Appl. Phys. 77, 3697 (1995)); the 17 keV shortfall is also the same for all three. Along <111> (Hobler 1990 Fig. 5,
  emulated (111) wafer, Phase 5ac) the preset fits within 5 % at 17-150 keV (two edge levels; same
  source as the <100> edges). The <110> excess against Cai's Fig. 2 is ONE FACTOR sqrt 2: with depth
  normal to a (100) surface (as if (100) wafers had been tilted 45 deg) the same runs are within
  about 10 %; the caption says zero tilt, i.e. (110) wafers: a coincidence or a geometry not as
  captioned (MISSING.md, Phase 5ac; Klein-Park-Tasch 1990 may say). The 17 keV shortfall does not
  appear along <111>. Tilt series near <111> at 150 keV (Phase 5ad): the channeling peak fades with
  the tilt as measured (within 0.1 decade up to 0.8 deg; the miss at 1.2 deg is mostly the 3 % range
  deficit). KADM is
  7-13 % too shallow for boron (blocked on Tian's thesis; the user could not find it: do not ask again).
- Phosphorus: the IMSIL stopping set (in hobler_table='imsil', OFF by default) gets channelled ranges
  right at 25 keV (Herzog) and passes the four no-damage curves of Posselt 2003 at 140 keV with a
  15 A oxide. The default de-channeling rule is 15-33 % too shallow near axis at 6e13-5e15; the rule
  five times weaker (rho_dechannel = 2 N_Si, or the interstitial mode with vacant sites removed,
  which is the same thing in effect) is within about 10-13 % with a thin oxide. See decision 1.
- Arsenic: no channel stopping (none of the eight table readings fits Cai's on-axis curves at 5-180
  keV; srim fits off axis at 5, 15, 100 keV; on axis at absolute levels it is too shallow at 5 and 15 keV
  (-4 to -26 %), about right at 50 keV (+13 to -5 %) and too deep at 180 keV (+14 to +18 %); Phases
  5x, 5aa). The default dose model over-de-channels arsenic already at 1e13 (Phase 5x).
- Dose model numerics: default n_batches = 400 since 2026-11-15 (the user's decision; 50 was too few
  near axis at high dose). Scripts of phases up to 5p are pinned to 50 so their logs reproduce.
- Options added this round, all OFF by default: implant_si(rho_dechannel=...), implant_si(
  dechanneling='interstitial', vacancy_sites='keep'|'remove') (kernel dmode 1), implant_si(
  amorphous_density=...) (criterion of amorphous_layers(), separate from the rule), hobler_table=
  'hobler1991' / 'hobler1991_const' (two more boron sets; equivalent to the preset, Phase 5ab).
- Amorphous layers (Phase 5y): the dose model's layer thickness is within 10 % of the stated values
  (P 140 keV 5e15: 280 nm; As 50 keV 5e14: 650 A), but that test is insensitive to the criterion
  (0.1-0.3 of the atom density all pass); near threshold (As 1e14 and below) the default criterion
  (0.2) amorphises too early against Tian's RBS edges, 0.4 would match them; boron never reaches the
  criterion in this model (max 0.08 N_Si at 8e15) although Tian reports amorphisation near 7e15.
- Arsenic amorphous thickness against Tian's measured points (Phase 5z, data/tian1998/
  fig3_thickness_points.csv): code criterion (0.2 N_Si) 11-17 % too thick against RBS at 5e14-8e15
  and 65 % at 1e14; 0.4 fits 5 of 6 RBS points; RBS and reflectometry disagree with each other.
  Criterion and f_rec are one knob in the dose model (0.4 at f_rec 2.1 = 0.2 at f_rec 0.92).
- 'tian1997' damage model: worse than the default with 50 or 400 steps (Phases 5e, 5t). Not adopted.
- Implant sequences: implant_si(..., prior_damage=earlier_result, prior_rule='continue' or 'sum')
  (Phase 5ak; same depth and oxide in both calls; give the second call another seed). No preset, no
  default, no command-line form.
- Command line for the crystal engine: `python -m openimplant crystal ION KEV DOSE --depth A ...`
  (summary.json, profile.csv, damage.csv); README.md has examples. pytest: 91 (since Phase 5bh).
- Speed on this PC (BENCHMARKS.md): amorphous engine x520-x804 lunasrim on 16 threads (2026-11-14);
  crystal engine 5,800-34,000 ions/s on 16 threads (benchmarks/bench_crystal.py, 2026-11-15).

## Next steps (HISTORY: this list was worked through; the validation phase is CLOSED, see "VALIDATION PHASE CLOSED" above)
0. Arsenic: (a) DONE in Phase 5am (the Phase 5al reading is not confirmed by Cai's curves; default
   rule too strong on both data sets at every oxide tried; weak rule fits Cai's 180 keV curve at
   10 A but not the 50 keV one at 5-16 A).
   (b) DONE in Phase 5ao: the figures alone are incomplete (no q, no reference energy), but the set is
   printed in Bohmayr's dissertation (TU Wien 1995, Table 2.5): As 1.00, 0.40, q = 0, 0.30; now in the
   'imsil' table (opt-in). Result: tail repaired, top of the low-dose profiles 11-13 % shallow.
   Left: the question to the user above; then close the validation phase (README settings page).
   Lesson: the TU Wien dissertations (iue.tuwien.ac.at/phd/...) print tables as IMAGES; text search
   misses them. Open the img*.gif of a table in the browser. Other theses there may hold more.
0c. DONE in Phase 5ap: Bohmayr's seven SIMS profiles (10 nm oxide stated) digitised and compared: the
   three presets hold (boron fits, arsenic 50 keV fits, phosphorus one level of six out); default too
   shallow; As 30 keV at 30 deg tilt 10-14 % too shallow with every setting: investigated, the amorphous
   engine shows the same and a 7 deg run matches, but the dissertation's own simulation at 30 deg is within
   3-6 % of the SIMS: OPEN (figure geometry / simulator difference at 30 keV through thick oxide / SIMS
   depth); not specific to the crystal model. Needs another large-tilt or thick-oxide arsenic profile.
   Search of 2026-11-16: none open for arsenic; the Surrey thesis of G. Claudio (2004, open) has boron and
   antimony SIMS against tilt angle (not read: the user was asked whether to fetch the PDF); the MRS paper
   on arsenic against tilt and rotation is paywalled. README carries the large-tilt limit.
   Phase 5aq (the user allowed the download): Claudio's tables of R_p against tilt (Sb 70 keV, B 10 keV,
   amorphised Si): verdict MIXED (antimony within 2-5 % at 15-45 deg; boron 5-8 % off at 30, 45 deg, the
   measured profiles shallower). Antimony shows the measured range follows cos(tilt). The As 30 keV
   question stays OPEN (no arsenic, no thick oxide in that data). NEXT SOURCE TO GET: Antony and Keenan,
   J. Vac. Sci. Technol. A 13, 1321 (1995) (arsenic against tilt, SIMS against TRIM; cited in the thesis as
   finding TRIM too shallow). Phase 5at used the thesis's junction depths (depth at 1e18): amorphised wafers within 7 % at 0-60 deg; boron in
   (100) Si: on axis -2 %, 45 / 60 deg within 7 % (not along <110>), 15 / 30 deg 11-31 % too shallow even without
   damage; the thesis's own simulator (SSUPREM4) matches the measurement there, so it leans towards too little
   channeling in THIS code at intermediate tilts for 10 keV boron. Diagnosed in Phase 5av (45 runs, one change
   each): no option closes the gap (119-164 nm against 177). BUT at equal concentration per dose Bohmayr's 10 keV
   profile at 7 deg (128 nm; matched within 6 %) disagrees with Claudio's 15-30 deg wafers by the size of the gap:
   two measurements at odds, not a shown weakness of the code. Needs Claudio's implant geometry or a third
   measurement. Left in the
   thesis: the profile figures (not digitised), antimony in crystalline Si (no damage numbers). Left from that
   dissertation: the amorphisation chapter (energy-density criterion, Maszara's data; decision 3),
   not read in full; BF2 40 keV (needs molecular ions in the crystal engine).
0d. BF2 (Phase 5ar, the user's choice: model A only, option not preset): DONE. implant_si('BF2', ..., bf2_damage=
   'bohmayr'). Fits Tian's 5e14 and 2e15 curves (needed there), too strong on Bohmayr's 5e13 curve, Tian 1e13
   fits with nothing (oxide). Open for the user: build model B (fluorine followed)?
   Phase 5as: BF2 amorphous layers with model A and the default criterion are too thin (25-49 % at 5e14; 2 of 11
   points fitted, 4 but for 0.2 nm of rounding); with the criterion 0.1 N_Si 9 of 11 fit (addition). So it is
   mostly the amount of damage against the threshold; only the 15 keV points (21 % thin) may speak for model B.
   For decision 3: arsenic wanted about 0.4, BF2 about 0.1: no single criterion serves both.
1. (FZR-448 done: Phase 5aj.) Next: 1b or 4; or, new, see 3.
1b. Park et al. 1991: Fig. 1 is left (15-80 keV at 7/30, bare against 22.5 nm oxide: crowded, noisy).
   Open from Phase 5ag: the bare 7/30 profile at 35 keV is 11-18 % too shallow with the preset two
   decades below its maximum; the range comes from Figs. 6 and 8 of the paper labelling the same two
   curves in opposite ways (MISSING.md; J. Electrochem. Soc. 138, 2107 (1991) would settle it).
2. Herzog et al. 1995 panels b, e, f: lowest dose DONE (Phase 5ah: b fits with 10 A oxide; {111} plane
   and [211]: shape right, shoulder concentration within about +-50 %; no fit by the 10 % rule). Left: the mid and high doses of b, e, f; rows with beam divergence. Phase 5ah also showed
   that the Phase 5n fit of panel a (tilt 7) is for twist 0; Phase 5ai: twist 22.5 and 45 are 18-32 % too
   shallow at the lowest dose, and the dose-dependence conclusion holds at all three twists.
   DATA WARNING: data/herzog1995/*_sims_lowdose.csv lack the maxima and hold a few stray points near
   the surface (tick marks): good for level depths behind the maximum only. A wrong "30 % dose
   deficit" came from integrating them (Phase 5ah, withdrawn in 5ai). Before integrating or using
   the top of any digitised curve, look at the overlay near the maximum. Panel d and the higher
   doses of b, e, f were not checked for this.
   For a (110) or (111) wafer emulated on the (100) crystal: oxide AND dose passed to implant_si are
   multiplied by cos(tilt in this code) / cos(wafer tilt); depth = projection on the wafer normal
   (validation/phase5ah/supplement.py).
3. FZR-448 single implants DONE (Phase 5aj; data/posselt2005, read exactly from vector figures).
   Open from it: (i) arsenic's maximum channeled range is too short with srim stopping (profiles end
   near 450 nm, SIMS beyond 500 nm): needs an arsenic channel stopping, none held; (ii) the report's
   implant SEQUENCES: DONE in Phase 5ak (option implant_si(prior_damage, prior_rule), OFF by default,
   NOT adopted as anything; weak rule reproduces 5 of 6 curves, default 0; 'continue' and 'sum' not
   told apart); (iii) an intermediate boron rule strength (between default and weak) was
   not run: it would be a fit to one curve, so only with Tian Fig. 10(b) (Phase 5ae) as a check.
   TIP: look for vector figures first (validation/phase5aj/paths.py lists the paths of a PDF page):
   exact points, no digitising.
4. Low-energy shallowness of boron at 15-17 keV on <100> (-6 to -14 %): the same with three parameter
   sets, absent along <111> (Phases 5ab, 5ac); no idea beyond the unstated oxide.
5. Low value / blocked: Tian boron RBS panel 9(b); Tian P curves fig5a (peak not digitised); BF2
   (needs molecular ions in the crystal engine); Qin 2016 high-dose data.

## Blocked on sources (do not ask again for those marked *)
A web search on 2026-11-16 found no open copy of any paper below (abstract pages only); list of what
was looked for: MISSING.md, "Web search of 2026-11-16". Most wanted now: Antony and Keenan, J. Vac. Sci. Technol. A 13, 1321 (1995) (arsenic
against tilt angle, SIMS against TRIM; Phase 5aq); for arsenic also Simionescu et
al., NIM B 100, 483 (1995) (its stopping set was found in Bohmayr's dissertation, Phase 5ao; the paper
would add the conditions of the fit and the damage settings); Hobler and Poetzl, MRS Proc. 279, 165 (1993); Yang et al., IEEE Trans.
Semicond. Manuf. 9, 49 (1996).
- Hobler, J. Appl. Phys. 77, 3697 (1995): <110> data, IMSIL damage details (asked 2026-11-16).
- G. Hobler et al., NASECODE VII Proc., p. 85 (1991): the <100> / <110> boron channeling experiments
  (17, 150 keV) behind the Hobler-Poetzl 1991 parameters.
- Simionescu et al., NIM B 100, 483 and B 106, 47 (1995): the arsenic stopping set is now held from Bohmayr's
  dissertation (Phase 5ao); the papers would add the conditions of the fit and the damage settings.
- * S. Tian's Ph.D. thesis (UT Austin 1997), Tian et al. IEDM 1996, Klein et al. TED 39, 1614 (1992):
  the KADM quench step. The user looked and could not find them.
- Park, Klein, Tasch, Ziegler, J. Electrochem. Soc. 138, 2107 (1991): the journal version of the
  screen-oxide work; would settle the Fig. 6 / Fig. 8 labelling (Phase 5ag).
- Klein, Park, Tasch, IEDM 1990, 745 / Appl. Phys. Lett. 57, 2701 (1990) (page 1 only held): would
  say how the UT Austin <110> boron samples were oriented (the sqrt 2 question of Phase 5ac); if it
  arrives complete, read it for that first.

## Working rules that matter here (full list in CLAUDE.md)
- Nothing made up: unstated values become required inputs or stay missing. New physics OFF by default;
  default results must stay bit for bit (re-run the affected gate and compare with validation/pc_run;
  EXCEPT gate4: its reference since the 400-step default is validation/phase5s/gate4_default400.log).
- Fix the metric (METRIC.md) and commit it before comparing; report "no decision" when the rule says
  so; additions made after a result is seen are labelled as such. Count ions per candidate; near a
  channel above 1e14 check 400 against 800 dose steps (n_ions must be a multiple of n_batches).
- A digitised curve: check that every level used has digitised points close by (Phase 5w lesson).
- Python on Windows: write files with `newline='\n'`; the repo stores bytes exactly (`* -text`).
  In shell heredocs a backslash-n inside Python strings gets expanded: write scripts with the Write
  tool or use chr(92).
- Gates that write into validation/phase1/gate1 or validation/phase4/kadm_series.npz overwrite the
  cloud versions: move the new output elsewhere and restore the original with `git checkout -- <path>`.
- Stage files by path: the untracked PDFs in refs/ stay out of git.
- The user is not a programmer by trade here: report results in plain words, tables for numbers.
