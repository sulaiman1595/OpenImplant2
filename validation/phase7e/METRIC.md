# Phase 7e - a TRIM.IN file run from the page: criteria fixed BEFORE building

Written 2026-11-17 on branch phase7e-trimin-page. The user (2026-11-17, after the report of Phase 7d, which listed the
candidates left): "Ok"; his standing word is to take the next candidate that needs no decision of his.
State when this file is written: nothing of this phase is written.

## What is known from the code (read before writing this)
- The command exists since Phase 1: `python -m openimplant run TRIM.IN [-n N] [-t N] [--sequential]`; it writes
  summary.json (13 numbers with errors), profiles.csv (per ion and Angstrom, 100 TRIM bins, the depth column is the UPPER
  edge of a bin), ions.csv. It has no dose: nothing in cm^-3.
- Its errors come from min(20, number of chunks of 64 ions) groups. Run with 50 ions the errors are "nan" (seen: -n 50),
  and --sequential always makes one group. JSON with NaN cannot be read by a browser.
- The page (webui.py) knows two kinds of run; it calls every run that is not amorphous a crystal run.
- The 46 reference files of lunasrim are of types 1, 2, 3 only and have Windows line ends.

## What is built (openimplant/webui.py only; no command, no engine file is changed)
- A third choice under Target: "a TRIM.IN file (made by SRIM)". Fields: the file (chosen in the browser, sent as its
  bytes), the number of ions (empty = the number in the file), threads, and a dose for the chart.
- The server writes the bytes unchanged as TRIM.IN into the new run folder and starts the existing command on it.
- The dose is used ONLY to draw the curve: concentration = (ions stopped per Angstrom and ion, row range_ions of
  profiles.csv) x dose x 1e8, at the bin centre (depth column minus half a bin). Same convention as tcad (the dose is
  per cm^2 of wafer surface, no cosine). It is an explicit input, nothing pre-filled, kept in a file of the page
  (page.json) and NOT written into summary.json. Without a dose the run is made and its numbers shown, not drawn.
- Not in this phase: --sequential in the page (it gives no errors: one group); other columns of profiles.csv (damage,
  energy loss) in the chart; writing or editing a TRIM.IN; progress inside the run (one compiled call).

## Criteria (openimplant/tests/test_phase7e_page.py unless said otherwise)
1. NOTHING ELSE CHANGES: the commit touches webui.py, tests and documents only (git diff --stat kept in the log);
   the Phase 7, 7b, 7c, 7d tests pass without a change to them (152).
2. THE FILE IS THE USER'S FILE: TRIM.IN in the run folder is byte-identical to what was sent (a reference file with
   Windows line ends); the name of the file in the browser is never used in a path.
3. PAGE RUN = TERMINAL RUN: profiles.csv and ions.csv byte-identical, summary.json equal but for 'seconds', against
   `python -m openimplant run` on the same file with the same -n; cases: type 1 and type 2 (full cascades), with and
   without a number of ions given.
4. THE CURVE IS RIGHT (known answers): (a) every drawn value = range_ions x dose x 1e8 and its error likewise, depth =
   bin centre; (b) the integral of the drawn curve over depth = dose x stopped fraction (stopped fraction from
   ions.csv), to 1e-4 relative (the file has 6 digits); (c) no dose -> no curve, numbers still returned.
5. ERRORS ARE NOT INVENTED (R7): the reply names the number of groups the errors come from (summary's
   batches_for_errors) and the page words it; with fewer than 2 groups the errors are null (not NaN: the reply must be
   valid JSON) and the page says that no error could be formed and why.
6. THREE KINDS: a TRIM.IN run is listed as its own kind; it is not offered for the map or as an earlier run of a
   second implant; the numbers card shows the 13 numbers with their errors, the ion, energy, angle, calculation type
   and number of ions read from the summary, and says the target is amorphous (no channeling).
7. REFUSALS IN PLAIN SENTENCES: no file; a file above 50,000 bytes; bytes that are not a TRIM.IN (the program's own
   last line is shown); a file of a calculation type that is not ported (4-7: the engine's sentence); ions not a whole
   number >= 1; dose not a positive number. Hostile values (path in the file name, options in the ions field) refused
   or without effect.
8. NO STRAY FILES: a run of a file with all "Diskfiles" switches on (ArSi) leaves nothing new outside its run folder.
9. PROGRESS WORDING: during a TRIM.IN run the page does not say "no step finished yet"; it says that this kind of run
   has no steps to report.
10. SEEN IN A BROWSER (screenshot kept): a TRIM.IN run drawn alone, laid over an amorphous run of the same implant
    (they should agree: same physics), and still listed and drawn after the page is loaded again.
