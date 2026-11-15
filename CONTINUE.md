# CONTINUE - where the work stands (read this first in a new session)

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next.

Last updated: 2026-11-15, during Phase 5f.

## How to resume
Open a new session in `C:\work\claude code handoff\OpenImplant2-handoff\OpenImplant2` and say:
"read CONTINUE.md and continue". Do not resume the old conversation (it is very long).
Environment: `.venv` (Python 3.13; numpy, numba, scipy, lunasrim, pytest, pypdfium2, pillow).
Run things with `.venv/Scripts/python.exe` from the repository root.

## Git
- GitHub (private): sulaiman1595/OpenImplant2. `master` = commit 10e68d2 (through Phase 5e), pushed.
- Local, NOT merged or pushed: `sources-cai-posselt` (126b725: Cai 1999 + Posselt 2003 PDFs and notes)
  and on top of it `phase5f-cai-sims` (86e6b28: Cai boron SIMS curves + METRIC.md). Current branch:
  `phase5f-cai-sims`. Uncommitted: `.gitignore` (adds validation/phase5f/runs/), untracked `refs/IEEE/`.
- The user says "Merge and push" at the end of each phase; merges are fast-forward; push the branch too.

## In progress: Phase 5f (channel stopping against Cai et al. boron SIMS)
- Done: nine SIMS curves extracted from vector paths (data/cai1999, validation/phase5f/extract_cai.py);
  validation/phase5f/METRIC.md committed BEFORE any comparison (do not edit it without saying so).
- Running or just finished: `python validation/phase5f/compare_cai.py` (120 runs, cached in
  validation/phase5f/runs, not in git). Output: validation/phase5f/compare_cai.log and .json.
  If the log does not end with a "DECISION:" line, re-run the command (cached runs are reused).
- To do: read the DECISION table; write the result into VALIDATION.md / STATUS.md / MISSING.md /
  FILES.md (and CLAUDE.md commands); commit `.gitignore`, script, log, json; report; wait for
  "Merge and push".

## Next after 5f: the 29 papers the user put in refs/IEEE/ (2026-11-15)
- Not read in full, not committed. One file name is too long for git on Windows (the "Simulation_of_3D_
  Doping_by_Plasma_Immersion..." PDF): ask the user before renaming.
- Read first (UT-MARLOWE sources listed in MISSING.md section A):
  "Monte Carlo simulation of ion implantation into single-crystal silicon including new models for
  electronic stopping and cumulative damage"; Morris et al. IEDM 1996 (B, P, As wide energy range);
  Yang et al. 1994 (deeply channeled profiles); Yang et al. (BF2); Park / Klein / Tasch and Lim et al.
  (screen oxide); then Obradovic et al. and Li et al. (2-D / 3-D); Micron data papers (Shu Qin).
- For each: notes file in refs/, SOURCES.md / MISSING.md rows, what it settles (channel stopping
  parameters with units? damage model details? electron density of Si?). Rule R3: only what is read.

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
