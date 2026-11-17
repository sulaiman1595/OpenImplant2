"""Phase 3a: implantation into single-crystal silicon (perfect crystal, no
damage accumulation).  See kernels/crystal_kernel.py for the model and
PROVENANCE.md / MISSING.md for what is sourced, what is not.
"""
import math
import time
import os
import numpy as np
import numba
from scipy import integrate

import lunasrim
from lunasrim import data_files
from lunasrim.api import _DISPLACEMENT, _LATTICE
from lunasrim.srim import Element, Ion, Layer, Target as LTarget, TRIM
from lunasrim.trim_setup import TrimTarget

from . import rng as _rng
from .engine import beam_directions
from .kernels import crystal_kernel as CK
from . import splitting as _splitting

# Silicon: diamond structure, lattice constant 5.4307 A (Hoessinger diss., sect. 2.3.1)
A_SI = 5.4307
# diamond structure = fcc with a two-atom basis (0,0,0), (1/4,1/4,1/4): 8 atoms per cubic cell
BASIS_DIAMOND = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0],
                          [.25, .25, .25], [.25, .75, .75], [.75, .25, .75], [.75, .75, .25]], dtype=np.float64)
# Debye temperature of silicon: 490 K from channeling experiments, the value
# used in MCIMPL-II (Wittmann diss., Table 3.1; others listed: 645 K, 450 K)
THETA_D_SI = 490.0

# Hobler electronic stopping parameters for silicon, Wittmann diss. Table 3.3:
# (k_corr, 'a_U' column, y_nl, q).  UNVERIFIED use, see hobler_setup().
HOBLER_SI = {5: (1.75, 0.450, 0.050, 0.230), 7: (1.6861, 0.4364, 0.3177, 0.1101),
             8: (1.55, 0.099, 3.193e-5, 0.97), 9: (0.9, 0.6586, 0.08, 0.0),
             14: (1.4, 0.4, 0.12, 0.1), 15: (1.2674, 0.4212, 0.1447, 0.0253),
             32: (1.15, 0.3, 0.3, 0.0), 33: (1.1316, 0.3056, 0.2991, 0.0243),
             49: (1.1, 0.3, 0.5, 0.0), 51: (1.1, 0.3, 0.5, 0.0), 54: (1.1, 0.3, 0.5, 0.0)}
# The same parameters as printed in Hoessinger diss. Table 4.1 (node61.html, read 2026-11-14).
# They contradict Wittmann Table 3.3 for P and As (y_nl and q exchanged) and for F; which is
# right is not stated (MISSING.md).  B, N, In, Sb agree (Table 4.1 rounds N).
HOBLER_SI_HOE = {5: (1.750, 0.450, 0.050, 0.230), 7: (1.6861, 0.436, 0.318, 0.110),
                 9: (1.6119, 0.607, 0.000, 0.000), 15: (1.267, 0.421, 0.025, 0.145),
                 33: (1.132, 0.306, 0.024, 0.299), 49: (1.100, 0.300, 0.500, 0.000),
                 51: (1.100, 0.300, 0.500, 0.000)}
# IMSIL's default parameters for boron in silicon as printed by Hobler and Murthy, Proc. IIT 2000,
# p. 209, ref. [55]: k/k_L = 1.5, c = 0.9, x_nl(1 eV) = 0.15, q = 0.11, f = 0.8 (read in full, equations on
# the page image).  CALIBRATION of IMSIL, boron only (R5).  Here f IS the screening pre-factor of
# a = f a_ZBL / 0.3 (their eq. 4) and E IS in eV, so no reading has to be chosen for this table.
# (k/k_L, f, x_nl at 1 eV, q); c is kept separately.
# Phosphorus (Phase 5m): Herzog, Simionescu, Hobler et al., ESSDERC 95, p. 188 (page image): k = 1.3 k_L,
# a = 0.55 a_OR (a_OR = a_12 / 0.3, so f = 0.55; Hobler and Murthy eq. 6 gives 0.556), y_nl = 0.26 eV^-0.05
# (0.25 in Hobler and Poetzl 1993, changed to 0.26 by Herzog et al.), q = 0.05.  CALIBRATION of IMSIL (R5).
# c for phosphorus is not printed as a number: Hobler and Murthy Fig. 2 shows 0.8 <= c <= 1.35 for all
# 3 <= Z1 <= 33; the lower bound 0.8 is used for the Bethe-Bloch guard only (it gives the largest change).
# Arsenic (Phase 5ao): W. Bohmayr, dissertation TU Wien 1995, Table 2.5 ("parameters of the electronic stopping
# power model after Hobler"; https://www.iue.tuwien.ac.at/phd/bohmayr/node37.html, read in full, table and eqs.
# 2.42-2.47 on the page images): k_corr = 1.00, f = 0.40, q = 0.00, y_nl = 0.30 eV^-q.  The same three values are
# plotted by Hobler and Murthy 2000 (Figs. 1, 3: measured 0.994, 0.398, 0.295).  The primary paper (Simionescu et
# al., NIM B 100, 483 (1995)) is not held.  CALIBRATION of IMSIL (R5); the IMSIL manual of 2021 gives other
# defaults today (f = 1.37 / Z1^(1/3), energy-dependent x_nl).  c for arsenic: not measured (Fig. 2 of Hobler and
# Murthy, interpolated line near 1.06); 0.8 is used for the Bethe-Bloch guard only, as for phosphorus.
HOBLER_IMSIL = {5: (1.5, 0.8, 0.15, 0.11), 15: (1.3, 0.55, 0.26, 0.05), 33: (1.0, 0.40, 0.30, 0.0)}
HOBLER_IMSIL_C = {5: 0.9, 15: 0.8, 33: 0.8}
# Hobler and Poetzl, IEDM 1991, pp. 693-696 (read; eqs. 1-4 and the parameters on the page image): the
# earlier boron calibration, from channeling experiments in <100> AND <110> silicon at 17 and 150 keV:
# S_e = k sqrt(E), k = 1.5 k_L, a = f a_12 / 0.3 (a_12: screening length of the ZBL potential), pmax = 2.35 A;
#   'hobler1991_const': x_nl = 0.4, f = 0.8 (their first set);
#   'hobler1991': the refined set, x_nl = min(y_nl E^q, 1), y_nl = 0.035 eV^-0.25, q = 0.25,
#                 f = f1 + (f2 - f1) x_nl with f1 = 1, f2 = 0.5 (eq. 4).
# CALIBRATION, boron only (R5); the column is f and E is in eV, as printed.  Third entry of 'hobler1991': f1.
HOBLER_1991 = {5: (1.5, 1.0, 0.035, 0.25)}
HOBLER_1991_F2 = {5: 0.5}
HOBLER_1991_CONST = {5: (1.5, 0.8, 0.4, 0.0)}
# Arsenic as PLOTTED by Hobler and Murthy, Proc. IIT 2000, Figs. 1 and 3 (Phase 5ao; marker centroids measured on
# the page image, validation/phase5ao/read_figs.py; the same reading gives 1.502 / 0.806 / 0.550 where the paper
# prints 1.5 / 0.8 / 0.55): k/k_L = 0.994 -> 1.0, (k/k_L) x_nl = 0.295 -> x_nl = 0.30 ("a value for As determined
# in [56]", Simionescu et al. 1995, not held), f point 0.398 -> 0.40 (eq. 6 gives 0.427).  Reading error about 0.01.
# (The complete set was then found in Bohmayr's dissertation, see HOBLER_IMSIL: this table is kept for the
# sensitivity runs of Phase 5ao only.)  Taken from that paper alone the set is INCOMPLETE: it states neither the energy E1 at which x_nl = 0.30 holds nor the exponent q for
# arsenic, nor which f goes with it; c has no measured point at Z1 = 33.  So hobler_q, hobler_e_ref and hobler_f
# are REQUIRED inputs (R4) and nothing here is a verified arsenic parameter set.  (k/k_L, f point, x_nl at E1)
HOBLER_MURTHY_FIG = {33: (1.0, 0.40, 0.30)}
HOBLER_TABLES = {'wittmann': HOBLER_SI, 'hoessinger': HOBLER_SI_HOE, 'imsil': HOBLER_IMSIL,
                 'hobler1991': HOBLER_1991, 'hobler1991_const': HOBLER_1991_CONST, 'hobler_murthy_fig': HOBLER_MURTHY_FIG}
HOBLER_FIXED = ('imsil', 'hobler1991', 'hobler1991_const')        # tables whose source fixes column and unit
# Named presets (chosen by the user, 2026-11-16).  A preset only sets options; nothing is a default.
#   'boron_imsil': IMSIL's boron calibration (Hobler and Murthy 2000) = stopping='hobler',
#   hobler_table='imsil'.  CALIBRATION valid for boron in (100) silicon; validated here against the
#   Cai et al. SIMS at 1e13 cm^-2, 15-80 keV, <100> on axis and 7/30 (VALIDATION.md, Phase 5k).
#   Independent check (Phase 5o, Hobler et al. ESSDERC 90, <100> edges): within 8 % at 45, 100, 150 keV;
#   12-14 % too shallow at 17 keV with a 20 A oxide (within 10 % with 10 A).
#   KNOWN LIMIT: along <110> the deepest channelled ions come out 30-40 % too deep against the same
#   paper's SIMS (VALIDATION.md, Phase 5l; open).  Not validated: higher doses with damage, other ions.
#   'phosphorus_imsil' and 'arsenic_weak' (chosen by the user, 2026-11-16, Phase 5an): opt-in CALIBRATIONS for
#   implant_si.  Besides the stopping they set dose-model options ('dose'), which implant_si applies:
#   'phosphorus_imsil': IMSIL's phosphorus stopping (hobler_table='imsil'; Herzog et al. 1995) with IMSIL's
#     f_rec = 0.8, N_sat = N_Si and the de-channeling rule five times weaker than the default
#     (rho_dechannel = 2 N_Si).  Checked against Herzog 1995 (25 keV, 1e13-1e15; Phases 5r, 5ai) and Posselt
#     2003 (140 keV; Phase 5w, a closely related setting): closer than the default, never a complete pass
#     (misses up to about 13 %), and it needs a thin oxide (10-15 A, assumed in both data sets).
#   'arsenic_weak': default (srim) stopping with rho_dechannel = 2 N_Si.  Checked against Posselt 2005
#     (50 keV on axis, 8e10-1.3e14, 5 A oxide assumed: three of five curves within 10 %; Phases 5aj, 5al)
#     and Cai 1999 (1e13; 180 keV on axis fits with 10 A oxide, 50 keV on axis does not at 5-16 A; Phase
#     5am).  KNOWN LIMITS: no arsenic channel stopping (the deepest channelled ions stop too early);
#     strong dependence on the oxide thickness.
#   Both keep amorphous_layers() on the default criterion (amorphous_density = RHO_AMORPH).
N_SI_CM3 = 8.0 / A_SI ** 3 * 1e24
PRESETS = {'boron_imsil': dict(ions=(5,), options=dict(stopping='hobler', hobler_table='imsil')),
           'phosphorus_imsil': dict(ions=(15,), options=dict(stopping='hobler', hobler_table='imsil'),
                                    dose=dict(f_rec=0.8, n_sat=N_SI_CM3, rho_dechannel=2 * N_SI_CM3, amorphous_density=2e22)),
           'arsenic_weak': dict(ions=(33,), options={}, dose=dict(rho_dechannel=2 * N_SI_CM3, amorphous_density=2e22))}


