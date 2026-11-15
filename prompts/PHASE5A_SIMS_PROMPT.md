# Phase 5a prompt - SIMS comparison and channel-stopping choice (DRAFT for review)

Drafted 2026-11-14. Send it back (edited or as is) and say "go" to start the phase.
Read CLAUDE.md first; rules R1-R7 apply unchanged and take precedence over this prompt.

## 1. Why this phase

The crystal engine passes all its gates, but channeled tails are too short with the default
SRIM stopping (B 80 keV on axis ends near 5600 A; Tian et al. 1998 Fig. 10(b) SIMS near
7000-7500 A, read by eye). The Hobler local / non-local stopping model is coded and its
equations are now confirmed (Wittmann eqs. 3.17, 3.20; Hoessinger 3.127, 3.128, read
2026-11-14), but four details are stated in no source we hold (STATUS.md, Open questions):

- Q1  the Table 3.3 column "a_U": the pre-factor f (a = f a_U / 0.3) or the length a in A;
- Q2  the unit of E in x_nl = y_nl E^q: eV or keV;
- Q3  P and As parameters: Wittmann Table 3.3 or Hoessinger Table 4.1 (y_nl and q exchanged);
- Q4  simultaneous collisions: non-local part once and local part per collision (Wittmann,
      what the code does now) or the opposite (Hoessinger sect. 4.4.3).

Hobler et al., J. Appl. Phys. 77 (1995) 3697 would settle them, but we do not hold it. This
phase decides them from measured data instead, by comparing the variants with the measured
profiles printed in Tian et al. 1998 (full text in refs/, already read). The data-based
choice is a CALIBRATION (R5), not a reading of the source, and must be labelled so. The same
comparison measures the KADM amorphisation-onset gap (Gate 4c: 3-7x too early in dose) point
by point instead of against the numbers in Tian's text.

## 2. Scope

In scope:
1. Inventory of Tian 1998 Figs. 1-11 and extraction (digitisation) of the measured curves.
2. Concentration profiles from the crystal engine for the same implant conditions, with
   errors and enough ions in the tails.
3. All variants of the Hobler model (Q1-Q4) plus the current default, compared with the
   measured profiles by a metric fixed before the first comparison is run.
4. A choice among the variants on a fitting set, checked on held-out figures, or the
   stated conclusion that the data cannot decide.
5. KADM onset compared point by point with Tian's measured damage / RBS data (comparison
   only; no KADM parameter changes in this phase).

Out of scope (later phases): UT-MARLOWE or Cai electron-density stopping, any change to KADM
physics or parameters, rare-event / trajectory splitting (Phase 6), Ge and other wafers,
2-D / 3-D, user interface. Hobler 1995 is used only if the user provides a copy obtained
legitimately; never an unauthorised copy.

## 3. Tasks, in order

### Step 1 - inventory of the figures (STOP point if a tool must be installed)
- No PDF renderer is installed on this PC. Ask the user before installing one (proposal:
  `pymupdf` into `.venv` from PyPI; state the size). Do not install anything else unasked.
- Render every page of refs/Tian1998_KADM_IEEE_TED45_1226.pdf that holds a figure, at a
  resolution good enough to read tick labels (at least 300 dpi), into validation/phase5a/pages/.
- Write refs/TIAN1998_FIGURES.md: for every figure and every curve in it, the ion, energy,
  dose, tilt, twist, temperature, beam current / dose rate, oxide, wafer, what the curve is
  (SIMS, RBS, TEM, UT-MARLOWE simulation, other), axis quantities and units, log or linear
  axes, and the page / caption / text that states each condition. A condition the paper does
  not state is written as NOT STATED, never guessed (R4).
- Only measured curves are reference data. UT-MARLOWE curves are kept as a secondary
  comparison (another simulator), never as truth.

### Step 2 - digitisation, reproducible and with errors
- A script (validation/phase5a/digitise.py) that, per figure:
  - calibrates each axis from at least 3 tick marks whose pixel positions are found on the
    rendered image and whose values are read from the tick labels; log axes in log space;
  - extracts each curve (by colour or line style where possible; otherwise by explicitly
    listed points, which are stored in the repository);
  - writes data/tian1998/<figure>_<curve>.csv (depth_A, value, unit) and a JSON with the
    calibration points, image file, its sha256, and the method;
  - writes an overlay PNG (digitised points drawn on the original image) for a visual check.
- Digitisation error, reported per figure: re-locate tick marks not used for the calibration
  and give the residual (depth in A, concentration as a factor); add half the line width.
  Gate: depth residual <= 1 % of the axis range and concentration residual <= 5 %, or the
  figure is flagged and not used to choose a variant.
- SIMS detection limit / noise floor: as stated in the paper, or else the level where the
  measured curve flattens, marked as this code's reading. Points below it are not compared.

