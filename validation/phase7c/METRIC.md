# Phase 7c - amorphous (SRIM-type) implants from the command line and in the page: criteria fixed BEFORE building

Written 2026-11-17 on branch phase7c-amorphous-page. The user (2026-11-17): "Let's make [sure] we update continue md as we
go. Do whatever is recommended by you" (the two candidates put to him: amorphous runs in the page, or a progress display;
recommended and chosen: amorphous runs in the page).
State when this file is written: nothing of this phase is written. The output of `run` (ArSi reference TRIM.IN, 2,000
ions) and of `crystal` (B 15 keV 5e14, 6,400 ions), and the three help texts, were saved before any change (scratch).

## Finding that fixes the design
An amorphous implant with a dose already exists in Python and was gated in Phase 2: `openimplant.tcad.run(structure,
Implant(species, keV, dose, tilt, twist), n_ions, calc, width, seed)` (target built by validation/cases.trim_input, compared
with lunasrim in Gate 1; dose -> cm^-3; molecular ions; substrate sized by a pilot run). So NO new construction of
targets or TRIM.IN files is written: the new command is a thin wrapper around tcad.run, and the page starts that
command. No physics, no parameter of its own. openimplant/tcad.py, engine.py, the kernels: not changed.

## What is built
- `python -m openimplant amorphous ION KEV DOSE --substrate MATERIAL [--layer MATERIAL,THICKNESS_A ...] [--width A]
  [--tilt 0] [--twist 0] [--divergence 0] [--calc 1|2|3] [-n 20000] [--seed 0 0] [--bins 200] [-t N] [-o DIR]`.
  Defaults = the defaults of tcad.run / tcad.Implant (read from their signatures in a test, not copied by eye).
  Writes summary.json, profile.csv (cm^-3 with errors, one pair of columns per atomic species), vacancies.csv.
- The page: a choice "silicon crystal / amorphous layers" at the top of the form; the amorphous fields; the profile of
  an amorphous run drawn in the same chart (so that it can be laid over a crystal run); its numbers and notes.
- Not in this phase: several implants in one run (sequences), per-layer densities other than the code's own, Pearson
  fits, the `run TRIM.IN` command in the page, the 2-D map for amorphous runs.

## Criteria (openimplant/tests/test_phase7c.py, test_phase7c_page.py unless said otherwise)
1. EXISTING COMMANDS UNCHANGED (R6): `run` and `crystal` give byte-identical files and printed text (but for time /
   folder / 'seconds') against the saved output; `run --help` and `crystal --help` identical; the top-level help
   differs only by the new sub-command (and re-wrapping). Script and log in validation/phase7c.
2. COMMAND = PYTHON, EXACTLY: for the same inputs and seed, every number in summary.json (moments and their errors,
   fractions, energy per atom, dose per species, substrate width) equals tcad.run(...) called in Python (==, not
   approximately), and profile.csv / vacancies.csv equal the Python arrays written with the same format. Cases: boron
   into a layer stack (SiO2 on Si) with tilt and twist; BF2 (two species); a full-cascade run; a given --width.
3. DEFAULTS ARE tcad's: the parser's defaults for tilt, twist, divergence, calc, ions, seed, width equal the defaults
   in the signatures of tcad.Implant and tcad.run; the page's pre-filled amorphous values equal the parser's.
4. NOTHING HIDDEN: summary.json and the printed notes state (a) per target element the displacement, lattice and
   surface binding energies in use and where they come from (lunasrim.api's values for the TRIM window; NOT called
   "SRIM's defaults": the ArSi reference file of SRIM has 2 eV lattice binding for silicon where lunasrim.api uses 3);
   (b) the density of every layer and its source (SiO2: 2.32 g/cm3, the choice of validation/cases.py); (c) the
   substrate width and whether it was given or sized by the pilot run; (d) that the target is amorphous: no channeling,
   no dose effect, so in crystalline silicon real profiles are deeper (the crystal command); (e) for a material other
   than Si, Ge, SiO2, Si3N4, W: that Gate 1 did not compare this material with the reference.
5. REFUSALS IN PLAIN SENTENCES: unknown material or ion (lunasrim's own sentence), a compound without a density, a
   layer without thickness, thickness <= 0, calc not 1 / 2 / 3, more than 0.1 % of the ions through the back when a
   width was given -> a WARNING in the output (not a refusal), as the crystal command does.
6. NO STALE FILES OF THE OTHER ENGINE: an amorphous run into a folder removes damage.csv, damage.npz, ions.npz and
   mask2d.* found there (a later --prior-damage or mask-edge would otherwise use files of another run).
7. THE PAGE: page run = terminal run (same files but for 'seconds'); request checked and passed as an argument list
   (hostile inputs refused); a finished amorphous run is drawn, alone and together with a crystal run; the map card
   says in its own sentence that the map is made from crystal runs only; the error hint names the number of groups of
   the run shown; Phase 7 and 7b page tests pass untouched.
8. SEEN IN A BROWSER (screenshot kept): boron 15 keV into SiO2 on Si, amorphous, laid over the crystal run of the same
   implant; a refused material shown with the program's sentence.
9. pytest: all earlier tests still pass (128).
