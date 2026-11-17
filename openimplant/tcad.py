"""Phase 2: TCAD-style outputs for amorphous targets.

Physics is unchanged from Phase 1 (TRIM / SRIM-2013).  This module only
turns ion histories into quantities a process engineer uses: concentration
in cm^-3 for a dose, moments, Pearson curves, tables, implant sequences and
molecular ions.  No crystal, no channeling, no dose (damage accumulation)
effects: every ion sees the same undamaged amorphous target, so profiles
scale linearly with dose and implants of a sequence simply add.

Sources
  moments, Pearson differential equation and coefficients:
      A. Hoessinger, dissertation TU Wien, sect. 3.1.1, eqs. (3.3)-(3.7),
      (3.16)-(3.22)   (iue.tuwien.ac.at/phd/hoessinger/node31.html)
  tilt and twist: same work, sect. 2.2.4 (node24.html)
  molecular ions: S. Tian et al., IEEE Trans. Electron Devices 45 (1998)
      1226, sect. IV-C: the molecule dissociates at the surface and each
      atom starts with the energy fraction m_atom / m_molecule.
"""
import csv
import re

import numpy as np
import lunasrim

from . import engine
from .kernels import trim_kernel as K
from .validation import cases

ANGSTROM_CM = 1.0e-8


def parse_species(species):
    """'As' -> {'As': 1};  'BF2' or {'B': 1, 'F': 2} -> molecule"""
    if isinstance(species, dict):
        return dict(species)
    out = {}
    for sym, n in re.findall(r'([A-Z][a-z]?)([0-9]*)', species):
        out[sym] = out.get(sym, 0) + (int(n) if n else 1)
    if not out:
        raise ValueError('unknown species %r' % (species,))
    return out


def molecule_energies(species, energy_kev):
    """Tian et al. 1998, sect. IV-C: E_atom = m_atom / m_molecule * E0.
    Masses: SRIM's default ion masses (most abundant isotope).
    -> {symbol: (atoms per molecule, keV per atom)}"""
    comp = parse_species(species)
    mass = {s: lunasrim.resolve_ion(s)[1] for s in comp}
    mtot = sum(mass[s] * n for s, n in comp.items())
    return {s: (n, energy_kev * mass[s] / mtot) for s, n in comp.items()}


class Implant(object):
    def __init__(self, species, energy_kev, dose, tilt=0.0, twist=0.0, divergence=0.0):
        self.species, self.energy_kev, self.dose = species, float(energy_kev), float(dose)
        self.tilt, self.twist, self.divergence = float(tilt), float(twist), float(divergence)


def _jackknife(f, groups):
    """delete-one-group jackknife standard error of the statistic f(list of groups)"""
    g = len(groups)
    full = f(groups)
    vals = np.array([f(groups[:i] + groups[i + 1:]) for i in range(g)])
    return full, np.sqrt((g - 1) / g * ((vals - vals.mean(axis=0)) ** 2).sum(axis=0))


def _moments4(x):
    rp = x.mean()
    d = x - rp
    m2 = (d ** 2).mean()
    s = np.sqrt(m2)
    return np.array([rp, s, (d ** 3).mean() / s ** 3, (d ** 4).mean() / s ** 4])


class Component(object):
    """one atomic species of one implant step"""

    def __init__(self, symbol, atoms, energy_kev, implant, result):
        self.symbol, self.atoms, self.energy_kev = symbol, atoms, energy_kev
        self.implant, self.result = implant, result
        self.dose = implant.dose * atoms                 # atoms / cm^2

    def _groups(self, col, nb=20):
        f = self.result.FIN
        idx = np.array_split(np.arange(len(f)), nb)
        return [f[i][f[i][:, 4] == 0][:, col] for i in idx], [len(i) for i in idx]

    def moments(self, nb=20):
        """Rp, straggling, skewness, kurtosis of the stopped ions (Hoessinger
        eqs. 3.3-3.7) with jackknife standard errors, plus lateral standard
        deviations along y and z."""
        gx, _ = self._groups(0, nb)
        v, e = _jackknife(lambda g: _moments4(np.concatenate(g)), gx)
        out = {'Rp_A': (v[0], e[0]), 'sigma_A': (v[1], e[1]), 'skewness': (v[2], e[2]),
               'kurtosis': (v[3], e[3])}
        for name, col in (('sigma_y_A', 1), ('sigma_z_A', 2)):
            g, _ = self._groups(col, nb)
            a, b = _jackknife(lambda q: np.array([np.concatenate(q).std()]), g)
            out[name] = (a[0], b[0])
        f = self.result.FIN
        n = len(f)
        for name, code in (('stopped_fraction', 0), ('backscattered_fraction', 1), ('transmitted_fraction', 2)):
            p = np.count_nonzero(f[:, 4] == code) / n
            out[name] = (p, np.sqrt(p * (1 - p) / n))
        return out

    def concentration(self, edges, nb=20):
        """atoms/cm^3 in the depth bins `edges` (A) and standard error (batches)"""
        gx, gn = self._groups(0, nb)
        w = np.diff(edges) * ANGSTROM_CM
        per = np.array([np.histogram(x, edges)[0] / n for x, n in zip(gx, gn)])
        c = self.dose * per.mean(axis=0) / w
        err = self.dose * per.std(axis=0, ddof=1) / np.sqrt(len(gx)) / w
        return c, err

    def vacancies(self, nb=20):
        """vacancies/cm^3 on TRIM's 100 depth bins (upper bin edges in A), +- error.
        Quick mode: modified Kinchin-Pease estimate; full cascades: counted."""
        r = self.result
        rows = r.rows()
        nel = r.target.nel
        if r.target.casc == 1:
            sel = [rows['vac_first'], rows['vac_1']]
        else:
            sel = [rows['vac_%d' % i] for i in range(1, nel + 1)]
        num = r.T[:, sel, :].sum(axis=1)
        m, e = r._stat(num, r.chunk_ions, nb)
        f = self.dose / (r.target.binw * ANGSTROM_CM)
        return r.depth, m * f, e * f