def bethe_bloch_hobler(z1, m1, z2, e_ev):
    """'Modified Bethe-Bloch' stopping (eV A^2 per atom) used in the Hobler model, as printed by
    Hoessinger, diss. TU Wien, eqs. 3.135-3.137 (LaTeX source of node44.html read 2026-11-16):
    S_eb = 8 pi Z1^2 e^4 / (I0 eps_b) ln(eps_b + 1 + 5 / eps_b), eps_b = 4 E (m_e / (M1 m_0)) / (Z2 I0),
    I0 = 12 + 7 / Z2 (Z2 < 13) or 9.76 + 58.5 Z2^-1.19 (Z2 >= 13), in eV.  e^2 = 14.39964 eV A."""
    i0 = 12.0 + 7.0 / z2 if z2 < 13 else 9.76 + 58.5 * z2 ** -1.19
    eps = 4.0 * e_ev / (1822.888486 * m1) / (z2 * i0)
    return 8.0 * np.pi * z1 * z1 * 14.39964 ** 2 / (i0 * eps) * np.log(eps + 1.0 + 5.0 / eps)


def hobler_se_ratio(z1, m1, z2, e_ev, k, c):
    """S_e / S_L of Hobler and Murthy eq. 1, S_e = (S_L^-c + S_B^-c)^(-1/c), S_L = k sqrt(E)"""
    return (1.0 + (k * np.sqrt(e_ev) / bethe_bloch_hobler(z1, m1, z2, e_ev)) ** c) ** (-1.0 / c)


def debye_amplitude(temperature, theta_d, mass):
    """one-dimensional rms thermal displacement (A):
    sigma = 12.1 A sqrt(K) * sqrt((Phi(x)/x + 1/4) / (M2 Theta_D)),  x = Theta_D / T,
    Phi(x) = (1/x) int_0^x t dt / (exp(t) - 1)          (Hoessinger diss. eqs. 3.140-3.142;
    the page text is garbled there; this form reproduces all three amplitudes of
    Wittmann Table 3.1: 0.065, 0.083, 0.090 A for 645, 490, 450 K at 300 K.  The same formula is
    printed in full in Posselt et al., Appl. Phys. Lett. 83, 545 (2003), eq. 2, with the constant
    12.06 A (here 12.1, kept so that earlier results do not change))"""
    x = theta_d / temperature
    phi = integrate.quad(lambda t: t / np.expm1(t) if t > 0 else 1.0, 0.0, x)[0] / x
    return 12.1 * np.sqrt((phi / x + 0.25) / (mass * theta_d))


def lindhard_k(z1, m1, z2):
    """Lindhard-Scharff coefficient: S_e = k sqrt(E), S_e in eV A^2, E in eV, M1 in amu.
    k = 8 pi hbar a0 sqrt(2) Z1^(7/6) Z2 / ((Z1^(2/3) + Z2^(2/3))^(3/2) sqrt(M1))
    (Wittmann eq. 3.20 = Hoessinger eq. 3.128; equation images read in full 2026-11-14)"""
    hbar = 6.582119569e-16                 # eV s
    a0 = 0.529177                          # A
    amu = 931.49410242e6 / (2.99792458e18) ** 2     # eV s^2 / A^2
    return 8 * np.pi * hbar * a0 * np.sqrt(2.0) / np.sqrt(amu) * z1 ** (7.0 / 6.0) * z2 / (
        (z1 ** (2.0 / 3.0) + z2 ** (2.0 / 3.0)) ** 1.5 * np.sqrt(m1))


def hobler_setup(z1, m1, z2, column_is, energy_unit, table='wittmann'):
    """Parameters of the local / non-local model.  Three things could not be
    read from the sources and must be chosen by the caller:
      column_is   'f' -> the Table 3.3 column headed a_U is the screening
                  pre-factor f of a = f a_U / 0.3;  'a' -> it is a itself (A)
      energy_unit 'eV' or 'keV': unit of E in x_nl = y_nl E^q
      table       'wittmann' (Table 3.3) or 'hoessinger' (Table 4.1)
    (x_nl = y_nl E^q is clamped at 1 in the kernel, this code's choice; with these tables it
    is reached only above 260 keV (As, Hoessinger, E in eV) or far above 1 MeV otherwise.)
    """
    tab = HOBLER_TABLES[table]
    if z1 not in tab:
        raise KeyError('no Hobler parameters for Z1 = %d in the %s table' % (z1, table))
    kcorr, col, y_nl, q = tab[z1]
    if table in HOBLER_FIXED:                              # the source fixes both readings
        if column_is not in (None, 'f') or energy_unit not in (None, 'eV'):
            raise ValueError("hobler_table='%s': the column is f and the energy unit is eV (as printed in its source)" % table)
        column_is, energy_unit = 'f', 'eV'
    a_u = 0.8854 * 0.529 / (z1 ** 0.23 + z2 ** 0.23)       # Wittmann eq. 3.14
    a = col * a_u / 0.3 if column_is == 'f' else col
    return kcorr * lindhard_k(z1, m1, z2), a, y_nl, q, {'eV': 1.0, 'keV': 1000.0}[energy_unit]


# Local electron-density stopping, stopping='density' (Phase 5g), OFF by default.
#   S_e = (Z1*)^2 S_p(v, r_s(x)), evaluated along the ion path with the local electron density
#   (Klein, Park, Tasch, IEDM 1990, eqs. 1-6; Cai et al., arXiv physics/9901056, eqs. 3-16).
#   Electron density of crystalline silicon: Hartree-Fock-Slater atoms (Latter tail) superposed on
#   the diamond lattice, spherical inside touching muffin-tin spheres (1.1758 A), uniform background
#   0.1193 e/A^3 between them: computed and checked in validation/phase5g (VALIDATION.md).
#   The two papers differ in three places; each must be chosen by the caller (R4):
#     density_correction  'cai_G'  : S_p = Ritchie x G(r_s), Cai eq. 15
#                         'klein_F': S_p = Ritchie x F(r_s) = 2.0 - 0.25 (r_s - 2.8)^2, Klein eq. 6
#     density_charge      'mean'   : charge state from one mean r_s0 (Cai; needs density_rs0 in A;
#                                    Cai's fitted value 1.109 A is a CALIBRATION of UT-MARLOWE)
#                         'local'  : charge state from the local r_s (Klein; that the stripping
#                                    velocity also uses the local r_s is this code's reading)
#     density_bracket     'squared': (Z1*)^2 = Z1^2 gamma^2 (Cai)
#                         'linear' : (Z1*)^2 = Z1^2 gamma (Klein eq. 2 as printed)
#     density_charge      'srim'   : this code's construction, no fitted parameter: the SRIM stopping
#                                    (table and straggling, as in the default) over each free flight,
#                                    multiplied by the mean local proton-stopping shape along the
#                                    flight divided by its unit-cell average.  Random motion then has
#                                    exactly the SRIM stopping; channeled ions have less.  It keeps
#                                    Cai's idea of a position-independent effective charge but takes
#                                    its value from SRIM, because the printed charge-state formulas
#                                    give 0.45x (squared) or 1.7x (linear) the SRIM stopping for boron
#                                    (validation/phase5g/random_stopping.log).
#   Choices of this code: the density follows the ideal lattice sites (no thermal displacement, no
#   change with damage); silicon recoils keep the SRIM stopping; midpoint integration in 0.1 A steps.
DENSITY_TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'silicon_density',      # inside the package since Phase 8a
                             'si_hfs_latter_superposition.csv')


def density_setup(z1, m1, correction, charge, bracket, rs0, table=None):
    if charge == 'srim':
        bracket = 'squared' if bracket is None else bracket          # not used in this mode
    if correction not in ('cai_G', 'klein_F') or charge not in ('mean', 'local', 'srim') or bracket not in ('squared', 'linear'):
        raise ValueError("stopping='density': choose density_correction ('cai_G' or 'klein_F'), density_charge "
                         "('mean', 'local' or 'srim') and, unless 'srim', density_bracket ('squared' or 'linear') "
                         "explicitly; see MISSING.md")
    if charge == 'mean' and rs0 is None:
        raise ValueError("density_charge='mean' needs density_rs0 (A); Cai et al. fitted 1.109 A with UT-MARLOWE")
    path = DENSITY_TABLE if table is None else table
    with open(path) as fh:
        head = fh.readline()
    bg = float(head.split('interstitial background')[1].split('e/A^3')[0])
    d = np.loadtxt(path, delimiter=',', skiprows=2)
    dr = d[-1, 0] / len(d)                       # r = dr, 2 dr, ..., n dr (the CSV rounds r to 1e-6 A)
    if not np.allclose(d[:, 0], dr * np.arange(1, len(d) + 1), atol=2e-6):
        raise ValueError('density table must be uniform in r')
    E = np.zeros(CK.ED_HDR + len(d))
    E[:CK.ED_HDR] = [len(d), dr, bg, 1.0 if correction == 'klein_F' else 0.0, {'mean': 0.0, 'local': 1.0, 'srim': 2.0}[charge],
                     1.0 if bracket == 'linear' else 0.0, (rs0 if rs0 is not None else 1.0) / CK.BOHR, z1, m1]
    E[CK.ED_HDR:] = d[:, 1]
    if charge == 'srim':
        # cell average of the proton-stopping shape: radial quadrature inside the muffin-tin sphere
        # (table interpolated linearly, as the kernel does) plus the uniform background outside
        rmt = len(d) * dr
        rf = np.linspace(0.0, rmt, 20001)[1:]
        rho = np.interp(rf, np.r_[0.0, d[:, 0]], np.r_[d[0, 1], d[:, 1]])
        shape = np.array([CK.ed_shape(x, E) for x in rho])
        omega = A_SI ** 3 / 8.0
        E[6] = (np.sum(4.0 * np.pi * rf ** 2 * shape) * (rf[1] - rf[0])
                + CK.ed_shape(bg, E) * (omega - 4.0 * np.pi * rmt ** 3 / 3.0)) / omega
    return E


