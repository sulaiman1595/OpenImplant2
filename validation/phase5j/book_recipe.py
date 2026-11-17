"""Phase 5j: does the SRIM textbook's recipe for heavy-ion stopping (pp. 3-28 to 3-38, "Summary of
Calculation of Stopping Powers") reproduce SRIM-2013's (lunasrim) boron stopping in silicon?
  gamma = q + (1 - q) (V0/VF)^2 / 2 ln[1 + (2 Lambda VF / (a0 V0))^2]          Eq. 3-33
  q from Eq. 3-41 with y_r = V_rel / (V0 Z1^(2/3)), V_rel from Eqs. 3-34 / 3-35
  Lambda Z1^(1/3) = empirical curve of Fig. 3-24 (read by read_fig324.py) x ion factor (Fig. 3-25)
  S_B = S_H (Z1 gamma)^2 (Eq. 3-15 / 3-19), S_H = SRIM proton stopping at the same velocity
  below V1 = VF / Z1^(2/3) (summary step 4): S proportional to V^0.75 (3 < Z1 < 19, Z2 = 14)
VF = SRIM's Fermi velocity of silicon (SCOEF03.DAT via lunasrim, 0.974 V0).  Boron factor of
Fig. 3-25: f_B = 1.005 (read_fig325.log; nitrogen reads 1.039 against the printed 1.04).  The last
column shows which f_B would reproduce SRIM-2013 exactly.
usage: python validation/phase5j/book_recipe.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from lunasrim import stopping as LS, data_files as DF
from openimplant.kernels import crystal_kernel as CK
out = open(os.path.join(here, 'book_recipe.log'), 'w', newline='\n')
def log(s):
    print(s); out.write(s + '\n')
Z1, M1, Z2 = 5, 11.009, 14
VF = DF.load_scoef()[Z2].fermi_velocity
A0, A1 = 0.8031, -0.8299                 # generic Lambda Z1^(1/3) = A0 + A1 q, q < 0.648 (read_fig324.log)
def vel(kev):
    return np.sqrt(kev * 1000 / (CK.E_PER_V2 * M1))
FB = 1.005
def gamma(v, fB=FB):
    vr = v * (1 + VF ** 2 / (5 * v ** 2)) if v >= VF else 0.75 * VF * (1 + 2 * v ** 2 / (3 * VF ** 2) - v ** 4 / (15 * VF ** 4))
    yr = vr / Z1 ** (2 / 3)
    q = 1 - np.exp(0.803 * yr ** 0.3 - 1.3167 * yr ** 0.6 - 0.38157 * yr - 0.008983 * yr ** 2)
    lam = fB * (A0 + A1 * q) / Z1 ** (1 / 3)
    return q + (1 - q) / (2 * VF ** 2) * np.log(1 + (2 * lam * VF) ** 2), q, yr, lam
SH = lambda kev: LS.electronic_stopping(1, 1.00782, Z2, kev / M1 * 1.00782)
SB = lambda kev: LS.electronic_stopping(Z1, M1, Z2, kev)
vc = VF / Z1 ** (2 / 3); ec = CK.E_PER_V2 * M1 * vc ** 2 / 1000
log('silicon VF = %.3f V0 (SRIM); crossover V1 = VF / Z1^(2/3) = %.4f V0 = %.1f keV for B-11' % (VF, vc, ec))
log('%7s %6s | %6s %6s %6s %6s | %9s %9s %7s | %s' % ('E keV', 'v', 'y_r', 'q', 'Lambda', 'gamma', 'S book', 'S SRIM', 'ratio', 'f_B that gives SRIM'))
for kev in (2, 5, 10, 15, 20, 30, 35, 50, 80, 100, 150, 200, 300):
    v = vel(kev)
    if v >= vc:
        g, q, yr, lam = gamma(v); sb = SH(kev) * (Z1 * g) ** 2; tag = ''
    else:
        g, q, yr, lam = gamma(vc); sb = SH(ec) * (Z1 * g) ** 2 * (v / vc) ** 0.75; tag = ' (V^0.75 below crossover)'
    target = SB(kev)
    # f_B such that the book value equals SRIM (bisection)
    lo, hi = 0.3, 3.0
    for _ in range(60):
        m = 0.5 * (lo + hi); gm = gamma(max(v, vc), m)[0]
        s = SH(max(kev, ec)) * (Z1 * gm) ** 2 * (min(v / vc, 1.0)) ** 0.75
        lo, hi = (m, hi) if s < target else (lo, m)
    log('%7g %6.3f | %6.3f %6.3f %6.3f %6.3f | %9.2f %9.2f %7.3f | %.3f%s' % (kev, v, yr, q, lam, g, sb, target, sb / target, 0.5 * (lo + hi), tag))
log('(stopping in eV/(1e15 atoms/cm2); S book with f_B = %.3f)' % FB)

# Would a position-dependent charge state (gamma evaluated with the LOCAL Fermi velocity, Klein's
# 'local' reading applied to the book's formulas) add channel contrast?  VF of an electron gas of
# density n: VF = (3 pi^2 n)^(1/3) in atomic units.
log('')
log('gamma with a local Fermi velocity (same formulas, f_B = %.3f; crossover rule with the local VF):' % FB)
def vf_of(n_e_A3):
    return (3 * np.pi ** 2 * n_e_A3 * CK.BOHR ** 3) ** (1 / 3)
cases = [('SRIM silicon VF', VF), ('channel background 0.1193 e/A^3', vf_of(0.1193)), ("Cai's 0.060 e/A^3 reading", vf_of(0.0604)),
         ('muffin-tin edge (table, last point)', None)]
import csv
tab = np.loadtxt(os.path.join(here, '..', '..', 'openimplant', 'data', 'silicon_density', 'si_hfs_latter_superposition.csv'), delimiter=',', skiprows=2)
cases[-1] = ('muffin-tin edge %.3f e/A^3' % tab[-1, 1], vf_of(tab[-1, 1]))
VF0 = VF
log('%-38s %6s ' % ('electron gas', 'VF') + ' '.join('%8s' % ('%g keV' % k) for k in (15, 35, 80)))
for name, vf in cases:
    VF = vf; vcl = VF / Z1 ** (2 / 3)
    log('%-38s %6.3f ' % (name, vf) + ' '.join('%8.3f' % gamma(max(vel(k), vcl))[0] for k in (15, 35, 80)))
VF = VF0
