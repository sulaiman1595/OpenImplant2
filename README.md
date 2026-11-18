# OpenImplant 2

Start with SCORECARD.md (one page: what has been checked against measurements and how well it fits),
PHYSICS_REPORT.md (how the physics works: models, equations, assumptions, limits),
CLAUDE.md (project, rules, commands), CONTINUE.md (where the work stands: a summary; CONTINUE_HISTORY.md has the long notes), STATUS.md,
SOURCES.md (every equation and parameter and its source) and FILES.md (file list).

Two engines: a fast multi-core engine with TRIM (SRIM-2013) physics for amorphous targets, next to
the untouched reference (third_party/LunaSRIM-main), and a (100) silicon crystal engine with
channeling, thermal vibrations, a surface oxide and dose effects. What has been checked against
measurements, and how well, is in VALIDATION.md; what is still missing in MISSING.md.

Install (Phase 8a). The program needs Python 3.13 and exactly these versions, the ones it was developed and
validated with: numpy 2.5.3, numba 0.68.1, scipy 1.18.1, lunasrim 1.0.0 (requirements.txt, pyproject.toml).
Four ways, all giving the same numbers as the repository on the PC they were tried on (VALIDATION.md, Phases 8a, 8b).
All need Microsoft's Visual C++ Redistributable (2015-2022, x64) on the PC, because numba uses it; many PCs have it,
and the two .bat files say so if it is missing:

- Without knowing Python (Windows): unzip OpenImplant2.zip, double-click `install_openimplant.bat` (once; it needs
  the internet), then `start_openimplant.bat`. INSTALL.txt has the steps. The zip is built by
  `python tools/make_zip.py --wheel` into dist/ (not in git; nothing is uploaded anywhere).
- Without installing anything but one Microsoft component (Windows; Phase 8b): unzip OpenImplant2-portable.zip (108 MB)
  and double-click `start_openimplant.bat`. The folder holds its own Python 3.13.17 and the packages; PORTABLE.txt in
  it has the steps and the licences. Built by `python tools/make_portable.py EMBED_ZIP` into dist/.
- With pip: `pip install openimplant-2.0.0-py3-none-any.whl` (or `pip install .` in the repository), then the
  command `openimplant` is the same as `python -m openimplant`. The page then keeps its runs in the folder
  "OpenImplant runs" in your home folder (in the repository and in the unzipped folder: in `ui_runs` there). The
  tests are not installed (they need third_party/).
- In the repository, as before: `pip install -r requirements.txt` and run everything from the repository root.

`python -m openimplant.selfcheck` checks an installed copy: the versions, the files of lunasrim against the hashes
of the frozen reference, and one short run of each engine against the numbers of the reference PC. It says so if
anything differs. "Same numbers" has been shown on ONE PC (Windows 11, Ryzen 7 7700); another processor was never
tried, so run the check there.

Licence: none has been chosen for this code yet, so it is not free to pass on until its owner says so. lunasrim is
under the MIT licence; the SRIM data files it contains are for personal, non-commercial use only (terms of the SRIM
authors).

Run a TRIM.IN file:

    python -m openimplant run path/to/TRIM.IN -n 100000 -t 16 -o out
    python -m openimplant run path/to/TRIM.IN --sequential     # random numbers exactly as TRIM

Implant into (100) crystalline silicon from the command line (writes summary.json, profile.csv with
the concentration in atoms/cm^3 and its standard error, damage.csv):

    python -m openimplant crystal B 35 1e13 --depth 20000 --tilt 0 --twist 0 --oxide 16 --no-damage --preset boron_imsil -o out_b
    python -m openimplant crystal As 50 5e14 --depth 4000 --tilt 7 --twist 30 -o out_as
    python -m openimplant crystal --help

`--depth` is the thickness of the simulated crystal in Angstrom (choose it deeper than the deepest
ion; the program warns if ions leave through the back). `--preset boron_imsil` is the checked channel
stopping for boron; without it channelled boron tails are about 20 % too shallow. `--no-damage` is
for low doses (about 1e13 and below).

From Python:

    import openimplant as oi
    r = oi.simulate('TRIM.IN', n_ions=100000, threads=16)
    r.scalar('range')            # (value, standard error), Angstrom
    r.profile(r.rows()['vac_1']) # (profile, standard error) per Angstrom per ion

