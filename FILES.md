# FILES

Every file in the project with a one-line description.
Two folders are third-party copies, not created by us, and are listed as folders only:
- `third_party/LunaSRIM-main/` - lunasrim 1.0.0, the frozen SRIM-2013 reference (never edit; hashes in third_party/lunasrim-1.0.0.files.sha256)
- `third_party/mytrim/` - mytrim (Idaho National Laboratory, LGPL 2.1), downloaded, not read, not used

Not included (from earlier in the chat, superseded): the OpenImplant 0.1/0.2 prototype, the PySRIM Phase 0 notes, the SRIM-2013 package itself and its wine set-up.

Total files listed below: 589

| File | Description |
|---|---|
| `FILES.md` | this list |
| `BENCHMARKS.md` | speed measurements (2-core cloud machine) |
| `CLAUDE.md` | handoff: what the project is, rules, structure, how to run and test |
| `INVENTORY.md` | Phase 0 report: contents of lunasrim and SRIM package, hashes, what is verified |
| `MISSING.md` | sources and details still missing, by phase (sections A-D partly from Phase 0) |
| `PROVENANCE.md` | every physics item -> source -> status; deliberate differences from the reference |
| `README.md` | short install and usage examples per phase |
| `SOURCES.md` | handoff: table model -> code -> source -> read? -> parameter values |
| `SOURCES_SEARCH_LOG.md` | earlier source-search notes (Phases 0-3), partly out of date |
| `STATUS.md` | handoff: done / not done / known issues / open questions / next milestone |
| `VALIDATION.md` | all gate results, Phases 1-4c |
| `benchmarks/bench.py` | speed benchmark vs lunasrim |
| `benchmarks/bench_cloud_2core.log` | benchmark result on the 2-core cloud machine |
| `examples/As_Si_moments.csv` | demo output: As in Si moment table vs energy and tilt |
| `examples/BF2_65keV_1e15.csv` | demo output: B and F concentration profiles |
| `examples/phase2_demo.log` | output of the demo |
| `examples/phase2_demo.py` | demo: BF2 implant through oxide, As moment table |
| `openimplant/__init__.py` | package entry: simulate, Target, Result, version |
| `openimplant/__main__.py` | command line: python -m openimplant run TRIM.IN |
| `openimplant/crystal.py` | Phases 3-4: silicon crystal setup, simulate_si, implant_si, implant_kadm, Debye, Hobler (unverified) |
| `openimplant/engine.py` | amorphous engine wrapper: Target, Result (tallies + errors), beam_directions, simulate |
| `openimplant/io.py` | writes summary.json, profiles.csv, ions.csv |
| `openimplant/rng.py` | TRIM's random generator seeds and jump-ahead (one stream per ion) |
| `openimplant/tcad.py` | Phase 2: concentration, moments, Pearson, molecular ions, sequences, moment tables |
| `openimplant/kernels/__init__.py` | package marker |
| `openimplant/kernels/crystal_kernel.py` | numba crystal transport, cascades, damage and KADM coupling |
| `openimplant/kernels/kadm.py` | numba defect store, diffusion, reactions, amorphisation (Tian 1998) |
| `openimplant/kernels/trim_kernel.py` | numba port of the TRIM transport loop (types 1, 2, 3) |
| `openimplant/tests/__init__.py` | package marker |
| `openimplant/tests/test_phase1.py` | tests: RNG, ion-by-ion vs lunasrim (46 inputs), threads, types 4-8 refused |
| `openimplant/tests/test_phase2.py` | tests: tilt/twist directions, BF2 split, Pearson, dose integral |
| `openimplant/tests/test_phase3.py` | tests: Debye, channeling, every-atom-once, implant_si, cascades, KADM bookkeeping |
| `openimplant/validation/__init__.py` | package marker |
| `openimplant/validation/cases.py` | Gate 1 test matrix and TRIM input builder |
| `openimplant/validation/compare.py` | statistical two-sample tests between runs; single-run errors (jackknife, order statistics, KADM amorphous depth) for the crystal gates |
| `openimplant/validation/reference.py` | runs the untouched lunasrim engine and collects its tallies |
| `refs/Cms.pdf` | Crystal-TRIM manual |
| `refs/Mori2013_JSAP_28p-G7-2_abstract.pdf` | Mori and Koike 2013 abstract (supplied by the user) |
| `refs/SRIM_DOC_CONTRADICTIONS.md` | Phase 0 notes on contradictions inside SRIM documents |
| `refs/Tian1998_KADM_IEEE_TED45_1226.pdf` | Tian et al. 1998 full text (supplied by the user) |
| `third_party/lunasrim-1.0.0.files.sha256` | sha256 of every lunasrim file (proves it is untouched) |
| `validation/phase2_determinism_after_change.log` | Phase 1 hashes unchanged after the Phase 2 kernel change |
| `validation/phase0/compare.py` | compares lunasrim and TRIM.exe output files line by line |
| `validation/phase0/lunasrim_tests.log` | lunasrim test suite result (125 passed) |
| `validation/phase0/trimexe_vs_lunasrim.txt` | Phase 0 summary of lunasrim vs TRIM.exe |
| `validation/phase0/trimexe_vs_lunasrim_8cases.txt` | per-file comparison of the 8 cases |
| `validation/phase0/lunasrim_runs/run_one.sh` | runs lunasrim on one TRIM.exe reference case |
| `validation/phase0/lunasrim_runs/As100_Si/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As100_Si_KP/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/As5_Si/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B1000_Si_KP/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_Si/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B100_SiO2/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/B10_Si/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/TRIM.IN` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/log.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/E2RECOIL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/IONIZ.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/LATERAL.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/NOVAC.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/PHONON.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/RANGE.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/RANGE_3D.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/TDATA.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/lunasrim_runs/P100_Si/out/VACANCY.txt` | lunasrim output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As100_Si_KP/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/As5_Si/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B1000_Si_KP/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_Si/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B100_SiO2/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/B10_Si/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/E2RECOIL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/IONIZ.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/LATERAL.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/NOVAC.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/PHONON.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/RANGE.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SR.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/TDATA.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/TRIM.IN` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/TRIMAUTO` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/TRIMAUTO.TXT` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/VACANCY.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/case.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/done.json` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Outputs/RANGE_3D.txt` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Outputs/SRIM Outputs.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/E2RECOIL.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/IONIZ.SAV` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/Ioniz3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/NOVAC.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/NoVac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/PHONON.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/Phonon3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/Range3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/Recoil3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/SPUTTER.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/SRIM Restore.rtf` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/STOPPING.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/TDATA.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/TRIMIN.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/VACANCY.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/Vac3D.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/XRANGE.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/YZRADIAL#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase0/trimexe_runs/P100_Si/SRIM Restore/YZRANGE#.sav` | TRIM.exe (SRIM-2013) output of one Phase 0 reference case |
| `validation/phase1/bias_probe.log` | result of the bias probe |
| `validation/phase1/bias_probe.py` | 2.4 M-ion samples to settle the P 300 keV range question |
| `validation/phase1/determinism.log` | determinism result |
| `validation/phase1/determinism.py` | checks identical results on 1/4/16 threads |
| `validation/phase1/gate1.log` | Gate 1 result |
| `validation/phase1/gate1.py` | Gate 1: statistical comparison fast engine vs lunasrim |
| `validation/phase1/make_refs.log` | reference-run log (part 1) |
| `validation/phase1/make_refs.py` | makes the lunasrim reference runs of the Gate 1 matrix |
| `validation/phase1/make_refs_b.log` | reference-run log (part 2) |
| `validation/phase1/pytest.log` | test run during Phase 1 |
| `validation/phase1/recheck.py` | independent repeat of a case flagged in Gate 1 |
| `validation/phase1/recheck_KP_P300_Si.log` | repeat of P 300 keV |
| `validation/phase1/recheck_KP_Sb100_Si.log` | repeat of Sb 100 keV |
| `validation/phase1/sequential_46.log` | ion-by-ion result, 46 lunasrim inputs |
| `validation/phase1/sequential_8.log` | ion-by-ion result, 8 TRIM.exe cases |
| `validation/phase1/sequential_P100.log` | ion-by-ion result, P 100 keV case |
| `validation/phase1/sequential_check.py` | ion-by-ion check vs lunasrim (first version) |
| `validation/phase1/sequential_check_v2.py` | ion-by-ion check vs lunasrim (EXYZ switched off) |
| `validation/phase1/streams_check.log` | result of the streams check |
| `validation/phase1/streams_check.py` | sequential vs per-ion random streams, high statistics |
| `validation/phase1/gate1/FC_Ar20_Ge.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_As100_W_SiO2_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_As10_Si_7deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_As40_SiO2_Si_45deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_B200_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_B30_SiO2.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_B5_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_He10_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_P20_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_Sb30_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_Si15_Si3N4.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/FC_Xe50_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_Ar100_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_As150_W_SiO2_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_As2_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_As40_SiO2.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_As500_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_As50_Si_7deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_As80_Ge.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B100_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B100_W_SiO2_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B10_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B15_SiO2_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B1_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B2000_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B20_SiO2.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B30_Si_45deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_B40_Ge_7deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_Ge20_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_H200_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_H5_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_He2000_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_He50_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_In150_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_P100_SiO2_Si_7deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_P300_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_P30_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_P50_Si3N4.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_Sb100_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_Si60_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/KP_Xe300_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/ML_Ar0p5_W.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/ML_Ar1_Si.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/ML_Ar2_Si_45deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/ML_As3_Si_7deg.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/ML_B1_SiO2.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/ML_Xe5_Ge.json` | Gate 1 test records for one case (name = case) |
| `validation/phase1/gate1/_summary.json` | Gate 1 summary per case |
| `validation/phase1/refs/FC_Ar20_Ge.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_Ar20_Ge.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_As100_W_SiO2_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_As100_W_SiO2_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_As10_Si_7deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_As10_Si_7deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_As40_SiO2_Si_45deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_As40_SiO2_Si_45deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_B200_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_B200_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_B30_SiO2.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_B30_SiO2.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_B5_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_B5_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_He10_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_He10_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_P20_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_P20_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_Sb30_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_Sb30_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_Si15_Si3N4.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_Si15_Si3N4.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/FC_Xe50_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/FC_Xe50_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_Ar100_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_Ar100_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_As150_W_SiO2_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_As150_W_SiO2_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_As2_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_As2_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_As40_SiO2.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_As40_SiO2.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_As500_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_As500_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_As50_Si_7deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_As50_Si_7deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_As80_Ge.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_As80_Ge.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B100_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B100_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B100_W_SiO2_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B100_W_SiO2_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B10_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B10_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B15_SiO2_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B15_SiO2_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B1_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B1_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B2000_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B2000_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B20_SiO2.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B20_SiO2.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B30_Si_45deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B30_Si_45deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_B40_Ge_7deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_B40_Ge_7deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_Ge20_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_Ge20_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_H200_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_H200_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_H5_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_H5_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_He2000_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_He2000_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_He50_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_He50_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_In150_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_In150_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_P100_SiO2_Si_7deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_P100_SiO2_Si_7deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_P300_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_P300_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_P30_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_P30_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_P50_Si3N4.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_P50_Si3N4.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_Sb100_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_Sb100_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_Si60_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_Si60_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/KP_Xe300_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/KP_Xe300_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/ML_Ar0p5_W.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/ML_Ar0p5_W.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/ML_Ar1_Si.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/ML_Ar1_Si.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/ML_Ar2_Si_45deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/ML_Ar2_Si_45deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/ML_As3_Si_7deg.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/ML_As3_Si_7deg.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/ML_B1_SiO2.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/ML_B1_SiO2.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase1/refs/ML_Xe5_Ge.TRIM.IN` | TRIM input of one Gate 1 reference case |
| `validation/phase1/refs/ML_Xe5_Ge.npz` | lunasrim reference tallies of one Gate 1 case |
| `validation/phase2/gate2.log` | Gate 2 result |
| `validation/phase2/gate2.py` | Gate 2: TCAD outputs consistency |
| `validation/phase3/gate3.log` | Gate 3a result |
| `validation/phase3/gate3.py` | Gate 3a: perfect crystal, channeling |
| `validation/phase4/gate4.log` | Gate 3b/4a result |
| `validation/phase4/gate4.py` | Gate 3b/4a: oxide on the crystal, statistical dose model |
| `validation/phase4/gate_cascades.log` | Gate 4b result |
| `validation/phase4/gate_cascades.py` | Gate 4b: recoil cascades in the crystal |
| `validation/phase4/gate_kadm.log` | Gate 4c result |
| `validation/phase4/gate_kadm.py` | Gate 4c: kinetic accumulative damage model |
| `validation/phase4/kadm_boron_sensitivity.log` | boron onset vs flux and cell size |
| `validation/phase4/kadm_series.npz` | saved KADM dose-series profiles (As, P, B) |

