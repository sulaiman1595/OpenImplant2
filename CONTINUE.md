# CONTINUE - where the work stands (read this first in a new session)

Rewritten as a summary on 2026-11-17. The long running notes of all earlier sessions are kept unchanged in
CONTINUE_HISTORY.md (look there for the details of a single phase). Keep THIS file short and current: update it
after every commit of a phase, not only at the end.

## 1. State in five lines
- The work is STOPPED at the user's word (2026-11-17, after Phase 9a: "Stop here"). In a new session do NOT start
  work on your own: ask the user what is wanted.
- Everything is merged and pushed: branch `master` = `origin/master`. Nothing is running. Nothing waits on the user.
- All tests pass: 177 (`python -m pytest openimplant/tests -q`, about 5.5 minutes on the user's PC).
- The program is used through the page in the browser, the command line or Python (section 4); three packages are
  built in `dist/` (not in git).
- What is still open is the user's to decide (section 7) or needs a paper that is not held (section 9).
- After the stop the user asked for three documents, all done (2026-11-17): this summary, PHYSICS_REPORT.md, and a draft
  manuscript in `paper/` (compiled to openimplant2.pdf, 14 pages, with Tectonic, a download the user allowed; NOT submitted;
  its red TODO items are the user's: authors, journal, related work, licence, declarations). No code changed since Phase 9a.
- To resume: open a new session in the repository folder and say "read CONTINUE.md". Do not resume an old conversation.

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
- The user is not a programmer here. Report in plain words, numbers in tables, state what failed and what was not
  checked.
- Decisions that are the user's are never made for them: defaults, presets, sources, scope, licence, publishing.
- Standing instruction (2026-11-15, repeated 2026-11-17): when told to keep going, work phase after phase without
  asking "go", update this file after each commit, fast-forward `master` and push `master` and the phase branch.
  When told to stop: stop, and in the next session ask first.
- The user often works remotely and cannot open things on the PC. Files go through the chat (limit 30 MB) or into a
  folder the user names.
- Sources: files the user supplies are legitimate copies (said twice, 2026-11-16); HAL (hal.science) is accepted as a
  source (search it through api.archives-ouvertes.fr; its pages are protected against robots: the user downloads the
  PDF); paywalled papers are not taken from unauthorised copies. Abstracts are not sources.
- Private: the user's e-mail address and Windows user name must not go into logs, commits or any outside request.

## 4. What exists and how to use it
| Way to use it | Command or file | Since |
|---|---|---|
| The page in the browser (easiest) | double-click `start_openimplant.bat`, or `python -m openimplant ui` | Phase 7 |
| Crystal implant from the terminal | `python -m openimplant crystal B 35 1e13 --depth 20000 --preset boron_imsil -o out` | Phase 5 (seed and sequences: 5bf) |
| Amorphous layers with a dose | `python -m openimplant amorphous B 15 1e13 --substrate Si --layer SiO2,100 -o out` | Phase 7c |
| A TRIM.IN file made by SRIM | `python -m openimplant run TRIM.IN -o out` (also from the page) | Phase 1 / 7e |
| 2-D map at a mask edge | `python -m openimplant mask-edge RUN_DIR --opening=... ` (also in the page) | Phase 6b / 7b |
| Python | `openimplant.simulate`, `tcad.run`, `crystal.implant_si` and others; README.md has examples | all |
README.md has every command with examples and the recommended settings. CLAUDE.md lists every validation script.

Packages (built on the user's PC into `dist/`, which is NOT in git; nothing was published anywhere):
| File | What it is | Needs on the other PC |
|---|---|---|
| `OpenImplant2-portable.zip` (108 MB) | unzip, double-click `start_openimplant.bat`; has its own Python inside | Microsoft's Visual C++ Redistributable |
| `OpenImplant2.zip` (165 kB) | unzip, double-click `install_openimplant.bat` once, then `start_openimplant.bat` | Python 3.13, the internet, the same Microsoft component |
| `openimplant-2.0.0-py3-none-any.whl` | `pip install` of this file, then the command `openimplant` | Python 3.13, the internet (pip fetches the four packages), the same Microsoft component |
To rebuild them: `python tools/make_zip.py --wheel` and `python tools/make_portable.py PATH/python-3.13.17-embed-amd64.zip`
(the second needs Python's official "embeddable package" as a file; the script checks its sha256 and downloads nothing.
That file was kept only in the scratch folder of the session that built it and is probably gone. The user's yes of
2026-11-17 covers fetching exactly this one file again from python.org/ftp/python/3.13.17/; nothing else.)
`python -m openimplant.selfcheck` tells whether a copy gives the same numbers as the user's PC.
NOTE: the packages in `dist/` were built before Phase 9a. They do not hold the adaptive splitting option (Python only).

## 5. What was done, phase by phase (details: STATUS.md; every number: VALIDATION.md)
| Phases | What | Result |
|---|---|---|
| 0-2 | Inventory; amorphous engine; doses, moments, sequences | Statistically the same as SRIM-2013 (lunasrim), ion by ion in sequential mode |
| 3-4 | Silicon crystal engine; oxide; dose model; kinetic damage model | Gates pass; the kinetic model is not validated for boron |
| 5a-5bn | Comparison with published SIMS data, one data set per phase (66 phase folders) | Summary on one page: SCORECARD.md. Three named presets came out of it. Closed on 2026-11-16 when the planned comparisons were done |
| 6a, 6b | Trajectory splitting with fixed depths; 2-D profile at a mask edge | Both opt-in; splitting pays only for very deep tails |
| 7, 7b-7e | The page in the browser; map; amorphous runs; progress display; TRIM.IN from the page | Page run = terminal run in every case |
| 8a, 8b | Install script, pip package, portable folder | Same numbers as the repository on the user's PC; a second PC: "it works" (the user's words) |
| 9a | Adaptive splitting, `implant_si(split_adaptive=N)` | Result unchanged; gain modest (median 1.7 against no splitting; mostly not better than hand-chosen depths) |

What the validation adds up to (README.md, "Recommended settings"; SCORECARD.md):
- USABLE: amorphous targets; boron with preset `boron_imsil` at 15-150 keV on and off the <100> axis, low and high
  dose; BF2 at 35-65 keV with the opt-in damage numbers (within about 15 %); arsenic with `arsenic_weak` off axis at
  50 and 180 keV; phosphorus with `phosphorus_imsil` on a wafer with a thin oxide (within 10-13 %, never a full pass).
- NOT SOLVED: arsenic on axis, at 15 keV and at 30 degrees tilt; boron below about 15 keV off axis (the data
  disagree among themselves); boron along <110> (Cai's curves are 31-66 % too deep; the independent data of Hobler 1995
  fit at 1e13 and 1e14 but not at 1e15 and 1e16 with the default rule); the kinetic damage model for boron; one de-channeling strength for all ions; the amorphisation criterion near its threshold.
- ERRORS: a level depth scatters by 0.6-2.3 % between independent runs of 102,400 ions; a result within about 4 %
  of the 10 % line is not decided.

## 6. Decisions the user has made (their words are in CONTINUE_HISTORY.md; do not ask again without new data)
| Date | Decision |
|---|---|
| 2026-11-15 | The dose is applied in 400 steps by default (50 was too few near a channel at high dose) |
| 2026-11-16 | Channel stopping and de-channeling strength: named, opt-in PRESETS (`boron_imsil`, `phosphorus_imsil`, `arsenic_weak`); the defaults stay unchanged |
| 2026-11-16 | `arsenic_weak` stays as it is; the arsenic channel stopping stays an option, in no preset |
| 2026-11-17 | High-dose boron: no new preset, the default de-channeling strength stays ("Do as recommended"; a preset would be a fit to one data set) |
| 2026-11-17 | The boron stopping set of Hobler 1995 is not added as a table ("Skip it") |
| 2026-11-17 | Amorphisation criterion (0.2 N_Si) and "BF2 model B" (both atoms followed; not built): left as they are for now ("Let's leave as it is now") |
| 2026-11-17 | Phases 6 and 7 in the recommended scope: a mask edge on a flat wafer in 2-D, not full shapes; a local page in the browser ("Ok do as you recommend") |
| 2026-11-17 | Binding energies of the amorphous targets: STAY ("Do as recommended"). They differ from an example file of SRIM; ion profiles are not affected; do not take sputtering yields from the `amorphous` command |
| 2026-11-17 | Packaging: "can i have both" = install script + pip package, and a standalone program; then "Yes, portable folder", which allowed ONE download: python-3.13.17-embed-amd64.zip from python.org |
| 2026-11-17 | "Yes, start it" (adaptive splitting, Phase 9a); after its report: "Stop here" |

## 7. Open on the user's side (ask only when it matters for the work at hand)
(The amorphisation criterion and BF2 model B are NOT open: see section 6.)
| Question | Where it stands |
|---|---|
| A licence for the user's code, and who the program is for | None chosen. No licence file; README, INSTALL.txt and PORTABLE.txt say the code is not free to pass on until its owner decides. The SRIM data inside lunasrim are for non-commercial use only |
| Publishing (PyPI, a GitHub release, making the page reachable from other PCs) | Nothing published. All of this needs the user's word |
| Second PC | The user reported "it works on that PC". Not in hand: the lines of `python\python.exe -m openimplant.selfcheck` from it, whether it has Python, its Windows version. Until then "same numbers on another PC" is not shown |
| The rule of Schmidt per cell, as published | Only the criterion on depth slabs is built. The full paper (section 9) would be needed |

## 8. Findings to remember
- lunasrim from PyPI differs from the frozen copy in `third_party` in three files of lunasrim's own web page. All
  code and SRIM data files are identical. No result is affected. The self-check names it on every run. (Known since
  2026-11-14, STATUS.md; Phase 8a found it a second time without having read that line: read STATUS.md first.)
- numba needs Microsoft's Visual C++ Redistributable (the file msvcp140.dll). It is a requirement of every way of
  installing. Both `.bat` files check for it. A start without it was never seen (the user's PC has it).
- Windows cannot handle paths longer than 260 characters; the portable zip must be unzipped into a short folder.
- A TRIM.IN file can set a depth window for its profiles; the page says so when it does.
- Runs with 64 ions or fewer of the `run` command have no error bars (fewer than two groups); the page says so.
- "Same numbers" (bit for bit) is known for the user's PC only: Windows 11, Ryzen 7 7700, Python 3.13.17, numpy 2.5.3,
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
| S. Tian's thesis (UT Austin 1997); Tian et al. IEDM 1996; Klein et al. IEEE TED 39, 1614 (1992) | The quench step of the kinetic damage model. The user looked and could not find them: do not ask again |
| SRIM's own per-element table of binding energies | Whether the amorphous targets should use other values (decided for now: stay) |

## 10. If the user asks "what could be done next" (none of these is started; each needs the user's word)
- Put the adaptive or fixed splitting into the command line and the page.
- The splitting rule per cell as published, once the full paper is held.
- A licence file and a release, once the user has chosen.
- Rebuild the packages so that they hold the state after Phase 9a.
- Linux / macOS start scripts; an installer; the page in dark colours and at phone width were never looked at.
- The open physics questions of section 5 ("not solved"); each needs data or a paper first.
- Data held and not compared (CONTINUE_HISTORY.md, the list of candidates, item c): Klein, Park, Tasch 1990
  Figs. 1-3; Di Li's chapter 3 (boron 3 keV, BF2 5 keV); Gupta Figs. 1, 2; Yang Figs. 3, 4.

## 11. Practical notes for the next session (things that went wrong before)
- Python: `.venv/Scripts/python.exe` (Python 3.13.17). Run everything from the repository root.
- Never put a commit in the same command line as a patch or a test: once a commit was made with 6 of 7 tests failing.
- In shell here-documents a backslash or an apostrophe inside Python text gets mangled. Write scripts as files
  (use chr(92) for a backslash if needed) and replace exact text with a check that it occurs once.
- The repository stores every file byte for byte (`* -text`): `.bat` files need Windows line ends, written on purpose.
- Stage files by name, never `git add -A`: untracked papers in `refs/`, large run folders and `dist/` stay out of git.
- Logs that go into git must not hold the Windows user name: replace the scratch path before saving them.
- After ANY change to a kernel (`openimplant/kernels/`): COPY `validation/phase9a/regress.sh` and `recheck.py` into the
  new phase's folder (change the folder name inside; otherwise they overwrite Phase 9a's kept logs) and run them
  (about 30 + 10 minutes) before building on the change. They need the cached runs in `validation/phase5ax`, `5ay`,
  `5ba`, `5bd` and `6a` (`runs/` folders, on this PC, not in git). Their differing lines for the cascades and kadm
  gates are run times only. The script restores `validation/phase4/kadm_series.npz`; a gate that writes into
  `validation/phase1/gate1` overwrites the logs of the first (cloud) machine: move the output away and restore with
  `git checkout -- <path>`.
- Bit-for-bit checks compare runs on THIS PC only (its logs in `validation/pc_run` are the baseline; the cloud machine
  of Phases 0-4 gave other last digits for the crystal). Gate 4 is compared with `validation/phase5s/gate4_default400.log`.
- Rules learned in the validation phase, still valid for any new comparison with data: choose the number of ions from
  the lowest concentration wanted BEFORE the metric is fixed; the error of a level depth comes from 8 disjoint subsets
  or from seeds (the delete-one jackknife is erratic for a single run); near a channel above 1e14 check 400 against 800
  dose steps (the ion number must be a multiple of the steps); check every digitised curve on a close-up and that each
  level used has digitised points close by.
- For a change outside the kernels: `python validation/phase8a/outputs.py OUT TRIM.IN` before and after, then
  `python validation/phase8a/same.py BEFORE AFTER` must say ALL IDENTICAL (a set of runs of every command).
- Starting the page for a look: `.claude/launch.json` has the entry "openimplant-ui" (port 8765, no browser window).
  `start_openimplant.bat` opens a browser window on the user's PC: do not start it while the user works remotely.
- Test runs made in `ui_runs/` are removed again afterwards.
- TWO files named CLAUDE.md are loaded into every session: the one in the repository (current) and an OLDER copy one
  folder above it (it says 65 tests and "the PC has not been used yet"). The repository's is the valid one. The older
  copy was not touched: it is outside the repository; the user may delete or replace it.
- A reviewer is asked before the criteria are fixed and before a phase is called done; what it finds is written into
  VALIDATION.md under "AFTER REVIEW", including statements that were wrong.

## 12. Where is what
| File | Content |
|---|---|
| CLAUDE.md | The rules, the folder structure, every command of every phase |
| CONTINUE.md | This summary |
| CONTINUE_HISTORY.md | The running notes of all sessions up to 2026-11-17, unchanged but for one line added at its top |
| README.md | How to install and use; examples; recommended settings and their limits |
| paper/ | Draft manuscript for a journal (LaTeX, reading copy, figures, CLAIMS.md: the source of every number). NOT compiled, NOT submitted; its TODO items are the user's (authors, related work, licence, declarations) |
| PHYSICS_REPORT.md | The physics in one document: every model with its equations, parameters, sources, assumptions and limits (written 2026-11-17; keep it in step when a model changes) |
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
- GitHub, a private repository. `master` = `origin/master`. Every phase has its own branch, also pushed (the last:
  `phase9a-adaptive-splitting`). Start a new phase on a new branch from `master`.
- Commit messages end with the line `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- Not in git, on purpose: `dist/`, `.venv/`, `ui_runs/`, large run folders under `validation/*/runs`, most PDFs in `refs/`.
