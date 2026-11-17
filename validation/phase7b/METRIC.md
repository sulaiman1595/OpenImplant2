# Phase 7b - the mask-edge map from the command line and in the page: criteria fixed BEFORE anything is built

Written 2026-11-17 on branch phase7b-mask-edge-cli. The user (2026-11-17, following remotely, could not try the page):
"Keep working on something else". Chosen by me among the candidates that need no decision of his, no new physics and
no new source: the two "not done" items of Phases 6b and 7 that belong together (mask_edge had no command line; the
page had no 2-D map). NO physics is added: openimplant/mask2d.py is not changed.
State when this file is written: nothing of this phase is written; the output of one command-line run and the two help
texts were saved before any change (scratch folder), for criterion 1.

## What is built
- `crystal ... --save-ions`: opt-in; writes one more file, ions.npz (end position and fate of every ion, and what
  mask_edge reads from a run: dose, the generated-damage profile; plus ion, energy, seed, tilt, twist, number of ions
  for cross-checking). OFF by default.
- `python -m openimplant mask-edge RUN_DIR --opening=A,B --edge-angle D --mask-thickness T --lateral=LO,HI,STEP
  --depth=LO,HI,STEP [--lateral-damage uniform] [--level C] [-o DIR]`: reads ions.npz and summary.json of a crystal
  run, calls mask2d.mask_edge, writes mask2d.csv (the map with its errors), mask2d_lateral.csv, mask2d.json.
- The page: a box "keep the ion positions" (unticked), and for a finished run that has them a form for the map and a
  picture of it (colour = logarithm of the concentration), the dose against the lateral position, the notes.
- Not in this phase: amorphous (TRIM.IN) runs, splitting and KADM runs (mask_edge refuses them), full 2-D shapes.

## Criteria (openimplant/tests/test_phase7b.py unless said otherwise)
1. DEFAULT UNCHANGED (R6): without --save-ions the crystal command gives byte-identical profile.csv, damage.csv,
   damage.npz arrays, summary.json (but for 'seconds'), the same list of files and the same printed text as before the
   change; `crystal --help` differs only by the new option, the top-level help only by the new sub-command.
   Script validation/phase7/cli_unchanged.sh (unchanged) on the output saved before, log kept in validation/phase7b.
2. WITH --save-ions: the files of criterion 1 are byte-identical to the run without it (same seed); exactly one file
   more (ions.npz); the printed text has one line more.
3. SAME NUMBERS AS PYTHON, BIT FOR BIT: for the same run (same seed), the arrays written by the mask-edge command
   (read back from mask2d.json's exact copy, see 4) equal mask2d.mask_edge(result, ...) called in Python on the
   implant_si result: conc, err, lateral_dose, lateral_dose_err, opening after the shadow: numpy.array_equal.
   Run for a (100) wafer with a thick mask and tilt, and for a (110) wafer (flat given), so that the lateral axes and
   the tilt / twist taken from summary.json are covered.
4. EXACT COPY: mask2d.npz holds the arrays in full precision (the .csv files are for reading: 6 significant digits).
5. NOTHING TYPED TWICE, NOTHING ASSUMED (R4): opening, edge angle, mask thickness, the lateral and the depth grid have
   no default (the command refuses without each of them); tilt, twist and dose come from the run's own summary.json
   and cannot be given; a run without ions.npz is refused with a plain sentence; an ions.npz that does not belong to
   the summary.json next to it (ion, energy, dose, seed or number of ions differ) is refused.
6. THE DAMAGE REFUSAL SURVIVES THE FILE: a run with damage loaded from disk is refused by the command unless
   --lateral-damage uniform is given, with mask_edge's own sentence; with it, the output says so (json and a note).
7. A stale ions.npz: a crystal run WITHOUT --save-ions into a folder that holds an ions.npz removes it (it would not
   belong to the new run), as is done for damage.npz.
8. THE PAGE: the box is unticked when the page loads (no default of its own); a run without positions shows a plain
   sentence instead of the map form; the map request is checked like the run request (numbers finite, a fixed
   pattern for the three lists, run name by the pattern) and passed as an argument list, never through a shell;
   hostile inputs refused; token and Host rules as before. If a level is given, the reach is shown WITH the caution
   on its error and the sentence that the sideways spread is checked against other simulations only.
9. SEEN IN A BROWSER (by hand, screenshot kept): a run with the box ticked, the map drawn; a run without it: the
   sentence; the refusal for a damaged run shown as it is.
10. pytest: all earlier tests still pass (117).
