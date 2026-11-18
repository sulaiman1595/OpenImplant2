# OpenImplant 2 - what the software is and how its physics works

Written 2026-11-17 from the code and the project's own documents (state: after Phase 9a, 177 tests passing).
Every model below names its source and the place in the code. Where a value is a calibration of another
simulator, an input the user must give, or a choice of this code, it is said. Numbers of the comparison with
measurements are in SCORECARD.md (one page) and VALIDATION.md (everything); sources in SOURCES.md.
Notation: energies in eV unless stated, lengths in Angstrom (A; 10 A = 1 nm), a = silicon lattice constant.

What this report is: a description of the code AS BUILT. How well it agrees with measurements is in SCORECARD.md.
What it rests on: read for it in full: SOURCES.md, PROVENANCE.md, the headers and parameter tables of crystal.py,
the header of kernels/crystal_kernel.py and its partner search, collision step, entry of the ion and energy-loss
branches; the scattering, energy-loss and free-flight routines of kernels/trim_kernel.py. Taken from the module
headers and the two tables, not from reading the routines line by line: kernels/kadm.py, tcad.py, mask2d.py and the
full-cascade routine of the amorphous kernel. Where a statement comes from a header only, the section says so.

## Contents
1. What the software does
2. How it is built, and what happens when a run is started
3. Pieces both engines share (beam, random numbers, errors)
4. The amorphous engine (SRIM-2013 / TRIM physics)
5. From ions to concentrations (dose, moments, Pearson curves, molecules)
6. The silicon crystal engine
7. Electronic stopping in the crystal (four options)
8. Damage and dose effects: the statistical model
9. Recoil cascades and the kinetic damage model (KADM)
10. Amorphous layers
11. Other wafer orientations, implant sequences, BF2
12. Two-dimensional profile at a mask edge
13. Trajectory splitting (statistics, not physics)
14. Numerical method and reproducibility
15. What was checked against measurements
16. Assumptions and limits, in one list
17. What is not in the software
18. Sources

---

## 1. What the software does
It follows single ions through a solid, one collision after another (the binary collision approximation, a Monte
Carlo method), and from many ions builds the depth profile of the implanted atoms and of the damage.

| Engine | Target | What it gives |
|---|---|---|
| Amorphous | any layers of elements and compounds, atoms at random | the same physics as SRIM-2013 (TRIM): ranges, damage, sputtering |
| Crystal | (100) silicon (other orientations as an option), with an oxide on top | channeling, thermal vibration, damage build-up with dose, amorphous layers |

Both are written in Python and compiled with numba; they run on all processor cores.

## 2. How it is built, and what happens when a run is started
```
openimplant/
  engine.py, kernels/trim_kernel.py     amorphous engine (a port of lunasrim's TRIM engine)
  tcad.py, cli_amorphous.py             dose -> cm^-3, moments, Pearson, molecules, sequences
  crystal.py, kernels/crystal_kernel.py crystal engine, dose model, presets
  kernels/kadm.py                       kinetic damage model (defects that move and react)
  mask2d.py                             2-D map at a mask edge (post-processing)
  splitting.py                          where to split trajectories (statistics)
  rng.py                                random numbers, one stream per ion
  webui.py, __main__.py                 the page in the browser, the command line
```
The reference is lunasrim 1.0.0 (J. Skowronski), a Python port of TRIM.exe that this project showed to be
byte-identical to TRIM.exe on 8 cases (27,262 of 27,262 output lines). It is kept untouched in `third_party/`.
The amorphous engine is a line-by-line port of it; the stopping tables are built by lunasrim itself.

What happens when a run is started:
1. The page in the browser (`python -m openimplant ui`, or `start_openimplant.bat`) is served by a small program on
   the same computer, at the address 127.0.0.1 only. Nothing is sent anywhere and nothing is loaded from the
   internet. The page checks the values typed in and builds a command line from them.
2. That command (`python -m openimplant crystal ...`, `amorphous ...`, `run TRIM.IN`, `mask-edge ...`) is started as
   a separate process; it is exactly what a user would type in a terminal, and the page shows it.
3. The command sets up the target (lattice or layers, stopping tables, parameters), compiles the kernel on its first
   use, and runs the ions on all processor threads; for a crystal run with a dose it does so dose step by dose step.
4. It writes a folder: `summary.json` (inputs, main numbers with errors, notes and warnings), `profile.csv`
   (concentration in atoms per cm^3 with its error against depth) and `damage.csv` or `vacancies.csv`. The page
   draws these files; several runs can be laid over each other.

## 3. Pieces both engines share

### 3.1 The beam (engine.py: beam_directions)
x is the depth (wafer normal, into the target); y is perpendicular to the primary flat, z parallel to it.
- Tilt = angle between beam and wafer normal. Twist (rotation) = angle between the plane (beam, normal) and the
  plane through the normal that is perpendicular to the primary flat. Definitions: Hoessinger, dissertation TU
  Wien, sect. 2.2.4. The beam direction is
  `(cos tilt, sin tilt cos twist, sin tilt sin twist)`. The sign of the twist rotation is a choice of this code.
