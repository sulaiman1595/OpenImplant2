# CONTINUE - where the work stands (read this first in a new session)

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next.

Last updated: 2026-11-15 night, Phase 5h (diagnosis) finished, merged and pushed.

## How to resume
Open a new session in `C:\work\claude code handoff\OpenImplant2-handoff\OpenImplant2` and say:
"read CONTINUE.md and continue". Do not resume the old conversation (it is very long).
Environment: `.venv` (Python 3.13; numpy, numba, scipy, lunasrim, pytest, pypdfium2, pillow).
Run things with `.venv/Scripts/python.exe` from the repository root.

## Git
- GitHub (private): sulaiman1595/OpenImplant2. `master` = through Phase 5h, pushed with its branch
  `phase5h-charge-diagnosis`. Start the next phase on a new branch from master.
- Standing instruction from the user (2026-11-15): keep moving phase to phase without waiting for
  "go"; at the end of each phase fast-forward master, push master and the phase branch, then go on.
  Stop only for decisions that are the user's (sources he must supply, changing defaults).

## State of work
- Phase 5f: SRIM stopping right off axis, 11-22 % too shallow on axis (boron, Cai SIMS).
- Phase 5g: local electron-density stopping coded (stopping='density', OFF by default); no variant
  chosen. Printed charge formulas give 0.45x or 1.7x SRIM's boron stopping; the SRIM-normalised
  variant (density_charge='srim') keeps the off-axis fit and cuts the on-axis deficit 17 -> 11 %.
- Phase 5h (diagnosis, no code change; VALIDATION.md "Phase 5h"): the code matches the equations;
  SRIM's boron gamma (0.39-0.42) comes from a FITTED screening length that no source we hold prints
  (SRIM textbook pp. 3-28 to 3-34); the printed formulas give 0.25-0.29. Cai's own simulated curves
  (now extracted, data/cai1999/figN_sim_*) are 11-17 % too deep off axis, so the published model also
  fails the +-10 % rule. Our run of Cai's recipe is deeper still than Cai's own (unexplained). The
  0.798-electron reading is not the cause; read as a uniform 0.060 e/A^3 background it gives more
  channel contrast (axis / random 0.79 instead of 0.88).

## Next steps
0. Read the five PDFs the user added to refs/ (untracked, not in git): "Precise ion-implantation
   analysis including channeling effects", "SIMS modular approach to ultra-low energy implants ...",
   "Paradoxical boron profile broadening ... screen oxide", "Parallel algorithm design ... ion
   implantation in silicon", "P3I ... PIII dose prediction". Look first for a sourced channel-stopping
   contrast (impact-parameter or density dependence with numbers) and for SIMS data with stated
   conditions. Notes into refs/IEEE_PAPERS_NOTES.md (or a new notes file), SOURCES.md.
0b. If a source gives a stronger channel contrast with stated parameters: plan a phase (new option,
   OFF by default; METRIC fixed first; data/cai1999 and data/tian1998 ready). Note that by the
   Phase 5f rule even Cai's published curves fail at 7/30: consider stating that in any new METRIC.
1. Two other files still hold page 1 only ("A compact model ...", and the space-named 2-D / 3-D file,
   whose full version exists under the underscore name): low priority.
2. Check on the page image: beam divergence "at most 0.5 deg" (Park 1991 p. 3; Lim 1995).
3. Read in full (text first, images only for equations): the 10-page 2-D / 3-D paper, Obradovic et al.,
   Li et al., the two Micron data papers, the 2024 channeling / co-implant paper; add to the notes.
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
  default results must stay bit for bit (re-run the affected gate and compare with validation/pc_run).
- Fix the metric before comparing; report "no decision" when the rule says so.
- Python on Windows: write files with `newline='\n'`; the repo stores bytes exactly (`* -text`).
- Gates that write into validation/phase1/gate1 or validation/phase4/kadm_series.npz overwrite the
  cloud versions: move the new output elsewhere and restore the original with `git checkout -- <path>`.
- The user is not a programmer by trade here: report results in plain words, tables for numbers.
