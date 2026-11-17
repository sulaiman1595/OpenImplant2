# Phase 5bg - the damage profile of the dose model against RBS amorphisation profiles (Tian et al. 1998) (fixed BEFORE the runs)

Written 2026-11-16 on branch phase5bg-damage-rbs; committed with the readings and the script before any run of this
phase. The user chose this ("1.") after asking what the engine can say about damage and amorphisation.

## Source
Tian et al., IEEE Trans. Electron Devices 45, 1226 (1998) (refs/, read in full in Phase 5a): RBS "amorphization percentage"
against depth. The paper's simulated curves normalise the interstitial profile "with respect to the amorphous
concentration", whose value is NOT stated (Phase 5c: 10 % and 5 % of the atom density are both possible readings).
Caption of Fig. 4: the flat RBS tails (20-45 %) are background, to be ignored. Oxide not stated (bare is run, as in the
earlier Tian phases); room temperature.

## Data (data/tian1998/rbs_edges_by_eye.csv, written by read_rbs.py; gridded crops inspected before this commit)
- Fig. 2(b), As 50 keV, 7 / 30, 1e14 and 5e14: digitised in Phase 5c (fig2b_rbs_*.csv); here the depth where the falling
  edge passes 75 % is interpolated from those points.
- Fig. 4(b), P 80 keV, 5e14, 7 / 30 and 1 / 0, and Fig. 9(b), B 8e15 at 1 / 0, 15 / 35 / 80 keV: read BY EYE on enlarged crops
  with gridlines (the dashed RBS curves are noisy and cross the simulated ones): the depth where the falling edge passes
  75 % (above the background tails) and, for boron, the height of the maximum.
| curve | maximum (%) | falling edge at 75 % (A) |
|---|---|---|
| As 50 keV 7 / 30, 1e14 | plateau near 100 | from the Phase 5c points |
| As 50 keV 7 / 30, 5e14 | plateau near 100 | from the Phase 5c points |
| P 80 keV 5e14, 7 / 30 | plateau 88-95 | 1440 +- 60 |
| P 80 keV 5e14, 1 / 0 | plateau 88-95 | 1590 +- 60 |
| B 15 keV 8e15, 1 / 0 | about 85 (near 350-400 A) | 480 +- 60 |
| B 35 keV 8e15, 1 / 0 | about 90 | 1380 +- 80 |
| B 80 keV 8e15, 1 / 0 | about 90 | 2600 +- 100 |
Not used: Figs. 1(b), 5(b), 7(b) (not digitised); the near-surface parts of the curves.

## Runs (compare_rbs.py)
implant_si with the preset of each ion (arsenic_weak, phosphorus_imsil, boron_imsil) and, as a row, the default; bare
surface, 300 K, geometry as labelled, 102,400 ions, two seeds (the difference is the error shown). Simulated
amorphisation percentage = 100 x (stable Frenkel pairs per cm^3) / A, capped at 100, for three values of A:
0.20 N (THE VERDICT: the criterion amorphous_layers() uses, RHO_AMORPH / 2 pairs), 0.10 N and 0.05 N (the two readings
of the paper's normalisation; N = atom density of silicon). Boron also with the kinetic model: implant_kadm(B, E, 8e15,
tilt 1, 8 windows), fraction of amorphous cells (row, no verdict).

## Statements fixed beforehand
- EDGE: the simulated depth where the percentage last falls through 75 %, against the measured one: FITTED within
  max(10 %, the reading uncertainty); "no layer" if the simulation never reaches 75 %.
- HEIGHT (boron): simulated maximum percentage against the read one: consistent within 15 points.
- THE VERDICT: normalisation 0.20 N, presets: the number of the seven edges fitted; boron heights reported beside it.
- The other normalisations and rows are reported the same way, no verdict.
- Nothing is adopted or changed (the amorphisation criterion is the user's open decision 3; this phase gives him numbers).

## Disclosure
Known: Phase 5y: amorphous layers within 10 % for P 140 keV 5e15 and As 50 keV 5e14 (0.1-0.3 N all pass); As near threshold
amorphises too early with 0.2 N against RBS thickness points (Phase 5z: 0.4 N fits 5 of 6); "boron never reaches the
criterion in this model (max 0.08 N_Si at 8e15) although Tian reports amorphisation near 7e15" (Phase 5y): so the boron
edges are EXPECTED to come out as "no layer" at 0.20 N. Phase 5c: KADM's arsenic layers 14-45 % too thick. KADM for boron:
gate case B 15 keV 3e15 amorphous to 774 A. No run of this phase exists.

## Note on the order (2026-11-16)
This file and compare_rbs.py were written before any run, but by a slip of the session the comparison was STARTED before
they were committed (a patch meant to add a --data-only switch failed and the unpatched script ran). Both files are
committed here exactly as they were when the run started (nothing in them was changed after output was seen); the
readings file is written by compare_rbs.py itself (not by "read_rbs.py" as said above). The first results (arsenic and
phosphorus) had scrolled past in the session before this commit.
