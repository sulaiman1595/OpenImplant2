# CONTINUE - where the work stands (read this first in a new session)

Rewritten as a summary on 2026-11-17. The long running notes of all earlier sessions are kept unchanged in
CONTINUE_HISTORY.md (look there for the details of a single phase). Keep THIS file short and current: update it
after every commit of a phase, not only at the end.

## 1. State in five lines
- The work is STOPPED at the user's word (2026-11-17, after Phase 9a: "Stop here"). In a new session do NOT start
  work on your own: ask him what he wants.
- Everything is merged and pushed: branch `master` = `origin/master`. Nothing is running. Nothing waits on him.
- All tests pass: 177 (`python -m pytest openimplant/tests -q`, about 5.5 minutes on his PC).
- The program is usable in four ways (section 4), and three packages are built in `dist/` (not in git).
- What is still open is his to decide (section 7) or needs a paper that is not held (section 9).

## 2. What this project is
OpenImplant 2 is a Python simulator of ion implantation. It has two engines:
- AMORPHOUS targets: the physics of SRIM-2013 / TRIM, run on many processor cores. It is checked statistically
  against lunasrim 1.0.0, a bit-exact Python port of TRIM that is kept untouched in `third_party/LunaSRIM-main`.
- SILICON CRYSTAL: channeling, thermal vibration, a surface oxide, damage build-up with dose, other wafer
  orientations. Built from published models and compared with published measurements (SIMS profiles).
The rules of the project are in CLAUDE.md (R1-R7). The three that matter most in daily work:
nothing is made up (every value has a source that was read, or is an explicit input, or is listed as missing);
new options are OFF by default and the default results must stay the same bit for bit;
the criteria of a test are written and committed BEFORE the test is run (a file METRIC.md per phase).

## 3. How to work with this user
- He is not a programmer here. Report in plain words, numbers in tables, state what failed and what was not checked.
- Decisions that are his are never made for him: defaults, presets, sources, scope, licence, publishing anything.
- When he says to keep going: work phase after phase without waiting, update this file after each commit,
  fast-forward `master` and push `master` and the phase branch. When he says stop: stop.
- He often works remotely and cannot open things on the PC. Files for him go through the chat (limit 30 MB) or into
  a folder he names.
- Sources: files he supplies are legitimate copies; HAL (hal.science) is accepted as a source; paywalled papers are
  not taken from unauthorised copies. Abstracts are not sources.
- Private: his e-mail address and Windows user name must not go into logs, commits or any outside request.

## 4. What exists and how to use it
| Way to use it | Command or file | Since |
|---|---|---|
| The page in the browser (easiest) | double-click `start_openimplant.bat`, or `python -m openimplant ui` | Phase 7 |
| Crystal implant from the terminal | `python -m openimplant crystal B 35 1e13 --depth 20000 --preset boron_imsil -o out` | Phase 5 |
| Amorphous layers with a dose | `python -m openimplant amorphous B 15 1e13 --substrate Si --layer SiO2,100 -o out` | Phase 7c |
| A TRIM.IN file made by SRIM | `python -m openimplant run TRIM.IN -o out` (also from the page) | Phase 1 / 7e |
| 2-D map at a mask edge | `python -m openimplant mask-edge RUN_DIR --opening=... ` (also in the page) | Phase 6b / 7b |
| Python | `openimplant.simulate`, `tcad.run`, `crystal.implant_si` and others; README.md has examples | all |
README.md has every command with examples and the recommended settings. CLAUDE.md lists every validation script.

