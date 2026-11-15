# CONTINUE - where the work stands (read this first in a new session)

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next.

Last updated: 2026-11-15 evening, Phase 5g comparison finished, write-up pending.

## How to resume
Open a new session in `C:\work\claude code handoff\OpenImplant2-handoff\OpenImplant2` and say:
"read CONTINUE.md and continue". Do not resume the old conversation (it is very long).
Environment: `.venv` (Python 3.13; numpy, numba, scipy, lunasrim, pytest, pypdfium2, pillow).
Run things with `.venv/Scripts/python.exe` from the repository root.

## Git
- GitHub (private): sulaiman1595/OpenImplant2. `master` = 911d46f (through Phase 5f), pushed.
- Local, NOT merged or pushed: `phase5g-density-stopping` (current) on top of `sources-ieee-notes` (notes on the IEEE papers, .gitignore, docs, this
  file). Current branch: `sources-ieee-notes`. Merge and push only when the user says so.
- The user says "Merge and push" at the end of each phase; merges are fast-forward; push the branch too.

## State of work
- Phase 5f is finished, merged and pushed (VALIDATION.md, Phase 5f): no Hobler reading chosen; SRIM
  stopping right off axis, 11-22 % too shallow on axis; needed: impact-parameter or electron-density
  dependence normalised to SRIM's stopping.
- First pass through the user's 29 papers in refs/IEEE/ is done: refs/IEEE_PAPERS_NOTES.md (committed
  on branch `sources-ieee-notes`; PDFs are not in git, refs/IEEE/ is ignored).

## Next steps
0. DONE: Klein, Park, Tasch 1990 read in full (refs/IEEE_PAPERS_NOTES.md, last section). The local
   electron-density stopping model is specified by Klein 1990 + Cai 1999 except for the silicon charge
   distribution rho(r) and muffin-tin radius (ZBL 1985 book; not in lunasrim's SRIM data files). The
   user was asked whether he can supply it (book pages or SRIM-side data). If yes: plan the
   channel-stopping phase (new stopping option, OFF by default; metric and data of Phase 5f). If no:
   decide with the user whether to use a labelled substitute density (free-atom Hartree-Fock, or a fit
   to Golovchenko et al. 1982).
0b. Phase 5g is IN PROGRESS on branch `phase5g-density-stopping` (on top of `sources-ieee-notes`;
   neither is merged or pushed). State on 2026-11-15, evening:
   - Step 1 DONE, committed: silicon electron density (validation/phase5g, data/silicon_density;
     VALIDATION.md "Phase 5g step 1").
   - Step 2 CODED, committed: stopping='density' in crystal.py / crystal_kernel.py (OFF by default):
     density_correction 'cai_G' | 'klein_F'; density_charge 'mean' (needs density_rs0, Cai 1.109 A) |
     'local' | 'srim' (this code's SRIM-normalised construction, no fitted parameter);
     density_bracket 'squared' | 'linear'. New unit test test_density_stopping. Metric file
     validation/phase5g/METRIC.md was committed BEFORE the comparison: do not edit it silently.
   - Findings so far (validation/phase5g/random_stopping.log): proton part and density are right
     (cell-averaged proton stopping within 0-7 % of SRIM at 1-5 keV); the printed effective-charge
     formulas give boron 0.44-0.76x (squared) or 1.6-2.1x (linear) the SRIM stopping for random motion;
     SRIM implies Z*^2 = 3.9-4.4 for boron. SRIM-normalised variants change the on-axis depth by only
     +2.5 % (cai_G) / +0.8 % (klein_F) for B 15 keV; SIMS needs 11-22 %.
   - RUN FINISHED (2026-11-15 evening), logs committed: pytest 70 passed; determinism, gate3, gate4
     identical to validation/pc_run apart from run times (default path unchanged);
     validation/phase5g/compare_density.log ends with
     "DECISION: no candidate chosen; defaults unchanged". Depth errors against SIMS (mean on axis /
     mean off axis): srim -16.8 % / -3.1 %; the four "squared" printed variants +52 % / +21 to +47 %;
     the four "linear" ones -41 to -46 % / -30 to -36 %; SRIM-normalised cai_G -11.3 % / -2.9 %,
     klein_F -14.9 % / -3.1 %. So: the printed charge-state formulas fail both ways; the
     SRIM-normalised variant keeps the off-axis agreement and removes about a third of the on-axis
     deficit (cai_G), not enough to fit.
     STILL TO DO for Phase 5g: write this into VALIDATION.md / STATUS.md / MISSING.md / PROVENANCE.md /
     SOURCES.md / FILES.md / CLAUDE.md (test count 70; commands: python validation/phase5g/
     silicon_density.py, random_stopping.py, compare_density.py, bash validation/phase5g/run_all.sh),
     commit, report to the user in plain words with a small table, then wait for "Merge and push"
     (fast-forward master through sources-ieee-notes and phase5g-density-stopping; push all three).
   - Open after 5g: the effective charge of slow boron. The proton part works; what is missing is a
     sourced charge-state description that gives the SRIM stopping for random motion AND a strong
     enough reduction in the channel. Check lunasrim's heavy-ion effective charge (stopping.py, the
     SRIM-2013 algorithm) as a sourced alternative to the printed Brandt-Kitagawa formulas.
   Books supplied by the user (SRIM textbook, Ziegler handbook) are read for the relevant pages; notes
   at the end of refs/IEEE_PAPERS_NOTES.md; the files are in .gitignore.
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
