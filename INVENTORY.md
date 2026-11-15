# PHASE 0 REPORT AND INVENTORY (2026-11-14)

Status: Phase 0 complete. No physics code written. Stopped for review.

## 1. Frozen reference
| Item | Value |
|---|---|
| Package | lunasrim 1.0.0, MIT licence (code); bundled SRIM data files under SRIM's terms |
| Supplied zip (LunaSRIM-main.zip) sha256 | 0fe38455e676439a70458ff5e188136674dd1593bed22b23ee5014f92b8fe4ba |
| PyPI sdist lunasrim-1.0.0.tar.gz sha256 | 9b2ac99b60380f3bad384208bdedacdfb991268e103f348e1976e344cb59afed |
| Untouched copy | third_party/LunaSRIM-main (per-file hashes: third_party/lunasrim-1.0.0.files.sha256) |
| Zip vs PyPI package | Python code and data identical; only three web front-end files differ, and the PyPI copy adds vendored JavaScript |

## 2. Reference checks run
| Check | Result |
|---|---|
| lunasrim test suite (46 TRIM.exe + 24 SRModule.exe reference cases, API, CLI, web, math) | **125 passed** in 112 s (validation/phase0/lunasrim_tests.log) |
| TRIM.exe (user's SRIM-2013) vs lunasrim, same TRIM.IN, 8 cases, 1000-3000 ions | **27,262 / 27,262 output lines identical** (validation/phase0/trimexe_vs_lunasrim.txt) |
| SRModule.exe vs lunasrim, 4 tables (B/Si, As/SiO2, H/water corr. 0.92, Sb/Ge) | all lines identical |

The 8 TRIM cases: B 10 keV, B 100 keV, P 100 keV, As 5 keV, As 100 keV in Si (full cascades);
B 1 MeV and As 100 keV in Si (quick damage); B 100 keV in SiO2 (full cascades).

**Where this ran:** a cloud Linux container with an Intel Xeon CPU, where lunasrim's exact
x87 path is active. It has **not** been run on the target AMD Ryzen PC. There lunasrim
uses its fallback math, and its documentation says one line of one case may differ in the
last digit. That run is still to do.

## 3. Measured speed of the reference (this container, one core)
| Case | lunasrim | TRIM.exe (under wine) |
|---|---|---|
| As 5 keV in Si, 3000 ions, full cascades | 98 s | 60 s |
| B 100 keV in Si, 3000 ions, full cascades | 403 s | 351 s |
| As 100 keV in Si, 1000 ions, full cascades | 444 s | 226 s |
These are the baselines the Phase 1 speed target is measured against.

## 4. What the reference covers and does not
Covers: TRIM calculation types 1 (quick), 2 (full cascades), 3 (monolayer / sputtering);
all TRIM output files; SR tables in 8 units and list mode; gases, compounds, up to 8 layers.
Does not cover: types 4-8 (TRIM.DAT input; present but untested), auto-save and resume,
compound corrections derived from bonds, anything crystalline.

## 5. Sources
See SOURCES.md (what is free and where) and MISSING.md (what needs library access).
Short version: Phases 1-2 need nothing more. Phase 3 can start from two free TU Wien
theses, the Hobler 1991 paper and the Crystal-TRIM manual. UT-MARLOWE models are blocked:
every UT-MARLOWE paper found so far is abstract-only.

## 6. Files in this repository
INVENTORY.md (this report), PROVENANCE.md (skeleton: every SRIM physics item mapped to its
lunasrim function), SOURCES.md, MISSING.md, refs/, third_party/, validation/phase0/.
