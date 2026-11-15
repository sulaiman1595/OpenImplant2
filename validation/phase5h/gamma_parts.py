"""Phase 5h: the effective charge fraction gamma of boron in silicon, piece by piece, for
  (1) Cai et al. eqs. 3-11 as coded (crystal_kernel.ed_stopping, mean r_s0 = 1.109 A, C = 0.5),
  (2) the SRIM textbook (Ziegler, Biersack, Ziegler), pp. 3-28 to 3-34: Brandt-Kitagawa with
      c = (V0/VF)^2 / 2 (Eq. 3-33), Lambda of Eq. 3-31, and q from the empirical fit Eq. 3-41
      (valid for y_r >= 0.13), V_rel from Eqs. 3-34 / 3-35, y_r from Eq. 3-39;
and the gamma that SRIM-2013's boron stopping implies, gamma^2 = S_B / (Z1^2 S_H) (Eq. 3-19), with
S_B, S_H from lunasrim at the same velocity, and the Lambda that (2) would need to reproduce it.
usage: python validation/phase5h/gamma_parts.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from lunasrim import stopping as LS
from openimplant.kernels import crystal_kernel as CK
out = open(os.path.join(here, 'gamma_parts.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n')
Z1, M1, Z2 = 5, 11.009, 14
alpha = (4 / (9 * np.pi)) ** (1 / 3); rs0 = 1.109 / CK.BOHR; vf = 1 / (alpha * rs0)
log('boron in silicon; r_s0 = 1.109 A = %.4f bohr; v_F = %.4f au; c (Eq. 3-33) = %.4f' % (rs0, vf, 0.5 / vf ** 2))
log('%6s %6s %6s %6s | %-34s | %-34s | %8s %10s' % ('E keV', 'v au', 'V_rel', 'y_r', 'Cai (coded): q  Lambda  gamma', 'SRIM book 3-41: q  Lambda  gamma', 'SRIM gam', 'Lambda need'))
for kev in (5, 15, 35, 80, 300):
    v = np.sqrt(kev * 1000 / (CK.E_PER_V2 * M1))
    vr = v * (1 + vf ** 2 / (5 * v ** 2)) if v >= vf else 0.75 * vf * (1 + 2 * v ** 2 / (3 * vf ** 2) - v ** 4 / (15 * vf ** 4))
    yr = vr / Z1 ** (2 / 3)
    lam_of = lambda q: 2 * 0.24005 * (1 - q) ** (2 / 3) / (Z1 ** (1 / 3) * (1 - (1 - q) / 7))
    q1 = max(0.0, 1 - np.exp(-0.95 * (yr - 0.07))); l1 = lam_of(q1)
    g1 = q1 + 0.5 * (1 - q1) * np.log(1 + (4 * l1 / rs0) ** 2)
    q2 = 1 - np.exp(0.803 * yr ** 0.3 - 1.3167 * yr ** 0.6 - 0.38157 * yr - 0.008983 * yr ** 2); l2 = lam_of(q2); c2 = 0.5 / vf ** 2
    g2 = q2 + c2 * (1 - q2) * np.log(1 + (2 * l2 * vf) ** 2)
    epu = kev / M1
    gs = np.sqrt(LS.electronic_stopping(Z1, M1, Z2, kev) / (Z1 ** 2 * LS.electronic_stopping(1, 1.00782, Z2, epu * 1.00782)))
    x2 = np.exp((gs - q2) / (c2 * (1 - q2))) - 1; lneed = np.sqrt(x2) / (2 * vf)
    log('%6g %6.3f %6.3f %6.3f | %8.4f %7.4f %7.4f            | %8.4f %7.4f %7.4f            | %8.4f %6.4f (%.2fx)' % (kev, v, vr, yr, q1, l1, g1, q2, l2, g2, gs, lneed, lneed / l2))