# Damage accumulation, statistical model of MCIMPL (TU Wien):
#   Frenkel pairs per recoil: modified Kinchin-Pease, Hoessinger eqs. 3.143-3.147
#       E_nu = E / (1 + k_d g(eps)), g = 3.4008 eps^(1/6) + 0.40244 eps^(3/4) + eps,
#       k_d = 0.1337 Z^(2/3) / M^(1/2), eps = 0.0115 Z^(-7/3) E; kappa = 0.8, E_d = 15 eV (Wittmann)
#   stable pairs: nu_st = nu_gen f_rec (1 - N_V / N_sat)          Wittmann eqs. 3.31-3.34
#   parameters f_rec, N_sat (cm^-3) for silicon                    Wittmann Table 3.4
#   (Hoessinger Table 3.5 has 0.125 / 1.0 / 2.0 and a 4 times stronger saturation term)
#   de-channeling: a partner is placed at random with probability
#       (rho_V + rho_I) / rho_a, 1 above rho_a = 2e22 cm^-3        Hoessinger eq. 3.174, sect. 4.4.4
RECOMB_SI = {5: (0.139, 4e21), 15: (1.0, 2e22), 33: (2.1, 5e22)}
# BF2 (Phase 5ar), model "boron with BF2 damage numbers", OFF unless asked for:
#   the molecule dissociates at the surface and the boron atom starts with E0 m_B / m_BF2 (Tian et al. 1998, sect.
#   IV-C; Bohmayr, dissertation TU Wien 1995, sect. "Statistisches Modell mit Rekombination": the same split);
#   only the boron atom is followed; the damage of the two fluorine atoms is contained in the damage numbers
#   fitted for the molecule: f_rec = 1.2, N_sat = 5e22 cm^-3 (Bohmayr Table 2.6, after Hobler / Simionescu; the IMSIL
#   manual 2021 has f_rec 1.2 for BF2 as well).  CALIBRATION of another simulator (R5), valid for BF2 only.
#   (f_rec, N_sat) by source name; the caller must name the source (bf2_damage=...).
BF2_DAMAGE = {'bohmayr': (1.2, 5e22)}
RHO_AMORPH = 2e22

# Statistical damage model of UT-MARLOWE 4.0 (Tian et al., SISPAD 1997, pp. 309-312; notes in
# refs/TIAN1997_SISPAD_NOTES.md), implant_si(damage_model='tian1997'), OFF by default:
#   n = kappa E / (2 E_d), kappa = 0.8, E_d ~ 15 eV                       eq. (1)
#   delta n = n f_rec (1 - N / N_alpha)                                    eq. (2)
#   defect encountering probability P = gamma N / N_alpha, gamma = 0.1     eq. (3)
#   N_alpha = critical defect density for amorphisation = 10 % of the lattice density;
#   in an amorphised region N = N_alpha
#   f_rec fitted per species with UT-MARLOWE: CALIBRATION (R5). Stated validity: energies up to
#   150 keV (As), 100 keV (P), 50 keV (B); the paper's rule for larger single-collision
#   energies is not specified and NOT coded.
# How it is mapped onto this code (choices of this code, not in the paper):
#   - n per recoil: the modified Kinchin-Pease count already tallied with damage_constants='mcimpl'
#     (0.8 E_nu / (2 E_d), E_d = 15 eV, with its 0 / 1 cases below 2.5 E_d);
#   - N is the density of the defects counted by eq. (1) (displacements), on the 100 depth bins;
#   - "encountering a defect": the collision partner is placed at random with probability P
#     (the kernel's existing mechanism; the paper puts an interstitial in a dumbbell and remarks
#     that a random interstitial changes little);
#   - eq. (2) approaches N_alpha only asymptotically, so "reaches the critical value" needs a
#     criterion the paper does not give: a bin is amorphous when N >= amorphous_at x N_alpha,
#     amorphous_at is a REQUIRED input (no default, R4); amorphous = every partner at random.
TIAN97_FREC = {5: 0.08, 15: 0.4, 14: 0.4, 33: 0.6}
TIAN97_GAMMA = 0.1
TIAN97_NALPHA = 0.10 * 8.0 / A_SI ** 3 * 1e24          # cm^-3


def wafer_rotation(wafer, flat):
    """Wafer orientation for Setup (Phase 5bh; default None = the (100) wafer of every earlier phase, unchanged).
    wafer: None / '100', or '110', '111', or a surface normal (h, k, l) in cubic crystal axes.
    flat:  direction PARALLEL to the primary flat, (u, v, w) in cubic axes, perpendicular to the normal.  For any wafer
           other than the default it MUST be given: no source read by this project fixes the flat of (110) or (111)
           wafers (R4), and twist is measured from it (twist 0 tilts the beam in the plane through the normal that is
           perpendicular to the flat, as for the (100) wafer, whose flat is along [011]).  The SIGN of flat matters:
           the in-surface axis the beam tilts towards at twist 0 is (flat x normal).  Example, (111) wafer with
           flat=(1, -1, 0): tilt 54.74 deg at twist 0 puts the beam on [001]; tilt 35.26 deg at twist 180 on [110].
           With flat=(-1, 1, 0) the two are exchanged (on a (110) wafer the two signs are mirror images).
    -> ((rot, ROT) for the kernel, description).  ROT columns: normal, in-surface axis perpendicular to the flat, flat
    direction, in cubic axes (lattice coordinates = ROT @ wafer coordinates)."""
    if wafer is None or (isinstance(wafer, str) and wafer.strip() == '100' and flat is None):
        if flat is not None:
            raise ValueError("flat belongs to wafer (the default (100) wafer has its flat along [011])")
        return (0, np.eye(3)), dict(normal=[1, 0, 0], flat=[0, 1, 1], rotated=False)
    named = {'100': (1, 0, 0), '110': (1, 1, 0), '111': (1, 1, 1)}
    nv = np.array(named[wafer.strip()] if isinstance(wafer, str) else wafer, dtype=float)
    if flat is None:
        raise ValueError("wafer=%r: give flat=(u, v, w), the direction parallel to the primary flat in cubic axes (perpendicular "
                         "to the normal), e.g. flat=(0, 0, 1) or (1, -1, 0) for a (110) wafer, (1, -1, 0) or (1, 1, -2) for a (111) "
                         "wafer; no source read here fixes it, and twist is measured from it" % (wafer,))
    fv = np.array(flat, dtype=float)
    if nv.shape != (3,) or fv.shape != (3,) or not np.any(nv) or not np.any(fv):
        raise ValueError('wafer normal and flat: three numbers each, not all zero')
    n = nv / np.linalg.norm(nv); z = fv / np.linalg.norm(fv)
    if abs(float(n @ z)) > 1e-9:
        raise ValueError('flat must be perpendicular to the wafer normal')
    y = np.cross(z, n)
    return (1, np.ascontiguousarray(np.column_stack([n, y, z]))), dict(normal=[float(q) for q in nv], flat=[float(q) for q in fv], rotated=True)


