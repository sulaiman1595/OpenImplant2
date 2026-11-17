# Phase 8a - packaging, part 1: install script, pip package, small zip. Criteria fixed BEFORE building

Written 2026-11-17 on branch phase8a-packaging. The user (2026-11-17): "Packaging"; then, to the options (A install
script, B pip package, C standalone Windows program; recommendation A and B together): "can i have both". Read as: A
and B now (this phase), C as the phase after (8b). NOT answered by him: who it is for, and a licence for his code.
So: the instructions are written for someone who has never used Python; NO licence file is added and the README says
so; nothing is published anywhere (no PyPI, no GitHub release): the zip and the wheel are built on this PC only.
State when this file is written: nothing of this phase is written. Saved before any change (scratch folder, master
ccd0c9a): validation/phase8a/outputs.py run from the repository (run, crystal with damage, crystal with ion positions
kept and a mask-edge map from it, amorphous BF2, and a Python call with stopping='density').

## What is known (looked at before writing this)
- No install file exists. The program needs: Python 3.13, numpy 2.5.3, numba 0.68.1, scipy 1.18.1 (pip freeze of the
  project's environment; its Python is 3.13.17), lunasrim 1.0.0. lunasrim in the project's environment was installed
  from a local copy of the PyPI sdist; a fresh install takes it from PyPI.
- One data table is read at run time from OUTSIDE the package: data/silicon_density/si_hfs_latter_superposition.csv
  (crystal.py, only with stopping='density', Python only).
- The page (webui.py) takes the folder above the package as its home: default folder of the runs (ui_runs) and working
  folder of the runs it starts. Installed with pip that folder would be Python's site-packages.
- The tests read third_party/ (lunasrim's reference files): they cannot run from an installed copy.
- lunasrim is MIT; SRIM's data files inside it are for personal, non-commercial use (lunasrim's README).

## What is built
- data/silicon_density moves into the package (openimplant/data/silicon_density; git mv, files unchanged); crystal.py,
  the two validation scripts that name the folder, SOURCES.md and FILES.md follow.
- pyproject.toml: package `openimplant` (version 2.0.0: a label chosen by this code, the first packaged state),
  Python 3.13 only, the four pinned dependencies, the command `openimplant` (= python -m openimplant), the data table as
  package data. No licence field. requirements.txt with the same pins.
- The page when installed (a choice of this code): if the folder above the package is the project folder (it holds
  start_openimplant.bat), everything stays as it is; otherwise the runs go to the folder "OpenImplant runs" in the
  user's home folder and the runs are started there. The command line of a run is built in one function.
- install_openimplant.bat: finds Python 3.13 by name (py -3.13), refuses in a plain sentence without it, makes .venv in
  the folder, installs the pinned packages, runs a short self-check and says how to start. start_openimplant.bat as it is.
- python -m openimplant.selfcheck: the versions found, and one short run of each engine compared with the numbers
  of this PC kept in the package (a difference is reported as a difference, not hidden; it does not stop the install).
- tools/make_zip.py: the small zip (program, the two .bat files, README, INSTALL.txt, SCORECARD.md, requirements.txt,
  pyproject.toml) from a fixed list checked against `git ls-files`; and the wheel. Both into dist/ (not in git).
- INSTALL.txt: for someone who has never used Python (get Python 3.13, unzip, double-click install, double-click start).
- Not in this phase: the standalone program (8b); a licence; publishing; Linux / macOS scripts; an uninstaller (delete
  the folder); offline install (the packages come from the internet).

## Criteria
1. THE REPOSITORY STILL GIVES THE SAME (R6): outputs.py from the repository after the change = the saved folder
   (same.py: ALL IDENTICAL); the six data tables have the same sha256 as before the move; the three help texts of
   `run`, `crystal`, `amorphous` and the top-level help are unchanged but for what this phase adds, which is stated.
2. pytest: all 166 earlier tests pass; no earlier test is changed except for a path, each such change listed.
3. THE ZIP: built from tracked files only (the script refuses a file git does not know); its list of files is kept in
   the log; it holds no paper, no run, no compile cache, no third_party; size stated.
4. FRESH INSTALL FROM THE ZIP, in a folder outside the repository WITH A SPACE in its path, with its own new
   environment (never the project's .venv): install_openimplant.bat finishes (run with empty input and a time limit);
   outputs.py run there = the saved folder (ALL IDENTICAL), and where.json proves that the copy in that folder ran;
   the page starts from start_openimplant.bat, a run started through its server = the same run in the terminal, and
   the runs land in that folder's ui_runs.
5. FRESH PIP INSTALL OF THE WHEEL in another new environment, used from a folder that holds no copy of the program:
   the wheel's list of files kept in the log (it holds the data table and no test needs to be in it: stated either
   way); `openimplant --help` works; outputs.py = the saved folder (ALL IDENTICAL), where.json shows site-packages;
   the page started there puts its runs into "OpenImplant runs" in the home folder (tested with a temporary home),
   and a run through its server = the terminal run.
6. lunasrim FROM PyPI IS THE FROZEN REFERENCE: every file of the installed lunasrim that is listed in
   third_party/lunasrim-1.0.0.files.sha256 has the listed hash (count stated), in both fresh environments.
7. INSTALL SCRIPT REFUSALS: without Python 3.13 (simulated by a wrong launcher name) the script stops with a plain
   sentence and a non-zero exit code, and makes no .venv.
8. SELF-CHECK: in both fresh installs it reports the versions and "same numbers as the reference PC"; with one kept
   number changed on purpose it reports the difference (so it can fail).
9. NOTHING HIDDEN: README says: no licence chosen yet; SRIM's data files are for non-commercial use; "same numbers"
   was shown on this PC only (another processor was never tried); the install needs the internet.
10. Nothing is published: no upload; dist/ is ignored by git.
