"""OpenImplant fast engine: TRIM (SRIM-2013) physics on many cores.

The target constants and stopping tables come from the untouched reference
(lunasrim.trim_setup.TrimTarget); the transport is kernels/trim_kernel.py.
"""
import time
import numpy as np
import numba

from lunasrim.trimin import TrimInput
from lunasrim.trim_setup import TrimTarget

from . import rng as _rng
from .kernels import trim_kernel as K


class Target(object):
    """Arrays for the kernel, built from the reference set-up."""

    def __init__(self, ti):
        if ti.cascade not in (1, 2, 3):
            raise NotImplementedError(
                'calculation type %r: only TRIM types 1 (Kinchin-Pease), 2 (full cascades) and '
                '3 (monolayer steps) are ported' % (ti.cascade,))
        t = TrimTarget(ti)
        self.ti = ti
        self.ref = t
        nel, nlay = t.nel, t.nlay
        self.nel, self.nlay = nel, nlay
        f = float
        LAY = np.zeros((nlay, 11))
        for j in range(nlay):
            LAY[j] = [f(t.depth[j]), f(t.L0[j]), f(t.L0pi[j]), f(t.N[j]), f(t.eps_fac[j]),
                      f(t.emin_fac[j]), f(t.a_ion[j]), f(t.bohr[j]), f(t.strag_low[j]),
                      f(t.c724[j]), f(t.c728[j])]
        self.LAY = LAY
        self.FRAC = np.array([[f(v) for v in row] for row in t.frac])
        self.ED = np.array([f(v) for v in t.ed])
        self.LATT = np.array([f(v) for v in t.lattice])
        self.SURF = np.array([f(v) for v in t.surface])
        self.ZOF = np.array(t.z, dtype=np.int64)
        self.M1000 = np.array([f(v) for v in t.mass1000])
        self.STOP = np.array(t.stop, dtype=np.float64)          # [atom, layer, 1000]
        self.grid_g = f(t.grid_g)
        self.grid_eg = float(np.exp(self.grid_g))
        self.EA = self.grid_eg ** np.arange(1001, dtype=np.float64)
        n_at = nel + 1
        self.PEPS = np.array(t.pair_eps, dtype=np.float64).reshape(n_at, n_at)
        self.PA = np.array(t.pair_a, dtype=np.float64).reshape(n_at, n_at)
        self.PM = np.array(t.pair_m, dtype=np.float64).reshape(n_at, n_at)
        self.PKIN = np.array(t.pair_kin, dtype=np.float64).reshape(n_at, n_at)
        # column 0 (partner = ion) is never used; avoid 0/0 if it ever were
        self.e0 = f(t.e0)
        ang = (ti.angle * 3.1415926) / 180.0
        self.cosa = float(np.cos(ang))
        self.sina = float(np.sin(ang))
        self.xmin = f(t.xmin)
        self.xmax = f(t.xmax)
        self.binw = f(t.binwidth)
        self.casc = int(ti.cascade)
        self.nrows = K.T_FIRST + 3 * (nel + 1)

    def kernel_args(self):
        return (self.casc, self.e0, self.xmin, self.xmax, self.binw,
                self.nel, self.nlay, self.LAY, self.FRAC, self.ED, self.LATT, self.SURF, self.ZOF,
                self.M1000, self.STOP, self.EA, self.grid_g, self.grid_eg,
                self.PEPS, self.PA, self.PM, self.PKIN)