Packages (built on his PC into `dist/`, which is NOT in git; nothing was published anywhere):
| File | What it is | Needs on the other PC |
|---|---|---|
| `OpenImplant2-portable.zip` (108 MB) | unzip, double-click `start_openimplant.bat`; has its own Python inside | Microsoft's Visual C++ Redistributable |
| `OpenImplant2.zip` (165 kB) | unzip, double-click `install_openimplant.bat` once, then `start_openimplant.bat` | Python 3.13, the internet, the same Microsoft component |
| `openimplant-2.0.0-py3-none-any.whl` | `pip install` of this file, then the command `openimplant` | Python 3.13 |
To rebuild them: `python tools/make_zip.py --wheel` and `python tools/make_portable.py PATH/python-3.13.17-embed-amd64.zip`
(the second needs Python's official "embeddable package" as a file; the script checks its sha256 and downloads nothing).
`python -m openimplant.selfcheck` tells whether a copy gives the same numbers as his PC.
NOTE: the packages in `dist/` were built before Phase 9a. They do not hold the adaptive splitting option (Python only).

## 5. What was done, phase by phase (details: STATUS.md; every number: VALIDATION.md)
| Phases | What | Result |
|---|---|---|
| 0-2 | Inventory; amorphous engine; doses, moments, sequences | Statistically the same as SRIM-2013 (lunasrim), ion by ion in sequential mode |
| 3-4 | Silicon crystal engine; oxide; dose model; kinetic damage model | Gates pass; the kinetic model is not validated for boron |
| 5a-5bn | Comparison with published SIMS data, one data set per phase (66 phase folders) | Summary on one page: SCORECARD.md. Three named presets came out of it |
| 6a, 6b | Trajectory splitting with fixed depths; 2-D profile at a mask edge | Both opt-in; splitting pays only for very deep tails |
| 7, 7b-7e | The page in the browser; map; amorphous runs; progress display; TRIM.IN from the page | Page run = terminal run in every case |
| 8a, 8b | Install script, pip package, portable folder | Same numbers as the repository on his PC; a second PC: "it works" (his words) |
| 9a | Adaptive splitting, `implant_si(split_adaptive=N)` | Result unchanged; gain modest (median 1.7 against no splitting; mostly not better than hand-chosen depths) |

What the validation adds up to (README.md, "Recommended settings"; SCORECARD.md):
- USABLE: amorphous targets; boron with preset `boron_imsil` at 15-150 keV on and off the <100> axis, low and high
  dose; BF2 at 35-65 keV with the opt-in damage numbers (within about 15 %); arsenic with `arsenic_weak` off axis at
  50 and 180 keV; phosphorus with `phosphorus_imsil` on a wafer with a thin oxide (within 10-13 %, never a full pass).
- NOT SOLVED: arsenic on axis, at 15 keV and at 30 degrees tilt; boron below about 15 keV off axis (the data
  disagree among themselves); Cai's boron curves along <110> (Hobler 1995's <110> data do fit); the kinetic damage
  model for boron; one de-channeling strength for all ions; the amorphisation criterion near its threshold.
- ERRORS: a level depth scatters by 0.6-2.3 % between independent runs of 102,400 ions; a result within about 4 %
  of the 10 % line is not decided.

## 6. Decisions the user has made (do not ask again)
| Date | Decision |
|---|---|
| 2026-11-16 | Channel stopping and de-channeling strength: named, opt-in PRESETS; the defaults stay unchanged |
| 2026-11-16 | The presets are `boron_imsil`, `phosphorus_imsil`, `arsenic_weak`; the arsenic channel stopping stays an option in no preset |
| 2026-11-16 | The validation phase is closed |
| 2026-11-17 | Full 2-D shapes (beyond a flat wafer with a mask edge): not now |
| 2026-11-17 | Binding energies of the amorphous targets: STAY as they are (they differ from an example file of SRIM; ion profiles are not affected; do not take sputtering yields from the `amorphous` command) |
| 2026-11-17 | Packaging: both kinds (install script + pip package, and a standalone program as a portable folder). He allowed ONE download for it: python-3.13.17-embed-amd64.zip from python.org |
| 2026-11-17 | Stop after Phase 9a |

## 7. Open on the user's side (ask only when it matters for the work at hand)
| Question | Where it stands |
|---|---|
| A licence for his code, and who the program is for | None chosen. No licence file; README, INSTALL.txt and PORTABLE.txt say the code is not free to pass on until he decides. The SRIM data inside lunasrim are for non-commercial use only |
| Publishing (PyPI, a GitHub release, making the page reachable from other PCs) | Nothing published. All of this needs his word |
| Amorphisation criterion (0.2 N_Si; arsenic RBS data want about 0.4) | Not decided by him. Recommendation given: leave it, because RBS and reflectometry disagree |
| Second PC | He reported "it works on that PC". Not in hand: the lines of `python\python.exe -m openimplant.selfcheck` from it, whether it has Python, its Windows version. Until then "same numbers on another PC" is not shown |
| The rule of Schmidt per cell, as published | Only the criterion on depth slabs is built. The full paper (section 9) would be needed |

## 8. Findings to remember
- lunasrim from PyPI differs from the frozen copy in `third_party` in three files of lunasrim's own web page. All
  code and SRIM data files are identical. No result is affected. The self-check names it on every run. (Known since
  2026-11-14, STATUS.md; Phase 8a found it a second time without having read that line: read STATUS.md first.)
- numba needs Microsoft's Visual C++ Redistributable (the file msvcp140.dll). It is a requirement of every way of
  installing. Both `.bat` files check for it. A start without it was never seen (his PC has it).
- Windows cannot handle paths longer than 260 characters; the portable zip must be unzipped into a short folder.
- A TRIM.IN file can set a depth window for its profiles; the page says so when it does.
- Runs with 64 ions or fewer of the `run` command have no error bars (fewer than two groups); the page says so.
- "Same numbers" (bit for bit) is known for his PC only: Windows 11, Ryzen 7 7700, Python 3.13.17, numpy 2.5.3,
  numba 0.68.1, scipy 1.18.1, lunasrim 1.0.0. The result does not depend on the number of threads.
- Lessons that cost time: open a source's own figure of a quantity before fixing the metric; a statement about a
  run's end must come from seeing the end; a test that passes for the wrong reason is found only by reading the log.

