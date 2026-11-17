# Phase 7 - a local page in the browser: acceptance criteria, fixed BEFORE the page is first run

Written 2026-11-17 on branch phase7-browser-page. The user: "Ok do as you recommend" (scope put to him: a local page
in his browser where he fills in the implant, presses run and sees the profile).
State when this file is written: openimplant/webui.py and openimplant/tests/test_phase7.py are drafted and have NOT
been run; openimplant/__main__.py is unchanged; the output of one command-line run and of the two help texts was saved
before any change (scratch folder), for criterion 1.

## What is built
- `python -m openimplant ui [--port N] [--no-browser] [--runs DIR]` and a double-click file `start_openimplant.bat`
  (uses .venv if it is there): starts a small web server on this computer and opens the page.
- The page: a form for the crystal implant command (ion, energy, dose, depth, tilt, twist, oxide, divergence, preset,
  damage on / off, number of ions, bin width; more options folded away: wafer and flat, divergence model, temperature,
  dose steps, threads, seed, f_rec, N_sat, rho_dechannel, amorphous criterion, second implant into an earlier run),
  Run and Cancel, the running time, the depth profile on a logarithmic scale with error bars, the numbers of the run,
  the notes and warnings of the program, what the program printed, and a list of finished runs that can be drawn
  together. Results are ordinary output folders of the command (ui_runs/<date_time_ion_energy>/).
- No physics and no number of its own: the page starts `python -m openimplant crystal ...` as a separate process.
- Not in this phase (stated on delivery): amorphous (TRIM.IN) runs, the 2-D mask-edge map, trajectory splitting,
  the kinetic damage model, the tcad outputs, a progress bar (the engine reports nothing while it runs; the page shows
  the elapsed time only).

## Criteria (openimplant/tests/test_phase7.py unless said otherwise)
1. COMMAND LINE UNCHANGED (R6): the only change to __main__.py is moving the parser into build_parser() and adding the
   `ui` sub-command. The same crystal run (B 15 keV 5e14, 7 / 30, oxide 10, 6,400 ions, preset boron_imsil) gives
   byte-identical profile.csv, damage.csv, damage.npz arrays and summary.json (but for 'seconds') and identical printed
   text (but for the time and the folder) before and after; `crystal --help` identical; the top-level help differs only
   by the new sub-command. Script: validation/phase7/cli_unchanged.sh, log kept.
2. SAME FILES AS THE COMMAND LINE: a run started through the page's server and the same arguments run from a terminal
   give byte-identical profile.csv and damage.csv and the same summary.json but for 'seconds'.
3. NO DEFAULTS OF ITS OWN: every pre-filled value of the form equals the default of the command-line parser (read from
   it at run time); fields left empty are not passed. The depth has no default and an empty depth is refused.
4. REFUSALS AS THEY ARE: a combination the program refuses (preset boron_imsil with arsenic) ends as "failed" and the
   program's own sentence is in the text the page shows.
5. SAFETY: the server listens on 127.0.0.1 only; requests without the token of this start, or with another Host
   header, get 403; the page loads nothing from the internet (no http:// or https:// address in it); form values are
   checked (numbers finite and in range, words from fixed lists, ion / wafer / flat / run names by pattern) and passed
   as a list of arguments, never through a shell; a list of hostile inputs is refused.
6. ONE RUN AT A TIME, CANCEL: a second run while one is going is refused; Cancel stops the process and the run is
   marked cancelled, with no summary.json left.
7. SEEN IN A BROWSER (by hand, screenshots kept in validation/phase7/): the page loads, a run of B 35 keV 1e13 on axis
   with oxide 16 A, no damage, preset boron_imsil finishes and is drawn with error bars; a refused run shows the
   program's sentence; light and dark colours readable; usable at phone width.
8. pytest: all earlier tests still pass.
