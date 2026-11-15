"""Phase 5g, step 1: self-consistent spherical atom (non-relativistic, spin-unpolarised) for the
electron density of silicon needed by the local electron-density stopping model.

Radial equation on the grid r = s^2 (see solve), second-order finite differences, symmetric
tridiagonal eigenproblem.
Hartree atomic units.  Exchange-correlation options:
  'lda'  Dirac exchange + Vosko-Wilk-Nusair correlation (paramagnetic): to validate the solver against
         NIST, Atomic Reference Data for Electronic Structure Calculations (Si: E_tot = -288.198397,
         eigenvalues 1s -65.184426, 2s -5.075056, 2p -3.514938, 3s -0.398139, 3p -0.153293 Hartree)
  'hfs'  Hartree-Fock-Slater: Slater exchange V_x = -(3/2) (3 rho / pi)^(1/3), no correlation
         (the "Hartree-Fock-Slater atomic distributions" of Herman and Skillman that Ziegler et al.
         use for silicon); latter=True adds the Latter tail correction V >= ... -> -(Z - N + 1)/r,
         which Herman and Skillman applied.
"""
import numpy as np
from scipy.linalg import eigh_tridiagonal

HARTREE_EV = 27.211386
BOHR_A = 0.529177211
SI_CONFIG = [(1, 0, 2.0), (2, 0, 2.0), (2, 1, 6.0), (3, 0, 2.0), (3, 1, 2.0)]      # (n, l, occupation)


def vwn(rho):
    """VWN (paramagnetic, their fit to Ceperley-Alder) correlation: energy per electron and potential"""
    A, x0, b, c = 0.0310907, -0.10498, 3.72744, 12.9352
    rs = (3.0 / (4.0 * np.pi * np.maximum(rho, 1e-300))) ** (1.0 / 3.0)
    x = np.sqrt(rs); X = x * x + b * x + c; X0 = x0 * x0 + b * x0 + c; Q = np.sqrt(4 * c - b * b)
    at = np.arctan(Q / (2 * x + b))
    ec = A * (np.log(x * x / X) + 2 * b / Q * at - b * x0 / X0 * (np.log((x - x0) ** 2 / X) + 2 * (b + 2 * x0) / Q * at))
    dec_dx = A * (2.0 / x - (2 * x + b) / X - 4 * b / (Q * Q + (2 * x + b) ** 2)
                  - b * x0 / X0 * (2.0 / (x - x0) - (2 * x + b) / X - 4 * (b + 2 * x0) / (Q * Q + (2 * x + b) ** 2)))
    return ec, ec - x / 6.0 * dec_dx                       # V_c = e_c - (rs/3) de_c/drs, drs = 2 x dx