class Setup(object):
    """everything that does not change from ion to ion"""

    def __init__(self, ion, energy_kev, thickness, temperature=300.0, theta_d=THETA_D_SI, pmax=2.35,
                 e_stop=15.0, rules='once', stopping='srim', hobler_column=None, hobler_energy_unit=None,
                 hobler_table=None, hobler_f=None, hobler_q=None, hobler_e_ref=None, sigma_vib=None, damage_constants='trim', cascades=False, e_disp=15.0,
                 density_correction=None, density_charge=None, density_bracket=None, density_rs0=None,
                 density_table=None, preset=None, wafer=None, flat=None):
        z1, m1 = lunasrim.resolve_ion(ion)
        self.rot_args, self.wafer = wafer_rotation(wafer, flat)
        if self.rot_args[0] and stopping == 'density':
            raise ValueError("stopping='density' has not been checked on wafers other than the default (100): not available with wafer=")
        if preset is not None:
            if preset not in PRESETS:
                raise ValueError('unknown preset %r; available: %s' % (preset, sorted(PRESETS)))
            if z1 not in PRESETS[preset]['ions']:
                raise ValueError('preset %r is a calibration for Z1 in %s only' % (preset, PRESETS[preset]['ions']))
            if stopping != 'srim' or hobler_table is not None:
                raise ValueError('give either preset or stopping / hobler_table, not both')
            stopping = PRESETS[preset]['options'].get('stopping', stopping)
            hobler_table = PRESETS[preset]['options'].get('hobler_table', hobler_table)
        z2 = 14
        m2 = lunasrim.material('Si').elements[0][2]
        self.z1, self.m1, self.z2, self.m2 = z1, m1, z2, m2
        ndens = 8.0 / A_SI ** 3
        density = ndens * m2 / 0.6022                 # g/cm3 giving TRIM's N = lattice density
        el = {Element(z2, m2): {'stoich': 1, 'E_d': _DISPLACEMENT.get(z2, 25), 'lattice': _LATTICE,
                                'surface': data_files.atomdata(z2).heat_sublimation}}
        ti = TRIM(LTarget([Layer(el, density=density, width=float(thickness), name='Si')]),
                  Ion(z1, energy=energy_kev * 1000.0, mass=m1), number_ions=1, calculation=1).trim_input()
        t = TrimTarget(ti)
        f = float
        LAY = np.zeros((1, 11))
        LAY[0] = [f(t.depth[0]), f(t.L0[0]), f(t.L0pi[0]), f(t.N[0]), f(t.eps_fac[0]), f(t.emin_fac[0]),
                  f(t.a_ion[0]), f(t.bohr[0]), f(t.strag_low[0]), f(t.c724[0]), f(t.c728[0])]
        STOP = np.array(t.stop, dtype=np.float64)
        grid_g = f(t.grid_g)
        grid_eg = float(np.exp(grid_g))
        EA = grid_eg ** np.arange(1001, dtype=np.float64)
        M1000 = np.array([f(v) for v in t.mass1000])
        PEPS = np.array(t.pair_eps, dtype=np.float64).reshape(2, 2)
        PA = np.array(t.pair_a, dtype=np.float64).reshape(2, 2)
        PM = np.array(t.pair_m, dtype=np.float64).reshape(2, 2)
        PKIN = np.array(t.pair_kin, dtype=np.float64).reshape(2, 2)
        a = A_SI
        if sigma_vib is None:
            sigma_vib = debye_amplitude(temperature, theta_d, m2)
        if rules == 'once':
            lmin, dmin, cmin = 1e-9, 0.0, -2.0
        elif rules == 'mcimpl-as-read':
            lmin, dmin, cmin = 0.05 * a, 0.15 * a, float(np.cos(np.deg2rad(30.0)))
        else:
            raise ValueError(rules)
        emode, kse, a_scr, y_nl, q_nl, e_unit = 0, 0.0, 1.0, 0.0, 0.0, 1.0
        f_var = 0.0
        EDEN = np.zeros(CK.ED_HDR + 1)
        if stopping in ('hobler', 'hobler_srim'):
            # 'hobler': S_e = k sqrt(E) (Lindhard, corrected);  'hobler_srim': the same local / non-local
            # partition applied to the SRIM stopping (a construction of this code, Phase 5k)
            fig = hobler_table == 'hobler_murthy_fig'
            if not fig and (hobler_f is not None or hobler_q is not None or hobler_e_ref is not None):
                raise ValueError("hobler_f, hobler_q and hobler_e_ref belong to hobler_table='hobler_murthy_fig' only")
            if hobler_table not in HOBLER_TABLES or (hobler_table not in HOBLER_FIXED and not fig and (
                    hobler_column not in ('f', 'a') or hobler_energy_unit not in ('eV', 'keV'))):
                raise ValueError("stopping='%s': choose hobler_table ('imsil': boron, phosphorus, arsenic; 'hobler1991' / 'hobler1991_const': boron, Hobler and Poetzl 1991; "
                                 "'hobler_murthy_fig': arsenic, INCOMPLETE, needs hobler_f / hobler_q / hobler_e_ref; or "
                                 "'wittmann' / 'hoessinger', UNVERIFIED, which also need hobler_column ('f' or 'a') "
                                 "and hobler_energy_unit ('eV' or 'keV')) explicitly; see MISSING.md" % stopping)
            emode = 1 if stopping == 'hobler' else 3
            if fig:
                # values read off Figs. 1 and 3 of Hobler and Murthy; what the paper does not state must be given
                if z1 not in HOBLER_MURTHY_FIG:
                    raise KeyError('no figure reading for Z1 = %d' % z1)
                if hobler_column is not None or hobler_energy_unit is not None:
                    raise ValueError("hobler_table='hobler_murthy_fig' takes hobler_f, hobler_q, hobler_e_ref, not hobler_column / hobler_energy_unit")
                if hobler_f not in ('point', 'eq6') or hobler_q is None or not (0.0 <= float(hobler_q) <= 1.0) or (
                        float(hobler_q) != 0.0 and (hobler_e_ref is None or float(hobler_e_ref) <= 0.0)):
                    raise ValueError("hobler_table='hobler_murthy_fig' (arsenic, read off the figures of Hobler and Murthy 2000) is an "
                                     "INCOMPLETE set: the paper does not state the exponent q, the energy at which x_nl = 0.30 holds, "
                                     "or which f goes with it.  Give hobler_q (0 to 1), hobler_e_ref (eV; needed unless q = 0) and "
                                     "hobler_f ('point': 0.40 as plotted, or 'eq6': 1.37 / Z1^(1/3)) explicitly; see MISSING.md")
                kk, f_pt, x1 = HOBLER_MURTHY_FIG[z1]
                ff = f_pt if hobler_f == 'point' else 1.37 / z1 ** (1.0 / 3.0)
                kse = kk * lindhard_k(z1, m1, z2); a_scr = ff * 0.8854 * 0.529 / (z1 ** 0.23 + z2 ** 0.23) / 0.3
                q_nl = float(hobler_q); y_nl = x1 if q_nl == 0.0 else x1 / float(hobler_e_ref) ** q_nl; e_unit = 1.0
                if stopping == 'hobler':
                    # as for 'imsil': S_e = S_L only.  c is not measured for arsenic (Fig. 2: interpolated line near
                    # 1.05); 0.8, the lower bound of the figure, gives the largest change and is used for the guard
                    r = hobler_se_ratio(z1, m1, z2, energy_kev * 1000.0, kse, 0.8)
                    if abs(r - 1.0) > 0.01:
                        raise ValueError("stopping='hobler', table 'hobler_murthy_fig': at %g keV the Bethe-Bloch interpolation changes "
                                         "S_e by %.1f %%; only S_e = S_L is coded (valid within 1 %%)" % (energy_kev, 100 * (r - 1)))
            else:
                kse, a_scr, y_nl, q_nl, e_unit = hobler_setup(z1, m1, z2, hobler_column, hobler_energy_unit, hobler_table)
            if hobler_table == 'hobler1991':
                if stopping != 'hobler':
                    raise ValueError("hobler_table='hobler1991' (energy-dependent screening length) is coded for stopping='hobler' only")
                f_var = HOBLER_1991_F2[z1] / HOBLER_1991[z1][1] - 1.0
            if stopping == 'hobler' and hobler_table == 'imsil':
                # the kernel has S_e = S_L only; refuse where the Bethe-Bloch interpolation (eq. 1) matters
                r = hobler_se_ratio(z1, m1, z2, energy_kev * 1000.0, kse, HOBLER_IMSIL_C[z1])
                if abs(r - 1.0) > 0.01:
                    raise ValueError("stopping='hobler', table 'imsil': at %g keV the Bethe-Bloch interpolation changes "
                                     "S_e by %.1f %%; only S_e = S_L is coded (valid within 1 %%)" % (energy_kev, 100 * (r - 1)))
        elif hobler_f is not None or hobler_q is not None or hobler_e_ref is not None:
            raise ValueError("hobler_f, hobler_q and hobler_e_ref belong to hobler_table='hobler_murthy_fig' (stopping='hobler') only")
        elif stopping == 'density':
            emode = 2
            EDEN = density_setup(z1, m1, density_correction, density_charge, density_bracket, density_rs0, density_table)
        elif stopping != 'srim':
            raise ValueError(stopping)
        if damage_constants == 'trim':          # as Phase 1 (TRIM's quick damage)
            c724, c728, ga, gb, ed = f(t.c724[0]), f(t.c728[0]), 0.4, 3.4, f(t.ed[1])
        else:                                   # 'mcimpl': Hoessinger eqs. 3.144-3.147, E_d = 15 eV
            c724, c728, ga, gb, ed = 0.0115 * z2 ** (-7.0 / 3.0), 0.1337 * z2 ** (2.0 / 3.0) / np.sqrt(m2), 0.40244, 3.4008, 15.0
        self.ga, self.gb = ga, gb
        self.cascades = bool(cascades)
        self.thickness = float(thickness)
        self.e0 = float(t.e0)
        self.args = (float(t.e0), float(e_stop), a, BASIS_DIAMOND * a, float(thickness),
                     lmin, 0.95 * a, float(pmax), dmin, 0.10 * a, cmin, float(sigma_vib), 50_000_000,
                     STOP, EA, LAY, M1000, grid_g, grid_eg, PEPS, PA, PM, PKIN,
                     emode, float(kse), float(a_scr), float(y_nl), float(q_nl), float(e_unit), float(f_var), ndens, EDEN,
                     c724, c728, ed, float(thickness) / 100.0, int(bool(cascades)), float(e_disp))
        self.kadm_args = (0, np.zeros(17), 1, 1.0, 0.0, 0)
        self.info = {'sigma_vib_A': float(sigma_vib), 'pmax_A': float(pmax), 'e_stop_eV': e_stop,
                     'stopping': stopping, 'atom_density_per_A3': ndens, 'lattice_constant_A': a,
                     'temperature_K': temperature, 'srim_Se_eV_per_A_at_E0': float(STOP[0, 0, 998]),
                     'hobler': (kse, a_scr, y_nl, q_nl, e_unit), 'hobler_f_var': f_var, 'damage_constants': damage_constants,
                     'cascades': bool(cascades), 'e_disp_eV': e_disp, 'preset': preset, 'wafer': self.wafer}

    def run(self, dirs_sim, energies, seed_state, first_ion, PD=None, threads=None, chunk=64, PV=None,
            x_split=None, restart=None, path_length=False):
        """dirs_sim[n,3]: directions in the simulation frame; energies[n] (eV, <= 0: ion skipped).
        first_ion: index of the first ion in the whole run (selects its random stream).
        -> FIN (crystal frame converted to simulation frame), T[chunks,3,100], S[chunks,:]
        Phase 6a (trajectory splitting, OFF unless x_split or restart is given): x_split = depth in the crystal (A) at
        which an ion is ended with status 5 and its state recorded; restart = (RI, RP, directions in the KERNEL frame):
        the ions go on from recorded states (dirs_sim is not used then).  In this mode the lateral positions stay in
        the kernel frame (see kernel_to_sim) and the call returns FIN, T, S, SO, SP.
        Phase 9a: path_length=True switches on the tally of the ion's path length per depth slab (A, summed over the
        ions of the call; one row per chunk) and appends it to what is returned."""
        if restart is not None:
            dirs_sim = np.zeros((len(energies), 3))
        n = len(energies)
        r2 = 1.0 / np.sqrt(2.0)
        ysim = np.array([0.0, r2, -r2])
        zsim = np.array([0.0, r2, r2])
        DC = dirs_sim[:, :1] * np.array([1.0, 0.0, 0.0]) + dirs_sim[:, 1:2] * ysim + dirs_sim[:, 2:3] * zsim
        rot = self.rot_args[0] == 1
        if rot:                 # other wafer orientation: the kernel works in the wafer frame itself (x normal, y, z in the surface)
            DC = np.array(dirs_sim[:, :3], dtype=float)
        splitting = x_split is not None or restart is not None
        if restart is not None:
            RI, RP, DC = restart
        else:
            RI, RP = np.zeros((1, 5)), np.zeros((1, 2 + 4 * CK.NPV), np.int64)
        SO = np.zeros((n if splitting else 1, 5))
        SP = np.zeros((n if splitting else 1, 2 + 4 * CK.NPV), np.int64)
        if threads is not None:
            numba.set_num_threads(int(threads))
        if first_ion % chunk:
            raise ValueError('batches must start at a multiple of the chunk size')
        nchunk = (n + chunk - 1) // chunk
        s1, s2 = seed_state
        seeds = np.empty((nchunk, 2), np.int64)
        for c in range(nchunk):
            seeds[c] = _rng.stream_start(s1, s2, first_ion + c * chunk)
        j1, j2 = _rng.jump_multipliers()
        T = np.zeros((nchunk, 9, 100))
        S = np.zeros((nchunk, CK.NCS))
        FIN = np.zeros((n, 5))
        PL = np.zeros((nchunk, 100 if path_length else 1))
        if PD is None:
            PD = np.zeros(100)
        # PV given: PD is the density of added random interstitials (A^-3) and PV the probability
        # that a lattice site is vacant (kernel dmode 1, Phase 5u); otherwise PD is the probability
        # that a lattice partner is placed at random (dmode 0, the default rule)
        dmode = 0 if PV is None else 1
        if PV is None:
            PV = np.zeros(100)
        CK.run_crystal_chunks(nchunk, chunk, n, seeds, j1, j2, np.ascontiguousarray(DC),
                              np.ascontiguousarray(energies, dtype=np.float64), np.ascontiguousarray(PD),
                              dmode, np.ascontiguousarray(PV, dtype=np.float64),
                              self.ga, self.gb, *self.args, *self.kadm_args, *self.rot_args, T, S, FIN,
                              float(np.inf if x_split is None else x_split), int(restart is not None),
                              np.ascontiguousarray(RI, dtype=np.float64), np.ascontiguousarray(RP, dtype=np.int64), SO, SP,
                              int(bool(path_length)), PL)
        if splitting:
            return (FIN, T, S, SO, SP, PL) if path_length else (FIN, T, S, SO, SP)
        if path_length:
            raise ValueError('path_length=True: in the splitting mode only (give x_split; a depth beyond the crystal splits nothing)')
        if rot:
            return FIN, T, S
        yc, zc = FIN[:, 1].copy(), FIN[:, 2].copy()
        FIN[:, 1] = r2 * (yc - zc)
        FIN[:, 2] = r2 * (yc + zc)
        return FIN, T, S


