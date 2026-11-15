"""Phase 5r: shared definitions (validation/phase5r/METRIC.md)."""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DATA = os.path.join(root, 'data', 'herzog1995'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
TOL = 0.10; BIN = 100.0; NG = 20; DEPTH = 8000; MIN_IONS = 20
N_SI = 8.0 / C.A_SI ** 3 * 1e24
STOP = dict(stopping='hobler', hobler_table='imsil')
CAND = {'D0': {}, 'D1': dict(f_rec=0.8, n_sat=N_SI), 'D2': dict(f_rec=0.8, n_sat=N_SI, rho_dechannel=N_SI),
        'D3': dict(f_rec=0.8, n_sat=N_SI, rho_dechannel=2 * N_SI)}
# panel: (role, tilt, twist, {dose name: (dose, levels)}); reference = 1e17 level of the lowest dose
PANELS = {'c': ('decision', 0.0, 0.0, {'low': (1.5e13, (1e17,)), 'mid': (1.5e14, (3e18, 1e18, 3e17)),
                                       'high': (1.5e15, (3e19, 1e19, 3e18, 1e18, 3e17))}),
          'a': ('veto', 7.0, 0.0, {'low': (1.3e13, (1e17,)), 'mid': (1.2e14, (3e18, 1e18, 3e17, 1e17)),
                                   'high': (1.2e15, (3e19, 1e19, 3e18, 1e18, 3e17, 1e17))})}
MERGED = {('c', 'mid'): (1e18, 3e17), ('c', 'high'): (1e18, 3e17)}      # levels taken from the common tail (straight-line fit)
ROWS = {'ox0': 0.0, 'ox10': 10.0}


def sims_depths(panel, dname):
    """SIMS depth (A) of each level of the panel / dose; levels the curve does not cross are left out"""
    dose, levels = PANELS[panel][3][dname]
    d = np.loadtxt(os.path.join(DATA, '%s_sims_%sdose.csv' % (panel, dname)), delimiter=',', skiprows=2)
    d = d[np.argsort(d[:, 0], kind='stable')]
    out = {}
    mlev = MERGED.get((panel, dname), ())
    if mlev:
        m = np.loadtxt(os.path.join(DATA, '%s_sims_merged_tail.csv' % panel), delimiter=',', skiprows=2)
        k, c0 = np.polyfit(m[:, 0], m[:, 1], 1)
    for L in levels:
        if L in mlev:
            out[L] = (np.log10(L) - c0) / k * 1e4
        else:
            r = M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L))
            if r is not None:
                out[L] = r[0]
    return out


def run(panel, dname, cand, row, ions, n_batches, log=print):
    role, tilt, twist, doses = PANELS[panel]; dose = doses[dname][0]
    f = os.path.join(RUNS, '%s_%s_%s_%s_n%d_b%d.npz' % (panel, dname, cand, row, ions, n_batches))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], int(z['n'])
    t = time.time()
    kw = dict(STOP); kw.update(CAND[cand])
    r = C.implant_si('P', 25, dose, tilt=tilt, twist=twist, n_ions=ions, depth=DEPTH, oxide=ROWS[row], n_batches=n_batches, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, x=x, grp=grp, n=len(r.FIN)); log('   run %s %-4s %s %-4s b%d: %.0f s' % (panel, dname, cand, row, n_batches, time.time() - t))
    return x, grp, len(r.FIN)


def level_depths(x, n, dose, levels):
    edges = np.arange(0.0, DEPTH + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    conc = np.histogram(x, edges)[0] * dose / (n * BIN * 1e-8)
    with np.errstate(divide='ignore'):
        y = np.log10(conc)
    y[~np.isfinite(y)] = -30.0
    out = {}
    for L in levels:
        r = M.deepest_crossing(c, y, np.log10(L)); out[L] = np.nan if r is None else r[0]
    return out


def ratios(panel, dname, cand, row, ions, n_batches, log=print):
    """{level: (ratio to the own lowest-dose 1e17 depth, jackknife error, depth A, ions beyond)}"""
    doses = PANELS[panel][3]; dose, levels = doses[dname]; dlow = doses['low'][0]
    x, grp, n = run(panel, dname, cand, row, ions, n_batches, log)
    x0, grp0, n0 = run(panel, 'low', cand, row, ions, n_batches, log)
    full = level_depths(x, n, dose, levels); ref = level_depths(x0, n0, dlow, (1e17,))[1e17]
    jk = {L: [] for L in levels}
    for g in range(NG):
        s = level_depths(x[grp != g], n * (NG - 1) / NG, dose, levels)
        r0 = level_depths(x0[grp0 != g], n0 * (NG - 1) / NG, dlow, (1e17,))[1e17]
        for L in levels:
            jk[L].append(s[L] / r0)
    out = {}
    for L in levels:
        v = np.array(jk[L]); err = float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2)))
        out[L] = (full[L] / ref, err, full[L], int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0)
    return out, ref