Checks: `python -m pytest openimplant/tests`, `python benchmarks/bench.py 1 8 16`.
Read VALIDATION.md, BENCHMARKS.md, PROVENANCE.md, MISSING.md.

Phase 2 (dose, cm^-3, moments, Pearson, tilt/twist, molecules, sequences):

    from openimplant import tcad
    r = tcad.run([('SiO2', 20), 'Si'], tcad.Implant('BF2', 65, 1e15, tilt=7, twist=30), n_ions=100000)
    depth, C, err = r.concentration('B')        # A, atoms/cm^3, standard error
    r.components[0].moments()                    # Rp, sigma, skewness, kurtosis, lateral, each with error
    r.write_csv('profile.csv')
    tcad.moment_table(['Si'], 'As', [5, 10, 20, 50, 100, 200], tilts=(0, 7), path='table.csv')

See examples/phase2_demo.py. Targets are amorphous: no channeling tail, no dose dependence yet.

The same for one implant from the command line (Phase 7c), without writing Python or a TRIM.IN file:

    python -m openimplant amorphous B 15 1e13 --substrate Si --layer SiO2,100 --tilt 7 --twist 30 -o out_a
    python -m openimplant amorphous BF2 65 1e15 --substrate Si --layer SiO2,20 --tilt 7 -n 100000 -o out_bf2

`--layer MATERIAL,THICKNESS` (A) is repeated from the surface down; `--substrate` is the bottom layer (its thickness is
chosen by the program unless `--width` is given). Written: summary.json (moments with errors, every value in use),
profile.csv (cm^-3 with errors, per atomic species), vacancies.csv. Compared with the reference in Gate 1: Si, Ge, SiO2,
Si3N4, W; other materials run the same code uncompared (the output says so). The binding energies of the target atoms
are lunasrim.api's, not SRIM's own per-element table: ion profiles do not depend on them; in the one case tested full-cascade
damage changed by 2.4 % and sputtering by 45 % (VALIDATION.md, Phase 7c): do not take sputtering yields from this command.

Phase 3a (perfect (100) silicon crystal, channeling; no damage, no oxide yet):

    from openimplant import crystal
    r = crystal.simulate_si('B', 15, tilt=7, twist=30, n_ions=20000, thickness=20000, temperature=300)
    x = r.stopped()[:, 0]            # depths (A);  r.energy_balance(), r.info

Channel tails are too shallow until the electronic stopping in channels is sourced (see VALIDATION.md).

Dose effects and oxide on (100) silicon (B, P, As):

    r = crystal.implant_si('As', 50, 5e14, tilt=7, twist=30, n_ions=6400, depth=4000, oxide=15)
    r.amorphous_layers()                 # [(top, bottom)] in A
    C, err = r.concentration(edges)      # atoms/cm^3 on your depth bins
    r.depth_grid, r.frenkel              # stable Frenkel pairs / cm^3 versus depth

Recoil cascades in the crystal:

    r = crystal.simulate_si('As', 50, tilt=7, twist=30, n_ions=2000, thickness=6000, cascades=True)
    r.T.sum(0)[3], r.T.sum(0)[4]         # vacancies and interstitials per depth bin (100 bins)

Kinetic accumulative damage model (Tian et al. 1998; B, P, As, Si):

    r = crystal.implant_kadm('As', 50, 5e14, tilt=7, twist=30, n_windows=32, depth=3000, flux=1e-3)
    r.amorphous_layers()                 # [(top, bottom)] A, cells >= 50 % amorphous
    r.per_cm3(6), r.per_cm3(7)           # remaining interstitials / vacancies (cm^-3) on 100 depth bins
    r.stopped_depths()                   # ion depths, for the dopant profile
    # implant_si dose model: 400 dose steps by default (n_ions must be a multiple of n_batches). Options, OFF by default:
    #   rho_dechannel=...            density of the de-channeling rule (default 2e22 cm^-3)
    #   amorphous_density=...        criterion of amorphous_layers() (default: the same density)
    #   dechanneling='interstitial', vacancy_sites='remove' | 'keep'
    #                                defects as added random interstitials (Phase 5u; not adopted, see VALIDATION.md)