def pearson(rp, sigma, gamma, beta, x):
    """Pearson curve with the given four moments, evaluated on the grid x (A).

    df/dy = (y - a) / (b0 + b1 y + b2 y^2) f,  y = x - Rp        (Hoessinger 3.16)
    a = b1 = -gamma sigma (beta + 3) / A,  b0 = -sigma^2 (4 beta - 3 gamma^2) / A,
    b2 = -(2 beta - 3 gamma^2 - 6) / A,  A = 10 beta - 12 gamma^2 - 18   (3.18-3.22)
    The equation is integrated numerically and normalised to unit area on x.
    Returns (f, info).  Curves are given for the bell-shaped cases: no real
    root of the denominator (Pearson IV; VII when gamma = 0) or two roots
    enclosing the mode (bounded Pearson I; II when gamma = 0).  Otherwise None.
    """
    A = 10 * beta - 12 * gamma ** 2 - 18
    info = {'A': A}
    if A == 0:
        info['type'] = 'undefined (A = 0)'
        return None, info
    a = -gamma * sigma * (beta + 3) / A
    b0 = -sigma ** 2 * (4 * beta - 3 * gamma ** 2) / A
    b1 = a
    b2 = -(2 * beta - 3 * gamma ** 2 - 6) / A
    disc = b1 * b1 - 4 * b0 * b2
    info.update(a=a, b0=b0, b1=b1, b2=b2, discriminant=disc)
    y = np.asarray(x, dtype=float) - rp
    if b2 == 0 and b1 == 0:
        info['type'] = 'Gaussian'
    elif disc < 0:
        info['type'] = 'IV' if gamma != 0 else 'VII'
    else:
        # real roots r1 < r2 of the denominator.  If they enclose the mode the
        # solution of the same equation lives between them (bounded curve,
        # Pearson I, or II when gamma = 0):  with partial fractions
        # ln f = c1 ln|y - r1| + c2 ln|y - r2|.
        info['type'] = 'not I/II/IV/VII: no bell-shaped Pearson curve for these moments'
        if b2 == 0:
            return None, info
        r1, r2 = sorted(((-b1 - np.sqrt(disc)) / (2 * b2), (-b1 + np.sqrt(disc)) / (2 * b2)))
        c1 = (r1 - a) / (b2 * (r1 - r2))
        c2 = (r2 - a) / (b2 * (r2 - r1))
        if not (r1 < a < r2 and c1 > 0 and c2 > 0):
            return None, info
        info.update(type='I' if gamma != 0 else 'II', support_A=(rp + r1, rp + r2))
        f = np.zeros_like(y)
        m = (y > r1) & (y < r2)
        lnf = c1 * np.log(y[m] - r1) + c2 * np.log(r2 - y[m])
        f[m] = np.exp(lnf - lnf.max())
        f /= np.trapezoid(f, x)
        return f, info
    y = np.asarray(x, dtype=float) - rp
    g = (y - a) / (b0 + b1 * y + b2 * y * y)
    lnf = np.concatenate([[0.0], np.cumsum(0.5 * (g[1:] + g[:-1]) * np.diff(y))])
    f = np.exp(lnf - lnf.max())
    f /= np.trapezoid(f, x)
    return f, info