## 9. Sources that are missing (full list: MISSING.md; search notes: SOURCES_SEARCH_LOG.md)
| Paper | What it would settle |
|---|---|
| B. Schmidt, M. Posselt, T. Feudel, N. Strecker, Comp. Mat. Sci. (announced 1997; ref. 8 of the FZR-212 article) | The splitting rule per cell: number of daughters, cell size, the start, the factor 2 |
| J. M. Anthony, J. A. Keenan, J. Vac. Sci. Technol. A 13, 1321 (1995) | Arsenic against tilt angle |
| A. Simionescu et al., Nucl. Instr. Meth. B 100, 483 (1995) | Conditions of the arsenic stopping fit and its damage settings |
| K. M. Klein et al. and C. Park et al., J. Electrochem. Soc. 138, 2102 and 2107 (1991) | Boron against tilt and rotation; the labelling of two figures of Park 1991 |
| G. Hobler, J. Appl. Phys. 77, 3697 (1995); Hobler and Poetzl, MRS Proc. 279, 165 (1993) | IMSIL damage details |
| S. Tian's thesis (UT Austin 1997); Tian et al. IEDM 1996; Klein et al. IEEE TED 39, 1614 (1992) | The quench step of the kinetic damage model. He looked and could not find them: do not ask again |
| SRIM's own per-element table of binding energies | Whether the amorphous targets should use other values (decided for now: stay) |

## 10. If he asks "what could be done next" (none of these is started; each needs his word)
- Put the adaptive or fixed splitting into the command line and the page.
- The splitting rule per cell as published, once the full paper is held.
- A licence file and a release, once he has chosen.
- Rebuild the packages so that they hold the state after Phase 9a.
- Linux / macOS start scripts; an installer; the page in dark colours and at phone width were never looked at.
- The open physics questions of section 5 ("not solved"); each needs data or a paper first.

## 11. Practical notes for the next session (things that went wrong before)
- Python: `.venv/Scripts/python.exe` (Python 3.13.17). Run everything from the repository root.
- Never put a commit in the same command line as a patch or a test: once a commit was made with 6 of 7 tests failing.
- In shell here-documents a backslash or an apostrophe inside Python text gets mangled. Write scripts as files
  (use chr(92) for a backslash if needed) and replace exact text with a check that it occurs once.
- The repository stores every file byte for byte (`* -text`): `.bat` files need Windows line ends, written on purpose.
- Stage files by name, never `git add -A`: untracked papers in `refs/`, large run folders and `dist/` stay out of git.
- Logs that go into git must not hold the Windows user name: replace the scratch path before saving them.
- After ANY change to a kernel (`openimplant/kernels/`): run `bash validation/phase9a/regress.sh` (about 30 minutes)
  and `python validation/phase9a/recheck.py` before building on it. Their differing lines for the cascades and kadm
  gates are run times only. Gates that rewrite `validation/phase4/kadm_series.npz` are restored by the script.
- For a change outside the kernels: `python validation/phase8a/outputs.py OUT TRIM.IN` before and after, then
  `python validation/phase8a/same.py BEFORE AFTER` must say ALL IDENTICAL (a set of runs of every command).
- Starting the page for a look: `.claude/launch.json` has the entry "openimplant-ui" (port 8765, no browser window).
  `start_openimplant.bat` opens a browser window on HIS PC: do not start it while he works remotely.
- Test runs made in `ui_runs/` are removed again afterwards.
- A reviewer is asked before the criteria are fixed and before a phase is called done; what it finds is written into
  VALIDATION.md under "AFTER REVIEW", including statements that were wrong.

## 12. Where is what
| File | Content |
|---|---|
| CLAUDE.md | The rules, the folder structure, every command of every phase |
| CONTINUE.md | This summary |
| CONTINUE_HISTORY.md | The running notes of all sessions up to 2026-11-17, unchanged |
| README.md | How to install and use; examples; recommended settings and their limits |
| SCORECARD.md | One page: every measured data set, the setting, how well it fits |
| STATUS.md | Done / not done, phase by phase |
| VALIDATION.md | Every gate result with its numbers, errors and corrections |
| MISSING.md | Sources and details that are missing, phase by phase |
| SOURCES.md, PROVENANCE.md | Every model and parameter with its source and where it is used |
| FILES.md | Every file of the project with one line |
| BENCHMARKS.md, INVENTORY.md | Speed measurements; what lunasrim and SRIM contain |
| INSTALL.txt, tools/portable/PORTABLE.txt | Instructions that go into the two zips |
| validation/phaseXX/METRIC.md | The criteria of each phase, written before it was built |

## 13. Git
- `master` = `origin/master`. Every phase has its own branch, also pushed (the last: `phase9a-adaptive-splitting`).
- Commit messages end with the line `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- Not in git, on purpose: `dist/`, `.venv/`, `ui_runs/`, large run folders under `validation/*/runs`, most PDFs in `refs/`.