## Channel stopping for boron (Phase 5k, OFF by default)
```python
from openimplant import crystal as C
# recommended for boron (the user's choice, 2026-11-16): the named preset = K1 below
r = C.implant_si('B', 35, 1e13, tilt=0, twist=0, n_ions=51200, depth=20000, oxide=16, damage=False, preset='boron_imsil')
# K1: IMSIL's boron calibration (Hobler and Murthy, Proc. IIT 2000); boron only, up to about 150 keV
r = C.implant_si('B', 35, 1e13, tilt=0, twist=0, n_ions=51200, depth=20000, oxide=16, damage=False,
                 stopping='hobler', hobler_table='imsil')
# also available, equivalent on the data held (Phase 5ab): hobler_table='hobler1991' / 'hobler1991_const' (Hobler and Poetzl 1991)
# K2: the same local / non-local partition applied to the SRIM stopping (a construction of this code)
r = C.implant_si('B', 35, 1e13, tilt=0, twist=0, n_ions=51200, depth=20000, oxide=16, damage=False,
                 stopping='hobler_srim', hobler_table='imsil')
```
Both fit the Cai et al. boron SIMS (1e13 cm^-2, 15-80 keV, <100> on axis and 7/30) within 10 %
(VALIDATION.md, Phase 5k). Known limit: along <110> the channelled ions come out 30-40 % too deep
(Phase 5l, open). Not validated: other ions, higher doses.

### Implant sequences in the crystal (Phase 5ak; off by default, experimental)
```python
from openimplant import crystal as C
first = C.implant_si('B', 35, 5.6e15, tilt=0, twist=0, depth=12000, oxide=5, n_ions=102400, preset='boron_imsil')
second = C.implant_si('As', 50, 1e13, tilt=0, twist=0, depth=12000, oxide=5, n_ions=102400, seed=(1, 2),
                      prior_damage=first, prior_rule='continue')      # or 'sum'; one of them must be given
# (this shows the mechanics only: with the default de-channeling rule in both steps the measured
#  sequences are NOT reproduced; see "Recommended settings" below for the options that are)
```
The second implant starts from the damage of the first (same depth and oxide in both calls).

### A cleaner deep tail for the same number of ions (Phase 6a; off by default)
```python
r = crystal.implant_si('B', 15, 1e13, tilt=4, twist=30, n_ions=102400, depth=5000, oxide=10, preset='boron_imsil',
                       split_depths=[1240, 1960, 2380], split_factor=10)     # depths in A from the surface: your choice
depths, weights, parents = r.stopped_weighted()       # every entry carries a weight; r.FIN is refused on purpose
conc, err, entries = r.concentration(edges)           # atoms/cm^3 with errors (groups of primary ions)
```
An ion that reaches a split depth is restarted as `split_factor` copies of 1 / split_factor weight (Yang et al. 1995).
The expected profile is unchanged (VALIDATION.md, Phase 6a). WHEN IT PAYS: only for the very deep tail. The run takes
2-3.5 times longer; for the part of the profile that holds 99.9 % of the ions a plain run with more ions is as good or
better; beyond the depth that only 1 ion in 10,000 reaches it is 4-17 times more efficient, at 3 in 100,000 10-37
times. The setting tested (a choice of this project, not from the paper): depths where about 10 %, 1 % and 0.1 % of
the ions of a short trial run lie deeper, 10 copies. Python only (no command line yet). Checked with the default dose
model, B and As; only run, not validated, together with interstitial mode, tian1997, cascades, prior_damage, BF2.

### The page in the browser (Phase 7): the easiest way to run an implant
Double-click `start_openimplant.bat` (or type `python -m openimplant ui`). A page opens in your browser. Fill in the ion,
energy, dose and the depth of the simulated crystal, press Run, and the depth profile is drawn when the run has finished,
with its error bars, the main numbers and any note or warning of the program. Leave the black window open while you use
the page; close it to stop (a run that is still going is stopped with it).
- It runs on this computer only (address 127.0.0.1); nothing is sent anywhere and nothing is loaded from the internet.
- Every run is kept as a folder in `ui_runs/` (summary.json, profile.csv, damage.csv), exactly what the command line
  writes; the page shows the matching command under the numbers. Tick several finished runs to draw them together.