class Result(object):
    """Raw tallies of a run, per chunk, with batch statistics.

    T[c, row, bin]  depth tallies (eV or counts per bin, un-normalised)
    S[c, :]         scalar tallies
    SP[c, 0|1, atom] sputtered atoms and their energy
    FIN[ion, :]     x, y, z (A), E (eV), status (0 stopped, 1 backscattered, 2 transmitted),
                    final direction cosines cx, cy, cz
    """

    def __init__(self, target, n_ions, chunk, T, S, SP, FIN, seconds, threads):
        self.target = target
        self.n_ions = n_ions
        self.chunk = chunk
        self.T, self.S, self.SP, self.FIN = T, S, SP, FIN
        self.seconds = seconds
        self.threads = threads
        nc = T.shape[0]
        self.chunk_ions = np.minimum(chunk, n_ions - chunk * np.arange(nc)).astype(np.float64)

    # ---- batches -----------------------------------------------------------
    def _batches(self, nb):
        nc = self.T.shape[0]
        nb = min(nb, nc)
        return np.array_split(np.arange(nc), nb)

    def _stat(self, num, den, nb=20):
        """mean = sum(num)/sum(den) and its standard error from nb batches
        (num: [chunk, ...], den: [chunk])"""
        tot = num.sum(axis=0) / den.sum()
        groups = self._batches(nb)
        if len(groups) < 2:
            return tot, np.full_like(np.asarray(tot, dtype=float), np.nan)
        vals = []
        for g in groups:
            d = den[g].sum()
            vals.append(num[g].sum(axis=0) / d if d > 0 else np.nan * tot)
        vals = np.array(vals)
        err = np.nanstd(vals, axis=0, ddof=1) / np.sqrt(len(groups))
        return tot, err

    # ---- depth axis ---------------------------------------------------------
    @property
    def depth(self):
        """upper edge of each depth bin (A), as printed by TRIM"""
        t = self.target
        return t.xmin + t.binw * np.arange(1, 101)

    # ---- profiles, per ion and per Angstrom ----------------------------------
    def profile(self, row, nb=20):
        """(mean, stderr) of tally row / (ion * A)"""
        m, e = self._stat(self.T[:, row, :], self.chunk_ions, nb)
        return m / self.target.binw, e / self.target.binw

    def rows(self):
        nel = self.target.nel
        d = {'ioniz_ions': K.T_IONIZ_ION, 'ioniz_recoils': K.T_IONIZ_REC,
             'phonon_ions': K.T_PHON_ION, 'phonon_recoils': K.T_PHON_REC,
             'replacements': K.T_NOVAC}
        e2r = K.T_FIRST
        vac = e2r + nel + 1
        rng = vac + nel + 1
        d['e2recoil_ions'] = e2r
        d['vac_first'] = vac            # full cascade: knock-ons by ions; KP: vacancies by ions
        d['range_ions'] = rng
        for i in range(1, nel + 1):
            d['e2recoil_%d' % i] = e2r + i
            d['vac_%d' % i] = vac + i   # KP: vac_1 = vacancies by recoils
            d['range_%d' % i] = rng + i
        return d

    # ---- scalars -------------------------------------------------------------
    def scalar(self, name, nb=20):
        S = self.S
        n = self.chunk_ions
        stop = S[:, K.S_NSTOP]
        simple = {'vacancies': K.S_VAC, 'displacements': K.S_DISP, 'interstitials': K.S_INTER,
                  'replacements': K.S_REPL, 'sputtered': K.S_SPUT, 'backscattered': K.S_NBACK,
                  'transmitted': K.S_NTRANS, 'collisions': K.S_NCOLL}
        if name in simple:
            return self._stat(S[:, simple[name]], n, nb)
        mom = {'range': K.S_X, 'lateral': K.S_AY, 'radial': K.S_R}
        if name in mom:
            return self._stat(S[:, mom[name]], stop, nb)
        if name in ('straggling', 'lateral_straggling', 'radial_straggling'):
            a, b, centred = {'straggling': (K.S_X, K.S_X2, True),
                             'lateral_straggling': (K.S_AY, K.S_Y2, False),
                             'radial_straggling': (K.S_R, K.S_R2, True)}[name]
            # TrimEngine.ion_stats: sqrt(|<x^2> - <x>^2|); lateral: sqrt(<y^2>)

            def f(idx):
                m = stop[idx].sum()
                if m <= 0:
                    return np.nan
                m1 = S[idx, a].sum() / m
                m2 = S[idx, b].sum() / m
                return np.sqrt(abs(m2 - m1 * m1)) if centred else np.sqrt(abs(m2))
            tot = f(np.arange(len(stop)))
            groups = self._batches(nb)
            vals = np.array([f(g) for g in groups])
            return tot, np.nanstd(vals, ddof=1) / np.sqrt(len(groups)) if len(groups) > 1 else np.nan
        raise KeyError(name)

    def totals(self):
        """energy bookkeeping per ion (eV)"""
        n = self.n_ions
        T = self.T.sum(axis=0)
        return {'ioniz_ions': T[K.T_IONIZ_ION].sum() / n, 'ioniz_recoils': T[K.T_IONIZ_REC].sum() / n,
                'phonon_ions': T[K.T_PHON_ION].sum() / n, 'phonon_recoils': T[K.T_PHON_REC].sum() / n}

    def stopped_positions(self):
        f = self.FIN
        return f[f[:, 4] == 0][:, :3]


