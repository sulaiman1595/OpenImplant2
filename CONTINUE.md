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
- Local, NOT merged or pushed: `sources-ieee-notes` (notes on the IEEE papers, .gitignore, docs, this
  file). Current branch: `sources-ieee-notes`. Merge and push only when the user says so.
- The user says "Merge and push" at the end of each phase; merges are fast-forward; push the branch too.

## State of work
- Phase 5f is finished, merged and pushed (VALIDATION.md, Phase 5f): no Hobler reading chosen; SRIM
  stopping right off axis, 11-22 % too shallow on axis; needed: impact-parameter or electron-density
  dependence normalised to SRIM's stopping.
- First pass through the user's 29 papers in refs/IEEE/ is done: refs/IEEE_PAPERS_NOTES.md (committed
  on branch `sources-ieee-notes`; PDFs are not in git, refs/IEEE/ is ignored).

## Next steps
0. (2026-11-15, just before a usage limit) The user says the full Klein, Park, Tasch IEDM 1990 PDF is
   now saved in refs/IEEE/. NOT yet opened. First action of the next session: check it has 4 pages
   (pypdfium2), read it in full (text layer first; page images only for equations and Fig. 1), add it
   to refs/IEEE_PAPERS_NOTES.md / SOURCES.md / MISSING.md, and report whether the local
   electron-density stopping model can be coded from it. Then the steps below.
1. Ask the user to re-save three files that hold page 1 only (see the notes file), above all Klein,
   Park, Tasch, IEDM 1990 (UT-MARLOWE local electron-density stopping + damage).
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
