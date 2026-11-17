# Phase 7d - progress of a run shown in the page: criteria fixed BEFORE building

Written 2026-11-17 on branch phase7d-progress. The user (2026-11-17, to the question whether the binding energies of
the amorphous targets should be changed to the values of SRIM's example file or stay, recommendation: stay): "Do as
recommended". So the energies STAY, and the next candidate that needs no decision of his is taken: the progress display.
State when this file is written: nothing of this phase is written. Saved before any change (scratch folder, parent
commit 3ee1ead): output and printed text of `run` (ArSi, 2,000 ions), `crystal` (B 15 keV 5e14 through 10 A oxide,
6,400 ions; a second implant As 30 keV 1e14 with --prior-damage of it; B 10 keV --no-damage), `amorphous` (BF2 30 keV
1e14, SiO2 50 A on Si, 4,000 ions), and the four help texts.

## What is known from the code (read before writing this)
- No command prints anything while it runs; the page shows only "running for N s".
- Crystal runs: the dose is applied in steps (default 400) in a Python loop of crystal.implant_si, also with
  --no-damage. So "step k of N" is known exactly, once per step, at no cost.
- Amorphous runs: each atomic species is ONE compiled call (engine.simulate); inside it nothing is known. Only the
  stages are known: pilot run (substrate thickness), then species k of m.

## What is built
- crystal.implant_si gets a named argument `progress=None` (a function called as progress(done, total) at the end of
  every dose step); tcad.run gets `progress=None` (called as progress(stage, k, m, symbol) before each pilot run and
  each species). No physics; with None (the default) no call is made.
- The page's server sets the environment variable OPENIMPLANT_PROGRESS (a file name in the run's folder) for the run
  it starts. Only when it is set do the commands `crystal` and `amorphous` pass a function that appends one short line
  per call to that file. The command line (arguments, help, printed text, files) is not changed; the variable is
  documented in README.md.
- The status reply of the server gets a key `progress`; the page shows a bar and "dose step k of N" for crystal runs,
  the stage for amorphous runs, and for crystal runs "about N s left".
- Not in this phase: progress inside one compiled call (amorphous species, the oxide pass); progress of the map; the
  terminal (no progress printed there).

## Criteria (openimplant/tests/test_phase7d.py, test_phase7d_page.py unless said otherwise)
1. WITHOUT THE VARIABLE, NOTHING CHANGES (R6): `run`, `crystal` (three cases above) and `amorphous` give byte-identical
   files and printed text (but for time / folder / 'seconds') against the saved output; all four help texts identical.
   Script and log in validation/phase7d.
2. WITH THE VARIABLE, THE RESULTS DO NOT CHANGE: for a crystal run with damage and oxide, a --prior-damage run, a
   --no-damage run and an amorphous BF2 run, the files written with the variable set equal those written without it
   (summary.json but for 'seconds'; no new key in it), and the printed text is the same.
3. WHAT IS REPORTED IS TRUE: crystal: exactly `--steps` lines, done = 1 .. N in order, total = N on each; amorphous:
   one line per pilot run and per species, in the order of tcad.run, naming the symbol; a width given -> no pilot line.
4. A FAILING PROGRESS FILE DOES NOT STOP A RUN: the variable pointing to a place that cannot be written -> the run
   finishes with the same results.
5. THE SERVER: while a real run goes on, the status reply's `progress` has done / total, done never falls between
   polls and total is the run's --steps; after done, after cancel and after a refused run `progress` is null (nothing
   stale); a run of an earlier start of the page: null. The reader takes the last COMPLETE line (a half-written last
   line is ignored; an empty or missing file gives null without an error).
6. THE TIME LEFT IS CALLED AN ESTIMATE AND IS NOT INVENTED: it is (mean time per step over the steps after the first)
   x (steps left); the first step is left out because it holds the compilation; nothing is shown before 3 steps are
   done; amorphous runs get NO percentage and NO time left (not known). The page words it "about ... left".
   Tested with made-up progress files (known answer).
7. EARLIER TESTS UNTOUCHED: the Phase 7, 7b, 7c tests pass without a change to them (141); Gate 2 (tcad) passes with
   the same log as before, because tcad.run is touched.
8. SEEN IN A BROWSER (screenshot kept, taken DURING a run): the bar and "dose step k of N, about N s left" of a crystal
   run; the stage line of an amorphous run.