def kernel_to_sim(yz, rot):
    """lateral positions of the kernel frame -> simulation frame (what Setup.run does when it is not splitting)"""
    if rot:
        return np.array(yz, dtype=float)
    r2 = 1.0 / np.sqrt(2.0)
    return np.column_stack([r2 * (yz[:, 0] - yz[:, 1]), r2 * (yz[:, 0] + yz[:, 1])])


def _concentration(FIN, groups, edges, dose):
    """atoms/cm^3 on depth bins `edges` (A) and its standard error.  groups: list of index
    arrays of ions that are statistically independent of each other; per group the stopped
    ions per bin are divided by the group size, and the error is the scatter of the groups.
    Also returns, per bin, the number of stopped ions in the bin or deeper (tail counts)."""
    edges = np.asarray(edges, dtype=np.float64)
    w = np.diff(edges) * 1e-8
    per = np.array([np.histogram(FIN[i][FIN[i][:, 4] == 0][:, 0], edges)[0] / len(i) for i in groups])
    x = FIN[FIN[:, 4] == 0][:, 0]
    deeper = np.array([np.count_nonzero(x >= e) for e in edges[:-1]])
    return dose * per.mean(axis=0) / w, dose * per.std(axis=0, ddof=1) / np.sqrt(len(groups)) / w, deeper


def interleaved(n, nb):
    """nb groups of ion indices taken by index modulo nb: in implant_si every group spans all
    dose steps, so the groups are independent given the damage profile"""
    return [np.arange(i, n, nb) for i in range(nb)]


class CrystalResult(object):
    def __init__(self, FIN, T, S, n, chunk, seconds, threads, thickness, info):
        self.FIN, self.T, self.S = FIN, T, S
        self.n_ions, self.chunk, self.seconds, self.threads = n, chunk, seconds, threads
        self.thickness, self.info = thickness, info

    def stopped(self):
        return self.FIN[self.FIN[:, 4] == 0]

    def concentration(self, edges, dose, nb=20):
        """(atoms/cm^3, standard error, ions in or beyond each bin) for `dose` (cm^-2) on depth
        bins `edges` (A); perfect crystal: ions independent, nb interleaved groups"""
        return _concentration(self.FIN, interleaved(len(self.FIN), nb), edges, dose)

    def energy_balance(self):
        """per ion (eV): nuclear, electronic non-local, electronic local, residual, exit; and their sum"""
        s = self.S.sum(axis=0) / self.n_ions
        nuc = s[CK.C_PHON] if self.info.get('cascades') else s[CK.C_ENUC]
        parts = [nuc, s[CK.C_EELEC_NL], s[CK.C_EELEC_LOC], s[CK.C_ERESID], s[CK.C_EEXIT]]
        return parts, sum(parts)


def simulate_si(ion, energy_kev, tilt=0.0, twist=0.0, n_ions=2000, thickness=1.0e7, divergence=0.0,
                threads=None, chunk=64, seed=(0, 0), divergence_model='gaussian', **kw):
    """Ions into bare, perfect (100) silicon (no oxide, no damage).  Result coordinates:
    x depth, y perpendicular to the primary flat, z parallel to it ([011], Hoessinger
    sect. 2.2.4); tilt/twist as in engine.beam_directions.  Keywords of Setup:
    temperature, theta_d, sigma_vib (large value = randomised lattice, a test device),
    pmax (default 2.35 A, Hobler et al. 1991), e_stop (15 eV, this code's choice),
    rules ('once' | 'mcimpl-as-read'), stopping ('srim' | 'hobler' = UNVERIFIED)."""
    st = Setup(ion, energy_kev, thickness, **kw)
    n = int(n_ions)
    s = _rng.default_seeds(*seed)
    D = beam_directions(n, tilt, twist, divergence, s, divergence_model)[:, :3]
    t0 = time.perf_counter()
    FIN, T, S = st.run(D, np.full(n, st.e0), s, 0, threads=threads, chunk=chunk)
    return CrystalResult(FIN, T, S, n, chunk, time.perf_counter() - t0, numba.get_num_threads(), st.thickness, st.info)


# Critical damage-energy-density (CED) criterion for amorphisation (Phase 5au), OFF unless asked for
# (amorphous_layers(criterion='energy')).  W. Bohmayr, dissertation TU Wien 1995, chapter 5 (text, eqs. 5.1-5.5 and
# Tables 5.1, 5.2 read; https://www.iue.tuwien.ac.at/phd/bohmayr/node94.html ff.), after Maszara and Rozgonyi:
#   a depth is amorphous when  dose x e_d(z) >= e_c(z, T)                                          (eq. 5.1)
#   e_d(z): DAMAGE energy per atom and unit dose: the nuclear energy transferred by the ions less what the recoils
#           lose to electrons (the modified Kinchin-Pease nu), recovered from the kernel's defect tally T[2] =
#           0.8 nu / (2 E_d) (a recoil between E_d and 2.5 E_d counts as one pair = 2.5 E_d).  With this definition the
#           code reproduces the dissertation's Fig. 5.3 (300 keV Si: 21.9 eV/A at 0.32 um; figure 21.8 at 0.335);
#           the raw nuclear transfer T[1] does not (32.4 at 0.29 um) and was the first, wrong, choice of Phase 5au
#   e_c(z, T) = e_c0 (1 - exp(E_act(z) (T - T_inf(z)) / (2 k T T_inf(z))))^-2,  e_c0 = 12 eV/atom  (eq. 5.2)
#   T_inf(z) = T_inf,max (e_d(z) / e_d,max)^e_T ;  E_act(z) = E_act,min (e_d,max / e_d(z))^e_E     (eqs. 5.3, 5.4)
#   at another ion energy T_inf,max scales with (e_d,max / e_d,max at the reference energy)^e_T    (eq. 5.5)
# Table 5.1: Z1 -> (reference energy keV, E_act,min eV, T_inf,max K);  Table 5.2 (silicon ions only; the
# dissertation uses it for every ion): e_E = 0.63, e_T = 0.31.  CALIBRATION of another simulator (R5).
# At T >= T_inf(z) no dose amorphises that depth.
CED_EC0 = 12.0
CED_TABLE = {5: (40.0, 0.077, 305.0), 14: (300.0, 0.120, 426.0), 15: (40.0, 0.090, 437.0), 33: (120.0, 0.120, 600.0)}
CED_EE, CED_ET = 0.63, 0.31
K_BOLTZMANN_EV = 8.617333e-5
# e_d,max at the reference energies, eV per A and ion, computed with THIS code (validation/phase5au/reference.py:
# 7 / 30, bare surface, randomised lattice, default stopping, 25,600 ions): a choice of this code, needed by eq. 5.5
# because the dissertation prints them for silicon ions only (Fig. 5.3).
CED_EDMAX_REF = {5: 7.245, 14: 21.89, 15: 35.90, 33: 86.05}       # validation/phase5au/reference.log (+- 0.02, 0.05, 0.04, 0.5)


def ced_threshold(ed_rel, e_act_min, t_inf_max, temperature):
    """e_c in eV per atom (eqs. 5.2-5.4) for e_d / e_d,max = ed_rel (array); inf where no dose amorphises"""
    ed_rel = np.asarray(ed_rel, dtype=float)
    out = np.full(ed_rel.shape, np.inf)
    ok = ed_rel > 0
    t_inf = t_inf_max * ed_rel[ok] ** CED_ET
    e_act = e_act_min * ed_rel[ok] ** (-CED_EE)
    with np.errstate(over='ignore', divide='ignore', invalid='ignore'):
        x = e_act * (temperature - t_inf) / (2.0 * K_BOLTZMANN_EV * temperature * t_inf)
        ec = np.where(temperature < t_inf, CED_EC0 * (1.0 - np.exp(x)) ** -2.0, np.inf)
    out[ok] = ec
    return out


