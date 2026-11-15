# CONTINUE - where the work stands (read this first in a new session)

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next.

Last updated: 2026-11-15, after Phase 5f and the first pass through refs/IEEE.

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
0b. Phase 5g is IN PROGRESS on branch `phase5g-density-stopping` (on top of `sources-ieee-notes`).
   Step 1 DONE and committed: silicon electron density (validation/phase5g, data/silicon_density;
   VALIDATION.md "Phase 5g step 1"). Adopted table: data/silicon_density/si_hfs_latter_superposition.csv
   (muffin-tin radius 1.1758 A, background 0.1193 e/A^3 = Cai's printed 0.119).
   Step 2 TO DO (waiting for the user's go): new stopping option in crystal_kernel, OFF by default:
   - along each free flight, electronic loss = integral of (Z1*)^2 S_p(v, r_s(x)) dx with the local
     density = sum over nearby lattice atoms of the muffin-tin density, else the background;
   - formulas: Klein 1990 eqs. 1-6; charge state: Cai 1999 eqs. 5, 8-11 (v_r, y_r, q, Lambda);
   - explicit choices where sources differ: proton stopping correction Klein F(r_s) or Cai G(r_s);
     effective charge with the local r_s (Klein) or the mean r_s0 (Cai, 1.109 A = CALIBRATION);
     bracket squared (Cai) or not (Klein as printed);
   - default 'srim' path must stay bit for bit (re-run gate3, gate4, determinism vs validation/pc_run);
   - then METRIC first, test on data/cai1999 with the Phase 5f metric (validation/phase5f).
   Books supplied by the user (SRIM textbook, Ziegler handbook) are read for the relevant pages; notes
   at the end of refs/IEEE_PAPERS_NOTES.md; the files are not in git.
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