### Step 3 - simulated profiles for the same conditions
- Concentration in cm^-3 versus depth for simulate_si (perfect crystal), implant_si
  (statistical dose model) and implant_kadm, on the bins of the measured curve, with
  errors (R7). Fix implant_si.concentration first: its batches are contiguous ion blocks,
  which coincide with the dose steps; use interleaved ion groups (as
  validation.compare.interleaved_groups) and KADM windows for implant_kadm. Add a unit test.
- Damage model per figure follows the dose: below the Gate 4 onset, perfect crystal and
  implant_si must agree within errors (check it); above it, use both implant_si and
  implant_kadm and report both.
- Enough ions: every compared depth point must have at least 20 simulated ions in its bin
  or beyond it (state the count). Brute force on 16 threads; estimate run time per figure
  first and ask the user before any single run planned to take more than 1 hour.
- Beam divergence stays 0 unless the paper states it; native oxide only if stated.

### Step 4 - the variants
- Variants: stopping='srim' (default) and stopping='hobler' with
  Q1 in {f, a} x Q2 in {eV, keV} x Q3 in {Wittmann, Hoessinger} (Q3 matters only for P, As)
  x Q4 in {nonlocal-once (current), local-once}.
- Q3 and Q4 are new explicit options of crystal.Setup (for example hobler_table =
  'wittmann' | 'hoessinger', hobler_multiple = 'nonlocal-once' | 'local-once'). Like Q1, Q2
  they have no default: stopping='hobler' refuses to run unless all are given (R4).
  stopping='srim' stays the default; with it every earlier gate must give the same numbers
  and determinism hashes as validation/pc_run/ (R6; on this PC, bit for bit).
- The clamp x_nl <= 1 in the kernel is this code's choice: document it in PROVENANCE.md and
  report how often it is active for each variant.

### Step 5 - comparison metric, fixed BEFORE the comparison runs
Write validation/phase5a/METRIC.md and commit it before any variant is compared. Proposal
(edit it in the prompt if you want another):
- primary: depth at which the profile falls to fixed concentrations (for example 1e18,
  1e17, 1e16 cm^-3, only those above the detection limit), simulated minus measured, in A,
  divided by the combined error (digitisation + statistical, in quadrature);
- secondary: chi2 of log10(concentration) over the compared depth range with the same
  combined errors, and the peak position.
- Fitting set and held-out set fixed in METRIC.md before running: for example the boron
  channeling figures for fitting and the other species / energies / doses held out. If
  there are too few measured curves for a held-out set, say so and do not choose.

### Step 6 - choice, or no choice
- A variant is chosen only if, on the held-out set, it is better than the default by more
  than the combined error and no other variant is equally good within errors. Otherwise
  report "the data do not decide Q1-Q4" with the numbers. That is a valid outcome.
- A chosen variant becomes a named, labelled preset (for example
  stopping='hobler-tian1998-calibration'), CALIBRATION per R5, valid only for the species,
  energies and doses it was fitted on, and OFF by default. Changing the default is the
  user's decision, asked for at the end, not done in this phase.

### Step 7 - KADM onset against the measured data
- For the figures that show amorphisation or damage versus dose (RBS / TEM / reflectometry):
  compare implant_kadm and implant_si point by point with errors. Report onset dose and
  layer thickness differences. No KADM parameter changes; list the candidate causes again
  with what each comparison says about them.

## 4. Gate 5a (validation/phase5a/gate5a.py + gate5a.log)
1. pytest passes; all earlier gates give the same numbers and hashes as validation/pc_run/
   with default options.
2. Every digitised figure passes the residual criterion or is flagged and excluded.
3. Every comparison point has >= 20 simulated ions in or beyond its bin; every number has an
   error (R7).
4. METRIC.md was committed before the first variant comparison (git history shows it).
5. stopping='hobler' still refuses to run without all four explicit choices.
6. Result table: every variant x every figure, metric with error; the held-out result; the
   decision (variant chosen, or no decision) with its reasoning.

## 5. Deliverables
- refs/TIAN1998_FIGURES.md; data/tian1998/ (CSV + JSON); validation/phase5a/ (scripts, pages,
  overlays, logs, METRIC.md, gate5a.py, gate5a.log).
- Updated VALIDATION.md (Phase 5a section), PROVENANCE.md (new options, CALIBRATION label,
  the x_nl clamp), SOURCES.md (Tian figures as a data source, how they were digitised),
  MISSING.md, STATUS.md, FILES.md, CLAUDE.md (new commands).
- Work on a git branch `phase5a-sims`, committed in logical steps. No push unless the user
  asks. Digitised data come from a copyrighted paper: keep the repository private.

## 6. Stop points (ask the user, then wait)
- before installing a PDF renderer or any other package;
- before any single run estimated at more than 1 hour;
- after METRIC.md is written, so the user can review the metric before it is used;
- at the end: the gate result, the decision, and whether to change any default.
Then STOP for review, as in every earlier phase.
