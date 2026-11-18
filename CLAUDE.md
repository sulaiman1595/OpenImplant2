# CLAUDE.md - OpenImplant 2

## Start here
Read `CONTINUE.md` first: it says where the work stands and what to do next. Update it at the end of
every phase and before stopping, so that a new session can continue without the old conversation.

## What this is
A standalone Python ion-implantation simulator. It reproduces SRIM-2013 / TRIM physics
(amorphous targets) on many cores, and extends it with single-crystal silicon,
channeling and dose effects in the style of Crystal-TRIM and UT-MARLOWE.

The open-source package **lunasrim 1.0.0** (a verified bit-exact Python port of TRIM.exe
and SR Module) is kept **untouched** in `third_party/LunaSRIM-main` as the exact SRIM-2013
reference. Our engine (`openimplant/`) is built next to it and is checked against it.

Goals, in order:
1. Accuracy first. Nothing made up: every equation and parameter traces to a source
   that was actually read (SOURCES.md).
2. Same physics as SRIM-2013 where SRIM applies (amorphous targets), proven statistically.
3. Crystal, channeling and dose effects from published models (TU Wien MCIMPL theses,
   Hobler et al., Tian et al. / UT-MARLOWE), each step validated before the next.
4. Speed (numba, multi-core) without changing results.

## Rules (from the project prompt; keep them)
- R1 Never modify `third_party/LunaSRIM-main` (lunasrim). It is the frozen reference.
  `third_party/lunasrim-1.0.0.files.sha256` lists its file hashes.
- R2 Zero fabrication. Every equation and parameter must trace to a published source
  listed in SOURCES.md, with the place where it is used in the code.
- R3 Abstracts are not sources. Only text that was read in full (or the specific section
  read) counts. Say which.
- R4 If a detail is missing from every source we have read, write it into STATUS.md /
  MISSING.md as missing. Never guess it. If code needs a value anyway, it must be a
  clearly labelled choice of this code, an explicit user input, or refuse to run
  (example: `stopping='hobler'` refuses unless both unreadable choices are given).
- R5 Fitted parameters from a paper are labelled CALIBRATION and valid only for the
  species / conditions they were fitted for.
- R6 New physics options are OFF by default; switching them off must reproduce the
  previous results bit for bit (every gate re-checks this).
- R7 Every reported number carries a statistical error (batches / jackknife).
- Work one phase at a time: build, run its gate (validation script + log), update
  VALIDATION.md / PROVENANCE.md / MISSING.md / STATUS.md, then STOP and report.
- Paywalled papers are not taken from unauthorised copies.

