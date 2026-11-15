"""Phase 5h diagnostic (NOT a model option): how much do the two readings of Cai et al.'s "0.798 electrons
per Si atom outside the muffin-tin" change the boron stopping, compared with this code's density
(1.577 electrons outside, uniform background 0.1193 e/A^3 = Cai's printed background)?
  A  this code (Phase 5g step 1 table)
  B  0.798 electrons outside, spread uniformly between the spheres (background 0.060 e/A^3); the
     sphere density scaled up so that the cell still holds 14 electrons per atom
  C  as B inside the spheres; the 0.798 electrons spread "between the maximum collision distance
     (0.35 a) and the muffin-tin radius" (Cai's second wording), i.e. in a shell 1.1758-1.9007 A around
     every atom; where shells overlap their densities add; zero beyond every shell
Printed: cell-averaged stopping / SRIM-2013 (random motion) for cai_G, mean r_s0 = 1.109 A, squared,
and the stopping along the <100> channel axis (line through the projected position (a/4, 0)) / the
cell average (channel contrast; the same ratio is what the 'srim'-normalised variant uses).
usage: python validation/phase5h/electron_count.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK
out = open(os.path.join(here, 'electron_count.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n')
a = C.A_SI; omega = a ** 3 / 8
E0 = C.density_setup(5, 11.009, 'cai_G', 'mean', 'squared', 1.109)
n = int(E0[0]); dr = E0[1]; bg = E0[2]; R = n * dr; vint = omega - 4 * np.pi * R ** 3 / 3
tab = E0[CK.ED_HDR:].copy()
rf = np.linspace(0, R, 20001)[1:]; wr = 4 * np.pi * rf ** 2 * (rf[1] - rf[0])
rho_in = np.interp(rf, np.r_[0, dr * np.arange(1, n + 1)], np.r_[tab[0], tab])
n_in = (wr * rho_in).sum(); n_out = 14.0 - n_in
log('this table: %.4f electrons inside the sphere (R = %.4f A), %.4f outside (background %.4f e/A^3)' % (n_in, R, n_out, bg))
scale = (14.0 - 0.798) / n_in
RC = 0.35 * a; vshell = 4 * np.pi * (RC ** 3 - R ** 3) / 3; rho_shell = 0.798 / vshell
log('B, C: sphere density x %.4f; B background %.4f e/A^3; C shell %.4f-%.4f A, %.4f e/A^3 per shell' % (scale, 0.798 / vint, R, RC, rho_shell))
# lattice sites (A) of the diamond lattice around the cell, for the shells of C
BASIS = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0], [.25, .25, .25], [.25, .75, .75], [.75, .25, .75], [.75, .75, .25]]) * a
sites = np.array([b + a * np.array([i, j, k]) for b in BASIS for i in range(-1, 3) for j in range(-1, 3) for k in range(-1, 3)])
rng = np.random.default_rng(1)
P = rng.random((400000, 3)) * a
dmin = np.full(len(P), 1e9); nsh = np.zeros(len(P))
for s in sites:
    d = np.sqrt(((P - s) ** 2).sum(1)); dmin = np.minimum(dmin, d); nsh += (d >= R) & (d < RC)
outside = dmin >= R
log('C: points outside the spheres %.1f %% (exact %.1f %%); mean number of shells covering them %.3f; empty (no shell) %.1f %%'
    % (100 * outside.mean(), 100 * vint / omega, nsh[outside].mean(), 100 * (nsh[outside] == 0).mean()))
# <100> channel axis: x varies, projected position (a/4, 0)
xs = np.linspace(0, a, 4001)[:-1]
L = np.c_[xs, np.full_like(xs, a / 4), np.zeros_like(xs)]
dL = np.full(len(L), 1e9); nL = np.zeros(len(L))
for s in sites:
    d = np.sqrt(((L - s) ** 2).sum(1)); dL = np.minimum(dL, d); nL += (d >= R) & (d < RC)
log('<100> channel axis: closest approach to an atom %.4f A (inside a sphere: %s); shells covering the axis: %.2f on average'
    % (dL.min(), bool((dL < R).any()), nL.mean()))
srim = {kev: C.Setup('B', kev, 1000).info['srim_Se_eV_per_A_at_E0'] for kev in (15, 35, 80)}
log('')
log('%-44s %s' % ('density', '  '.join('%5d keV: random/SRIM  axis/random' % k for k in srim)))
for name in ('A this code', 'B 0.798 e, uniform', 'C 0.798 e, shells to 0.35 a'):
    row = '%-44s' % name
    for kev in srim:
        e = kev * 1000.0
        f = 1.0 if name[0] == 'A' else scale
        s_in = (wr * np.array([CK.ed_stopping(e, f * d, E0) for d in rho_in])).sum()
        if name[0] == 'A':
            s_out = CK.ed_stopping(e, bg, E0) * vint; s_ax = CK.ed_stopping(e, bg, E0)
        elif name[0] == 'B':
            s_out = CK.ed_stopping(e, 0.798 / vint, E0) * vint; s_ax = CK.ed_stopping(e, 0.798 / vint, E0)
        else:
            sp = np.array([CK.ed_stopping(e, k * rho_shell, E0) if k > 0 else 0.0 for k in range(9)])
            s_out = sp[nsh[outside].astype(int)].mean() * vint; s_ax = sp[nL.astype(int)].mean()
        avg = (s_in + s_out) / omega
        row += '      %8.3f      %8.3f    ' % (avg / srim[kev], s_ax / avg)
    log(row)