- The values already in the form are the program's own defaults; a field left empty is left to the program.
- If the program refuses a combination, its own sentence is shown in red.
- Map at a mask edge (Phase 7b): tick "Keep the ion positions" before the run; afterwards choose the run in the card
  "Two-dimensional map at a mask edge", fill in the open region, the angle of the edge, the mask thickness and the
  size of the picture (nothing is pre-filled), and press "Draw the map". Its limits are those of the section below.
- Amorphous layers (Phase 7c): choose "amorphous layers" under Target, give ion, energy, dose, the substrate and any
  layers on top. The profile is drawn in the same chart, so a crystal run and an amorphous run of the same implant can
  be laid over each other (tick both under "Finished runs").
- A TRIM.IN file (Phase 7e): choose "a TRIM.IN file made by SRIM" under Target and pick the file. It is run as it is
  (calculation types 1, 2, 3), the same as `python -m openimplant run`. A TRIM.IN has no dose: the "dose for the
  chart" only scales the drawn curve (stopped ions per A and ion x dose x 1e8) and is not written into the run's
  files; without it the numbers are shown and no curve. Give at least 1280 ions for errors from 20 groups; with 64
  ions or fewer no error can be formed and the page says so. If the file sets a plot window (Xmin, Xmax), the curve
  covers only that depth range, and the page says so.