## Folder structure
```
CLAUDE.md               this file
CONTINUE.md             where the work stands, what to do next (read first in a new session; a summary since 2026-11-17)
CONTINUE_HISTORY.md     the running notes of all sessions up to 2026-11-17 (details of single phases)
STATUS.md               done / not done / known issues / next milestone
SOURCES.md              source table (model -> code -> reference -> read? -> values)
SOURCES_SEARCH_LOG.md   earlier search notes (Phase 0-3), URLs, what was reachable (partly stale)
FILES.md                every file in the project with a one-line description
README.md               short usage examples
paper/                  draft manuscript (LaTeX source, reading copy, figures, CLAIMS.md); see paper/README.md
PHYSICS_REPORT.md       the physics in one document: every model, its equations, parameters, sources, assumptions and limits
INVENTORY.md            Phase 0 report (what lunasrim / SRIM contain, sha256 of the inputs)
PROVENANCE.md           every physics item -> source -> status, deliberate differences
VALIDATION.md           all gate results, per phase
SCORECARD.md            one page: every data set compared, setting, how well it fits (update with VALIDATION.md)
BENCHMARKS.md           speed measurements (cloud machine and the PC; crystal engine on the PC)
MISSING.md              sources and details still missing, per phase
openimplant/            the simulator (package)
  __init__.py           exports simulate, Target, Result
  __main__.py           command line: python -m openimplant run TRIM.IN ... | crystal ION KEV DOSE ... | amorphous ION KEV DOSE ... | mask-edge RUN_DIR ... | ui
  cli_amorphous.py      Phase 7c: the command `amorphous` (amorphous layers with a dose; a wrapper around tcad.run)
  selfcheck.py          Phase 8a: python -m openimplant.selfcheck (versions, lunasrim file hashes, two short runs against the reference PC)
  data/                 Phase 8a: silicon_density/ (tables, moved here from data/), selfcheck.json, lunasrim-1.0.0.files.sha256 (copy of third_party's list)
  splitting.py          Phase 9a: where to split trajectories (Schmidt's criterion on depth slabs; a pure function)
  progress.py           Phase 7d: progress of a run for the page (one line per dose step / stage; only when OPENIMPLANT_PROGRESS is set)
  webui.py              Phase 7: local page in the browser for the crystal command (standard library only, 127.0.0.1)
  engine.py             amorphous (TRIM) engine wrapper: Target (arrays from lunasrim's
                        TrimTarget), Result (tallies, errors), beam_directions (tilt,
                        twist, divergence), simulate()
  rng.py                TRIM's L'Ecuyer generator with jump-ahead: one stream per ion
  io.py                 summary.json / profiles.csv / ions.csv writer
  mask2d.py             Phase 6b: 2-D profile at a mask edge on a flat wafer (sum of point responses; post-processing)
  tcad.py               Phase 2: dose -> cm^-3, moments, Pearson curves, molecular ions,
                        implant sequences, moment tables
  crystal.py            Phases 3-4: (100) silicon crystal. Setup, simulate_si (perfect
                        crystal), implant_si (oxide + statistical dose model),
                        implant_kadm (kinetic accumulative damage model), Debye amplitude,
                        Lindhard k, Hobler parameters (UNVERIFIED)
  kernels/trim_kernel.py   numba port of lunasrim TrimEngine (types 1, 2, 3)
  kernels/crystal_kernel.py numba crystal transport: lattice partner search, simultaneous
                        collisions, thermal vibration, recoil cascades, damage hooks
  kernels/kadm.py       numba defect store, hopping, reactions, amorphisation (Tian 1998)
  validation/cases.py   Gate 1 test matrix -> lunasrim TrimInput
  validation/reference.py runs the untouched lunasrim engine and collects its tallies
  validation/compare.py statistical two-sample tests (z, permutation chi2, KS); single-run
                        errors for the crystal gates (jackknife, order statistics)
  tests/                pytest suite (177 tests)
validation/             gate scripts and their logs, per phase (phase0 ... phase9a); each phase from 5a on has a METRIC.md written before it was built
tools/                  make_zip.py, make_portable.py, portable/ (packaging, Phases 8a, 8b); dist/ (their output) is not in git
benchmarks/bench.py     speed vs lunasrim
examples/               Phase 2 demo script and its outputs
refs/                   PDFs and notes we hold (Tian 1998 full text, Crystal-TRIM manual,
                        Mori 2013 abstract, SRIM document contradictions)
third_party/            LunaSRIM-main (frozen reference), mytrim (INL, not read, not used)
pyproject.toml, requirements.txt, install_openimplant.bat, start_openimplant.bat, INSTALL.txt, tools/make_zip.py   packaging (Phase 8a); dist/ is not in git
tools/make_portable.py, tools/portable/ (start_openimplant.bat and PORTABLE.txt of the portable folder)   Phase 8b
```