- Beam divergence, OFF by default. `'gaussian'`: two independent Gaussian angles with the given standard
  deviation (a definition of the input, not a sourced model). `'cone'`: directions uniform in solid angle within
  a cone of the given half angle (the first model of UT-MARLOWE, Klein, Park, Tasch, IEEE TED 39, 1614 (1992);
  "uniform in solid angle" is this code's reading of "isotropically").

### 3.2 Random numbers (rng.py)
TRIM's own generator (L'Ecuyer's combined generator): `s1 <- 40014 s1 mod 2147483563`,
`s2 <- 40692 s2 mod 2147483399`, seeds 16381 / 12345 when none is given. Two modes:
- sequential: one stream, used exactly as TRIM uses it (the ions then agree with TRIM one by one);
- fast (default): ion i starts 2^32 draws after ion 0 of the same sequence (jump-ahead by modular
  exponentiation), so ions can run on any number of threads and the result does not depend on that number.
  2^32 draws per ion is a choice of this code.

### 3.3 Statistical errors
Every reported number carries a standard error. The ions are divided into groups (20 by default); the error is
the scatter of the group results divided by the square root of the number of groups. For depths at a fixed
concentration level the validation phase found the single-run "delete one group" estimate erratic; such errors
are taken from disjoint subsets or from runs with different seeds (VALIDATION.md, Phase 5az).

## 4. The amorphous engine (SRIM-2013 / TRIM physics)
Source for everything in this section: lunasrim 1.0.0 (trim.py, trim_setup.py, stopping.py), read in full;
code: kernels/trim_kernel.py. Nothing here is new physics.

### 4.1 Target
Each layer has an atomic density `N = 0.6022 rho / (mean atomic mass)` (atoms per A^3 with rho in g/cm^3) and a
mean atomic distance `L0 = N^(-1/3)`. The atoms have no positions: at every collision an atom is drawn at random
according to the layer's composition.

### 4.2 One step of an ion
1. Free flight path. With the reduced energy eps of the ion in the layer,
   `p_max = a_ion / (eeg + sqrt(eeg) + 0.125 eeg^0.1)`, `eeg = sqrt(eminf * eps)` (TRIM's constants per layer),
   and the path `L = 1 / (pi p_max^2 N)`. In full-cascade mode the path is L times a random number (not below
   L0); in monolayer mode it is L0. The path is cut at layer boundaries and at the surface as TRIM does.
2. Electronic energy loss over the path (4.4).
3. Impact parameter `p = sqrt(R / (pi L N))`, R a random number in (0, 1).
4. Scattering angle and energy transfer (4.3); new direction with a random azimuth.
5. The ion is followed down to 1 eV, or until it leaves through the surface (backscattered) or the back
   (transmitted).

### 4.3 Nuclear scattering: universal potential and the MAGIC formula
The interatomic potential is the ZBL universal potential: a Coulomb term times the screening function
```
Phi(r) = 0.18175 exp(-3.1998 r) + 0.50986 exp(-0.94229 r) + 0.28022 exp(-0.4029 r) + 0.02817 exp(-0.20162 r)
r = distance / a_u,   a_u = 0.8853 x 0.5292 A / (Z1^0.23 + Z2^0.23)
```
With the reduced energy eps and the reduced impact parameter b = p / a_u:
- eps > 10: closed form, `sin^2(theta/2) = 1 / (1 + (1 + b (1 + b)) (2 eps b)^2)`.
- eps <= 10: the distance of closest approach r0 is found by Newton's method (at most 14 steps, relative
  change 3e-4), then Biersack's MAGIC formula `cos(theta/2) = (b + delta + rho) / (r0 + rho)` with the fitted
  correction delta (constants 0.99229, 0.011615, 0.0071222, 9.3066, 14.813).
Energy given to the struck atom: `T = gamma E sin^2(theta/2)`, `gamma = 4 M1 M2 / (M1 + M2)^2`.
The laboratory angles of ion and recoil follow from theta and the mass ratio.

### 4.4 Electronic stopping and straggling
(The formulas of the SRIM stopping itself are not repeated here: lunasrim's `docs/physics.md`, sect. 2, eqs. 3-10,
has them; this engine only reads the tables lunasrim builds from them.)
- Stopping: the SRIM-2013 stopping of the ion in each layer (proton, helium and lithium fits, heavy-ion scaling,
  Bethe formula with shell, Barkas and Bloch terms at high energy, phase factor, Bragg rule with compound
  correction), tabulated by lunasrim on 1000 logarithmically spaced energies from 1 eV to E0 + 1 eV and
  interpolated linearly. Energy loss over a path L: `dE = L S(E)`.
- Straggling: a uniformly distributed term `(R - 0.5) w sqrt(L)`, with w the Bohr width
  `177 Z1 sqrt(Z2 N)` (with a relativistic factor) or, at low energy, a width proportional to E; it is limited
  so that it cannot exceed the loss itself.

### 4.5 Damage, three modes as in TRIM
| Mode | What is done |
|---|---|
| 1, quick (Kinchin-Pease) | only the ion is followed. Each energy transfer T is turned into a damage energy by TRIM's partition function and into vacancies by the modified Kinchin-Pease rule (0 below Ed, 1 up to 2.5 Ed, then 0.8 E_nu / (2 Ed)) |
| 2, full cascades (from the module header and PROVENANCE.md) | every atom that receives more than its displacement energy Ed leaves its site with T minus the lattice binding energy and is followed like an ion, down to 1 eV; TRIM's replacement rule (a recoil that stops where it has just displaced an atom can take that site) and its near-surface rules are kept |
| 3, monolayer steps | as 2 with a path of L0 per step, for sputtering |
Sputtering: an atom reaching the surface leaves if `E cos^2 >= Es` (planar surface barrier), else it is
reflected. Default energies when a TRIM.IN gives none: as in TRIM.

### 4.6 Behaviours of TRIM that are kept on purpose
Because the aim is "the same as SRIM-2013": pi = 3.1415926; e^2 = 14.4 and 14.41 in different places; a path
cut at the window edge that adds a density to a length; an energy bookkeeping in cascade modes that can sum to
more than 100 %; the random state restored after each cascade so that the ion path does not depend on its
cascades. PROVENANCE.md lists them.

### 4.7 Differences from the reference
All arithmetic is IEEE double precision (the reference emulates Visual Basic's single precision and x87
extended precision); tallies are kept un-normalised; the depth-by-lateral arrays are not kept; one random stream
per ion in fast mode. TRIM types 4-8 (driven by a TRIM.DAT file) are not ported.

### 4.8 How it was checked
Sequential mode: 46 of 46 reference inputs give the same ions one after another as lunasrim. Fast mode: 1430
statistical tests against lunasrim, none beyond 4 standard errors, 4 beyond 3 (about what chance gives).
Speed on the user's PC (BENCHMARKS.md): 58-77 times lunasrim on one thread, 520-804 times on 16 threads.

Known limit of the `amorphous` command (not of `run TRIM.IN`): its targets take the binding energies of
lunasrim's convenience table (lattice binding 3 eV for every atom; surface binding = heat of sublimation, and a
missing value becomes 4 eV), which differ from an example file of SRIM (silicon 2 eV; oxygen 2 eV). Ion profiles
are identical; in one test case full-cascade vacancies differ by 2.4 % and sputtering by 45 %. Do not take
sputtering yields from that command.