## Added by the PC run (2026-11-14)
| File | Description |
|---|---|
| `.venv/` | Python 3.13 virtual environment used on the user's PC (not part of the source) |
| `validation/pc_run/run_all.sh` | runs every gate and the benchmark on the PC, one log per step |
| `validation/pc_run/phase0_rerun.py` | runs lunasrim on the 8 TRIM.exe inputs and compares line by line |
| `validation/pc_run/phase0/` | lunasrim outputs of that re-run |
| `validation/pc_run/seed_spread.py` | seed spread of the crystal-gate numbers that moved most between machines |
| `validation/pc_run/*.log`, `timings.txt` | PC logs of pytest, lunasrim tests, every gate, seed spread, benchmark |
| `validation/pc_run/gate1_json/`, `kadm_series.npz` | PC outputs of gate1.py and gate_kadm.py (cloud versions kept in place) |
| `validation/pc_run/error_check.py`, `error_check_orderstat.py`, `error_check_amorph.py` (+ .log) | error methods of the crystal gates checked against 10 independent seeds |
| `validation/pc_run/errors/` | crystal gates and pytest re-run after the errors were added (run.sh, logs, kadm_series.npz) |
| `prompts/PHASE5A_SIMS_PROMPT.md` | draft prompt for Phase 5a (SIMS comparison, channel-stopping choice), for review |
| `refs/TIAN1998_FIGURES.md` | inventory of Tian 1998 Figs. 1-11 and their conditions (Phase 5a) |
| `validation/phase5a/digitise.py` | digitiser of the dashed SIMS curves (calibration, extraction, overlays) |
| `validation/phase5a/pages/`, `tian1998_text.txt` | Tian 1998 pages at 300 dpi and its text layer |
| `validation/phase5a/overlays/` | digitised points drawn on each figure |
| `validation/phase5a/METRIC.md` | comparison metric and decision rule, fixed before the comparison |
| `validation/phase5a/regress/` | earlier gates re-run after the Phase 5a code changes |
| `data/tian1998/` | digitised SIMS curves (CSV) and per-figure calibration (JSON) |
| `validation/phase5a/compare.py`, `compare_*.log`, `compare_*.json` | simulations against the SIMS curves per METRIC.md (decision, veto, consistency stages) |
| `validation/phase5a/gate5a.py`, `gate5a.log` | Gate 5a |
| `validation/phase5b/diagnose.py` (+ logs) | extra interstitial atoms seen by the ions in implant_kadm versus dose, with and without amorphous_is_si |
| `validation/phase5b/kadm_vs_sims.py` (+ log, json) | implant_kadm with amorphous_is_si against the SIMS curves (Phase 5a metric) and the amorphous depth series |
| `validation/phase5b/gate_kadm_default.log`, `determinism.log`, `kadm_series.npz` | default path re-run after the kernel change (identical to validation/pc_run) |
| `validation/phase5c/rbs_compare.py` (+ log) | KADM amorphisation by Tian's measure against the digitised RBS edges of Fig. 2(b) |
| `validation/phase5d/retention_scan.py`, `normalisation_scan.py` (+ logs) | sensitivity of the As amorphous layer to model settings and to the unstated normalisation |
| `refs/TIAN1997_SISPAD_NOTES.md` | notes on Tian et al., SISPAD 1997 (UT-MARLOWE Kinchin-Pease damage model), read from the open TU Wien archive |
| `validation/phase5e/tian1997_vs_data.py` (+ log), `gate4_default.log`, `determinism.log` | Tian 1997 dose model against SIMS and RBS; default-path regression |
| `refs/Phenomenological electronic stopping power model.pdf` | Cai et al., arXiv physics/9901056 (supplied by the user) |
| `refs/crystal-trim results for P channeling.pdf` | Posselt et al., Appl. Phys. Lett. 83, 545 (2003) (supplied by the user; copyrighted) |
| `refs/CAI1999_POSSELT2003_NOTES.md` | notes on both papers |
| `paper/` (`openimplant2.tex`, `openimplant2.html`, `figures/`, `make_figures.py`, `figlib.py`, `tex2html.py`, `CLAIMS.md`, `README.md`) | draft manuscript for a journal (2026-11-17): LaTeX source (not compiled here), a reading copy with rendered equations, seven figures made from stored runs with their plotted values, and the table of where every number comes from |
| `PHYSICS_REPORT.md` | report for the reader: what the software is and how its physics works (models, equations, parameters with their sources, assumptions, limits), written 2026-11-17 from the code and the documents |
| `CONTINUE.md` | current state and next steps, for resuming in a new session (rewritten as a summary on 2026-11-17) |
| `CONTINUE_HISTORY.md` | the running notes of all sessions up to 2026-11-17, unchanged (the former CONTINUE.md) |
| `.gitattributes`, `.gitignore` | every file is stored byte for byte (no line-end conversion); what stays out of git (environment, runs, `dist/`, papers) |
| `data/cai1999/` | boron SIMS curves of Cai et al. arXiv physics/9901056 Figs. 1-3, from vector paths |
| `validation/phase5f/` | extract_cai.py, METRIC.md, compare_cai.py (+ log, json), vector_dump.py |
| `refs/IEEE_PAPERS_NOTES.md` | first-pass notes on the 29 papers in refs/IEEE/ (PDFs not in git) |
| `validation/phase5g/atom.py` | self-consistent atom solver (LDA for validation against NIST, Hartree-Fock-Slater for the model) |
| `validation/phase5g/silicon_density.py` (+ log) | crystalline silicon electron density and its checks against published numbers |
| `openimplant/data/silicon_density/` (until Phase 8a: `data/silicon_density/`; moved into the package so that an installed copy has it; files unchanged) | radial density tables inside the muffin-tin sphere and the interstitial background |
| `validation/phase5g/random_stopping.py` (+ log) | cell-averaged boron stopping of each density-stopping variant against SRIM-2013 |
| `validation/phase5g/METRIC.md` | metric and decision rule for the Phase 5g comparison, fixed before it |
| `validation/phase5g/compare_density.py` (+ log, json) | density-stopping variants against the Cai boron SIMS curves (runs cached in validation/phase5g/runs, not in git) |
| `validation/phase5g/run_all.sh` | pytest, default-path regression and the comparison in one run |
| `validation/phase5g/pytest.log`, `regress_*.log` | pytest and default-path regression (determinism, gate3, gate4) after the kernel change |
| `validation/phase5h/list_thin.py` | lists the thin vector paths in Cai Figs. 1-3 (finding the simulated curves) |
| `validation/phase5h/extract_cai_sim.py` (+ cai_sim_levels.log) | Cai's own simulated curves; their depths at the Phase 5f levels against SIMS and against our Phase 5g runs |
| `data/cai1999/figN_sim_EkeV.csv` | Cai et al. simulated curves (thin lines), Figs. 1-3 |
| `validation/phase5h/gamma_parts.py` (+ log) | boron effective charge fraction piece by piece: Cai, SRIM textbook, SRIM-2013 implied |
| `validation/phase5h/electron_count.py` (+ log) | diagnostic: stopping with Cai's 0.798-electron readings of the silicon density |
| `validation/phase5i/METRIC.md` | Phase 5i metric (screen-oxide trends of Park et al. 1991), fixed before any run |
| `validation/phase5i/screen_oxide.py` (+ log, json) | Phase 5i gate: implant_si through 0-40 nm oxide at 0/0 and 7/30, 35 and 80 keV (runs cached in validation/phase5i/runs, not in git) |
| `validation/phase5j/read_fig324.py` (+ log) | reads the fitted screening-length curve of SRIM textbook Fig. 3-24 from the scan |
| `validation/phase5j/read_fig325.py` (+ log) | reads the per-ion screening-length factors of Fig. 3-25 (nitrogen check, boron value) |
| `validation/phase5j/book_recipe.py` (+ log) | SRIM textbook heavy-ion recipe for boron in Si against SRIM-2013; gamma with local Fermi velocities |
| `validation/phase5k/METRIC.md` | Phase 5k metric (Phase 5f rule), candidates K1 / K2, disclosure; fixed before the comparison |
| `validation/phase5k/predisclosure.py` (+ log) | stopping numbers of K1 / K2 without SIMS: random vs SRIM, axis / random, Bethe-Bloch term, conservation check |
| `validation/phase5k/compare_hobler.py` (+ logs, json; rows nominal, div0.5, div1.0, tilt0.5) | K1 / K2 against the Cai boron SIMS curves (runs cached in validation/phase5k/runs, not in git) |
| `validation/phase5k/report_110.py` (+ log) | reported only: the emulated <110> case |
| `validation/phase5k/run_all.sh`, `pytest.log`, `regress_*.log` | tests and default-path regression after the kernel change |
| `validation/phase5k/clause3.py` (+ log) | clause 3 of the Phase 5f rule applied to the sensitivity rows, level by level |
| `validation/phase5l/shapes.py` (+ log) | <110>: profile shapes of SIMS, Cai's simulation and our runs at fixed depths |
| `validation/phase5l/divergence_110.py` (+ log) | <110>: effect of beam divergence, vibration amplitude and oxide on the deep plateau |
| `validation/phase5l/axis_110.py` (+ log) | stopping on the <100> and <110> axes relative to random with the IMSIL boron set |
| `validation/phase5m/extract_cai_p.py` (+ log), `list_paths.py` | phosphorus curves of Cai et al. (arXiv physics/9901057) from the PDF vector paths |
| `data/cai1999p/` | those curves: SIMS, Cai's BCA and MD simulations, per figure; extract.json |
| `validation/phase5m/METRIC.md`, `predisclosure.py` (+ log) | Phase 5m metric and pre-comparison stopping numbers |
| `validation/phase5m/compare_p.py` (+ log, json), `pytest.log` | phosphorus candidates against the SIMS curves, three divergence rows (runs cached in validation/phase5m/runs, not in git) |
| `validation/phase5n/digitise_herzog.py` (+ log), `overlays/` | digitiser of the lowest-dose SIMS curves of Herzog et al. 1995 Fig. 1 (panels a, c, d); overlays for inspection |
| `data/herzog1995/` | those curves and digitise.json (frame, axis calibration, coverage) |
| `validation/phase5n/METRIC.md`, `compare_herzog.py` (+ log, json) | Phase 5n metric and comparison (runs cached in validation/phase5n/runs, not in git) |
| `validation/phase5o/digitise_hobler90.py` (+ log), `overlays/` | falling edges of the boron <100> SIMS profiles of Hobler et al. ESSDERC 90 Fig. 6 |
| `data/hobler1990/` | those edges (four energies) and digitise.json |
| `validation/phase5o/METRIC.md`, `compare_hobler90.py` (+ log, json), `supplement.py` (+ log) | Phase 5o metric, comparison, and the per-candidate evaluation of the 1e3 level (runs cached, not in git) |
| `validation/phase5p/METRIC.md` | what the dose-dependent re-runs compare, fixed before the runs |
| `validation/phase5p/tian_reruns.py` (+ log, json) | Tian 1998 boron curves, statistical model and KADM, default stopping (cached) vs preset |
| `validation/phase5p/park_preset.py` (+ log, json) | Phase 5i screen-oxide tests with the preset |
| `validation/phase5q/onset_flux.py` (+ log) | boron amorphisation in implant_kadm against the beam current |
| `validation/phase5q/retention.py` (+ log) | retained fraction of generated defect pairs per species and dose |
| `validation/phase5q/amorph_switch.py` (+ log, json) | diagnostic: Fig. 9(a) boron tails with the amorphisation criterion at 10 %, 30 %, off |
| `validation/phase5r/METRIC.md` | Phase 5r metric (phosphorus dose dependence, Herzog 1995), fixed before the runs; addendum on dose steps and ions |
| `validation/phase5r/digitise_herzog_doses.py`, `seeds.json` (+ log, overlays) | digitiser of the two higher-dose SIMS curves of Herzog Fig. 1 a, c (line following from seeds; common tail of panel c) |
| `data/herzog1995/*_sims_middose.csv`, `*_sims_highdose.csv`, `c_sims_merged_tail.csv`, `digitise_doses.json` | those curves |
| `validation/phase5r/common.py` | candidates D0-D3, levels, runs (cached, not in git), ratios with jackknife errors |
| `validation/phase5r/predisclosure.py` (+ log, json), `steps800.log`, `steps800_204800.log` | de-channeling probability against dose; dose-step convergence (50 / 200 / 400 / 800) |
| `validation/phase5r/compare_doses.py` (+ log, json) | the comparison and the rule |
| `validation/phase5r/pytest.log`, `regress_gate4.log` | tests and default-path regression |
| `validation/phase5s/METRIC.md` | Phase 5s: what is re-run and what counts as converged, fixed before the runs |
| `validation/phase5s/steps.py` (+ log, json), `chunk_check.log` | Tian curves, statistical model, srim and preset, 50 / 200 / 400 dose steps (runs cached, not in git) |
| `validation/phase5s/steps800.py` (+ log) | addition: 800 steps on the four curves that agreed only within their errors |
| `validation/phase5s/spot.py` (+ log) | spot checks of the low-dose callers, 50 against 400 steps |
| `validation/phase5s/gate4_default400.log`, `pin_check.log`, `regress_gate3.log` | gate4 with the new default of 400 dose steps: the reference from 2026-11-15 on |
| `validation/phase5t/METRIC.md`, `tian1997_steps.py` (+ log, json) | Phase 5t: the Phase 5e comparison of damage_model='tian1997' with 50 / 400 (/ 800) dose steps (runs cached, not in git) |
| `validation/phase5u/METRIC.md` | Phase 5u: the added-interstitial mode, its choices, and the comparison (= Phase 5r), fixed before the runs |
| `validation/phase5u/limits.py` (+ log) | limit checks of kernel dmode 1 without data (no damage; fully damaged; encounter rate) |
| `validation/phase5u/compare_inter.py` (+ steps.log, compare_inter.log, json) | dose-step precondition and the Herzog comparison for I1 / I2 (runs cached in validation/phase5r/runs) |
| `validation/phase5u/regress.sh`, `pytest.log`, `regress_*.log`, `stopping_regress.log` | tests and default-path regression after the kernel change |
| `validation/phase5v/METRIC.md`, `tian_inter.py` (+ log, json) | Phase 5v: interstitial mode (J1, J2) against the default rule on the 13 Tian curves (runs cached, not in git) |
| `validation/phase5v/weak_rule.py` (+ log) | addition: old rule with rho_a = 2 N_Si against the mode (same behaviour); 1600-step check |
| `validation/phase5v/oxide_row.py` (+ log) | addition: near-axis high-dose curves with a 16 A oxide (sensitivity row) |
| `validation/phase5w/METRIC.md` | Phase 5w: Posselt 2003 comparison (hot curves without damage; RT curves with damage), fixed before the runs |
| `validation/phase5w/digitise_posselt.py`, `curves.json` (+ log, overlays) | digitiser of the eight SIMS curves (line following in columns or rows, segments) |
| `data/posselt2003/` | the eight curves (depth nm, log10 concentration) and digitise.json |
| `validation/phase5w/weak_rule.py` (+ log) | addition: old rule with rho_a = 2 N_Si on the two on-axis RT curves |
| `validation/phase5w/compare_posselt_v1.log`, `_v1.json` | the comparison as first run, before the digitising gap of one curve was closed |
| `validation/phase5w/compare_posselt.py` (+ steps.log, compare_posselt.log, json) | step check and comparison (runs cached, not in git) |
| `validation/phase5x/METRIC.md` | Phase 5x: arsenic (stopping candidates, damage at 1e13) and boron 5 keV against Cai Figs. 4-6, fixed before the runs |
| `validation/phase5x/extract_cai_p10.py` (+ log) | vector-path extraction of Cai Figs. 4-6 (data/cai1999/fig4_*, fig5_*, fig6_*) |
| `validation/phase5x/absolute_levels.py` (+ log) | addition: Part 2 at absolute concentrations, simulated maxima, 0.5 deg divergence row |
| `validation/phase5x/compare_cai_as.py` (+ log, json) | the comparison (runs cached, not in git) |
| `validation/phase5y/sensitivity.py` (+ log) | addition: thickness against the criterion (0.1-0.4 N_Si), lower arsenic doses, boron, weak rule on axis |
| `validation/phase5y/METRIC.md`, `layers.py` (+ log, json) | Phase 5y: amorphous-layer thickness of the dose model against Posselt's 280 nm and Tian's arsenic values |
| `data/tian1998/fig3_thickness_points.csv` | Tian Fig. 3: 13 measured arsenic thickness points, read on the page image (positions and calibration in the file) |
| `validation/phase5z/degeneracy.py` (+ log), `thickness_v1.log` | addition: criterion 0.4 = f_rec 0.92 at criterion 0.2; the first run before one data value was corrected |
| `validation/phase5z/METRIC.md`, `thickness.py` (+ thickness.log, check_points.log, json) | Phase 5z: dose-model layer thickness against those points for criteria 0.2 / 0.3 / 0.4 N_Si |
| `validation/phase5aa/additions.py` (+ log) | additions: Fig. 8 at absolute levels with the simulated maxima; SIMS moments of Fig. 7 on a fine grid |
| `validation/phase5aa/METRIC.md`, `extract_cai_p11.py` (+ log), `compare_p11.py` (+ log, json) | Phase 5aa: Cai Figs. 7, 8 (data/cai1999/fig7_*, fig8_*): amorphous engine against SIMS; As 5 keV in the crystal |
| `benchmarks/bench_crystal.py`, `bench_crystal_pc.log` | speed of the crystal engine (perfect crystal, dose model, options) on 1 / 8 / 16 threads; the PC run of 2026-11-15 |
| `validation/amorphous_criterion/regress_gate4.log` | gate4 after adding implant_si(amorphous_density=...): identical to the reference |
| `openimplant/__main__.py` | command line: `run` (TRIM.IN, amorphous) and `crystal` (implant into (100) Si: summary.json, profile.csv, damage.csv) |
| `SCORECARD.md` | one page: every measured data set compared so far, the setting used and how well it fits, with the phase to look up |
| `validation/phase5ab/METRIC.md`, `compare_h91.py` (+ log, json), `regress.sh`, `pytest.log`, `regress_*.log` | Phase 5ab: the two Hobler-Poetzl 1991 boron sets against the Cai boron curves and the Hobler 1990 edges; regression after the kernel change |
| `validation/phase5ac/METRIC.md`, `digitise_fig5.py` (+ log, overlays), `compare_111.py` (+ log, json) | Phase 5ac: boron <111> edges of Hobler 1990 Fig. 5 (data/hobler1990/fig5_*, digitise_fig5.json) against the emulated (111) wafer |
| `validation/phase5ad/additions.py` (+ log) | additions: windows scaled by the range deficit, a generic tilt azimuth, 10 A oxide |
| `validation/phase5ad/METRIC.md`, `read_fig4.py` (+ log, fig4_overlay.png), `compare_tilt.py` (+ log, json) | Phase 5ad: tilt series of Hobler 1990 Fig. 4 (data/hobler1990/fig4_tilt_points.csv): peak-to-shoulder ratio against the tilt |
| `validation/phase5ae/more_ions.py` (+ log) | addition: the same with 1,638,400 ions (the deepest levels need them) |
| `validation/phase5ae/METRIC.md`, `compare_fig10b.py` (+ log, json) | Phase 5ae: Tian Fig. 10(b) boron 80 keV on axis at 2e15 / 5e15 (curves assigned by monotonicity in dose): default against weak rule |
| `validation/phase5af/METRIC.md`, `read_park.py` (+ log, overlay_fig2.png, overlay_fig3.png), `compare_park.py` (+ log, json) | Phase 5af: Park 1991 Figs. 2, 3 read at two levels (data/park1991/fig2_fig3_levels.csv); boron through screen oxides in magnitude |
| `validation/phase5ag/METRIC.md`, `read_park2.py` (+ log, overlay_fig6/7/8.png), `compare_park2.py` (+ log, json) | Phase 5ag: Park 1991 Figs. 6-8 (data/park1991/fig6_fig7_fig8_levels.csv): boron 35 keV bare / through 40 nm oxide / preamorphised |
| `validation/phase5ah/METRIC.md`, `digitise_bef.py`, `trace_f.py`, `seeds.json` (+ logs, overlays/), `compare_bef.py` (+ log, json), `supplement.py` (+ log, overlays/sim_panel_*.png), `supplement2.py` (+ log) | Phase 5ah: Herzog 1995 panels b, e, f, lowest dose (data/herzog1995/b_, e_, f_sims_lowdose.csv, digitise_bef.json, digitise_f.json): P 25 keV into (110) wafers off axis, emulated on the (100) crystal; supplement = dose-corrected re-runs, SIMS integrals, overlays; supplement2 = shoulder concentration ratios, window integrals, scale sensitivity (cached runs) |
| `validation/phase5ai/METRIC.md`, `calib.py` (+ log, calib.json), `twist_scale.py` (+ log, json), `calib_bef.py` (+ calib_bef.json), `scale_bef.py` (+ log), `overlays/zoom_*.png` | Phase 5ai: Herzog 1995 panel a at twist 0 / 22.5 / 45 (three doses); SIMS integrals against the stated dose with the maxima read by eye (data/herzog1995/peak_points.csv; gridded 4x enlargements in overlays/); addition: the same for panels b, e, f |
| `validation/phase5aj/METRIC.md`, `paths.py`, `extract.py` (+ log, overlay_fig1a/1c/2a.png), `compare_fzr.py` (+ log, json), `plot_fzr.py` (sim_B.png, sim_As.png) | Phase 5aj: Posselt et al. FZR-448 (2005): B 35 keV and As 50 keV along [001]; SIMS curves and the paper's Crystal-TRIM histograms read from the vector figures (data/posselt2005/*_sims.csv, *_ctrim.csv); comparison at oxide 0 / 5 / 15 A, default and weak rule |
| `validation/phase5ak/METRIC.md`, `regress.sh` (+ pytest.log, regress_*.log / .diff), `extract_seq.py` (+ log), `compare_seq.py` (+ log, json) | Phase 5ak: implant_si(prior_damage, prior_rule); sequence curves of Posselt 2005 Figs. 1(b), 2(b) from the vector figures (data/posselt2005/fig1b_*, fig2b_*); comparison of the with / without pre-implant depth ratio for default and weak rule, both hand-over rules, oxide 5 and 15 A |
| `validation/phase5al/METRIC.md`, `compare_as_tables.py` (+ log, json) | Phase 5al: srim and the eight readings of the TU Wien arsenic table against As 50 keV [001] at 8.1e10 and 1.2e12 (Posselt 2005), damage off, oxide 0 / 5 / 15 A; Part 2: the passing reading with default and weak rule at 1.2e13-1.3e14 |
| `validation/phase5al/addition.py` (+ log) | Phase 5al addition: the passing reading and srim with the dose model (default and weak rule) at 8.1e10 and 1.2e12 |
| `validation/phase5am/METRIC.md`, `compare_cai_damage.py` (+ log, json), `addition.py` (+ log) | Phase 5am: srim and three arsenic table readings, damage off / weak rule / default rule, against Cai's five arsenic curves at absolute levels (16 A oxide); addition: the on-axis curves with 5 A |
| `validation/phase5an/regress.sh` (+ pytest.log, regress_*.log / .diff), `preset_identity.log` | Phase 5an: presets 'phosphorus_imsil' and 'arsenic_weak': regression and identity with the validated runs |
| `validation/phase5an/seq_presets.py` (+ log) | Phase 5an addition: the Posselt 2005 sequences with the presets combined (1 of 6 curves) |
| `validation/phase5ao/METRIC.md`, `read_figs.py` (+ log), `compare_fig.py`, `addition.py`, `compare_dose.py`, `lowdose.py` (+ logs, json), `regress.sh` (+ logs) | Phase 5ao: arsenic values from the figures of Hobler and Murthy 2000; the set printed in Bohmayr's dissertation; sensitivity and comparison with srim |
| `data/hobler_murthy2000/points.csv` | marker positions measured on Figs. 1-3 of Hobler and Murthy 2000 |
| `validation/phase5ap/METRIC.md`, `digitise.py` (+ log), `compare_bohmayr.py` (+ log, json), `addition.py` (+ log) | Phase 5ap: seven SIMS profiles of Bohmayr's dissertation (stated oxide) against the default and the presets |
| `data/bohmayr1995/*_sims.csv` | the digitised SIMS points (B 5, 10, 40, 280 keV; P 50 keV; As 30, 50 keV) |
| `validation/phase5ap/as30.py` (+ log), `their_sim.py` (+ log) | Phase 5ap investigation: As 30 keV at 30 deg tilt on the amorphous and the crystal engine, other oxides and tilts |
| `validation/phase5aq/METRIC.md`, `tilt_range.py` (+ log) | Phase 5aq: range against tilt angle, SIMS tables of Claudio's thesis (Surrey 2004) against the amorphous engine |
| `validation/phase5ar/METRIC.md`, `digitise_tian7a.py` (+ overlays/fig7a.png), `digitise_bohmayr_bf2.py` (+ log), `compare_bf2.py` (+ log, json), `regress.sh` (+ logs) | Phase 5ar: BF2 as boron with the damage numbers of the molecule, against Bohmayr Fig. 6.8 and Tian Fig. 7(a) |
| `data/tian1998/fig7a_*.csv`, `fig7a.json`; `data/bohmayr1995/BF2_40_sims.csv` | digitised BF2 SIMS curves (boron concentration) |
| `validation/phase5as/METRIC.md`, `thickness_bf2.py` (+ thickness_bf2.log, check_points.log, json) | Phase 5as: BF2 amorphous-layer thickness (model A) against Tian's measured points |
| `data/tian1998/fig8_bf2_thickness_points.csv` | the eleven measured BF2 layer thicknesses of Tian's Fig. 8 |
| `validation/phase5as/addition.py` (+ log) | Phase 5as addition: amount of damage and the criterion 0.1 N_Si |
| `validation/phase5at/METRIC.md`, `junction.py` (+ log, json), `addition.py` (+ log) | Phase 5at: junction depth against tilt angle (0-60 deg), Claudio's tables against the amorphous and the crystal engine |
| `validation/phase5au/METRIC.md`, `reference.py`, `thickness_ced.py`, `check_fig54.py`, `addition.py` (+ logs, json; v1_* = the first run, before the correction), `regress.sh` (+ logs) | Phase 5au: amorphous layers by deposited energy (CED criterion) against the measured arsenic and phosphorus thicknesses |
| `validation/phase5av/METRIC.md`, `scan.py` (+ log) | Phase 5av: diagnosis of the weak channeling of 10 keV boron at 15-30 deg tilt (one change at a time) |
| `validation/phase5aw/METRIC.md`, `digitise_klein.py` (+ log), `compare_klein.py` (+ log, json) | Phase 5aw: boron at tilt 0, 4, 9 deg and rotation 0, 30 deg (Klein, Park, Tasch 1990) against the default and the preset |
| `validation/phase5ax/METRIC.md`, `compare_conditions.py` (+ log, json), `plot_conditions.py` | Phase 5ax: the same curves with a 10 A oxide (inferred) and the stated beam divergence; picture runs/profiles.png |
| `validation/phase5ay/METRIC.md`, `digitise_gupta.py` (+ log), `compare_gupta.py` (+ log, json), `addition.py` (+ log), `plot_gupta.py`; `data/gupta1992/fig3a_crossings.csv` | Phase 5ay: BF2 35 keV dose series at 0 / 0 and 8 / 30 (Gupta et al. 1992, Fig. 3a) against model A, boron alone, weak rule; the addition repeats 8e15 with 16 times the ions |
| `validation/phase5az/METRIC.md`, `subsets.py`, `seeds.py`, `screen.py`, `rerun.py`, `screen_generic.py` (+ logs, json) | Phase 5az: why small and large runs differ (subsets of the large runs, eight seeds, a damage-free control, a 6.5-million-ion run); screening of Phases 5k, 5aw, 5ax, 5ar from their cached runs |
| `validation/phase5ba/METRIC.md`, `digitise_yang.py` (+ log), `compare_yang.py` (+ log, json), `addition.py` (+ log), `plot_yang.py`; `data/yang1992/fig1_crossings.csv` | Phase 5ba: arsenic 15 / 50 / 180 keV, 1e14, tilt 0 / 2 / 10 deg and rotations 0 / 22 / 45 deg (Yang et al. 1992, Fig. 1) against the preset, the optional channel stopping and the default |
| `validation/phase5bb/METRIC.md`, `read_fig4.py` (+ log), `compare_contours.py` (+ log, json), `addition.py` (+ log); `data/gupta1992/fig4_contours.csv` | Phase 5bb: boron concentration at a fixed depth against tilt and rotation for BF2 35 / 65 keV at 1e13 (Gupta et al. 1992, Fig. 4) against model A and boron alone |
| `validation/phase5bc/pytest.log` | pytest at the close of the validation phase (86 passed) |
| `validation/phase5bd/METRIC.md`, `digitise_klein91.py` (+ log), `compare_klein91.py` (+ log, json), `addition.py` (+ log); `data/klein1991/fig3a_crossings.csv` | Phase 5bd: boron 15 keV on axis at 1e13, 5e14, 2e15, 8e15 (Klein, Park, Tasch 1991, Fig. 3a) against the preset with the default and the weak rule |
| `validation/phase5be/METRIC.md`, `regress.sh` (+ logs), `compare_cone.py` (+ log, json), `addition.py` (+ log) | Phase 5be: opt-in cone model of the beam divergence: regression of the default path; cone against the Gaussian stand-in on the Klein boron curves |
| `validation/phase5bf/pytest.log` | Phase 5bf: command line `--seed`, `--prior-damage`, `--prior-rule`, damage.npz; test in openimplant/tests/test_phase3.py (88 passed) |
| `validation/phase5bg/METRIC.md`, `compare_rbs.py` (+ log, json), `overlay_rbs.py`; `data/tian1998/rbs_edges_by_eye.csv` | Phase 5bg: damage profile of the dose model (and the kinetic model for boron) against RBS amorphisation edges of Tian 1998 |
| `validation/phase5bh/METRIC.md`, `regress.sh` (+ logs), `verify_wafer.py` (+ log, json), `diagnose.py` (+ log), `verify_more.py` (+ logs) | Phase 5bh: opt-in wafer orientation (rotated lattice in the kernel): default-path regression, equivalence checks against the default path and the earlier emulations, diagnosis of the failed (110) check |
| `validation/phase5bi/METRIC.md`, `rerun_wafers.py` (+ log, json), `addition.py` (+ log) | Phase 5bi: Phases 5ac ((111), boron) and 5ah ((110), phosphorus) re-run with the real wafer option against the logged emulation results |
| `validation/phase5bj/METRIC.md`, `cai_110.py` (+ log), `addition.py` (+ log), `bench_crystal_16.out` | Phase 5bj: boron 15 / 35 / 80 keV along <110> (Cai Fig. 2) on a real (110) wafer against the emulated results |
| `validation/phase5bk/METRIC.md`, `digitise_hobler95.py` (+ `seeds.json`, log, json, `overlays/`), `compare_hobler95.py` (+ log, `compare_hobler95_first.log`, json, `geometry.log`), `addition.py` (+ log, json), `plot_hobler95.py` (-> `profiles.png`), `fig4_1e15_first_reading.csv`; `data/hobler1995/*.csv` | Phase 5bk: boron 20 keV along [110], [100], a (111) plane and [211] on real wafers (Hobler et al. 1995, Figs. 3-7): digitised SIMS lines, comparison fixed beforehand, additions, picture |
| `validation/phase5bl/METRIC.md`, `rule_scan.py` (+ log, json) | Phase 5bl: scan of the de-channeling strength on Klein 1991 and Hobler 1995 (boron, high dose, on axis) |
| `validation/phase5bm/NOTE.md`, `read_bands.py` (+ log, `overlay_fig7b.png`, `overlay_fig7c.png`) | Phase 5bm: Yang 1996 Fig. 7 (arsenic on axis, dose series): not digitisable; the attempt |
| `validation/phase5bn/METRIC.md`, `thickness_low.py` (+ log, json), `addition.py`, `addition2.py` (+ logs); `data/tian2004/table2_bf2_thickness.csv` | Phase 5bn: BF2 amorphous-layer thickness at 5, 10, 20 keV against the values quoted in Tian 2004 |
| `openimplant/splitting.py`; `openimplant/tests/test_phase9a.py`; `validation/phase9a/METRIC.md`, `regress.sh` (+ `regress.out`, `regress_*.log`), `recheck.py` (+ `.log`), `gate9a.py` (+ `gate9a_unbiased.log`, `.json`, `gate9a_damage.log`, `gate9a_determinism.log`), `addition.py` (+ `addition.log`, `addition64.log`), `pytest.log` | Phase 9a: adaptive trajectory splitting (Schmidt's criterion on depth slabs, opt-in); criteria, regression after the kernel change, gate, the follow-up of one number over 64 seeds |
| `tools/make_portable.py`, `tools/portable/start_openimplant.bat`, `tools/portable/PORTABLE.txt`; `validation/phase8b/METRIC.md`, `inspect_portable.py`, `check_portable.sh` (+ `.log`), `small_zip_again.log`, `pytest.log` | Phase 8b: the portable folder (Python's embeddable package + pinned packages + the program); criteria, the scripts that read the zip and test an unzipped copy, logs. The zip itself is in `dist/`, not in git |
| `pyproject.toml`, `requirements.txt`, `install_openimplant.bat`, `INSTALL.txt`, `tools/make_zip.py`, `openimplant/selfcheck.py`, `openimplant/data/selfcheck.json`, `openimplant/data/lunasrim-1.0.0.files.sha256`; `openimplant/tests/test_phase8a.py`; `validation/phase8a/METRIC.md`, `outputs.py`, `same.py`, `page_check.py`, `fresh_install.sh` (+ `.log`), `same_repository.log`, `pytest.log` | Phase 8a: packaging, part 1 (install script and small zip, pip package / wheel, self-check); criteria, the scripts that install into fresh folders and compare with the repository, logs. `dist/` (the zip and the wheel) is not in git |
| `openimplant/tests/test_phase7e_page.py`; `validation/phase7e/METRIC.md`, `pytest.log`, `changed_files.log`, `overlay_check.py` (+ `.log`: a TRIM.IN run against an amorphous run of the same implant, in numbers), `page_trimin_over_amorphous_chart.jpg`, `page_trimin_over_amorphous_after_reload.png` | Phase 7e: a TRIM.IN file run from the page (code in `openimplant/webui.py`); criteria, tests, log, two small screenshots |
| `openimplant/progress.py`; `openimplant/tests/test_phase7d.py`, `test_phase7d_page.py`; `validation/phase7d/METRIC.md`, `unchanged.sh`, `same.py` (+ `unchanged.log`), `gate2_same.log`, `pytest.log`, `estimate_check.py` (+ `.log`: the estimate of the time left against the true time, one run), `page_crystal_run_in_progress.jpg`, `page_amorphous_run_in_progress.jpg` | Phase 7d: progress of a run for the page (dose steps, stages; written only when the page's server sets OPENIMPLANT_PROGRESS); criteria, tests, logs, screenshots taken during runs |
| `openimplant/cli_amorphous.py`; `openimplant/tests/test_phase7c.py`, `test_phase7c_page.py`; `validation/phase7c/METRIC.md`, `unchanged.sh` (+ `.log`), `binding_energies.py` (+ `.log`), `binding_energies_split.py` (+ `.log`: each change alone; 0 eV = 4 eV in the engine), `pytest.log`, `page_amorphous_over_crystal.jpg` | Phase 7c: the `amorphous` command (a wrapper around `tcad.run`), amorphous runs in the page; criteria, tests, logs; what the binding energies of the target atoms change |
| `openimplant/tests/test_phase7b.py`, `test_phase7b_page.py`; `validation/phase7b/METRIC.md`, `cli_unchanged.log`, `pytest.log`, `page_map_drawn.jpg`, `page_damaged_run_refused.jpg` | Phase 7b: `crystal --save-ions`, the `mask-edge` command (both in `openimplant/__main__.py`) and the map in the page (`openimplant/webui.py`): criteria, tests, logs, screenshots |
| `openimplant/webui.py`, `start_openimplant.bat`, `.claude/launch.json` (starts the page for a preview); `openimplant/tests/test_phase7.py`; `validation/phase7/METRIC.md`, `cli_unchanged.sh` (+ `.log`), `stop_server.ps1` (+ `.log`: a run ends with the page's server), `page_run_finished.jpg`, `page_refusal_shown.jpg`, `pytest.log`; `ui_runs/` (runs started from the page; not in git) | Phase 7: local page in the browser for the crystal command |
| `openimplant/mask2d.py`; `openimplant/tests/test_phase6b.py`; `validation/phase6b/METRIC.md`, `gate6b.py` (+ logs: `gate6b_ABCD.log`, `gate6b_ABCD_first.log`, `gate6b_ABCD_second.log`, `gate6b_E.log`), `read_hp91.py` (+ `hp91_reach.json`, `read_hp91.log`; `hp91_panels.png` = crops of the paper's figures with the reading marked, not in git), `plot_maps.py` (+ `maps_hp91.png`), `addition.log` (thick-oxide direction check), `pytest.log` | Phase 6b: 2-D profile at a mask edge (sum of point responses), gate, reading of Hobler and Poetzl's Figs. 2, 3, 4, 6, pictures of our maps |
| `validation/phase6a/METRIC.md`, `gate6a.py` (+ logs: `gate6a_unbiased.log`, `gate6a_unbiased_first.log`, `gate6a_damage_determinism.log`, json), `addition.py` (+ log: weights per stage, gain on the tail share, other settings), `regress.sh` (+ `pytest.log`, `regress_*.log`), `bench_crystal_16.out`; `openimplant/tests/test_phase6a.py` | Phase 6a: trajectory splitting (Yang et al. 1995), gate and default-path regression |
| `data/klein1990/crossings.csv` | depths at which the SIMS curves of Klein 1990, Figs. 3, 4 fall through three levels |
