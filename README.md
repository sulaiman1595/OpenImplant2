# OpenImplant 2

Start with SCORECARD.md (one page: what has been checked against measurements and how well it fits),
CLAUDE.md (project, rules, commands), CONTINUE.md (where the work stands), STATUS.md,
SOURCES.md (every equation and parameter and its source) and FILES.md (file list).

Two engines: a fast multi-core engine with TRIM (SRIM-2013) physics for amorphous targets, next to
the untouched reference (third_party/LunaSRIM-main), and a (100) silicon crystal engine with
channeling, thermal vibrations, a surface oxide and dose effects. What has been checked against
measurements, and how well, is in VALIDATION.md; what is still missing in MISSING.md.

Install (Python 3.10+):

    pip install numpy numba scipy lunasrim==1.0.0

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
```
The second implant starts from the damage of the first (same depth and oxide in both calls).
