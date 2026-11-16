# CONTINUE - where the work stands (read this first in a new session)

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next.

Last updated: 2026-11-15, Phases 5r-5y done; default dose steps raised to 400 (merged and pushed). Next: (b6).

## How to resume
Open a new session in `C:\work\claude code handoff\OpenImplant2-handoff\OpenImplant2` and say:
"read CONTINUE.md and continue". Do not resume the old conversation (it is very long).
Environment: `.venv` (Python 3.13; numpy, numba, scipy, lunasrim, pytest, pypdfium2, pillow).
Run things with `.venv/Scripts/python.exe` from the repository root.

## Git
- GitHub (private): sulaiman1595/OpenImplant2. `master` = through Phase 5y, pushed with its phase branches
  (latest: `phase5y-amorphous-layers`). Start the next phase on a new branch from master.
- Standing instruction from the user (2026-11-15): keep moving phase to phase without waiting for
  "go"; at the end of each phase fast-forward master, push master and the phase branch, then go on.
  Stop only for decisions that are the user's (sources he must supply, changing defaults).

## State of work
- Phases 5f-5j: SRIM stopping right off axis, 11-22 % too shallow on axis (boron, Cai SIMS); the
  electron-density / charge-state routes did not close the gap (VALIDATION.md).
- Phase 5i: screen-oxide trends of Park et al. 1991 reproduced (Gate 5i passed).
- Phase 5k (2026-11-16): Hobler and Murthy (Proc. IIT 2000) supplied by the user gives the IMSIL
  channel-stopping model with boron defaults. Two options, OFF by default:
  K1 stopping='hobler', hobler_table='imsil' (published calibration);
  K2 stopping='hobler_srim', hobler_table='imsil' (same partition on SRIM's stopping; this code's
  construction). BOTH fit every level of all six Cai boron curves within 10 % (nominal row; boron
  1e13, 15-80 keV, <100> and 7/30); both pass the 0.5-deg rows by clause 3 and fail at 1.0 deg. By the
  pre-set rule none is "chosen" (two fit). <110> (emulated) is 32-66 % too deep: not understood.
  Default path bit for bit (determinism, gate3, gate4, gate_cascades, gate_kadm); pytest 71.

## Next steps
0. DONE (2026-11-16): the user chose K1 as the recommended boron setting: `preset='boron_imsil'`
   (crystal.PRESETS). Defaults unchanged (the preset is not switched on by default).