## Environment used
numba 0.68.1, numpy 2.5.3, scipy 1.18.1, lunasrim 1.0.0 (the PyPI sdist has sha256
9b2ac99b60380f3bad384208bdedacdfb991268e103f348e1976e344cb59afed). Python: 3.13.18 on the cloud machine, 3.13.17 on the PC.
On the PC lunasrim is installed from the frozen copy in third_party; PyPI's differs from it in three files of lunasrim's
own web page only (all code and data files identical; STATUS.md 2026-11-14, VALIDATION.md Phase 8a).
Phases 0-4 were developed on a 2-core Linux cloud machine (Intel); Phase 5 runs on the user's PC
(Windows 11, Ryzen 7 7700, 32 GB; `.venv`, Python 3.13). BENCHMARKS.md has both machines.

## Install
```
pip install -r requirements.txt        # numpy 2.5.3, numba 0.68.1, scipy 1.18.1, lunasrim 1.0.0; Python 3.13
```
Portable folder (Phase 8b): `python tools/make_portable.py PATH/python-3.13.17-embed-amd64.zip` builds
dist/OpenImplant2-portable.zip (the embeddable Python is given as a file and checked by sha256; no download inside).
Packaging (Phase 8a): `python tools/make_zip.py --wheel` builds dist/OpenImplant2.zip (with install_openimplant.bat,
start_openimplant.bat, INSTALL.txt) and the wheel; nothing is uploaded. `python -m openimplant.selfcheck` checks a copy.
(or `pip install ./third_party/LunaSRIM-main`; do not edit it). Run everything from the
repository root so that `import openimplant` finds the package.

## Run
```
python -m openimplant run path/to/TRIM.IN -n 100000 -t 16 -o out      # amorphous, fast mode
python -m openimplant run path/to/TRIM.IN --sequential                 # random numbers as TRIM
python -m openimplant amorphous B 15 1e13 --substrate Si --layer SiO2,100 --tilt 7 --twist 30 -o out_a   # amorphous layers with a dose (cm^-3), no TRIM.IN needed
python -m openimplant crystal B 35 1e13 --depth 20000 --tilt 0 --twist 0 --oxide 16 --no-damage --preset boron_imsil -o out   # crystal
python -m openimplant crystal BF2 65 2e15 --depth 4000 --tilt 1 --twist 0 --preset boron_imsil --bf2-damage bohmayr -o out_bf2   # BF2 (boron atom only)
python -m openimplant crystal As 50 1e13 --depth 12000 --tilt 0 --twist 0 --oxide 5 --preset arsenic_weak --seed 1 2 --prior-damage out --prior-rule continue -o out2   # second implant into the wafer of an earlier run (folder out)
python -m openimplant crystal P 25 1e13 --depth 8000 --tilt 7 --twist 0 --oxide 10 --preset phosphorus_imsil --wafer 110 --flat 0,0,1 -o out_110   # other wafer orientation (the flat must be given)
python -m openimplant crystal B 15 1e13 --depth 4000 --no-damage --preset boron_imsil --save-ions -o out_m; python -m openimplant mask-edge out_m --opening=-500,500 --edge-angle 30 --mask-thickness 2000 --lateral=-1500,1500,50 --depth=0,3000,50   # 2-D map at a mask edge (Phase 7b)
python -m openimplant ui                                                # the page in the browser (or double-click start_openimplant.bat)
python examples/phase2_demo.py                                          # TCAD outputs demo
```
Python API: see README.md (`openimplant.simulate`, `openimplant.tcad.run`,
`openimplant.crystal.simulate_si / implant_si / implant_kadm`).