## 5. From ions to concentrations (tcad.py)
(From the module's function headers and PROVENANCE.md.)
- A simulated ion stands for `dose / n_ions` real ions per cm^2. Concentration in a depth bin of width w:
  `C = dose x (fraction of ions stopped in the bin) / w`. The dose is per cm^2 of wafer surface (no cosine).
- Moments of the stopped ions: projected range Rp (mean), straggling sigma (standard deviation), skewness gamma,
  kurtosis beta (Hoessinger eqs. 3.3-3.7).
- Pearson curve with these four moments: `df/dy = (y - a) / (b0 + b1 y + b2 y^2) f`, y = x - Rp, with
  `a = b1 = -gamma sigma (beta + 3) / A`, `b0 = -sigma^2 (4 beta - 3 gamma^2) / A`,
  `b2 = -(2 beta - 3 gamma^2 - 6) / A`, `A = 10 beta - 12 gamma^2 - 18` (Hoessinger eqs. 3.16, 3.18-3.22). It is
  integrated numerically; only the bell-shaped cases are given (types IV, VII, I, II).
- Molecular ions: the molecule breaks up at the surface and each atom starts with
  `E_atom = E0 m_atom / m_molecule` (Tian et al. 1998, sect. IV-C); each atomic species is run separately.
- A substrate thickness, when not given, is chosen from a short pilot run so that all ions stop inside.
- A sequence of implants into an AMORPHOUS target is the sum of its steps (amorphous targets have no dose effect).

## 6. The silicon crystal engine (crystal.py, kernels/crystal_kernel.py)

### 6.1 Lattice and frame
Diamond structure, a = 5.4307 A, 8 atoms per cubic cell, N = 8 / a^3 = 4.995e22 cm^-3 (Hoessinger sect. 2.3.1).
The default wafer is (100) with its primary flat along [011]. The crystal fills 0 <= x <= thickness.

### 6.2 Thermal vibration
Each lattice atom met is displaced by a Gaussian in the plane perpendicular to the ion's motion, with the
one-dimensional Debye amplitude
```
sigma = 12.1 A sqrt(K amu) x sqrt( (Phi(x)/x + 1/4) / (M2 Theta_D) ),   x = Theta_D / T,
Phi(x) = (1/x) Integral_0^x t dt / (exp(t) - 1)
```
Theta_D = 490 K (the value of MCIMPL, Wittmann Table 3.1), giving 0.083 A at 300 K. The same formula is
printed by Posselt et al. 2003 with the constant 12.06. The displacements of different atoms are independent
(no correlation between neighbours).

### 6.2a Where an ion enters
An ion starts half a lattice constant above the surface, at a sideways position drawn uniformly at random within
one lattice cell (a x a); the lattice is periodic, so this covers every entry point. (For other wafer orientations a
wide window is used instead; in the kinetic model the whole implant window.) This is what makes some ions enter a
channel and others hit an atom row.

### 6.3 Finding the collision partners
At each step all lattice sites ahead of the ion are searched (Hoessinger sect. 4.4.1.2): a site counts if its
distance along the flight direction l is between 0 and 0.95 a and its impact parameter is below
`p_max = 2.35 A` (the value of Hobler et al. 1991 for boron in silicon; used here for every ion). The nearest
such site defines the collision; all sites whose l lies within 0.10 a of it are treated in the same step
(simultaneous collisions). The free flight is the largest l of the accepted partners. The partners of the
previous step are always excluded in the default rule set, so that each atom is met once (a rule of this code;
checked: 1.004 +- 0.003 collisions per atom passed, and the depth in a random direction within 1 % of the amorphous
engine). p_max is a convergence parameter: results shift by a few per cent between 2.35 A and one lattice constant. The further thresholds of the source (minimum path 0.05 a, minimum distance 0.15 a,
a 30 degree rule) are available but NOT the default: as read from the source they made the code miss most close
collisions.

### 6.4 The collision
- Each partner is treated as a separate binary collision with the same universal potential and MAGIC formula as
  the amorphous engine (4.3), at the impact parameter measured to the displaced atom.
- Asymptotic treatment: positions are not changed by the collision, only momenta. The momentum transfers of the
  simultaneous collisions are added (Hoessinger sect. 4.4.2; Hobler et al. 1991). If the transfers together ask
  for more energy than the ion has, all are scaled down (energy conservation).
- The ion is followed until its energy falls to 15 eV (a choice of this code), or it leaves through the surface
  or the back.

### 6.5 Oxide on top
An amorphous SiO2 layer (density 2.32 g/cm^3, SRIM's compound dictionary) is handled by the amorphous engine;
ions leaving its back enter the crystal engine with their energy, direction and lateral position. Ions scattered
back out of the crystal are counted as backscattered and are not followed in the oxide again. This hand-off is a
construction of this code from the two validated engines.

## 7. Electronic stopping in the crystal (four options)
The choice matters most for channelled ions, which travel between the atom rows where there are fewer electrons.

| `stopping=` | Model | Status |
|---|---|---|
| `'srim'` (default) | the SRIM table of 4.4 along the whole path, with its straggling | right off axis and in amorphous material; channelled tails come out too shallow (boron about 20 %) |
| `'hobler'` | local / non-local split (below); NO straggling term for the ion | opt-in; with published parameter sets, see the presets |
| `'hobler_srim'` | the same split applied to the SRIM stopping, with straggling on the non-local share | a construction of this code (Phase 5k), opt-in |
| `'density'` | stopping from the local electron density (Klein 1990, Cai 1999) | opt-in; no variant fitted the SIMS data; not recommended |

### 7.1 The local / non-local model (Hobler)
Sources: Hobler and Poetzl, IEDM 1991; Hobler and Murthy, Proc. IIT 2000; Wittmann and Hoessinger
dissertations. The total stopping is `S_e = k sqrt(E)` with `k = k_corr k_L`, k_L the Lindhard-Scharff
coefficient
```
k_L = 8 pi hbar a0 sqrt(2) Z1^(7/6) Z2 / ( (Z1^(2/3) + Z2^(2/3))^(3/2) sqrt(M1) )     (S_e in eV A^2, E in eV)
```
A fraction x_nl of it is non-local (lost along the path, wherever the ion is), the rest is local (lost in each
collision, falling off exponentially with the impact parameter p):
```
x_nl = min( y_nl E^q , 1 )
non-local, over a path L:   dE = N k sqrt(E) L ( x_nl + (1 - x_nl) (1 + p_max/a) exp(-p_max/a) )
local, per collision:       dE = (1 - x_nl) k sqrt(E) / (2 pi a^2) x exp(-p / a)
a = f a_U / 0.3,   a_U = 0.8854 x 0.529 A / (Z1^0.23 + Z2^0.23)
```
(The term with p_max makes up for the local losses of the atoms beyond p_max, so that in a random direction the
total is S_e.) A well-channelled ion keeps large impact parameters and so loses only little more than the
non-local part. In this mode the ion's electronic loss is deterministic (no straggling). Silicon recoils, when they
are followed, always use the SRIM table with straggling, whatever the mode.

Parameter sets held (all are CALIBRATIONS, valid for the ion they were fitted for; the first three are IMSIL's,
the two of 1991 are the earlier fit of Hobler and Poetzl to boron channeling experiments):
| Set | k / k_L | f | x_nl | q | Source |
|---|---|---|---|---|---|
| boron, `hobler_table='imsil'` | 1.5 | 0.8 | 0.15 at 1 eV | 0.11 | Hobler and Murthy 2000 |
| phosphorus, `'imsil'` | 1.3 | 0.55 | 0.26 at 1 eV | 0.05 | Herzog et al., ESSDERC 1995 |
| arsenic, `'imsil'` | 1.0 | 0.40 | 0.30 | 0 | Bohmayr, dissertation 1995, Table 2.5 |
| boron, `'hobler1991'` | 1.5 | 1 -> 0.5 with x_nl | 0.035 E^0.25 | 0.25 | Hobler and Poetzl 1991 |
| boron, `'hobler1991_const'` | 1.5 | 0.8 | 0.4 | 0 | the same paper, first set |
Hobler and Murthy join S_L = k sqrt(E) to a Bethe-Bloch form at high energy,
`S_e = (S_L^-c + S_B^-c)^(-1/c)`; the kernel uses S_L alone and REFUSES energies where the other term matters.
Two older tables (Wittmann Table 3.3, Hoessinger Table 4.1) contradict each other for phosphorus, arsenic and
fluorine and leave the meaning of one column and the energy unit open; they can be used only when the caller
states both readings explicitly.

### 7.2 Local electron-density stopping (`'density'`)
`S_e = (Z1*)^2 S_p(v, r_s)`, the proton stopping in an electron gas of the local density along the path, times an
effective charge (Klein, Park, Tasch, IEDM 1990, eqs. 1-6; Cai et al. 1999, eqs. 3-16). The electron density of
crystalline silicon was computed in this project (the formulas as coded: `ed_stopping`, `ed_shape`, `ed_loss` in
kernels/crystal_kernel.py; in the papers: Klein eqs. 1-6, Cai eqs. 3, 5-12, 14-16): Hartree-Fock-Slater atoms superposed on the lattice, spherical
inside touching spheres of radius 1.1758 A, a uniform background of 0.1193 electrons per A^3 between them
(reproduces Cai's 0.119). The two papers differ in three places (correction function, charge state from a mean
or the local density, charge squared or linear); each must be chosen by the caller. As printed, the charge-state
formulas give 0.45 or 1.7 times the SRIM stopping for boron in a random direction. No variant fitted the boron
SIMS data, so nothing of it is a default or a preset.

### 7.3 The three presets (the user's choice, 2026-11-16; all opt-in)
| Preset | What it sets | Checked against |
|---|---|---|
| `boron_imsil` | Hobler stopping with the boron set of IMSIL | SIMS at 5-150 keV, on and off axis, low and high dose |
| `phosphorus_imsil` | the phosphorus set; f_rec = 0.8, N_sat = N_Si; de-channeling five times weaker (rho = 2 N_Si) | Herzog 1995 (25 keV), Posselt 2003 (140 keV): within 10-13 %, needs a thin oxide |
| `arsenic_weak` | default stopping; de-channeling five times weaker | Posselt 2005, Cai 1999, Yang 1992: off axis at 50 and 180 keV |
The weaker de-channeling value (2 N_Si) has NO source: it is the value that was compared with the data.

## 8. Damage and dose effects: the statistical model (crystal.implant_si)
This is the default way a dose acts in the crystal engine. It is the model of the simulator MCIMPL (TU Wien).

### 8.1 Defects made by one collision (modified Kinchin-Pease)
For an energy transfer T to a silicon atom (Hoessinger eqs. 3.143-3.147; Wittmann):
```
E_nu = T / (1 + k_d g(eps)),   g = 3.4008 eps^(1/6) + 0.40244 eps^(3/4) + eps
k_d = 0.1337 Z^(2/3) / M^(1/2),   eps = 0.0115 Z^(-7/3) T          (Z, M of the silicon atom; T in eV)
pairs = 0                      for E_nu < E_d
      = 1                      for E_d <= E_nu < 2.5 E_d
      = 0.8 E_nu / (2 E_d)     above,                 E_d = 15 eV
```
E_nu is the part of T that goes into atomic motion (the rest is lost to electrons by the recoils).

### 8.2 Recombination and saturation
Only a part of the generated Frenkel pairs (a vacancy and an interstitial) survives (Wittmann eqs. 3.31-3.34):
```
stable pairs = generated pairs x f_rec x (1 - C / N_sat)       C: density of stable pairs at that depth
```
| Ion | f_rec | N_sat (cm^-3) | Source |
|---|---|---|---|
| boron | 0.139 | 4e21 | Wittmann Table 3.4 |
| phosphorus | 1.0 | 2e22 | the same |
| arsenic | 2.1 | 5e22 | the same |
These are CALIBRATIONS of MCIMPL. Hoessinger's Table 3.5 prints 0.125 / 1.0 / 2.0. For other ions the two
numbers must be given.

### 8.3 How the dose is applied
The dose is split into steps (400 by default). Within a step every ion sees the same damage; the first step sees
a perfect crystal. After a step, with G the density of pairs generated in the step at a depth (100 depth bins):
```
dC/dG = f_rec (1 - C / N_sat)     ->     C_new = N_sat - (N_sat - C_old) exp(-f_rec G / N_sat)
```
(the exact solution over the step). 50 steps, the earlier default, gave tails 5-18 % too deep near a channel
above 1e14 cm^-2; 400 was adopted by the user on 2026-11-15.

### 8.4 How damage acts on the next ions (de-channeling)
With probability
```
P = min( (rho_V + rho_I) / rho_a , 1 ) = min( 2 C / rho_a , 1 ),     rho_a = 2e22 cm^-3
```
a collision partner is not taken at its lattice site but placed at random within p_max of the ion's path
(Hoessinger eq. 3.174 and sect. 4.4.4; Hoessinger and Selberherr 1999). Above rho_a every partner is random: the
material acts as amorphous. Option `dechanneling='interstitial'`: the interstitials are ADDED as extra partners
at random positions (Herzog et al. 1995, one sentence); what happens to the vacated sites is not stated, so
`vacancy_sites='keep'` or `'remove'` must be given.

### 8.5 The alternative of UT-MARLOWE (`damage_model='tian1997'`, opt-in)
`n = 0.8 E / (2 E_d)`; `delta n = n f_rec (1 - N / N_alpha)`; probability of meeting a defect
`P = gamma N / N_alpha`, gamma = 0.1, N_alpha = 10 % of the atom density; f_rec per ion: B 0.08, P 0.4, Si 0.4,
As 0.6 (Tian et al., SISPAD 1997; CALIBRATION of UT-MARLOWE). The fraction of N_alpha at which a depth counts as
amorphous is not in the paper and is a required input. Against the SIMS data it was worse than the default.

### 8.6 What the statistical model assumes
- Damage depends on depth only (one dimension), not on the lateral position.
- No time and no temperature: nothing diffuses or anneals between ions; the dose rate plays no role. The
  wafer temperature enters only through the thermal vibration amplitude.
- Vacancies and interstitials are not followed; only their density at a depth is kept.
- Earlier implanted atoms do not act on later ions.

## 9. Recoil cascades and the kinetic damage model

### 9.1 Following each recoil in the crystal (`cascades=True`)
A lattice atom that receives more than E_d = 15 eV leaves a vacancy and is followed like an ion (silicon in
silicon, same collisions); where it stops is an interstitial (Hoessinger eqs. 3.152-3.153, 3.162). Choices of
this code: no binding energy is subtracted, recoils stop at 15 eV, and TRIM's replacement rule is used.

### 9.2 Kinetic accumulative damage model, KADM (crystal.implant_kadm, kernels/kadm.py)
Source: Tian et al., IEEE Trans. Electron Devices 45, 1226 (1998), read in full. (This section follows the module
header, the driver function and PROVENANCE.md; the routines of kadm.py were not re-read line by line for it.) Here the defects are real
objects in three dimensions, and time exists.
- Geometry: implant windows of 10 a x 10 a, periodic sideways; a window receives `n = dose x area` ions, one
  after another.
- Time between two ions in a window: `dt = 1 / (6.25e18 x flux[A/cm^2] x area[cm^2])` (eq. 3). The default flux
  1e-3 A/cm^2 gives the 0.5 ms the paper quotes.
- Motion: only single vacancies and single interstitials move, by hops of length `d = sqrt(3)/4 a` with the
  frequency `nu = nu0 exp(-E_m / kT)`, nu0 = 1e13 per second, E_m = 0.45 eV (vacancy), 0.55 eV (interstitial);
  diffusion coefficient `D = d^2 nu / 6` (eqs. 1-2).
- Reactions: a defect made of n point defects has the reaction radius `n^(1/3) r0`, r0 = 0.4 a; two defects
  react when closer than the sum of their radii. I + V -> nothing; I + V_n -> V_(n-1); V + I_n -> I_(n-1);
  like defects join into clusters, which do not move. The surface removes mobile defects.
- Amorphisation: a cell whose point-defect concentration reaches 10 % of the atom density becomes amorphous;
  the rules above no longer apply inside it.
- "Amorphous pocket" probability P_a: As 0.52, P 0.4, Si 0.4, B 0 in the code (CALIBRATION; the paper's table also
  gives BF2 0.52, which the code does not hold: other ions need the two numbers as inputs).
- De-channeling: interstitials and clusters are extra collision partners, a cluster of n acting as a sphere of
  radius `n^(1/3) r_c`, r_c = 0.24 a (boron 0.20 a; CALIBRATION); atoms in an amorphous cell are random.
Choices of this code where the paper is silent: hops go in a random direction (same d, so the same D);
P_a immobilises a mobile defect where it meets one of the opposite kind; amorphisation cells are cubes of edge
2 a; a mobile defect entering an amorphous cell stays there; dopant-defect complexes are not included; vacancies
are not removed from the lattice seen by later ions; an interstitial that is struck is not set in motion; the
paper's "shadow ions" are not done.
Status: gates pass, but for boron the profiles are 7-13 % too shallow near the axis and the model amorphises
where the statistical one does not. One step of the published procedure (the "quench") is in sources that are
not held. It is not the recommended model.

## 10. Amorphous layers
A way of reading the damage profile; it does not act on the ions beyond 8.4.
- Default criterion: a depth is amorphous where `rho_V + rho_I >= 2e22 cm^-3`, i.e. where the density of
  stable pairs reaches 1e22 cm^-3 = 0.2 of the atom density. Near the threshold dose the thickness depends strongly on this number; arsenic RBS data would
  want about twice the value, while reflectometry data disagree with RBS. Left as it is (the user, 2026-11-17).
  Boron never reaches the criterion in this model (its N_sat is 0.08 of the atom density).
- Option `criterion='energy'` (Bohmayr, dissertation 1995, chapter 5, after Maszara and Rozgonyi): a depth is
  amorphous when `dose x e_d(z) >= e_c(z, T)`, with e_d the damage energy per atom and unit dose and
  `e_c = e_c0 (1 - exp(E_act (T - T_inf) / (2 k T T_inf)))^-2`, e_c0 = 12 eV per atom, and E_act, T_inf
  depending on depth through e_d (Tables 5.1, 5.2; CALIBRATION). Tested: WORSE than the default; kept as an
  option, advised against.

## 11. Other wafer orientations, implant sequences, BF2
- `wafer='110'`, `'111'` or any normal (h, k, l): the lattice is rotated in the kernel. The direction of the
  flat MUST be given, because no source read fixes it and twist is measured from it.
- Sequences: `prior_damage=` starts an implant from the damage of an earlier one (same depth and oxide). How the
  two combine is a required input: `'continue'` (the accumulation law of the new ion acts on the total; MCIMPL
  stores and re-uses the damage, Hoessinger sect. 4.5.1) or `'sum'` (Crystal-TRIM's rule, Posselt 2005). The
  measured sequences are not reproduced with the presets as they are.
- BF2: only the boron atom is followed, with `E0 m_B / m_BF2` (22 % of the energy); the damage of the two
  fluorine atoms is contained in damage numbers fitted for the molecule, f_rec = 1.2, N_sat = 5e22 (Bohmayr
  Table 2.6; the source must be named by the caller). No fluorine profile. Amorphous layers for BF2 come out
  mostly too thin, by up to 49 %.

## 12. Two-dimensional profile at a mask edge (mask2d.py)
Post-processing of a finished 1-D run; no engine is changed. The 2-D distribution is the sum of the "point
responses" over the open region of an impenetrable mask (Hobler and Poetzl, IEDM 1991; the same idea in
UT-MARLOWE, Klein et al. 1991). The sum is done exactly: an ion that stops at the sideways displacement d from
its entry point contributes to a lateral bin the length of the overlap of the bin, shifted by -d, with the
open region.
Assumptions: an ideal mask (every ion that meets it is removed; none passes through or is scattered out of its
wall); vertical walls; the shadow of a thick mask is that of the beam axis; a flat wafer under the mask; for a
run with damage the 1-D damage of the full dose is used everywhere (over-states the damage at the edge; must be
asked for explicitly). No measured 2-D profile for an ideal mask exists in what is held; the check was against
another simulation.

## 13. Trajectory splitting (statistics, not physics)
Deep channelling tails are made by few ions. Splitting restarts an ion that reaches a certain depth as several
copies of smaller weight, so that more trajectories are computed where they are rare. The expected profile does
not change. A split state holds position, direction, energy and the lattice partners of the last step, so the
copies differ only by the thermal vibration of the atoms they meet afterwards.
- Fixed depths (`split_depths`, `split_factor`; Yang et al., NIM B 102, 242 (1995)): depths and number of
  copies are inputs. Pays only for the very deep tail (4-17 times more efficient beyond the depth one ion in
  10,000 reaches; a loss for the main part of the profile).
- Adaptive (`split_adaptive=N`): Schmidt's criterion (FZR-212, 1997) applied to depth slabs: with s the
  weighted trajectory length per slab and s_s its value at the surface, an ion of weight w is split where
  `s / s_s < 2 w`, weights 1 / 2^L, at most N times. Here s is frozen during a dose step, and one depth per
  level is used; the published rule tests every cell. Gain at N = 10: median 1.7 against no splitting, mostly
  not better than well-chosen fixed depths.

## 14. Numerical method and reproducibility
- 100 depth bins for the damage (bin width = crystal depth / 100); profile bins are chosen at output.
- Ions are processed in chunks on all threads; each ion has its own random stream, so the result is identical
  on 1, 4 or 16 threads (tested in every phase that touched an engine).
- New options are off by default, and the default results are compared bit for bit with stored runs after
  every change of an engine.
- "Bit for bit" holds on one machine. A copy on another PC reports with `python -m openimplant.selfcheck`
  whether it gives the same numbers as the reference PC.
- Speed on the user's PC (16 threads; BENCHMARKS.md): amorphous engine 378,000-398,000 ions per second in quick
  mode, 3,500-15,000 with full cascades; crystal engine 5,800-34,000 ions per second depending on ion, energy and
  options.

## 15. What was checked against measurements (summary; SCORECARD.md has every row)
"Fits" means within 10 % in depth at fixed concentration levels unless stated. The rule of each comparison was
written down before it was run.
| Case | Setting | Result |
|---|---|---|
| Amorphous targets against SRIM-2013 | default | statistically the same |
| As 180 keV into amorphous Si (SIMS) | default | range +4.9 %, straggling -4 % |
| Boron 15-150 keV, low dose, on and off the <100> axis | `boron_imsil` | within about 10 %, but 6-14 % too shallow at 15-17 keV (without the preset the on-axis tails are 11-22 % too shallow) |
| Boron 80 keV through 10-40 nm thermal oxide | `boron_imsil` | all eight curves within 6 % |
| Boron 5e14-8e15, 15-80 keV | `boron_imsil` + dose model | 2-5 % RMS on the Tian curves |
| Boron along <111>, 17-150 keV | `boron_imsil`, (111) wafer | edges within -5.6 to +3.2 % |
| Boron 20 keV along [110] on (110) wafers, 1e13-1e14 | `boron_imsil` | within 8.5 % |
| the same at 1e15-1e16 | default de-channeling | NOT fitted (channelled part 2.4-3 times too small) |
| Phosphorus 25 and 140 keV | `phosphorus_imsil` | within 10-13 % with a thin oxide; never a full pass |
| Arsenic 50 and 180 keV off axis | `arsenic_weak` | fits; on axis 9-20 % too shallow |
| BF2 35-65 keV, 1e14-8e15 | boron atom + BF2 damage numbers | within about 15 % |
Not solved: arsenic on axis, at 15 keV and at 30 degrees tilt; boron below about 15 keV off axis (the data
disagree among themselves); Cai's boron curves along <110>; the kinetic model for boron; one de-channeling
strength for all ions and doses; the amorphisation criterion near its threshold.
A recurring limit of the comparisons: the native oxide thickness and the beam divergence are often not stated
in the papers, and channelled tails depend on both.

## 16. Assumptions and limits, in one list
Method
1. Binary collision approximation: the ion meets atoms one at a time (or a few at once, added as separate
   binary collisions); no many-body forces, no molecular dynamics. It becomes unreliable at very low energies.
2. One interatomic potential for all pairs (ZBL universal), with the MAGIC approximation of the scattering
   integral.
3. Collisions are treated asymptotically in the crystal (positions unchanged).
4. Electronic stopping is a continuous loss; no charge-state history of the ion. The SRIM table comes with a simple
   straggling term; the channel stopping of the presets `boron_imsil` and `phosphorus_imsil` has none.
Amorphous engine
5. Atoms at random with the layer's density; no structure, so no channeling and no dose effect.
6. Everything else is what TRIM does, including its known oddities.
Crystal engine
7. Perfect diamond lattice of silicon only; lattice constant fixed; no strain, no other crystal. Ions enter at a
   random point of the surface cell, half a lattice constant above it.
8. Thermal vibrations independent from atom to atom, Gaussian, Debye amplitude with 490 K.
9. Maximum impact parameter 2.35 A for every ion (a boron value); stop energy 15 eV.
10. Default electronic stopping has no reduction in channels; the channel stopping is opt-in and its
    parameters are calibrations for boron, phosphorus and arsenic only.
11. The oxide is amorphous SiO2 handled by the other engine; its thickness is an input and often unknown.
Damage
12. Statistical model: one-dimensional, no time, no temperature, no dose rate; parameters calibrated per ion
    with another simulator; only B, P, As (and BF2 as boron) have values.
13. De-channeling by random placement of partners with one density rho_a; no single value fits all data.
14. Kinetic model: defects hop in random directions; several details are this code's choices; not validated
    for boron.
15. Implanted atoms themselves do not change the target (no composition change, no swelling, no sputter
    erosion of the surface during a crystal run).
Output
16. Profiles are as implanted: no diffusion, no annealing, no activation.
17. Errors are statistical only; they say nothing about the error of the model.

## 17. What is not in the software
Annealing and diffusion; targets other than silicon in the crystal engine; full two- or three-dimensional
structures (trenches, real masks); fluorine from BF2; cluster and molecular ions followed as a whole; plasma
immersion implantation; channeling in the oxide; TRIM's types 4-8; a licence (none chosen yet).

## 18. Sources
The table of every model, the place in the code, the source and how much of it was read is SOURCES.md. The main
ones:
- J. F. Ziegler, SRIM-2013; J. Skowronski, lunasrim 1.0.0 (the amorphous engine).
- A. Hoessinger, dissertation, TU Wien (MCIMPL: geometry, partner search, damage, de-channeling).
- R. Wittmann, dissertation, TU Wien (Debye temperature, recombination parameters, stopping tables).
- G. Hobler, H. Poetzl, IEDM 1991; G. Hobler, C. S. Murthy, Proc. IIT 2000 (channel stopping; 2-D method).
- S. Herzog et al., ESSDERC 1995; W. Bohmayr, dissertation, TU Wien 1995 (phosphorus, arsenic, BF2 numbers;
  energy criterion).
- S. Tian et al., IEEE TED 45, 1226 (1998) (kinetic damage model); S. Tian et al., SISPAD 1997.
- K. M. Klein, C. Park, A. F. Tasch, IEDM 1990 and IEEE TED 39, 1614 (1992); J. Cai et al., 1999
  (electron-density stopping; beam divergence).
- S.-H. Yang et al., NIM B 102, 242 (1995); B. Schmidt et al., FZR-212 (1997) (trajectory splitting).
What is missing (papers not held, details not stated in any source read): MISSING.md.
