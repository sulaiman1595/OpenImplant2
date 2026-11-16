# CONTINUE - where the work stands (read this first in a new session)

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next. SCORECARD.md is the
one-page table of what fits what (for the user): keep it in step with VALIDATION.md.

Last updated: 2026-11-15 (local date; git commit dates are the reference), after Phase 5am (2026-11-16).

## DECISIONS WAITING FOR THE USER (ask once when he is back; do not decide for him)
1. A named phosphorus setting? Candidate: IMSIL stopping (stopping='hobler', hobler_table='imsil') +
   dechanneling='interstitial', vacancy_sites='remove', f_rec=0.8, n_sat=N_Si. Evidence: Phases 5n,
   5r, 5u, 5w (Herzog 25 keV; Posselt 140 keV). It never passed a pre-set rule completely (misses of
   0.3-3 points outside 10 %), and it needs a thin oxide (10-15 A, assumed in both data sets).
2. The default strength of the de-channeling rule (rho_a = 2e22 cm^-3, one number for all species).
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
   Options: per-species rho_a, a new default, the interstitial mode. Any of them changes default
   results (R6). Note: amorphous_layers() uses the same density as its criterion, and the interstitial
   mode has no criterion; a weaker default would silently change or empty the amorphous layers. The
   criterion is now a separate input (amorphous_density), so a change of the rule can keep it.
3. The amorphisation criterion (rho_V + rho_I >= 2e22, i.e. 0.2 of the atom density): for arsenic
   the RBS thicknesses of Tian Fig. 3 want about 2.3 times more generated damage at the edge (Phase
   5z): either a criterion of about 0.4, or f_rec about 0.9 instead of 2.1 (the same thing for the
   thickness; only the second would also weaken arsenic de-channeling, which Phase 5x asks for).
   Reflectometry disagrees with RBS. Nothing fitted; his call whether to pursue either.

4. (new, Phase 5al) Arsenic: nothing to decide yet, but know this before deciding 2: one of the
   eight unverified readings of the TU Wien arsenic stopping table (stopping='hobler',
   hobler_column='a', hobler_energy_unit='keV', hobler_table='hoessinger') with the weak rule is
   within 10 % on four of the five single arsenic curves of Posselt 2005 at the assumed 5 A oxide and
   -10.4 % at one level of the fifth (default stopping: three of five). It was one of nine candidates
   and passed its pre-set rule by 0.1 point. It failed all five arsenic curves of Cai in Phase 5x,
   but that was run with damage off. CHECKED in Phase 5am with the dose model: NOT CONFIRMED (weak
   rule: 0 of Cai's 5 curves; without damage it fits Cai's 50 keV on-axis curve). It is a fit to
   one data set, not a sourced parameter set. Drop it unless a paper supports it. What would settle it: the IMSIL / MCIMPL arsenic
   parameters from a paper (Simionescu et al., NIM B 100, 483 (1995); Hobler and Poetzl, MRS Proc.
   279, 165 (1993)), both paywalled.
NOTE on decisions 1 and 2 (Phases 5ah / 5ai, 2026-11-16): Herzog's 7 deg panel was always run at one
assumed wafer rotation (the paper gives none). Checked in Phase 5ai: the conclusion "the default rule
is too shallow for phosphorus at 1e14-1e15, the weak rule closer" holds at all three rotations tried,
so it does not hang on that assumption. Herzog's curves hold 0.87-1.04 of the stated doses. Of the 12
combinations run for the 7 deg panel (3 rotations, oxide 0 / 10 A, default / weak rule) none fits all
three doses; the nearest is rotation 0, weak rule, 10 A oxide: 11 of 13 levels within 10 % (two
misses at +13 %, middle dose). A fact for decision 1, not a recommendation.

## How to resume
Open a new session in `C:\work\claude code handoff\OpenImplant2-handoff\OpenImplant2` and say:
"read CONTINUE.md and continue". Do not resume the old conversation (it is very long).
Environment: `.venv` (Python 3.13; numpy, numba, scipy, lunasrim, pytest, pypdfium2, pillow).
Run things with `.venv/Scripts/python.exe` from the repository root (this PC: Windows, Ryzen 7 7700).

## Git
- GitHub (private): sulaiman1595/OpenImplant2. `master` = through Phase 5am, pushed with its phase
  branches (latest: `phase5am-arsenic-cai-damage`). Start the next phase on a new branch from master.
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
  with the preset is within 2-5 % RMS on the Tian curves (Phase 5s, 400 dose steps). Open: <110> is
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
  (summary.json, profile.csv, damage.csv); README.md has examples. pytest: 82.
- Speed on this PC (BENCHMARKS.md): amorphous engine x520-x804 lunasrim on 16 threads (2026-11-14);
  crystal engine 5,800-34,000 ions/s on 16 threads (benchmarks/bench_crystal.py, 2026-11-15).

## Next steps (start at the top)
0. Arsenic: (a) DONE in Phase 5am (the Phase 5al reading is not confirmed by Cai's curves; default
   rule too strong on both data sets at every oxide tried; weak rule fits Cai's 180 keV curve at
   10 A but not the 50 keV one at 5-16 A).
   (b) Hobler and Murthy 2000 (held, refs/) show the IMSIL values for Z1 = 33 as points in Figs. 1-3
   (k / k_L about 1.0, (k / k_L) x_nl about 0.3, c and x_nl at the maximum; f from the fit of eq. 6,
   1.37 / Z1^(1/3)); the figures are scans. Read pages 210-212 closely: if the reference energy and
   the exponent q for arsenic are stated, a SOURCED arsenic set (values read off the figure, with
   reading errors, labelled as such) can be tried; if q is not given, it is a required input.
   Such values are IMSIL calibration values read from a scan: label them CALIBRATION with reading
   errors (R5), and refuse to run if the exponent or the reference energy for arsenic is not stated.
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
was looked for: MISSING.md, "Web search of 2026-11-16". Most wanted now, for arsenic: Simionescu et
al., NIM B 100, 483 (1995); Hobler and Poetzl, MRS Proc. 279, 165 (1993); Yang et al., IEEE Trans.
Semicond. Manuf. 9, 49 (1996).
- Hobler, J. Appl. Phys. 77, 3697 (1995): <110> data, IMSIL damage details (asked 2026-11-16).
- G. Hobler et al., NASECODE VII Proc., p. 85 (1991): the <100> / <110> boron channeling experiments
  (17, 150 keV) behind the Hobler-Poetzl 1991 parameters.
- Simionescu et al., NIM B 100, 483 and B 106, 47 (1995): IMSIL arsenic and boron numbers.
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