## Tests and gates
```
python -m pytest openimplant/tests -q                    # 177 tests; 5.5 min measured on the PC (Phase 9a)
python validation/phase0/compare.py As5_Si B100_SiO2     # lunasrim vs TRIM.exe files (cached runs)
python validation/phase1/sequential_check_v2.py third_party/LunaSRIM-main/tests/reference/*/TRIM.IN
python validation/phase1/make_refs.py 0 1 100            # reference runs (skips existing refs/*.npz)
python validation/phase1/gate1.py 10                     # statistical gate vs lunasrim (about 4 min)
python validation/phase1/determinism.py                  # 1/4/16 threads identical
python validation/phase2/gate2.py
python validation/phase3/gate3.py
python validation/phase4/gate4.py
python validation/phase4/gate_cascades.py
python validation/phase4/gate_kadm.py                    # about 15 min on 2 cores
python benchmarks/bench.py 1 8 16
python validation/phase5a/digitise.py            # Phase 5a: re-digitise the Tian 1998 SIMS curves
python validation/phase5a/compare.py decision    # then: veto, consistency (about 45 min in all, 16 threads)
python validation/phase5a/gate5a.py
python validation/phase5f/extract_cai.py; python validation/phase5f/compare_cai.py   # Phase 5f, about 35 min
python validation/phase5b/diagnose.py [amorphous_is_si=True]   # Phase 5b
python validation/phase5b/kadm_vs_sims.py        # about 15 min
python validation/phase5g/silicon_density.py     # Phase 5g step 1: silicon electron density
python validation/phase5g/random_stopping.py; python validation/phase5g/compare_density.py   # Phase 5g step 2, about 30 min
bash validation/phase5g/run_all.sh                 # Phase 5g: pytest, default-path regression, comparison
python validation/phase5h/extract_cai_sim.py; python validation/phase5h/gamma_parts.py; python validation/phase5h/electron_count.py   # Phase 5h diagnosis
python validation/phase5i/screen_oxide.py        # Phase 5i: screen-oxide trends (Park 1991), about 1.5 h
python validation/phase5j/read_fig324.py; python validation/phase5j/read_fig325.py; python validation/phase5j/book_recipe.py   # Phase 5j
bash validation/phase5k/run_all.sh                 # Phase 5k: tests, regression, Hobler-Murthy candidates vs SIMS (about 40 min)
python validation/phase5k/compare_hobler.py 51200 div0.5   # sensitivity rows: div0.5, div1.0, tilt0.5
python validation/phase5l/shapes.py; python validation/phase5l/divergence_110.py; python validation/phase5l/axis_110.py   # Phase 5l (<110> diagnosis)
python validation/phase5m/extract_cai_p.py; python validation/phase5m/predisclosure.py; python validation/phase5m/compare_p.py   # Phase 5m (phosphorus), about 45 min
python validation/phase5n/digitise_herzog.py; python validation/phase5n/compare_herzog.py   # Phase 5n (Herzog phosphorus), about 20 min
python validation/phase5o/digitise_hobler90.py; python validation/phase5o/compare_hobler90.py; python validation/phase5o/supplement.py   # Phase 5o (boron check), about 25 min
python validation/phase5p/tian_reruns.py; python validation/phase5p/park_preset.py   # Phase 5p (re-runs with the preset), about 1 h
python validation/phase5q/onset_flux.py; python validation/phase5q/retention.py; python validation/phase5q/amorph_switch.py   # Phase 5q (KADM boron diagnosis), about 40 min
cd validation/phase5r; python digitise_herzog_doses.py; python predisclosure.py; python compare_doses.py 400 204800   # Phase 5r (phosphorus dose dependence), about 30 min
python validation/phase5s/steps.py; python validation/phase5s/spot.py   # Phase 5s (dose-step convergence), about 30 min
python validation/phase5t/tian1997_steps.py     # Phase 5t ('tian1997' with 400 dose steps), about 15 min
bash validation/phase5u/regress.sh; python validation/phase5u/limits.py; python validation/phase5u/compare_inter.py steps; python validation/phase5u/compare_inter.py compare 400   # Phase 5u (added interstitials), about 40 min
python validation/phase5v/tian_inter.py; python validation/phase5v/oxide_row.py   # Phase 5v (interstitial mode on the Tian curves), about 25 min
python validation/phase5w/digitise_posselt.py; python validation/phase5w/compare_posselt.py steps; python validation/phase5w/compare_posselt.py compare   # Phase 5w (Posselt 2003, P 140 keV), about 40 min
python validation/phase5x/extract_cai_p10.py; python validation/phase5x/compare_cai_as.py   # Phase 5x (Cai arsenic, boron 5 keV), about 15 min
python validation/phase5y/layers.py              # Phase 5y (amorphous-layer thickness), about 5 min
python validation/phase5z/thickness.py check; python validation/phase5z/thickness.py   # Phase 5z (As thickness against Tian's points), about 5 min
python validation/phase5aa/extract_cai_p11.py; python validation/phase5aa/compare_p11.py   # Phase 5aa (As into amorphous Si; As 5 keV), about 5 min
bash validation/phase5ab/regress.sh; python validation/phase5ab/compare_h91.py   # Phase 5ab (Hobler-Poetzl 1991 boron sets), about 40 min
python validation/phase5ac/digitise_fig5.py; python validation/phase5ac/compare_111.py   # Phase 5ac (boron along <111>), about 15 min
python validation/phase5ad/read_fig4.py; python validation/phase5ad/compare_tilt.py   # Phase 5ad (tilt series near <111>), about 15 min
python validation/phase5ae/compare_fig10b.py     # Phase 5ae (boron 80 keV on axis, 2e15 / 5e15), about 10 min
python validation/phase5af/read_park.py; python validation/phase5af/compare_park.py   # Phase 5af (boron through screen oxides, magnitudes), about 10 min
python validation/phase5ag/read_park2.py; python validation/phase5ag/compare_park2.py   # Phase 5ag (boron 35 keV: bare / oxide / preamorphised), about 5 min
python validation/phase5ah/digitise_bef.py; python validation/phase5ah/trace_f.py; python validation/phase5ah/compare_bef.py; python validation/phase5ah/supplement.py   # Phase 5ah (Herzog panels b, e, f on (110) wafers), about 45 min
python validation/phase5ai/calib.py; python validation/phase5ai/twist_scale.py; python validation/phase5ai/calib_bef.py; python validation/phase5ai/scale_bef.py   # Phase 5ai (Herzog: wafer rotation, SIMS integrals), about 40 min
cd validation/phase5aj; python extract.py; cd ../..; python validation/phase5aj/compare_fzr.py; python validation/phase5aj/plot_fzr.py   # Phase 5aj (Posselt 2005: B 35 keV, As 50 keV on axis), about 1 h
bash validation/phase5ak/regress.sh; python validation/phase5ak/extract_seq.py; python validation/phase5ak/compare_seq.py   # Phase 5ak (implant sequences, prior_damage), about 45 min
python validation/phase5al/compare_as_tables.py   # Phase 5al (arsenic table readings against Posselt 2005), about 15 min
python validation/phase5am/compare_cai_damage.py; python validation/phase5am/addition.py   # Phase 5am (arsenic candidates with damage against Cai), about 10 min
bash validation/phase5an/regress.sh              # Phase 5an (presets phosphorus_imsil, arsenic_weak): tests and regression
bash validation/phase5ao/regress.sh; python validation/phase5ao/read_figs.py; python validation/phase5ao/compare_fig.py; python validation/phase5ao/addition.py; python validation/phase5ao/compare_dose.py; python validation/phase5ao/lowdose.py   # Phase 5ao (arsenic channel stopping), about 1 h
python validation/phase5ap/digitise.py; python validation/phase5ap/compare_bohmayr.py   # Phase 5ap (Bohmayr's SIMS profiles, 10 nm oxide), about 15 min; digitise.py needs the GIF figures in validation/phase5ap/runs/img
python validation/phase5ap/as30.py; python validation/phase5ap/their_sim.py; python validation/phase5aq/tilt_range.py   # Phase 5ap investigation and Phase 5aq (range against tilt angle), about 5 min
bash validation/phase5ar/regress.sh; python validation/phase5ar/digitise_tian7a.py; python validation/phase5ar/digitise_bohmayr_bf2.py; python validation/phase5ar/compare_bf2.py   # Phase 5ar (BF2, model A), about 20 min
python validation/phase5as/thickness_bf2.py check; python validation/phase5as/thickness_bf2.py   # Phase 5as (BF2 amorphous-layer thickness), about 3 min
python validation/phase5at/junction.py; python validation/phase5at/addition.py   # Phase 5at (junction depth against tilt, 0-60 deg), about 15 min
bash validation/phase5au/regress.sh; python validation/phase5au/reference.py; python validation/phase5au/thickness_ced.py; python validation/phase5au/check_fig54.py; python validation/phase5au/addition.py   # Phase 5au (amorphous layers by deposited energy), about 15 min
python validation/phase5av/scan.py               # Phase 5av (diagnosis: boron 10 keV at 15-30 deg tilt), about 10 min
python validation/phase5aw/digitise_klein.py; python validation/phase5aw/compare_klein.py   # Phase 5aw (boron at tilt 0 / 4 / 9 deg, Klein 1990), about 10 min
python validation/phase5ax/compare_conditions.py; python validation/phase5ax/plot_conditions.py   # Phase 5ax (the Klein curves with 10 A oxide and the stated divergence), 11 min of runs on the PC
python validation/phase5ay/digitise_gupta.py; python validation/phase5ay/compare_gupta.py; python validation/phase5ay/addition.py; python validation/phase5ay/plot_gupta.py   # Phase 5ay (BF2 35 keV dose series, Gupta 1992), a few minutes; the digitiser needs the PDF in refs/uploaded_2026-11-16
python validation/phase5az/subsets.py; python validation/phase5az/seeds.py; python validation/phase5az/screen.py; python validation/phase5az/rerun.py; python validation/phase5az/screen_generic.py   # Phase 5az (errors of level depths, screening, re-runs), about 40 min; needs the cached runs of Phases 5k, 5ar, 5aw, 5ax, 5ay
python validation/phase5ba/digitise_yang.py; python validation/phase5ba/compare_yang.py; python validation/phase5ba/plot_yang.py   # Phase 5ba (arsenic against tilt and rotation, Yang 1992), 43 min of runs; the digitiser needs the PDF in refs/uploaded_2026-11-16
python validation/phase5bb/read_fig4.py; python validation/phase5bb/compare_contours.py   # Phase 5bb (Gupta Fig. 4: concentration at fixed depth against tilt), 56 min of runs
python validation/phase5bd/digitise_klein91.py; python validation/phase5bd/compare_klein91.py   # Phase 5bd (boron 15 keV on axis, dose series, Klein 1991), about 15 min; the digitiser needs the PDF in refs/uploaded_2026-11-16
bash validation/phase5be/regress.sh; python validation/phase5be/compare_cone.py   # Phase 5be (cone model of the beam divergence, opt-in), about 15 min
python validation/phase5bg/compare_rbs.py        # Phase 5bg (damage profile against RBS, Tian 1998); then python validation/phase5bg/overlay_rbs.py
bash validation/phase5bh/regress.sh; python validation/phase5bh/verify_wafer.py; python validation/phase5bh/diagnose.py; python validation/phase5bh/verify_more.py   # Phase 5bh (wafer orientation option), about 25 min
python validation/phase5bi/rerun_wafers.py      # Phase 5bi (Phases 5ac and 5ah with the real wafer option), 16 min of runs
python validation/phase5bj/cai_110.py           # Phase 5bj (boron along <110> on a real (110) wafer); then python validation/phase5bj/addition.py
python validation/phase5bk/digitise_hobler95.py; python validation/phase5bk/compare_hobler95.py geometry; python validation/phase5bk/compare_hobler95.py; python validation/phase5bk/addition.py; python validation/phase5bk/plot_hobler95.py   # Phase 5bk (boron 20 keV on real (110) / (100) wafers, Hobler 1995), about 35 min; the digitiser needs the PDF in refs/uploaded_2026-11-16
python validation/phase5bl/rule_scan.py; python validation/phase5bm/read_bands.py; python validation/phase5bn/thickness_low.py; python validation/phase5bn/addition.py; python validation/phase5bn/addition2.py   # Phases 5bl (boron de-channeling strength on two data sets; needs the cached runs of 5bd and 5bk), 5bm (Yang 1996 Fig. 7: not digitisable), 5bn (BF2 thin layers), about 25 min
bash validation/phase6a/regress.sh; python validation/phase6a/gate6a.py; python validation/phase6a/addition.py   # Phase 6a (trajectory splitting, opt-in), about 30 min + 5 min + 3 min
python validation/phase6b/read_hp91.py; python validation/phase6b/gate6b.py; python validation/phase6b/plot_maps.py   # Phase 6b (2-D profile at a mask edge), about 12 min; the reader needs the PDF in refs/IEEE
bash validation/phase7/cli_unchanged.sh DIR   # Phase 7: command line unchanged (DIR holds the output saved before the change; see the script)
powershell -File validation\phase7\stop_server.ps1   # Phase 7: a run in progress ends with the page's server (Windows)
bash validation/phase7/cli_unchanged.sh DIR > validation/phase7b/cli_unchanged.log; python -m pytest openimplant/tests/test_phase7b.py openimplant/tests/test_phase7b_page.py -q   # Phase 7b (mask-edge command, map in the page), about 1.5 min
bash validation/phase7c/unchanged.sh DIR; python validation/phase7c/binding_energies.py; python validation/phase7c/binding_energies_split.py; python -m pytest openimplant/tests/test_phase7c.py openimplant/tests/test_phase7c_page.py -q   # Phase 7c (amorphous command and page; DIR: see the script)
bash validation/phase7d/unchanged.sh DIR; python -m pytest openimplant/tests/test_phase7d.py openimplant/tests/test_phase7d_page.py -q   # Phase 7d (progress of a run in the page; DIR: see the script), about 3 min
python -m pytest openimplant/tests/test_phase7e_page.py -q   # Phase 7e (a TRIM.IN file run from the page), about 20 s; python validation/phase7e/overlay_check.py TRIMIN_RUN AMORPHOUS_RUN compares two runs of the page
python tools/make_zip.py --wheel; bash validation/phase8a/fresh_install.sh WORK BEFORE > validation/phase8a/fresh_install.log 2>&1   # Phase 8a (packaging): fresh installs of the zip and the wheel in the empty folder WORK against BEFORE = python validation/phase8a/outputs.py BEFORE TRIM.IN from the repository; about 10 min, needs the internet
python tools/make_portable.py EMBED_ZIP; python validation/phase8b/inspect_portable.py dist/OpenImplant2-portable.zip; bash validation/phase8b/check_portable.sh WORK BEFORE   # Phase 8b (portable folder): WORK empty, BEFORE as in Phase 8a; about 10 min
bash validation/phase9a/regress.sh; python validation/phase9a/recheck.py; python validation/phase9a/gate9a.py unbiased; python validation/phase9a/gate9a.py damage; python validation/phase9a/gate9a.py determinism; python validation/phase9a/addition.py 64   # Phase 9a (adaptive trajectory splitting, opt-in), about 30 min + 10 min + 15 min + 20 min + 1 min + 60 min
```
After any change to a kernel: rerun pytest and the gates of all earlier phases; with the
new option off they must give the same numbers / hashes as before.

## How a phase was run in this project
Phases 0-4 (2026-11): the user asked for a detailed prompt, sent it back, then said "go"; each phase ended with a gate,
updated documents, a zip, and a STOP for review.
Since 2026-11-15 (the user's standing instruction; CONTINUE.md, section 3): phase after phase without waiting for "go";
each phase: METRIC.md committed first, build, gate, a review, documents, fast-forward master, push. No zip per phase.
Stop when the user says stop, and then ask before starting anything.