0a. 14 more files in refs/IEEE read on 2026-11-16 (refs/IEEE_PAPERS_NOTES.md, last section). New:
   IMSIL phosphorus set (Herzog 1995), an earlier boron set (Hobler and Poetzl 1991), independent
   on-axis boron data <100> / <111> at 17-150 keV (Hobler ESSDERC 90, scans).
   Phase 5m DONE (VALIDATION.md): IMSIL phosphorus set added to hobler_table='imsil' (OFF by default);
   against the Cai phosphorus SIMS (second-hand, divergence unknown) NO candidate passes the pre-set
   rule; P1 gets the channelled tail and the off-axis profile right, misses the first level at 15 and
   50 keV. No phosphorus preset.
   Phase 5n DONE (VALIDATION.md): Herzog 1995 Fig. 1 digitised (data/herzog1995). No candidate passes:
   P1 fits the 7-deg and [110] panels without oxide, misses one level of the [100] panel (+13 %); with
   10 A oxide 15-23 % too shallow. 25 keV P is very sensitive to the unstated oxide and to damage.
   <110>: P1 puts the end of the [110] plateau within 3 % of the SIMS, so the engine's <110> range is
   right for the calibration data; the boron <110> mismatch (Phase 5l) points at Cai's boron data or
   the boron parameters, not the engine.
   Phase 5o DONE (VALIDATION.md): Hobler ESSDERC 90 Fig. 6 edges digitised (data/hobler1990). By the
   pre-set rule no pass (17 keV 12-14 % shallow with 20 A oxide; plus a rule artefact). Numbers: srim
   21-27 % too shallow at 17-150 keV; preset within 8 % at 45 / 100 / 150 keV. Preset unchanged.
   Phase 5p DONE (VALIDATION.md): Tian boron curves and Park tests re-run with the preset. Low-dose
   channel profile 22 % -> 3 %; statistical model within 5 % RMS everywhere (CORRECTED in Phase 5s:
   true with the preset only; srim 4-8 % on the 8e15 near-axis curves); KADM still 7-13 % too
   shallow at 8e15 near axis (damage model, not stopping); Park T4 fails its one-third threshold
   (this code's choice) though the effect is still significant.
   Phase 5q DONE (diagnosis, VALIDATION.md): KADM's boron shortfall is early amorphisation from too
   much retained damage (29-39 % of pairs kept; UT factor 8 %); not the dechanneling rules, not the
   beam current (stated: 5-20 uA/cm^2). Blocked on the paper's unstated quench step. The user looked
   (2026-11-16) and could NOT find Tian's IEDM 1996 paper, Ph.D. / Master's theses or Klein et al.
   TED 39, 1614 (1992): do not ask again; KADM for boron stays as it is (statistical dose model is
   the one that fits boron, Phase 5p).
   Phase 5r DONE (VALIDATION.md): Herzog's higher-dose phosphorus curves digitised; new input
   implant_si(rho_dechannel=...) (default unchanged). No candidate passes: the default de-channeling
   rule (rho_a = 2e22) is 15-27 % too shallow in the tail at 1.5e14 / 1.5e15 with either parameter set;
   Herzog's f_rec 0.8, N_sat = N_Si with rho_a = 2 N_Si and 10 A oxide misses two ratios by 12 %.
   FOUND: 50 dose steps (implant_si default) are not converged for P at 1.5e15 on axis (400 needed).
   Phase 5s DONE (VALIDATION.md): 50 dose steps were enough off axis and at low dose; high-dose
   near-axis curves were 5-18 % too deep at the deep levels. Corrected: statistical model on the 8e15
   boron near-axis curves is 4-8 % RMS with srim, 2-5 % with the preset (mean -3 to -5 / 0 to -2 / -3 %); Gate 5a
   and KADM unaffected. RULE FROM NOW ON: n_batches >= 200 (400 for P / As) for doses above 1e14 near
   a channel; check 200 against 400 in every new metric. DONE 2026-11-15, the
   user's decision: default n_batches is now 400 (gate4 re-run, changes within errors; scripts of
   the earlier phases pinned to 50; VALIDATION.md last section).
   NEXT (start here in a new session; the user wants work to continue without being asked, see
   'Git' above):
   (a) DONE (Phase 5t): 'tian1997' with 400 dose steps is still worse than the default (near axis
       37 % too deep); the Phase 5e verdict stands.
   (b) DONE (Phase 5u): kernel option implant_si(dechanneling='interstitial', vacancy_sites='keep' |
       'remove'), OFF by default, all gates identical with it off. Herzog P dose series: no candidate
       passes; 'remove' with 10 A oxide fits 15 of 18 ratios, misses 10.0-12.8 % (inside the
       uncertainties), without the unstated rho_a; 'keep' is worse at 1e15.
   (b2) DONE (Phase 5v): on the Tian curves the interstitial mode is better off axis for B, P, As
       (As 1e14: 25 % -> 4 %) but 9-37 % too deep near axis at high dose on a bare surface (-8 to
       +13 % with 16 A oxide, unstated in the paper); the default rule does the opposite. The old rule
       with rho_dechannel = 2 N_Si gives the same numbers: the mode is the old rule five times
       weaker (density from atom conservation), nothing more. Not adopted.
   (b3) DONE (Phase 5w): Posselt 2003 digitised (data/posselt2003), P 140 keV. With 15 A oxide
       (the authors' simulation setting, not measured): IMSIL P stopping PASSES the four hot
       (no-damage) curves, srim is 11-22 % too shallow on axis; no damage treatment passes fully; at RT the default de-channeling rule is 20-33 % too shallow on
       axis at 6e13 AND 5e15 and has the wrong sign of the temperature effect, the weak rule
       (interstitial mode = old rule with rho_a = 2 N_Si) has all 12 levels within 10.3 % with the
       oxide and is up to 29 % too deep without it.
       PENDING USER DECISION (do not decide for him): name a phosphorus setting = IMSIL stopping +
       dechanneling='interstitial', vacancy_sites='remove', f_rec 0.8, N_sat = N_Si?
   (b4) DONE (Phase 5x): Cai Figs. 4-6 extracted. Arsenic 1e13: srim fits off axis, nothing fits on
       axis (no arsenic channel stopping; the eight table readings do not single one out); the DEFAULT
       dose model makes arsenic 12-22 % too shallow off axis at 15 keV (where srim is right without
       damage) and 34-47 % on axis already at 1e13. Boron 5 keV: preset fits if the oxide was 16 A
       (unstated for those samples).
       PENDING USER DECISION (do not decide for him): the default de-channeling strength (rho_a =
       2e22, one number for all species) is too high for P by about five (thin oxide assumed) and
       for As by an undetermined factor, but about right for boron near axis on a bare surface
       (Phase 5v). Options: per-species rho_a, a new default, the interstitial mode. Changes default
       results (R6): his call.
   (b5) DONE (Phase 5y): amorphous-layer thickness of the dose model with its existing criterion:
       P 140 keV 5e15: 284-304 nm against 280 nm (Posselt RBS/C); As 50 keV 5e14: 641 A against 650 A
       (Tian, reflectometry): fits; independent of the de-channeling rule. (Park cases skipped: boron
       at 1e14 has about 2 % de-channeling probability, the two rules cannot differ there.)
   (b6) NEXT candidates, in this order:
       (1) Cai Fig. 8 (As 5 keV, oxide 3 A stated) and Fig. 7 (As 180 keV into AMORPHOUS Si: checks
           the amorphous engine and srim stopping against SIMS) on page 11: extract with
           validation/phase5x/extract_cai_p10.py as a model; same quantities.
       (2) Tian P curves (fig4a, fig5a incl. the two 'excluded' 2e15 ones) and BF2: not much left.
       (3) Speed / PC benchmark: benchmarks/bench.py and the gates have never been run for the
           record on this PC (Ryzen 7 7700): run, write BENCHMARKS.md (no physics).
       (4) item (d) Tian boron RBS panel 9(b): low value (normalisation unstated; techniques
           disagree for boron by the paper's own words).
   (c) low-energy shallowness of boron at 15-17 keV (-6 to -14 %; at 5 keV -5 to -7 % if the oxide was 16 A, Phase 5x);
   (d) digitise Tian's RBS panel 9(b) and Fig. 11 (boron amorphous thickness), see Phase 5q.
   For new metrics: count ions per candidate; the default is now 400 dose steps (n_ions must be a
   multiple of 400); compare gate4 with validation/phase5s/gate4_default400.log, not with pc_run.
   Dates: Phases 5r / 5s were done on 2026-11-15 (git commit dates); the "2026-11-16" stamps of the
   phases before were written the same local day by the previous session.
   - <110>: Phase 5l DONE as a diagnosis (VALIDATION.md): with K1 the <110> channelled ions are 30-40 %
     too deep against Cai Fig. 2; not the metric, not divergence. Blocked on independent <110> data
     (user asked 2026-11-16 for Hobler et al., J. Appl. Phys. 77, 3697 (1995)). A (110) wafer
     orientation in the engine is not the issue (the emulation differs only at the surface).
   - (done in Phase 5p) dose-dependent re-runs with the preset.
   - Phosphorus and arsenic: IMSIL parameters are only in figures of Hobler and Murthy; numbers are
     in papers not held (MISSING.md, Phase 5k). Cai As curves (Figs. 5-8) are not digitised.
   - Left from before: digitise Posselt 2003; Phase 5e kernel change; Qin 2016 high-dose data.
1. Two other files still hold page 1 only ("A compact model ...", and the space-named 2-D / 3-D file,
   whose full version exists under the underscore name): low priority.
2. DONE for Park 1991 ("typically <= 0.5 deg", page image); Lim 1995 not checked.
3. DONE 2026-11-16 (refs/IEEE_PAPERS_NOTES.md, "Second pass").
4. If Klein 1990 arrives complete: read it, then plan a channel-stopping phase from it (metric of
   Phase 5f, data in data/cai1999 and data/tian1998 are ready).
5. Otherwise candidates: digitise Posselt 2003 figures (temperature dependence of P channeling; tests
   the vibration model); defect encounter as an added interstitial in the dose model (Phase 5e).

## Open problems (short)
1. Channel stopping: default SRIM stopping 19-24 % too shallow on axis (Phase 5a). Hobler readings
   "a, keV" and "f, eV" bracket the data; none chosen. Cai model needs the ZBL Si charge distribution.
2. KADM: use `amorphous_is_si=True` for sensible profiles (still OFF by default; the user has not
   decided on defaults). Amorphous layer too thick by Tian's measure unless the unstated normalisation
   is about 30 % of the atom density (Phase 5d).
3. Tian 1997 dose model coded (`damage_model='tian1997'`), worse than the default as mapped (Phase 5e):
   the defect encounter should be an added interstitial, not a randomised partner (kernel change).
4. Not digitised: Tian RBS panels 1b, 4b, 9b and thickness figures; Posselt 2003 figures; Cai As figures.

## Working rules that matter here (full list in CLAUDE.md)
- Nothing made up: unstated values become required inputs or stay missing. New physics OFF by default;
  default results must stay bit for bit (re-run the affected gate and compare with validation/pc_run;
  EXCEPT gate4: its reference since the 400-step default is validation/phase5s/gate4_default400.log).
- Fix the metric before comparing; report "no decision" when the rule says so.
- Python on Windows: write files with `newline='\n'`; the repo stores bytes exactly (`* -text`).
- Gates that write into validation/phase1/gate1 or validation/phase4/kadm_series.npz overwrite the
  cloud versions: move the new output elsewhere and restore the original with `git checkout -- <path>`.
- The user is not a programmer by trade here: report results in plain words, tables for numbers.