class ImplantResult(object):
    def __init__(self, structure, implants, components, width):
        self.structure, self.implants, self.components, self.width = structure, implants, components, width

    def species(self):
        return sorted({c.symbol for c in self.components})

    def edges(self, nbins=200):
        fixed = sum(l[1] for l in self.structure if isinstance(l, tuple))
        return np.linspace(0.0, fixed + self.width, nbins + 1)

    def concentration(self, symbol, edges=None, nbins=200):
        """total concentration of one element over all implant steps: (bin centres A, cm^-3, error)"""
        edges = self.edges(nbins) if edges is None else np.asarray(edges, dtype=float)
        c = np.zeros(len(edges) - 1)
        v = np.zeros(len(edges) - 1)
        for comp in self.components:
            if comp.symbol == symbol:
                a, e = comp.concentration(edges)
                c += a
                v += e ** 2
        return 0.5 * (edges[1:] + edges[:-1]), c, np.sqrt(v)

    def vacancies(self):
        d, c, v = None, 0.0, 0.0
        for comp in self.components:
            d, a, e = comp.vacancies()
            c = c + a
            v = v + e ** 2
        return d, c, np.sqrt(v)

    def write_csv(self, path, nbins=200):
        edges = self.edges(nbins)
        cols, head = [0.5 * (edges[1:] + edges[:-1])], ['depth_A']
        for s in self.species():
            _, c, e = self.concentration(s, edges)
            cols += [c, e]
            head += ['%s_cm-3' % s, '%s_stderr' % s]
        with open(path, 'w', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(head)
            for r in np.array(cols).T:
                w.writerow(['%.6g' % q for q in r])


def run(structure, implants, n_ions=20000, calc=1, width=None, threads=None, seed=(0, 0), chunk=64, progress=None):
    """structure: layers from the surface down, 'Si' or ('SiO2', thickness A);
    the last one is the substrate (thickness `width`, or sized by a pilot run
    so that all ions of every step stop inside it).  A screen oxide is just a
    first layer.  implants: one Implant or a list (a sequence).
    progress: None, or a function called as progress(stage, k, m, symbol) before each
    pilot run ('pilot') and each run of a species ('species'), k = 1 .. m (Phase 7d; no physics)."""
    if isinstance(implants, Implant):
        implants = [implants]
    plan = []
    for imp in implants:
        for sym, (atoms, kev) in molecule_energies(imp.species, imp.energy_kev).items():
            plan.append((imp, sym, atoms, kev))
    fixed = sum(l[1] for l in structure if isinstance(l, tuple))
    if width is None:
        deep = 0.0
        for k, (imp, sym, atoms, kev) in enumerate(plan):
            if progress is not None:
                progress('pilot', k + 1, len(plan), sym)
            ti = cases.trim_input(sym, kev, structure, 1, imp.tilt, 1.0e7)
            p = engine.simulate(ti, n_ions=2000, chunk=chunk, twist=imp.twist, divergence=imp.divergence)
            xs = p.FIN[p.FIN[:, 4] == 0][:, 0]
            deep = max(deep, float(xs.max()) if len(xs) else fixed + 100.0)
        width = cases.nice_width(max(1.5 * deep - fixed, 50.0))
    comps = []
    for k, (imp, sym, atoms, kev) in enumerate(plan):
        if progress is not None:
            progress('species', k + 1, len(plan), sym)
        ti = cases.trim_input(sym, kev, structure, calc, imp.tilt, width)
        s = (int(seed[0]) + 7919 * k if seed[0] else 16381 + 7919 * k, int(seed[1]) if seed[1] else 12345)
        r = engine.simulate(ti, n_ions=n_ions, threads=threads, chunk=chunk, seed=s,
                            twist=imp.twist, divergence=imp.divergence)
        comps.append(Component(sym, atoms, kev, imp, r))
    return ImplantResult(structure, implants, comps, width)


def moment_table(structure, species, energies_kev, tilts=(0.0,), n_ions=20000, path=None, **kw):
    """Rp, straggling, skewness, kurtosis, lateral sigma vs energy and tilt (single-atom species)"""
    rows = []
    for t in tilts:
        for e in energies_kev:
            res = run(structure, Implant(species, e, 1.0, tilt=t), n_ions=n_ions, **kw)
            m = res.components[0].moments()
            rows.append((e, t, m))
    if path:
        keys = ['Rp_A', 'sigma_A', 'skewness', 'kurtosis', 'sigma_y_A', 'sigma_z_A', 'stopped_fraction']
        with open(path, 'w', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['energy_keV', 'tilt_deg'] + [k + s for k in keys for s in ('', '_stderr')])
            for e, t, m in rows:
                w.writerow([e, t] + ['%.6g' % q for k in keys for q in m[k]])
    return rows
