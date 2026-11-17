"""Phase 5g, step 1: electron density of crystalline silicon for the local electron-density stopping
model, built as the sources describe (Ziegler handbook / SRIM textbook; Klein 1990; Cai 1999):
Hartree-Fock-Slater free atoms on the diamond lattice sites ("first-order solid"), made spherical
inside a muffin-tin sphere, the remaining electrons spread uniformly between the spheres.
Two readings of "first-order solid" are computed:
  truncated      the atom's own density only, cut at the sphere radius;
  superposition  own density + the spherically averaged tails of all neighbouring atoms
                 (average of rho(|r - R_j|) over directions = (1 / (2 r R_j)) int_{|R_j - r|}^{R_j + r} rho(t) t dt).
Checks against published numbers: mean ionisation potential in the local plasma approximation
(lambda = 1): isolated atom 111.4 eV, first-order solid 123.5 eV (Ziegler, Handbook of Stopping
Cross-Sections ..., Table 1); 0.798 electrons outside the muffin-tin and an interstitial density of
0.119 e/A^3 as printed (Cai et al. 1999).
usage: python validation/phase5g/silicon_density.py        -> log + openimplant/data/silicon_density/*.csv (until Phase 8a: data/silicon_density)
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, here)
import atom as A
B = A.BOHR_A
a_lat = 5.4307 / B; omega = a_lat ** 3 / 8; r_touch = a_lat * np.sqrt(3) / 8
basis = np.array([[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0], [.25, .25, .25], [.25, .75, .75], [.75, .25, .75], [.75, .75, .25]])
rng = range(-4, 5)
sites = np.array([(i + b[0], j + b[1], k + b[2]) for i in rng for j in rng for k in rng for b in basis]) * a_lat
dist = np.sqrt((sites ** 2).sum(1)); dist = np.sort(dist[(dist > 1e-6) & (dist < 3.2 * a_lat)])
shells, counts = np.unique(np.round(dist, 6), return_counts=True)
logf = open(os.path.join(here, 'silicon_density.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')

def superposed(a, rr):
    """own density + spherically averaged neighbour tails at radii rr (bohr)"""
    r, rho = a['r'], a['rho']
    F = np.concatenate([[0.0], np.cumsum(0.5 * (rho[1:] * r[1:] + rho[:-1] * r[:-1]) * np.diff(r))])     # int_0^r rho t dt
    Fi = lambda t: np.interp(t, r, F)
    out = np.interp(rr, r, rho)
    for R, c in zip(shells, counts):
        out = out + c * (Fi(R + rr) - Fi(np.abs(R - rr))) / (2.0 * rr * R)
    return out

log('diamond silicon: a = 5.4307 A; volume per atom %.4f A^3; touching (muffin-tin) radius %.4f A; %d neighbour shells to %.1f A'
    % (omega * B ** 3, r_touch * B, len(shells), shells[-1] * B))
log('published: <I> isolated 111.4 eV, first-order solid 123.5 eV (Ziegler Table 1); 0.798 electrons outside, 0.119 e/A^3 (Cai et al.)')
log('%-22s %-14s %10s %12s %14s %12s' % ('atom model', 'construction', '<I> atom', 'e outside', 'background', '<I> solid'))
os.makedirs(os.path.join(root, 'openimplant', 'data', 'silicon_density'), exist_ok=True)
for name, kw in (('hfs_latter', dict(xc='hfs', latter=True)), ('hfs', dict(xc='hfs', latter=False)), ('lda_vwn', dict(xc='lda'))):
    a = A.solve(n=16000, **kw); r, rho, w = a['r'], a['rho'], a['w']
    I_atom = A.mean_excitation_ev(r, rho, w, 14)
    m = r <= r_touch
    rr = r[m]; dv = w[m] / rho[m]
    for cons, dens_in in (('truncated', rho[m]), ('superposition', superposed(a, rr))):
        n_in = float(np.sum(dens_in * dv)) + (A.electrons_inside(a, r_touch) - float(np.sum(rho[m] * dv)))     # same quadrature edge correction
        q = 14.0 - n_in; bg = q / (omega - 4 * np.pi * r_touch ** 3 / 3)
        lnI = (np.sum(dens_in * dv * np.log(np.sqrt(4 * np.pi * dens_in))) + q * np.log(np.sqrt(4 * np.pi * bg))) / 14.0
        log('%-22s %-14s %7.1f eV %12.3f %9.4f e/A^3 %9.1f eV' % (name, cons, I_atom, q, bg / B ** 3, np.exp(lnI) * A.HARTREE_EV))
        f = os.path.join(root, 'openimplant', 'data', 'silicon_density', 'si_%s_%s.csv' % (name, cons))
        g = np.linspace(0.0, r_touch, 401)[1:]
        with open(f, 'w', newline='\n') as fh:
            fh.write('# crystalline Si, %s atom, %s, muffin-tin radius %.5f A, interstitial background %.6f e/A^3 (%.4f electrons per atom); validation/phase5g/silicon_density.py\n'
                     % (name, cons, r_touch * B, bg / B ** 3, q))
            fh.write('r_A,rho_e_per_A3\n')
            for x, y in zip(g, np.interp(g, rr, dens_in)):
                fh.write('%.6f,%.8e\n' % (x * B, y / B ** 3))
