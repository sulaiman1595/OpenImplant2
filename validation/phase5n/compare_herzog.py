"""Phase 5n: phosphorus 25 keV against the lowest-dose SIMS curves of Herzog et al. (ESSDERC 95, Fig. 1),
as fixed in validation/phase5n/METRIC.md.  Runs cached in validation/phase5n/runs (not in git).
usage: python validation/phase5n/compare_herzog.py [ions]
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
ions = int(sys.argv[1]) if len(sys.argv) > 1 else 51200
DATA = os.path.join(root, 'data', 'herzog1995'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
TOL = 0.10; BIN = 100.0; NG = 20; C45 = np.cos(np.pi / 4)
# panel: (role, tilt, twist, dose, levels, crystal depth A, along-beam factor)
PANELS = {'c': ('decision', 0.0, 0.0, 1.5e13, (3e17, 1e17), 8000, 1.0),
          'a': ('veto', 7.0, 0.0, 1.3e13, (3e17, 1e17, 3e16), 8000, 1.0),
          'd': ('diagnostic', 45.0, 45.0, 1.2e13, (1e17, 3e16), 12000, C45)}
CAND = {'srim': {}, 'P1_imsil': dict(stopping='hobler', hobler_table='imsil'),
        'P2_imsil_srim': dict(stopping='hobler_srim', hobler_table='imsil')}
# row: (oxide A, divergence deg, damage)
ROWS = {'ox0': (0.0, 0.0, True), 'ox10': (10.0, 0.0, True), 'ox20': (20.0, 0.0, True), 'ox10_div0.5': (10.0, 0.5, True),
        'ox10_nodamage': (10.0, 0.0, False)}
RULE_ROWS = ('ox0', 'ox10', 'ox20', 'ox10_div0.5')
logf = open(os.path.join(here, 'compare_herzog.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def sims_levels(panel, levels):
    d = np.loadtxt(os.path.join(DATA, '%s_sims_lowdose.csv' % panel), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    out = {}
    for L in levels:
        r = M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L))
        if r is not None:
            out[L] = r[0]
    return out


def run(panel, cand, row):
    role, tilt, twist, dose, levels, depth, fac = PANELS[panel]; ox, div, dmg = ROWS[row]
    f = os.path.join(RUNS, '%s_%s_%s.npz' % (panel, cand, row))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], int(z['n'])
    t = time.time()
    r = implant_si('P', 25, dose, tilt=tilt, twist=twist, n_ions=ions, depth=depth, oxide=ox * fac, damage=dmg, divergence=div, **CAND[cand])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0] / fac; grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, x=x, grp=grp, n=len(r.FIN)); log('   run %s %-14s %-14s %.0f s' % (panel, cand, row, time.time() - t))
    return x, grp, len(r.FIN)


def level_depths(x, n, dose, depth, levels):
    edges = np.arange(0.0, depth + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    conc = np.histogram(x, edges)[0] * dose / (n * BIN * 1e-8)
    with np.errstate(divide='ignore'):
        y = np.log10(conc)
    y[~np.isfinite(y)] = -30.0
    out = {}
    for L in levels:
        r = M.deepest_crossing(c, y, np.log10(L)); out[L] = np.nan if r is None else r[0]
    return out


def sim(panel, cand, row):
    role, tilt, twist, dose, levels, depth, fac = PANELS[panel]
    x, grp, n = run(panel, cand, row); dmax = depth / fac
    full = level_depths(x, n, dose, dmax, levels); jk = {L: [] for L in levels}
    for g in range(NG):
        s = level_depths(x[grp != g], n * (NG - 1) / NG, dose, dmax, levels)
        for L in levels:
            jk[L].append(s[L])
    out = {}
    for L in levels:
        v = np.array(jk[L]); err = float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2)))
        out[L] = (full[L], err, int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0)
    return out


res = {}
for row in ROWS:
    log('=== row %s (oxide %g A, divergence %g deg, damage %s)' % ((row,) + ROWS[row]))
    for panel, (role, tilt, twist, dose, levels, depth, fac) in PANELS.items():
        dl = sims_levels(panel, levels); S = {c: sim(panel, c, row) for c in CAND}
        used = [L for L in levels if L in dl and all(np.isfinite(S[c][L][0]) and S[c][L][2] >= M.MIN_IONS for c in CAND)]
        log('panel %s (%s) | levels used %s of %s | SIMS depth (A): %s' % (panel, role, ['%.0e' % L for L in used], ['%.0e' % L for L in levels],
                                                                         ' '.join('%.0f' % dl[L] for L in used)))
        for c in CAND:
            rel = [S[c][L][0] / dl[L] - 1 for L in used]; fits = bool(used) and all(abs(q) <= TOL for q in rel)
            res['%s|%s|%s' % (row, panel, c)] = dict(role=role, rel=rel, fits=fits, depth=[S[c][L][0] for L in used], err=[S[c][L][1] for L in used])
            log('   %-14s ' % c + ' '.join('%6.0f +- %-3.0f (%+5.1f %%)' % (S[c][L][0], S[c][L][1], 100 * q) for L, q in zip(used, rel)) + ('   FITS' if fits else ''))
json.dump(res, open(os.path.join(here, 'compare_herzog.json'), 'w', newline='\n'), indent=1, default=float)
log('')
log('fits per row: panel c (decision) | panel a (veto) | panel d (diagnostic, emulated <110>)')
passed = {}
for c in CAND:
    for row in ROWS:
        f = [res['%s|%s|%s' % (row, p, c)]['fits'] for p in ('c', 'a', 'd')]
        log('%-14s %-14s %s | %s | %s' % (c, row, 'Y' if f[0] else 'n', 'Y' if f[1] else 'n', 'Y' if f[2] else 'n'))
        if f[0] and f[1] and row in RULE_ROWS:
            passed.setdefault(c, []).append(row)
log('RESULT: ' + ('; '.join('%s passes in row(s) %s' % (c, r) for c, r in passed.items()) if passed else 'no candidate passes in any row'))