def beam_directions(n, tilt_deg, twist_deg=0.0, divergence_deg=0.0, seed=(1, 1), divergence_model='gaussian'):
    """Direction rows (cx, cy, cz, sine) for n ions.

    x is the depth (wafer normal, into the target).  tilt = angle between the
    beam and the wafer normal; twist = angle between the plane (beam, normal)
    and the plane through the normal perpendicular to the primary flat
    (definitions: Hoessinger, TU Wien dissertation, sect. 2.2.4).  y is taken
    perpendicular to the primary flat, z parallel to it, so the beam is
    (cos tilt, sin tilt cos twist, sin tilt sin twist).  With twist = 0 and no
    divergence this is exactly TRIM's start direction.

    divergence_deg (OFF = 0): standard deviation of two independent Gaussian
    angular deviations of each ion about the beam axis.  This is a definition
    of the input, not a model taken from a source.

    divergence_model (Phase 5be; default 'gaussian' = the above, unchanged):
    'cone': the directions are spread isotropically (uniform in solid angle) within a
    cone of half angle divergence_deg about the beam axis, the first of the two models
    of UT-MARLOWE described by Klein, Park, Tasch, IEEE Trans. Electron Devices 39, 1614
    (1992), p. 1615 ("spreads the incoming ion beam isotropically within a cone defined
    by the divergence angle"; 'uniform in solid angle' is this code's reading of
    'isotropically').  Their second model (Gaussian with the divergence as the three-sigma
    angle) is the default model with divergence_deg = angle / 3.
    """
    if divergence_model not in ('gaussian', 'cone'):
        raise ValueError("divergence_model must be 'gaussian' or 'cone'")
    PI = 3.1415926                       # TRIM's pi, so that tilt = TRIM's angle
    a = (tilt_deg * PI) / 180.0
    D = np.zeros((n, 4))
    if twist_deg == 0.0 and divergence_deg == 0.0:
        D[:, 0] = np.cos(a)
        D[:, 1] = np.sin(a)
        D[:, 3] = np.sin(a)
        return D
    t = np.deg2rad(twist_deg)
    b = np.array([np.cos(a), np.sin(a) * np.cos(t), np.sin(a) * np.sin(t)])
    if divergence_deg == 0.0:
        D[:, :3] = b
        D[:, 3] = np.sin(a)
        return D
    # two unit vectors perpendicular to the beam
    e1 = np.array([-np.sin(a), np.cos(a) * np.cos(t), np.cos(a) * np.sin(t)])
    e2 = np.cross(b, e1)
    g = np.random.default_rng([int(seed[0]), int(seed[1]), 2026])
    if divergence_model == 'cone':
        ca = np.cos(np.deg2rad(divergence_deg))
        ct = 1.0 - g.random(n) * (1.0 - ca)          # cos(polar angle) uniform in [cos a, 1]: uniform in solid angle
        ph = 2.0 * np.pi * g.random(n)
        st = np.sqrt(np.maximum(1.0 - ct * ct, 0.0))
        v = ct[:, None] * b + (st * np.cos(ph))[:, None] * e1 + (st * np.sin(ph))[:, None] * e2
        D[:, :3] = v
        D[:, 3] = np.sqrt(np.abs(1.0 - v[:, 0] ** 2))
        return D
    d = np.deg2rad(divergence_deg) * g.standard_normal((n, 2))
    v = b + np.tan(d[:, :1]) * e1 + np.tan(d[:, 1:]) * e2
    v /= np.linalg.norm(v, axis=1)[:, None]
    D[:, :3] = v
    D[:, 3] = np.sqrt(np.abs(1.0 - v[:, 0] ** 2))
    return D


def simulate(ti, n_ions=None, threads=None, chunk=64, seed=None, sequential=False,
             twist=0.0, divergence=0.0, divergence_model='gaussian'):
    """Run `n_ions` histories of the TRIM calculation `ti` (a lunasrim
    TrimInput or the path of a TRIM.IN file).

    sequential=True  one thread, one random stream used exactly as TRIM
                     does (for trajectory-by-trajectory checks against the
                     reference).
    sequential=False independent stream per ion, chunks of `chunk` ions on
                     `threads` threads.  The result depends on (seed, chunk)
                     but not on the number of threads.
    """
    if isinstance(ti, str):
        ti = TrimInput.read(ti)
    tg = Target(ti)
    n = int(ti.number_ions if n_ions is None else n_ions)
    s1, s2 = _rng.default_seeds(ti.seed1, ti.seed2) if seed is None else _rng.default_seeds(*seed)
    j1, j2 = _rng.jump_multipliers()
    args = tg.kernel_args()
    DIR = beam_directions(n, ti.angle, twist, divergence, (s1, s2), divergence_model)
    FIN = np.zeros((n, 8))
    if sequential:
        # units=True: tallies kept per `chunk` ions (random stream carried on).
        # For full cascades the stale first-recoil energy is then reset at
        # every unit, as in parallel mode.
        u = chunk if sequential == 'units' else n
        nchunk = (n + u - 1) // u
        T = np.zeros((nchunk, tg.nrows, 100))
        S = np.zeros((nchunk, K.NS))
        SP = np.zeros((nchunk, 2, tg.nel + 1))
        rs = np.array([s1, s2], np.int64)
        t0 = time.perf_counter()
        for c in range(nchunk):
            i0 = c * u
            m = min(u, n - i0)
            K.run_ions(m, 1, rs, j1, j2, DIR[i0:i0 + m], *args, T[c], S[c], SP[c], FIN[i0:i0 + m])
        dt = time.perf_counter() - t0
        return Result(tg, n, u, T, S, SP, FIN, dt, 1)
    if threads is not None:
        numba.set_num_threads(int(threads))
    nchunk = (n + chunk - 1) // chunk
    seeds = _rng.chunk_seeds(s1, s2, nchunk, chunk)
    T = np.zeros((nchunk, tg.nrows, 100))
    S = np.zeros((nchunk, K.NS))
    SP = np.zeros((nchunk, 2, tg.nel + 1))
    t0 = time.perf_counter()
    K.run_chunks(nchunk, chunk, n, seeds, j1, j2, DIR, *args, T, S, SP, FIN)
    dt = time.perf_counter() - t0
    return Result(tg, n, chunk, T, S, SP, FIN, dt, numba.get_num_threads())