- Not in the page (Python or command line only): `run --sequential`, trajectory splitting, the kinetic damage model.
  Trajectory splitting (Python only, both opt-in): `implant_si(..., split_depths=[...], split_factor=m)` with depths
  you choose (Phase 6a), or `implant_si(..., split_adaptive=N)` where the program chooses the depths itself from
  the trajectories of the earlier dose steps (Phase 9a; Schmidt's criterion on depth slabs; N = 10 was tested). Both
  leave the result unchanged within the errors; the adaptive one needs no depths but is mostly not faster than
  well-chosen fixed depths (VALIDATION.md).
- Progress (Phase 7d): during a crystal run the page shows "dose step k of N" with a bar and an estimate of the time left
  (from the steps done so far, the first one left out; it is an estimate). During an amorphous run only the stage is
  shown (the short run that sizes the substrate, then atom k of m): how far the program is inside a stage is not known.
  How it works: the page sets the environment variable OPENIMPLANT_PROGRESS to a file name (progress.log in the run's
  folder) and the commands `crystal` and `amorphous` then append one line per step to it. In a terminal the variable
  is not set and nothing is written; the results are the same either way.

### Two-dimensional profile at a mask edge (Phase 6b; command line since Phase 7b)
From the command line (or from the page, see above): keep the ion positions of a run, then make the map from its folder.
```
python -m openimplant crystal B 15 1e13 --depth 4000 --no-damage --preset boron_imsil --save-ions -o out_m
python -m openimplant mask-edge out_m --opening=-500,500 --edge-angle 30 --mask-thickness 2000 --lateral=-1500,1500,50 --depth=0,3000,50 --level 1e16
```
`--opening=A,B` is the region NOT covered by the mask (A; `-inf` / `inf` for no mask on that side), `--lateral` and `--depth`
are LO,HI,STEP of the picture (A). None of these has a default. Tilt, twist and dose are read from the run. Written:
mask2d.csv (the map with its errors), mask2d_lateral.csv, mask2d.json (numbers and notes), mask2d.npz (full precision).
Write values that start with a minus sign with `=` as above. In Python:
```python
import numpy as np
from openimplant import crystal, mask2d
r = crystal.implant_si('B', 15, 1e13, tilt=7, twist=0, n_ions=409600, depth=5000, oxide=10, preset='boron_imsil', damage=False)
m = mask2d.mask_edge(r, opening=(-np.inf, 0),        # open for u <= 0, mask over u > 0 (A); a window: opening=(-1000, 1000)
                     edge_angle=0,                   # angle between the mask edge and the primary flat (deg)
                     mask_thickness=0,               # A; with a thickness also give tilt= and twist= (shadow of the beam)
                     lateral_edges=np.arange(-3000, 3001, 100.), depth_edges=np.arange(0, 5011, 100.))
m.conc, m.err          # atoms/cm^3 and its error, [lateral bin, depth bin]; m.u, m.x: bin centres (A)
m.lateral_dose         # atoms/cm^2 against u (the map summed over depth)
m.reach(1e16, edge=0)  # how far under the mask the concentration is still 1e16 cm^-3 (A), with an error (see below)
```
The map is built from the ions of a normal run: every ion is placed at every entry point of the open region (Hobler and
Poetzl 1991). u is the sideways axis perpendicular to the mask edge; a beam with twist = edge_angle is tilted towards +u.
On the (100) wafer edge_angle 0 is an edge along <110> and 45 an edge along <100>. The error of `reach` can be trusted
only where the bins at the contour hold many ions (hundreds); at the edge of the statistics it is unreliable and the
value itself moves with the bin size (10-20 nm in the test). LIMITS: the mask is ideal (every ion
that meets it is removed: no scattering out of its wall, no ion through its corner), its walls are vertical; a run with
damage build-up is refused unless `lateral_damage='uniform'` is given (the damage is then taken as if the mask were not
there, which is wrong near the edge); results of trajectory splitting are not accepted. Checked: exact identities with
the 1-D profile, SRIM for amorphous targets, and four published simulated maps (VALIDATION.md, Phase 6b: the sideways
reach comes out from about 30 % shorter to 7 % longer than in those figures depending on the bin size (mostly shorter; not resolved better than +- 10-20 nm)). There is no measured 2-D profile to check against.

## Recommended settings for (100) silicon, and their known limits (2026-11-16)
State at the close of the validation phase (2026-11-16, Phases 5a-5bb; one page: SCORECARD.md; every number: VALIDATION.md):
- USABLE with the limits listed below: amorphous targets (the SRIM-2013 physics); boron with `boron_imsil` at 15-150 keV on
  and off the <100> axis, low and high dose; BF2 with the opt-in damage numbers at 35-65 keV from 1e14 to 8e15 (within about
  15 %); arsenic with `arsenic_weak` off axis at 50 and 180 keV (checked at 1e14-5e14); phosphorus with `phosphorus_imsil` on a wafer with a thin
  oxide (within 10-13 %, never a complete pass).
- NOT SOLVED: arsenic on axis (needs the optional channel stopping, which costs elsewhere), at 15 keV and at 30 deg tilt;
  boron below about 15 keV off axis (the data disagree among themselves); boron along <110>; the kinetic damage model for
  boron; one de-channeling strength for all ions; the amorphisation criterion near its threshold.
- ERRORS (Phase 5az): the scatter of a level depth between independent runs of 102,400 ions was 0.6-2.3 % of the depth.
  Take it from repeated runs with different `seed=` or from disjoint parts of one run; the delete-one-group jackknife used
  in the older validation logs is right on average but unreliable for a single run. No dependence of the result on the
  number of ions was found (bounded at about 2 %). Choose the ion number from the lowest concentration wanted: the runs
  that worked had about 40-160 ions per bin at that level, i.e. the level 40-160 times above dose / (ions x bin width)
  (example: 1.6 million ions and 25 A bins for 1e18 at a dose of 8e15: about 50 ions per bin).

- WAFER ORIENTATION (Phase 5bh): the default is a (100) wafer. Others: `wafer='110'`, `'111'` or a normal `(h, k, l)` together with
  `flat=(u, v, w)`, the direction parallel to the primary flat in cubic axes (required: it is not taken from any source,
  and twist is measured from it: at twist 0 the beam tilts towards flat x normal, so the SIGN of flat matters, e.g. on a
  (111) wafer with flat=(1,-1,0) tilt 54.74 at twist 0 is [001]); `--wafer 110 --flat 0,0,1` on the command line. The lattice is rotated, so oxide, dose
  model and damage profile are those of that wafer. Checked against the default path and against beam-tilt emulations;
  compared with measurements in Phase 5bi (boron along [111]: edges within 6 % with the preset; phosphorus on (110) wafers: the
  earlier mixed result unchanged). Not for implant_kadm, not with stopping='density'.
- BEAM DIVERGENCE: `divergence=` is by default the standard deviation of a Gaussian spread (degrees). If the implanter's
  half-angle divergence is known, use `divergence=half_angle, divergence_model='cone'` (Phase 5be; `--divergence-model cone`
  on the command line; available in the crystal functions and engine.simulate, not in tcad.run). Where tested (boron 15-35 keV,
  arsenic 180 keV near the axis) the cone of 0.5 deg and a Gaussian of 0.25 deg agree within about 1-2 %.

Defaults are unchanged; each line below is an opt-in preset, a CALIBRATION valid for its ion only.
| ion | use | what it sets |
|---|---|---|
| boron | `preset='boron_imsil'` | IMSIL boron channel stopping. Nothing else: the dose model stays the default. |
| phosphorus | `preset='phosphorus_imsil'` | IMSIL phosphorus channel stopping; damage numbers f_rec = 0.8 and N_sat = N_Si (IMSIL's, Herzog 1995) instead of 1.0 and 2e22; de-channeling rule five times weaker than the default (rho_dechannel = 2 N_Si); the criterion read by amorphous_layers() pinned at the default 2e22. |
| arsenic | `preset='arsenic_weak'` | default stopping; de-channeling rule five times weaker than the default; amorphous_layers() criterion pinned at 2e22. |

What each was checked against (run with exactly these options unless a note says otherwise) and where it fails:
- **boron_imsil**: Cai 1999, Park 1991, Hobler 1990 / 1991, Posselt 2005, 5-150 keV, on axis and tilted, 0-40 nm
  oxide, mostly 1e13-1e14: usually within 5-10 %. On axis at 15 keV from 1e13 to 8e15 (Phase 5bd, Klein 1991): within about 8 % up to
  2e15, at 8e15 9-13 % too shallow with a 10 A oxide and right on a bare surface (oxide not stated); the weak rule, run with
  the 10 A oxide, is 8-27 % too deep at 2e15 and 8e15. Limits: 15-17 keV on <100> 6-14 % too shallow; on axis at
  5.6e15 the (default) dose model is 13-21 % too shallow near the top; along <110> see VALIDATION.md.
- **phosphorus_imsil**: Herzog 1995, 25 keV, 7 deg and on axis, 1.3e13-1.5e15 (Phases 5r, 5ai): with 10 A oxide
  most levels within 10 %, misses up to about 13 %; WITHOUT oxide up to 24 % too deep. Closely related
  settings, not the preset itself: Posselt 2003, 140 keV (Phase 5w: the interstitial mode, which behaves the
  same within about 1 point) within 10-13 % with 15 A oxide; planar and [211] channeling (Phase 5ah: default
  f_rec / N_sat): shape right, shoulder height within about 50 %. Limits: on a BARE surface near a channel it
  overshoots (Tian's 80 keV, 5e14, on axis: +37 % in depth; +13 % with 16 A; off axis at 7/30 within 2-9 %).
  Highest dose run: 1.5e15 (25 keV), 5e15 (140 keV, related setting).
- **arsenic_weak**: Posselt 2005, 50 keV on axis, 8e10-1.3e14, 5 A oxide assumed (Phases 5aj, 5al): three of
  five curves within 10 %, the others up to 17 % short in the tail; Cai 1999, 1e13 (Phase 5am): 180 keV on
  axis fits with 10 A oxide, 50 keV on axis fits at none of 5, 10, 16 A; Tian's 50 keV at 1e14-5e14, 7/30
  (Phase 5v): 4-9 %. Limits: the preset uses no arsenic channel stopping, so the deepest channelled ions stop too
  early (profiles end near 450 nm at 50 keV where the measurement runs past 500 nm); near a channel on a
  bare surface it overshoots (Tian 1e14 at 1 deg: +19 %); results move by tens of percent between 0 and 15 A
  of oxide. HIGHEST DOSE CHECKED: 5e14 off axis, 1.3e14 on axis: below typical source / drain doses.
- **thick oxide** (Phase 5ap; Bohmayr 1995, 10 nm oxide stated, 7 deg tilt): boron_imsil fits B 40 keV (twist read as 0), arsenic_weak
  fits As 50 keV at 1e14 (2-5 points better than the default), phosphorus_imsil is within 4 % at five of six levels of P 50 keV at 3e14; the default
  is 9-24 % too shallow in the tails.
- **large tilt** (halo / LATID-type implants): checked on ONE profile only (As 30 keV, 1e14, 30 deg, 10 nm oxide), and there
  every setting, the amorphous engine included, is 10-14 % too shallow; the cause is open (VALIDATION.md, Phase 5ap
  investigation). Separately, for AMORPHISED silicon and the amorphous engine (Phase 5aq: Sb 70 keV, B 10 keV,
  measured ranges against tilt): the change of range with tilt agrees within 2-8 % at 15-45 deg and is 12-28 % off at
  60 deg. For CRYSTALLINE silicon at large tilt: the arsenic profile above (10-14 % off), and boron 10 keV junction depths
  (Phase 5at): on axis -2 % bare and -10 % with 15 A oxide, at 45 and 60 deg within 7 % unless the beam meets a <110> axis, at
  15 and 30 deg 11-31 % too shallow against Claudio's table: no option of this code closes that gap, but another
  measurement of 10 keV boron (Bohmayr, 7 deg) disagrees with those wafers and is matched within 6 % (Phase 5av). In amorphised silicon junction depths
  agree within 7 % from 0 to 60 deg.
- **BF2** (Phase 5ar; an option, not a preset): `C.implant_si('BF2', 65, 2e15, tilt=1, twist=0, depth=4000, n_ions=102400,
  preset='boron_imsil', bf2_damage='bohmayr')` runs the boron atom of the molecule at 22.5 % of the energy with damage
  numbers fitted for the molecule; the dose counts boron atoms; fluorine is not followed (no fluorine profile).
  Checked on three data sets: 65 keV at 1 / 0 on a bare surface, 5e14-2e15: 3-10 % too deep (without the fluorine
  damage 28-41 %); 40 keV at 7 / 63 through 10 nm oxide, 5e13: 12-15 % too shallow (there plain boron at the reduced
  energy fits). Phase 5ay (35 keV, 1e14 and 8e15, on axis and at 8 / 30, stated 1 nm oxide, -20 C): by the rule fixed beforehand
  with 102,400 ions no curve passed (two for lack of ions); with 1.6 million ions: 8e15 on axis within 6 %, the 8 / 30 curves
  3-10 % shallow, 1e14 on axis 9-15 % too deep; without the fluorine damage 14-59 % too deep except at 1e14, 8 / 30. At high
  dose use enough ions for the lowest level wanted (1.6 million for 1e18 at 8e15). Amorphous layers for BF2 come out mostly TOO THIN with the default criterion (Phase 5as: 25-49 % at 5e14,
  10-28 % at 15-35 keV; right only at 65 keV and 2e15-8e15); with `amorphous_density=1e22` (0.1 of the atom density in
  pairs, Tian's criterion) nine of eleven measured points are within 10 %. Do not rely on the default there.
- **damage profile** (Phase 5bg; RBS of Tian 1998): `r.frenkel` on `r.depth_grid` (damage.csv on the command line). For arsenic
  and phosphorus at 5e14 the depth of the heavily damaged zone is right within about 3-6 % off axis; at 1e14 arsenic it is 34 %
  too deep (against a reading uncertain by 19 %). For BORON treat it with caution: the model's boron damage saturates at
  40 % of the amorphisation criterion whatever the dose, while RBS at 8e15 shows more (between 48 and 90 %, depending on how
  its background is subtracted); the kinetic model gives 100 % and a zone 21-61 % deeper (single runs).
- **amorphous layers, optional energy criterion** (Phase 5au): `r.amorphous_layers(criterion='energy')` uses the published
  deposited-energy threshold (boron, silicon, phosphorus, arsenic; depends on wafer temperature). NOT recommended:
  against measured thicknesses it is 10-54 % too thin for arsenic and 24-29 % for phosphorus, worse than the default.
- **boron off axis at low dose** (Phase 5aw; Klein, Park, Tasch 1990: 15 and 35 keV, tilt 4 and 9 deg, rotation 0 and 30 deg):
  by the rule fixed beforehand boron_imsil fits 4 of 8 off-axis curves on a bare surface (misses 11-14 %, too shallow at
  rotation 30). As a sensitivity only (the oxide of those wafers is not stated): with a 15 A oxide all curves are within 8 %.
  Phase 5ax: with a 10 A oxide (inferred from sister wafers of the same implanter) and the stated beam divergence
  (`oxide=10, divergence=0.25`) 7 of 8 curves fit; the eighth (15 keV, rotation 30, tilt 4) is 9-10 % too shallow, on the 10 % line (a miss by the plain rule of Phase 5aw).
- **boron from BF2 at low dose against tilt** (Phase 5bb; Gupta 1992, map of the boron concentration at a fixed depth, 35 and
  65 keV, 1e13, tilt 0-10 deg): on axis the simulation is 1.2-1.45 times the map; beyond 4 deg it is 0.4-0.55 times at 35 keV and
  0.56-1.13 times at 65 keV. At the nominal depth the concentration falls about twice too fast with tilt (not along
  rotation 0 at 65 keV), but the paper's depth scale (10 %) is enough to remove that: not decided.
- **arsenic against tilt and rotation** (Phase 5ba; Yang 1992: 15 / 50 / 180 keV, 1e14, tilt 0 / 2 / 10 deg, stated 1 nm oxide):
  read by energy, at 50 and 180 keV arsenic_weak fits off axis (five of six curves within 8 %, one at -11 %) and reproduces
  the rotation effect; on axis it is 9-20 % too shallow below 1e17 unless the optional channel stopping is added (then within 8 %).
  By the rule fixed beforehand over all twelve curves: 5 fitted, 1 undecided, 6 missed (three of them within 20 %).
  At 15 keV neither setting fits (15-23 % too deep at the upper levels off axis; the channel stopping is worse there), but
  that panel of the paper holds at most 75 % of the stated dose, so it is not a clean test. The default is up to 46 % too shallow.
- **arsenic, optional channel stopping** (Phase 5ao; not part of any preset): `stopping='hobler', hobler_table='imsil'`
  (IMSIL's 1995 arsenic set, from Bohmayr's dissertation). Together with the weak rule (`rho_dechannel=2 * N_SI`)
  it repairs the deep tail (1-3 % instead of 11-17 % short on Posselt's curves) but puts the top of the
  low-dose on-axis profiles 12-13 % too shallow; three of Posselt's five curves within 10 % either way.
- **amorphous layers**: with the phosphorus and arsenic presets amorphous_layers() has not been compared
  with any measurement.
- **Implant sequences** (prior_damage): the presets as they are do NOT reproduce the measured sequences of
  Posselt 2005 (1 of 6 curves, validation/phase5an/seq_presets.log), because 'boron_imsil' keeps the default
  de-channeling rule. With the weak rule in the boron step as well, 5 of 6 (Phase 5ak):
```python
from openimplant import crystal as C
N_SI = 8.0 / C.A_SI ** 3 * 1e24
first = C.implant_si('B', 35, 5.6e15, tilt=0, twist=0, depth=12000, oxide=5, n_ions=102400, preset='boron_imsil', rho_dechannel=2 * N_SI)
second = C.implant_si('As', 50, 1e13, tilt=0, twist=0, depth=12000, oxide=5, n_ions=102400, seed=(1, 2),
                      preset='arsenic_weak', prior_damage=first, prior_rule='continue')
```
Always give the oxide you believe is on the wafer (`oxide=` in A): for on-axis implants it matters as
much as the model. Without a preset (the default) phosphorus and arsenic profiles near a channel come
out 15-50 % too shallow from about 1e13-1e14 cm^-2 on. Details and numbers: SCORECARD.md, VALIDATION.md.
```python
r = C.implant_si('As', 50, 1e14, tilt=0, twist=0, depth=12000, oxide=5, n_ions=102400, preset='arsenic_weak')
r = C.implant_si('P', 25, 1e14, tilt=7, twist=0, depth=8000, oxide=10, n_ions=102400, preset='phosphorus_imsil')
```
    python -m openimplant crystal As 50 1e14 --depth 12000 --tilt 0 --twist 0 --oxide 5 --preset arsenic_weak -o out_as

Command line, further options of the `crystal` command only (Phase 5bf): `--seed A B` (two integers; repeat a run with another seed to see its
statistical scatter) and implant sequences: run the first implant, then the second with
`--prior-damage FOLDER_OF_THE_FIRST --prior-rule continue` (or `sum`), the same `--depth` and `--oxide`, and another `--seed`:

    python -m openimplant crystal B 35 5.6e15 --depth 12000 --tilt 0 --twist 0 --oxide 5 --preset boron_imsil --rho-dechannel 9.99e22 -o out_b
    python -m openimplant crystal As 50 1e13 --depth 12000 --tilt 0 --twist 0 --oxide 5 --preset arsenic_weak --seed 1 2 --prior-damage out_b --prior-rule continue -o out_as2

(9.99e22 cm^-3 is twice the atom density of silicon: the weak rule in the boron step, without which the measured
sequences are not reproduced; see "Implant sequences" above.)
