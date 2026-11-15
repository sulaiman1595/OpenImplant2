# CONTINUE - where the work stands (read this first in a new session)

Purpose: lets a NEW session pick up the work without replaying the old conversation. Keep it short
and current: update it at the end of every phase and before any stop. Details live in STATUS.md,
VALIDATION.md, MISSING.md; this file only says where we are and what to do next.

Last updated: 2026-11-16, Phase 5j merged and pushed; remaining refs/IEEE papers read.

## How to resume
Open a new session in `C:\work\claude code handoff\OpenImplant2-handoff\OpenImplant2` and say:
"read CONTINUE.md and continue". Do not resume the old conversation (it is very long).
Environment: `.venv` (Python 3.13; numpy, numba, scipy, lunasrim, pytest, pypdfium2, pillow).
Run things with `.venv/Scripts/python.exe` from the repository root.

## Git
- GitHub (private): sulaiman1595/OpenImplant2. `master` = through Phase 5j, pushed with the branches
  `phase5h-charge-diagnosis`, `sources-new-pdfs`, `phase5i-screen-oxide`, `phase5j-book-charge`. Start the next phase on a new branch from master.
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
0. DONE (2026-11-15): the five PDFs added to refs/ are read (refs/IEEE_PAPERS_NOTES.md, last
   section). None gives a channel-stopping formula with numbers (Takeda 1986 cites Krimmel 1975
   without the formula). Park et al. IEDM 1991 confirms the beam divergence "typically <= 0.5 deg"
   and holds SIMS of boron through 10-40 nm screen oxide at 0/0 and 7/30 (15-80 keV).
0b. DONE: Phase 5i (screen-oxide trends, Park et al. IEDM 1991), Gate 5i PASSED with the default
   code (VALIDATION.md "Phase 5i"); merged and pushed.
0c. DONE: Phase 5j (diagnosis; VALIDATION.md "Phase 5j"): the SRIM textbook's fitted screening
   length (Figs. 3-24 / 3-25, read) gives boron gamma 0.36; a local Fermi velocity changes it by < 2 %,
   so the charge-state route gives no channel contrast. The 1980 handbook in refs/ is Volume 5, not
   the ZBL 1985 book. Channel stopping now needs a source the user must supply (asked 2026-11-16;
   the user is looking): best candidate, on IEEE Xplore: Hobler and Murthy, "Towards a comprehensive
   model of electronic stopping in amorphous and crystalline silicon", Proc. IIT (2000), pp. 209-212
   (IMSIL's channel stopping; cited by Current et al. 2024). Others: ZBL 1985 (Volume 1), UT-MARLOWE
   manual / code, Hobler et al. J. Appl. Phys. 77, 3697 (1995), a Crystal-TRIM paper (Posselt).
0d. Work that needs no new source: DONE the remaining refs/IEEE papers (notes, "Second pass"). Left:
   digitise Posselt 2003 (item 5); Phase 5e kernel change (defect encounter as an added interstitial);
   Qin 2016 high-dose 0-deg data (xj at 2e18, a-Si by TEM) as a dose-model test.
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
  default results must stay bit for bit (re-run the affected gate and compare with validation/pc_run).
- Fix the metric before comparing; report "no decision" when the rule says so.
- Python on Windows: write files with `newline='\n'`; the repo stores bytes exactly (`* -text`).
- Gates that write into validation/phase1/gate1 or validation/phase4/kadm_series.npz overwrite the
  cloud versions: move the new output elsewhere and restore the original with `git checkout -- <path>`.
- The user is not a programmer by trade here: report results in plain words, tables for numbers.