def solve(Z=14, config=SI_CONFIG, xc='lda', latter=False, n=8000, s_min=0.006, r_max=60.0, mix=0.3, tol=1e-9, verbose=False):
    """grid r = s^2 with s uniform (a logarithmic grid reaching 1e-7 bohr makes the matrix span 26
    orders of magnitude and loses the eigenvalues to rounding).  With P = sqrt(2 s) phi(s):
        -1/2 phi'' + [4 s^2 V + 2 l (l+1) / s^2 + 3 / (8 s^2)] phi = E 4 s^2 phi
    psi = 2 s phi is normalised with sum psi^2 h = 1.  Returns r, weights w (electrons per point =
    4 pi rho r^2 dr), rho, eigenvalues, total energy."""
    sg = np.linspace(s_min, np.sqrt(r_max), n); h = sg[1] - sg[0]; r = sg ** 2; fp = 2 * sg
    N = sum(o for _, _, o in config)
    rho = N * (Z / 2.0) ** 3 / np.pi * np.exp(-Z * r) * 0.7 + N * 0.8 ** 3 / (8 * np.pi) * np.exp(-0.8 * r) * 0.3
    dv = 4 * np.pi * r ** 2 * fp * h                                       # volume element per grid point
    e_old = 0.0
    def potentials(rho):
        w = rho * dv
        Q = np.cumsum(w) - 0.5 * w
        vh = Q / r + (np.cumsum((w / r)[::-1])[::-1]) - 0.5 * w / r
        vx = -(3.0 * rho / np.pi) ** (1.0 / 3.0)
        ex = -0.75 * (3.0 / np.pi) ** (1.0 / 3.0) * rho ** (1.0 / 3.0)
        if xc == 'lda':
            ec, vc = vwn(rho); return vh, vx + vc, ex + ec
        return vh, 1.5 * vx, 1.5 * ex
    for it in range(500):
        vh, vxc, exc = potentials(rho)
        v = -Z / r + vh + vxc
        if latter:
            v = np.minimum(v, -(Z - N + 1.0) / r)
        new = np.zeros(n); eig = {}; esum = 0.0
        for l in sorted({l for _, l, _ in config}):
            ns = sorted(nn for nn, ll, _ in config if ll == l)
            d = (1.0 / h ** 2 + 2.0 * l * (l + 1) / sg ** 2 + 0.375 / sg ** 2) / fp ** 2 + v
            # inner boundary: not a wall at s_min (that shifts s-states by about 2 Z^3 r_min) but the
            # analytic small-r form P ~ r^(l+1) (1 - Z r / (l+1)), i.e. phi ~ s^(2l+3/2) (1 - Z s^2 / (l+1)),
            # used for the ghost point at s_min - h
            sm = sg[0] - h
            g = (sm / sg[0]) ** (2 * l + 1.5) * (1 - Z * sm ** 2 / (l + 1)) / (1 - Z * sg[0] ** 2 / (l + 1))
            d[0] -= 0.5 * g / h ** 2 / fp[0] ** 2
            e = -0.5 / h ** 2 / (fp[:-1] * fp[1:])
            ev, vec = eigh_tridiagonal(d, e, select='i', select_range=(0, len(ns) - 1))
            for k, nn in enumerate(ns):
                occ = [o for a, b, o in config if a == nn and b == l][0]
                new += occ * vec[:, k] ** 2 / h / (fp * 4 * np.pi * r ** 2)
                eig[(nn, l)] = ev[k]; esum += occ * ev[k]
        diff = np.abs((new - rho) * dv).sum()
        rho = (1 - mix) * rho + mix * new
        if verbose:
            print(it, diff)
        if diff < tol:
            break
    vh, vxc, exc = potentials(rho); w = rho * dv
    veff_minus_ext = vh + vxc
    if latter:
        veff_minus_ext = np.minimum(-Z / r + vh + vxc, -(Z - N + 1.0) / r) + Z / r
    etot = esum - np.sum(w * veff_minus_ext) + 0.5 * np.sum(w * vh) + np.sum(w * exc)
    return dict(r=r, w=w, rho=rho, eig=eig, etot=float(etot), iterations=it + 1, electrons=float(w.sum()), h=h)


def electrons_inside(a, R):
    """electrons within radius R (bohr)"""
    return float(np.interp(R, a['r'], np.cumsum(a['w']) - 0.5 * a['w']))


def mean_excitation_ev(r, rho, w, Z, lam=1.0, r_cut=None, extra=()):
    """local-plasma mean ionisation potential (Ziegler, Handbook of Stopping Cross-Sections ..., Table 1):
    ln I = (1/Z) integral rho ln(lam hbar omega_p) dV, hbar omega_p = sqrt(4 pi rho) Hartree.
    r_cut: integrate the atom only inside this radius; extra: [(electrons, density)] uniform parts."""
    m = np.ones_like(r, bool) if r_cut is None else r <= r_cut
    s = np.sum(w[m] * np.log(lam * np.sqrt(4 * np.pi * np.maximum(rho[m], 1e-300))))
    for q, dens in extra:
        s += q * np.log(lam * np.sqrt(4 * np.pi * dens))
    return float(np.exp(s / Z) * HARTREE_EV)