class ImplantSiResult(object):
    """FIN[ion]: depth below the top surface (A), y, z, E, status (0 stopped, 1 backscattered,
    2 left through the back); depth grid of 100 bins over the crystal for the damage."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    def stopped_depths(self):
        return self.FIN[self.FIN[:, 4] == 0][:, 0]

    def concentration(self, edges, nb=20):
        """(atoms/cm^3, standard error, ions in or beyond each bin) on depth bins `edges` (A from
        the top surface).  Groups are interleaved ions (index modulo nb), so that every group
        spans all dose steps (contiguous blocks would coincide with the damage build-up)."""
        return _concentration(self.FIN, interleaved(len(self.FIN), nb), edges, self.dose)

    def deposited_energy(self):
        """damage energy (nuclear transfer less the recoils' electronic losses), eV per atom, on the 100 depth
        bins: dose x e_d(z); from the Kinchin-Pease tally, see the note at CED_TABLE"""
        nu = np.asarray(self.T)[:, 2, :].sum(axis=0) * (2.0 * self.e_displacement / 0.8)      # eV per bin, all ions
        return nu / self.n_ions / (self.binw * 1e-8) * self.dose / N_SI_CM3

    def ced(self, temperature=None):
        """(deposited energy, threshold e_c) in eV per atom on the depth bins: the CED criterion (see CED_TABLE)"""
        z1 = self.__dict__.get('z1')
        if self.__dict__.get('molecule') is not None or z1 not in CED_TABLE:
            raise ValueError("criterion='energy': published parameters exist for B, Si, P and As only (Bohmayr Table 5.1); "
                             'not for molecules')
        e_ref, e_act, t_inf = CED_TABLE[z1]
        dep = self.deposited_energy()
        edmax = dep.max() / self.dose * N_SI_CM3 * 1e-8                  # eV per A and ion
        if edmax <= 0:
            return dep, np.full(100, np.inf)
        if abs(self.energy_kev - e_ref) > 1e-9:
            if z1 not in CED_EDMAX_REF:
                raise ValueError('no reference e_d,max for Z1 = %d (eq. 5.5)' % z1)
            t_inf = t_inf * (edmax / CED_EDMAX_REF[z1]) ** CED_ET
        T = self.temperature if temperature is None else float(temperature)
        return dep, ced_threshold(dep / dep.max(), e_act, t_inf, T)

    def amorphous_layers(self, criterion='defects', temperature=None):
        """[(top, bottom)] in A from the top surface.
        criterion='defects' (default): where rho_V + rho_I >= rho_a (the dose model's stable pairs);
        criterion='energy' (Phase 5au, opt-in): where the deposited nuclear energy exceeds the critical
        damage-energy density of Bohmayr's dissertation (B, Si, P, As; depends on the wafer temperature,
        by default that of the run)."""
        if criterion == 'energy':
            dep, ec = self.ced(temperature)
            am = dep >= ec
        elif criterion == 'defects':
            if temperature is not None:
                raise ValueError("temperature belongs to criterion='energy'")
            am = self.frenkel >= self.__dict__.get('amorphous_pairs', RHO_AMORPH / 2)
        else:
            raise ValueError("criterion: 'defects' or 'energy'")
        out, start = [], None
        for k in range(100):
            if am[k] and start is None:
                start = k
            if (not am[k] or k == 99) and start is not None:
                end = k if not am[k] else k + 1
                out.append((self.oxide + start * self.binw, self.oxide + end * self.binw))
                start = None
        return out


class SplitImplantResult(ImplantSiResult):
    """Result of implant_si with trajectory splitting (Phase 6a).  The entries are WEIGHTED: particles[i] = depth, y, z,
    E, status of one end of a trajectory, weights[i] its weight (1 / split_factor^stage), parents[i] the index of the
    primary ion it descends from.  The unit-weight list FIN is deliberately not offered."""

    @property
    def FIN(self):
        raise AttributeError('this run used trajectory splitting: its entries carry weights. Use stopped_weighted() '
                             '(depths, weights, parents) or concentration(edges); FIN would count every copy as one ion')

    def stopped_depths(self):
        raise AttributeError('this run used trajectory splitting: use stopped_weighted() (depths, weights, parents)')

    def stopped_weighted(self):
        """(depths A, weights, index of the primary ion) of the stopped entries; sum of weights / n_ions = stopped fraction"""
        ok = self.particles[:, 4] == 0
        return self.particles[ok, 0], self.weights[ok], self.parents[ok]

    def concentration(self, edges, nb=20):
        """as ImplantSiResult.concentration, with weights; the nb groups are groups of PRIMARY ions (index modulo nb):
        the copies of one ion are correlated and stay together"""
        edges = np.asarray(edges, dtype=np.float64)
        w = np.diff(edges) * 1e-8
        x, wt, par = self.stopped_weighted()
        per = np.array([np.histogram(x[par % nb == i], edges, weights=wt[par % nb == i])[0] / len(np.arange(i, self.n_ions, nb))
                        for i in range(nb)])
        deeper = np.array([np.count_nonzero(x >= e) for e in edges[:-1]])
        return self.dose * per.mean(axis=0) / w, self.dose * per.std(axis=0, ddof=1) / np.sqrt(nb) / w, deeper


def implant_si(ion, energy_kev, dose, tilt=7.0, twist=30.0, n_ions=6400, depth=None, oxide=0.0,
               damage=True, f_rec=None, n_sat=None, n_batches=400, threads=None, chunk=64, seed=(0, 0),
               divergence=0.0, damage_model='mcimpl', amorphous_at=None, rho_dechannel=None,
               dechanneling='partner', vacancy_sites=None, amorphous_density=None, prior_damage=None,
               prior_rule=None, bf2_damage=None, divergence_model='gaussian', split_depths=None, split_factor=None, progress=None,
               split_adaptive=None, **kw):
    """Implant `dose` (cm^-2) into (100) silicon, optionally through an amorphous SiO2 layer
    of thickness `oxide` (A), with damage accumulation (see RECOMB_SI above).

    Oxide: the ions are first run through the oxide with the Phase 1 (TRIM) engine; those
    leaving its back enter the crystal with their energy, direction and lateral position.
    Ions scattered back out of the crystal are counted as backscattered (they are not
    followed in the oxide again).
    Damage: the dose is applied in `n_batches` steps; within a step all ions see the same
    damage (the first step a perfect crystal).  Default 400 (until 2026-11-15: 50, which is enough
    off axis and at low dose, but gives tails 5-18 % too deep for doses above about 1e14 cm^-2
    within a few degrees of a channel; VALIDATION.md, Phases 5r / 5s).  n_ions must be a multiple
    of n_batches; chunk (a threading parameter that does not change results) is reduced
    automatically so that it divides the ions per step and a step has about 16 chunks.
    Each simulated ion stands for dose / n_ions real ions per cm^2.
    depth: thickness of the simulated crystal (A) = range of the damage grid (100 bins).
    damage_model: 'mcimpl' (default; Wittmann Table 3.4) or 'tian1997' (UT-MARLOWE's Kinchin-Pease
    damage model, see TIAN97_FREC above; needs amorphous_at, e.g. 0.95: fraction of N_alpha at
    which a depth bin counts as amorphous, a value the paper does not give).
    rho_dechannel (cm^-3; damage_model='mcimpl' only): density rho_a of the de-channeling rule, a
    partner is placed at random with probability (rho_V + rho_I) / rho_dechannel.  Default None =
    RHO_AMORPH = 2e22 (Hoessinger).  For parameter sets fitted with another code (e.g. IMSIL's
    f_rec = 0.8, N_sat = N_Si for phosphorus, Herzog et al. 1995, where interstitials sit at
    random positions and no such density is stated) the value is a choice of the user.
    dechanneling (damage_model='mcimpl' only): 'partner' (default; the rule above) or 'interstitial'
    (Phase 5u): the stable interstitials (density N_I = N_V = the Frenkel-pair density of the depth
    bin) are ADDED collision partners at random positions, as Herzog et al. 1995 describe IMSIL
    ("interstitials are located at random positions in the lattice"); no rho_a is needed.  What
    happens to the vacated lattice sites is not stated in the paper, so vacancy_sites is a REQUIRED
    input then: 'keep' (the lattice stays complete) or 'remove' (a lattice partner is absent with
    probability N_V / N_Si, which conserves the atom density).  amorphous_layers() is empty in this
    mode unless amorphous_density is given.
    amorphous_density (cm^-3; damage_model='mcimpl' only): the criterion used by amorphous_layers(),
    a depth bin is amorphous where rho_V + rho_I >= amorphous_density.  It is only a way of reading
    the damage profile: it does not act on the ions.  Default None = the de-channeling density
    (rho_dechannel, 2e22 by default), as before; with dechanneling='interstitial' there is no
    criterion unless one is given here.  (Phases 5y / 5z: the layer thickness at high dose hardly
    depends on it; Tian's arsenic RBS thicknesses want about twice the default.)
    prior_damage (Phase 5ak; OFF by default): the result of an EARLIER implant_si call into the same
    target (same depth and oxide, same damage_model; refused otherwise).  Its damage profile is the
    starting damage of this implant, so that a sequence of implants can be simulated (the implanted
    atoms of the earlier step are not included, as in Tian et al. 1997, sect. III).
    prior_rule says how the earlier damage and the new damage combine:
      damage_model='tian1997': 'continue' (the only rule; Tian et al. 1997, sect. III: the earlier
        damage profile is the initial damage profile and eq. 2 goes on from it; N_alpha is the same
        for every species).
      damage_model='mcimpl': REQUIRED input.  MCIMPL itself stores the damage of a step and uses it
        "to set an initial damage distribution" of the next (Hoessinger, sect. 4.5.1): that is
        'continue'.  What it does where the earlier damage exceeds the new ion's N_sat (N_sat differs
        between species) is not stated (MISSING.md):
        'continue': the accumulation law d C / d G = f_rec (1 - C / N_sat) of the new ion acts on the
          total density; where the total already exceeds the new ion's N_sat nothing is added (and
          nothing removed).  A split dose of one species reproduces the single implant.
        'sum': the new implant accumulates its own damage as a single implant would, and the
          de-channeling sees earlier + own (the rule Posselt et al. 2005 (FZR-448) state for
          Crystal-TRIM's damage probability, transferred to this model's defect density).
    The result has frenkel (the total, read by amorphous_layers()), frenkel_own and frenkel_prior.
    preset (keyword of Setup, passed on): 'boron_imsil' sets the stopping only; 'phosphorus_imsil' and
    'arsenic_weak' (Phase 5an) also set f_rec / n_sat / rho_dechannel / amorphous_density as listed at
    PRESETS above.  Giving one of those arguments together with such a preset is refused.
    ion='BF2' (Phase 5ar): the boron atom of the molecule is implanted with E0 m_B / m_BF2; `dose` counts
    molecules = boron atoms; fluorine is not followed and no fluorine profile is produced.  With damage the
    source of the damage numbers must be named: bf2_damage='bohmayr' (f_rec 1.2, N_sat 5e22, see BF2_DAMAGE);
    f_rec / n_sat, damage_model other than 'mcimpl' and prior_damage are refused with it.  The result has
    molecule='BF2', molecule_kev and atom_kev.
    split_depths, split_factor (Phase 6a; OFF by default): trajectory splitting, the "rare event" approach of Yang,
    Lim, Morris, Tasch, Nucl. Instr. Meth. B 102, 242 (1995): an ion that reaches the depth split_depths[0] (A from
    the top surface, inside the crystal) is ended there and started again split_factor times from the same state, each
    copy with 1 / split_factor of the weight; the copies are split again at split_depths[1], and so on.  It does not
    change the expected result, only where the computer time goes (more entries in the deep tail).  The paper gives
    neither the depths nor the number of copies: both are REQUIRED inputs, there is no default.  Choices of this
    code: the state is taken at the end of a collision step; the damage of a copy is counted with its weight within the
    dose step of its ion; the copies use the random streams after those of the n_ions primaries.  The result is a
    SplitImplantResult (weighted entries; no FIN).  Validated (VALIDATION.md, Phase 6a) with the default dose model for B
    and As; together with dechanneling='interstitial', damage_model='tian1997', cascades, prior_damage and BF2 it is only
    run in the tests, not validated.  It pays only for the very deep tail (beyond the depth 1 ion in 10,000 reaches).
    """
    split = None
    adaptive = None
    if split_adaptive is not None:
        # Phase 9a (OFF by default): adaptive trajectory splitting, Schmidt's criterion (FZR-212, pp. 26-29) applied to
        # the depth slabs of the damage grid and frozen per dose step: openimplant/splitting.py and
        # validation/phase9a/METRIC.md say what is the paper's and what is a choice of this code.  split_adaptive = N,
        # the maximum splitting level (the paper's only input; no default); two copies per splitting point (implied by
        # the paper's weights 1 / 2^L).  N = 0 splits nothing and only switches the path-length tally on.
        if split_depths is not None or split_factor is not None:
            raise ValueError('split_adaptive (Schmidt\'s criterion) and split_depths / split_factor (fixed depths) are two '
                             'ways of splitting: not together')
        if isinstance(split_adaptive, bool) or int(split_adaptive) != split_adaptive or split_adaptive < 0:
            raise ValueError('split_adaptive: the maximum splitting level, a whole number of 0 or more')
        if split_adaptive > 30:
            raise ValueError('split_adaptive: at most 30 (a particle of level 30 has the weight 1e-9)')
        if depth is None:
            raise ValueError('give depth (A): thickness of the simulated crystal and of the damage grid')
        adaptive = int(split_adaptive)
        split = ([], 2)
    if split_depths is not None or split_factor is not None:
        if split_depths is None or split_factor is None:
            raise ValueError('trajectory splitting: give both split_depths and split_factor (Yang et al. 1995 state neither; '
                             'there is no default)')
        xs = [float(v) for v in np.atleast_1d(split_depths)]
        if int(split_factor) != split_factor or split_factor < 2:
            raise ValueError('split_factor: an integer of at least 2')
        if depth is None or not xs or any(b <= a for a, b in zip(xs, xs[1:])) or xs[0] <= oxide or xs[-1] >= oxide + depth:
            raise ValueError('split_depths: increasing depths (A from the top surface) inside the crystal '
                             '(oxide < depth < oxide + crystal depth)')
        split = ([v - float(oxide) for v in xs], int(split_factor))
    molecule = None
    if isinstance(ion, str) and ion.strip().upper() == 'BF2':
        from . import tcad
        e_b = tcad.molecule_energies('BF2', energy_kev)['B'][1]
        if damage:
            if bf2_damage not in BF2_DAMAGE:
                raise ValueError("ion='BF2' with damage: name the source of the damage numbers, bf2_damage='bohmayr' "
                                 "(f_rec 1.2, N_sat 5e22: fitted for the molecule in another simulator, CALIBRATION); "
                                 "the fluorine atoms are not followed")
            if f_rec is not None or n_sat is not None or damage_model != 'mcimpl' or prior_damage is not None:
                raise ValueError("ion='BF2': f_rec / n_sat, damage_model and prior_damage cannot be combined with bf2_damage")
            f_rec, n_sat = BF2_DAMAGE[bf2_damage]
        elif bf2_damage is not None:
            raise ValueError('bf2_damage belongs to damage=True')
        molecule = dict(molecule='BF2', molecule_kev=float(energy_kev), atom_kev=float(e_b))
        ion, energy_kev = 'B', e_b
    elif bf2_damage is not None:
        raise ValueError("bf2_damage belongs to ion='BF2'")
    pdose = PRESETS.get(kw.get('preset'), {}).get('dose')
    if pdose:
        given = dict(f_rec=f_rec, n_sat=n_sat, rho_dechannel=rho_dechannel, amorphous_density=amorphous_density)
        clash = [k for k in pdose if given[k] is not None]
        if clash or damage_model != 'mcimpl' or dechanneling != 'partner':
            raise ValueError('preset %r sets the dose model (%s): do not give %s, damage_model or dechanneling with it'
                             % (kw['preset'], ', '.join(sorted(pdose)), ', '.join(clash) or 'these'))
        f_rec = pdose.get('f_rec', f_rec); n_sat = pdose.get('n_sat', n_sat)
        rho_dechannel = pdose.get('rho_dechannel', rho_dechannel); amorphous_density = pdose.get('amorphous_density', amorphous_density)
    n = int(n_ions)
    if n % n_batches:
        raise ValueError('n_ions must be a multiple of n_batches = %d' % n_batches)
    # batches must start at a multiple of the chunk size, and a step should be split into about 16
    # chunks for the threads: the largest divisor of the ions per step that is not above that
    nb_ = n // n_batches
    chunk = max(c for c in range(1, max(1, min(int(chunk), nb_ // 16)) + 1) if nb_ % c == 0)
    if depth is None:
        raise ValueError('give depth (A): thickness of the simulated crystal and of the damage grid')
    st = Setup(ion, energy_kev, depth, damage_constants='mcimpl', **kw)
    s = _rng.default_seeds(*seed)
    D = beam_directions(n, tilt, twist, divergence, s, divergence_model)
    E = np.full(n, st.e0)
    lat = np.zeros((n, 2))
    FINALL = np.zeros((n, 5))
    pre = np.zeros(n, dtype=bool)
    if oxide > 0:
        from . import engine
        from .validation import cases
        ti = cases.trim_input(ion, energy_kev, [('SiO2', float(oxide))], 1, tilt, float(oxide))
        ro = engine.simulate(ti, n_ions=n, threads=threads, chunk=chunk, seed=s, twist=twist, divergence=divergence, divergence_model=divergence_model)
        F = ro.FIN
        through = F[:, 4] == 2
        # back to the oxide / silicon interface along the exit direction
        back = (F[:, 0] - oxide) / np.where(through, F[:, 5], 1.0)
        lat[:, 0] = np.where(through, F[:, 1] - back * F[:, 6], 0.0)
        lat[:, 1] = np.where(through, F[:, 2] - back * F[:, 7], 0.0)
        D = np.where(through[:, None], F[:, 5:8], D[:, :3])
        E = np.where(through, F[:, 3], 0.0)
        pre = ~through
        FINALL[pre] = F[pre][:, :5]
    D = np.ascontiguousarray(D[:, :3])
    z1 = st.z1
    if damage_model not in ('mcimpl', 'tian1997'):
        raise ValueError(damage_model)
    tian = damage and damage_model == 'tian1997'
    if dechanneling not in ('partner', 'interstitial'):
        raise ValueError(dechanneling)
    inter = damage and dechanneling == 'interstitial'
    if dechanneling == 'interstitial':
        if damage_model != 'mcimpl' or rho_dechannel is not None:
            raise ValueError("dechanneling='interstitial': with damage_model='mcimpl' and without rho_dechannel")
        if vacancy_sites not in ('keep', 'remove'):
            raise ValueError("dechanneling='interstitial': give vacancy_sites='keep' or 'remove' (not stated in "
                             "Herzog et al. 1995; MISSING.md)")
    elif vacancy_sites is not None:
        raise ValueError("vacancy_sites belongs to dechanneling='interstitial'")
    n_si = 8.0 / A_SI ** 3 * 1e24
    if amorphous_density is not None and (damage_model != 'mcimpl' or not amorphous_density > 0):
        raise ValueError("amorphous_density: a positive density (cm^-3), with damage_model='mcimpl' only")
    if rho_dechannel is None:
        rho_d = RHO_AMORPH
    else:
        if damage_model != 'mcimpl' or not rho_dechannel > 0:
            raise ValueError("rho_dechannel: a positive density (cm^-3), with damage_model='mcimpl' only")
        rho_d = float(rho_dechannel)
    if tian:
        if amorphous_at is None or not 0.0 < amorphous_at < 1.0:
            raise ValueError("damage_model='tian1997': give amorphous_at (0 < value < 1), the fraction of N_alpha at "
                             "which a bin is amorphous; the paper does not state it (MISSING.md)")
        if f_rec is None:
            if z1 not in TIAN97_FREC:
                raise KeyError('Tian et al. 1997 give f_rec for B, P, Si, As (and BF2); give f_rec')
            f_rec = TIAN97_FREC[z1]
        n_sat = TIAN97_NALPHA
    if damage:
        if f_rec is None or n_sat is None:
            if z1 not in RECOMB_SI:
                raise KeyError('no recombination parameters for Z1 = %d (Wittmann Table 3.4 has B, P, As); '
                               'give f_rec and n_sat' % z1)
            f_rec, n_sat = RECOMB_SI[z1]
    binw = st.thickness / 100.0
    C = np.zeros(100)                      # stable Frenkel pairs / cm^3 (N_V = N_I = C)
    C0 = None                              # damage of an earlier implant (prior_damage)
    if prior_damage is None:
        if prior_rule is not None:
            raise ValueError('prior_rule belongs to prior_damage')
    else:
        if not damage:
            raise ValueError('prior_damage: with damage=True only')
        pr = prior_damage
        if pr.__dict__.get('damage_model') != damage_model or pr.__dict__.get('frenkel') is None:
            raise ValueError('prior_damage: the result of an implant_si call with damage and the same damage_model')
        if abs(pr.binw - binw) > 1e-9 * binw or abs(pr.oxide - float(oxide)) > 1e-9:
            raise ValueError('prior_damage: same depth and oxide as the earlier implant (its damage grid is used as it is; '
                             'Tian et al. 1997: the oxide should not be modified)')
        if tian:
            if prior_rule not in (None, 'continue'):
                raise ValueError("damage_model='tian1997': prior_rule is 'continue' (Tian et al. 1997, sect. III)")
            prior_rule = 'continue'
        elif prior_rule not in ('continue', 'sum'):
            raise ValueError("prior_damage with damage_model='mcimpl': give prior_rule='continue' or 'sum' (N_sat differs "
                             "between species and no source read says how earlier damage enters; MISSING.md)")
        C0 = np.array(pr.frenkel, dtype=float)
        if prior_rule == 'continue':
            C = C0.copy()
    gen = np.zeros(100)
    nb = n // n_batches
    w = dose / n / (binw * 1e-8)           # cm^-3 per defect of one simulated ion in one bin
    hist = []
    t0 = time.perf_counter()
    Ts, Ss = [], []
    if split is not None:
        xsp, msp = split
        rot_ = st.rot_args[0] == 1
        stream = n                             # random streams of the copies: after those of the n primary ions
        SPART, SWGT, SPAR = [], [], []
        Tw = np.zeros((1, 9, 100))
        Sw = np.zeros((1, CK.NCS))
        if pre.any():                          # ions that ended in the oxide: entries of weight 1
            SPART.append(FINALL[pre].copy()); SWGT.append(np.ones(int(pre.sum()))); SPAR.append(np.nonzero(pre)[0])
        s_path = np.zeros(100)                 # Phase 9a: weighted path length per slab (A), all EARLIER dose steps
        depth_hist = []
        pl = adaptive is not None
    for b in range(n_batches):
        sl = slice(b * nb, (b + 1) * nb)
        PV = None
        Ct = C if (C0 is None or prior_rule == 'continue') else C0 + C      # density seen by the ions
        if inter:
            PD = Ct * 1e-24                                  # interstitials per A^3
            PV = np.minimum(Ct / n_si, 1.0) if vacancy_sites == 'remove' else np.zeros(100)
        elif tian:
            PD = np.where(Ct >= amorphous_at * n_sat, 1.0, TIAN97_GAMMA * Ct / n_sat)
        else:
            PD = np.minimum(2 * Ct / rho_d, 1.0) if damage else np.zeros(100)
        if split is None:
            FIN, T, S = st.run(D[sl], E[sl], s, b * nb, PD=PD, threads=threads, chunk=chunk, PV=PV)
            Ts.append(T)
            Ss.append(S)
            ent = FIN[:, 4] != 9
            FIN[:, 0] += oxide
            FIN[:, 1] += lat[sl, 0]
            FIN[:, 2] += lat[sl, 1]
            blk = FINALL[sl]
            blk[ent] = FIN[ent]
        else:
            # Phase 6a: stage 0 = the primary ions up to the first depth; stage k = the copies made at depth k
            if pl:                             # Phase 9a: the depths of this dose step from what the earlier steps registered
                xsp = [v for v in _splitting.schmidt_depths(s_path, adaptive, binw) if v < st.thickness]
                depth_hist.append(tuple(v + float(oxide) for v in xsp))
                s_step = np.zeros(100)
            out_ = st.run(D[sl], E[sl], s, b * nb, PD=PD, threads=threads, chunk=chunk, PV=PV,
                          x_split=(xsp[0] if xsp else np.inf), path_length=pl)
            FIN, T, S, SO, SP = out_[:5]
            if pl:
                s_step += out_[5].sum(axis=0)
            par = np.arange(b * nb, (b + 1) * nb)
            wk_ = 1.0
            T = T.sum(axis=0)
            Tw[0] += T
            Sw[0] += S.sum(axis=0)
            for k in range(len(xsp) + 1):
                done = (FIN[:, 4] != 9) & (FIN[:, 4] != 5)
                if done.any():
                    P = FIN[done].copy()
                    P[:, 1:3] = kernel_to_sim(P[:, 1:3], rot_) + lat[par[done]]
                    P[:, 0] += oxide
                    SPART.append(P); SWGT.append(np.full(len(P), wk_)); SPAR.append(par[done])
                go = np.nonzero(FIN[:, 4] == 5)[0]
                if k == len(xsp) or len(go) == 0:
                    break
                go = np.repeat(go, msp)
                RI = np.column_stack([FIN[go, 0], SO[go, 0], SO[go, 1], FIN[go, 1], FIN[go, 2]])
                par = par[go]
                wk_ /= msp
                out_ = st.run(None, FIN[go, 3], s, stream, PD=PD, threads=threads, chunk=chunk, PV=PV,
                              x_split=(xsp[k + 1] if k + 1 < len(xsp) else None),
                              restart=(RI, SP[go], np.ascontiguousarray(SO[go, 2:5])), path_length=pl)
                FIN, Tk, Sk, SO, SP = out_[:5]
                if pl:
                    s_step += out_[5].sum(axis=0) * wk_
                stream += ((len(go) + chunk - 1) // chunk) * chunk
                Tk = Tk.sum(axis=0) * wk_
                T = T + Tk
                Tw[0] += Tk
                Sw[0] += Sk.sum(axis=0) * wk_
            T = T[None]
            if pl:
                s_path += s_step                   # frozen during the step: taken into account from the next step on
        if damage:
            g = T[:, 2, :].sum(axis=0) * w
            gen += g
            # d C / d G = f_rec (1 - C / N_sat), integrated over the step
            if C0 is not None and prior_rule == 'continue':
                C = np.where(C < n_sat, n_sat - (n_sat - C) * np.exp(-f_rec * g / n_sat), C)
            else:
                C = n_sat - (n_sat - C) * np.exp(-f_rec * g / n_sat)
            hist.append(C.copy())
        if progress is not None:               # Phase 7d: progress(done, total) after every dose step; no physics
            progress(b + 1, n_batches)
    extra = {}
    if C0 is not None:
        own = C - C0 if prior_rule == 'continue' else C
        C = C if prior_rule == 'continue' else C0 + C
        extra = dict(frenkel_own=own, frenkel_prior=C0, prior_rule=prior_rule)
    if molecule is not None:
        extra.update(molecule)
    extra.update(z1=int(z1), energy_kev=float(energy_kev), temperature=float(st.info['temperature_K']), e_displacement=15.0)
    if split is not None:
        if adaptive is not None:               # Phase 9a: the depths differ from dose step to dose step
            extra.update(split_adaptive=adaptive, split_depth_history=depth_hist, path_length=s_path)
        return SplitImplantResult(particles=np.concatenate(SPART), weights=np.concatenate(SWGT), parents=np.concatenate(SPAR),
                                  split_depths=(None if adaptive is not None else tuple(v + float(oxide) for v in xsp)), split_factor=msp, T=Tw, S=Sw,
                                  dose=float(dose), n_ions=n, oxide=float(oxide), binw=binw,
                                  depth_grid=oxide + binw * (np.arange(100) + 0.5), frenkel=C, generated=gen, history=hist,
                                  info=st.info, f_rec=f_rec, n_sat=n_sat, seconds=time.perf_counter() - t0,
                                  entered=int((~pre).sum()), damage_model=damage_model,
                                  amorphous_pairs=(amorphous_density / 2 if amorphous_density is not None
                                                   else np.inf if inter else amorphous_at * n_sat if tian else rho_d / 2),
                                  dechanneling=dechanneling, vacancy_sites=vacancy_sites, **extra)
    return ImplantSiResult(FIN=FINALL, T=np.concatenate(Ts), S=np.concatenate(Ss), dose=float(dose), n_ions=n,
                           oxide=float(oxide), binw=binw, depth_grid=oxide + binw * (np.arange(100) + 0.5),
                           frenkel=C, generated=gen, history=hist, info=st.info, f_rec=f_rec, n_sat=n_sat,
                           seconds=time.perf_counter() - t0, entered=int((~pre).sum()), damage_model=damage_model,
                           amorphous_pairs=(amorphous_density / 2 if amorphous_density is not None
                                            else np.inf if inter else amorphous_at * n_sat if tian else rho_d / 2),
                           dechanneling=dechanneling, vacancy_sites=vacancy_sites, **extra)


# ---------------------------------------------------------------------------
# Kinetic accumulative damage model (Tian et al., IEEE TED 45 (1998) 1226)
# Table I: E_d 15 eV, amorphisation at 10 % of the atom density, Em 0.45 / 0.55 eV,
# r0 = 0.4 a, r_c = 0.24 a (0.20 a for B), Pa = 0.52 (As, BF2), 0.4 (P, Si), 0 (B).
# r_c and Pa are fitted per species in the paper: CALIBRATION.
KADM_TABLE = {33: (0.24, 0.52), 15: (0.24, 0.40), 14: (0.24, 0.40), 5: (0.20, 0.0)}


class KadmResult(object):
    def __init__(self, **kw):
        self.__dict__.update(kw)

    def per_cm3(self, row):
        """depth profile of a final-state tally row (6 interstitials, 7 vacancies) in cm^-3"""
        return self.T.sum(0)[row] / (self.n_windows * self.window_area_cm2 * self.binw * 1e-8)

    def amorphous_fraction(self):
        return self.T.sum(0)[8] / self.n_windows

    def amorphous_depth(self, level=0.5):
        """depth (A) down to which the amorphous fraction stays at or above `level` (0 if none)"""
        f = self.amorphous_fraction()
        if f[0] < level:
            return 0.0
        k = 0
        while k < 100 and f[k] >= level:
            k += 1
        return k * self.binw

    def amorphous_layers(self, level=0.5):
        """[(top, bottom)] in A where the amorphous fraction is >= level (buried layers included)"""
        f = self.amorphous_fraction() >= level
        out, start = [], None
        for k in range(101):
            if k < 100 and f[k] and start is None:
                start = k
            if (k == 100 or not f[k]) and start is not None:
                out.append((start * self.binw, k * self.binw))
                start = None
        return out

    def stopped_depths(self):
        return self.FIN[self.FIN[:, 4] == 0][:, 0]

    def concentration(self, edges):
        """(atoms/cm^3, standard error, ions in or beyond each bin); error groups = the
        independent windows (ions inside one window share their damage)"""
        n = self.ions_per_window
        return _concentration(self.FIN, [np.arange(w * n, (w + 1) * n) for w in range(self.n_windows)], edges, self.dose)


def implant_kadm(ion, energy_kev, dose, tilt=7.0, twist=30.0, n_windows=32, depth=3000.0, flux=1e-3,
                 window_cells=10, temperature=300.0, r_c=None, pa=None, kcap=3_000_000, amorph_cell=2.0,
                 maxhops=2_000_000_000, threads=None, seed=(0, 0), divergence=0.0, amorphous_is_si=False,
                 divergence_model='gaussian', **kw):
    """Implant `dose` (cm^-2) into bare (100) silicon with the kinetic accumulative damage
    model.  Each implant window (window_cells x window_cells lattice constants, periodic
    sideways) receives n = dose x area real ions, one after another, with defect diffusion
    for dt = 1 / (6.25e18 flux area) between them (Tian eq. 3; flux in A/cm^2).
    The default flux 1e-3 A/cm^2 gives the 0.5 ms of the paper's footnote 1 (which says
    1 A/cm^2; eq. 3 gives 0.5 ms for 1e-3 A/cm^2).  n_windows independent windows.
    amorphous_is_si (OFF by default): ions in an amorphous cell see amorphous silicon only
    (Tian sect. II-E); see kernels/kadm.py."""
    z1 = lunasrim.resolve_ion(ion)[0]
    if r_c is None or pa is None:
        if z1 not in KADM_TABLE:
            raise KeyError('Tian et al. Table I covers As, BF2, P, Si, B; give r_c and pa')
        r_c = KADM_TABLE[z1][0] if r_c is None else r_c
        pa = KADM_TABLE[z1][1] if pa is None else pa
    from .kernels import kadm as KD
    area = (window_cells * A_SI * 1e-8) ** 2
    nper = int(round(dose * area))
    if nper < 1:
        raise ValueError('dose x window area = %.3g ions: use larger windows (window_cells)' % (dose * area))
    if PRESETS.get(kw.get('preset'), {}).get('dose'):
        raise ValueError('preset %r sets options of the statistical dose model (implant_si); it does not apply to implant_kadm' % kw['preset'])
    st = Setup(ion, energy_kev, depth, temperature=temperature, cascades=True, e_disp=15.0, **kw)
    G = KD.geometry(A_SI, depth, window_cells=window_cells, r0=0.4, pa=pa, temperature=temperature,
                    amorph_cell=amorph_cell, amorphous_is_si=amorphous_is_si)
    dt = 1.0 / (6.25e18 * flux * area)
    if st.rot_args[0]:
        raise ValueError('implant_kadm: only the default (100) wafer (the defect lattice of the kinetic model is not rotated)')
    st.kadm_args = (1, G, int(kcap), float(r_c) * A_SI, float(dt), int(maxhops))
    n = nper * n_windows
    s = _rng.default_seeds(*seed)
    D = beam_directions(n, tilt, twist, divergence, s, divergence_model)[:, :3]
    t0 = time.perf_counter()
    FIN, T, S = st.run(D, np.full(n, st.e0), s, 0, threads=threads, chunk=nper)
    return KadmResult(FIN=FIN, T=T, S=S, n_windows=n_windows, ions_per_window=nper, window_area_cm2=area,
                      binw=st.thickness / 100.0, depth=st.thickness, dose=float(dose), dt=dt, r_c=r_c, pa=pa,
                      seconds=time.perf_counter() - t0, info=st.info, n_ions=n)
