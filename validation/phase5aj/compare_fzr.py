"""Phase 5aj: B 35 keV and As 50 keV along [001] against the SIMS curves of Posselt et al., FZR-448 (2005), as fixed in
validation/phase5aj/METRIC.md.  Runs cached in validation/phase5aj/runs (not in git).
usage: python validation/phase5aj/compare_fzr.py
"""
import json, math, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); DATA = os.path.join(root, 'data', 'posselt2005')
N_SI = 8.0 / C.A_SI ** 3 * 1e24; DEPTH = 12000; BIN = 100.0; NG = 20; TOL = 0.10
# curve: (file stem, ion, keV, fluence, log10 levels)
def per(flu, offs):
    return tuple(round(math.log10(flu) + o, 4) for o in offs)
# curve: (file stem, ion, keV, fluence, log10 levels, ions); arsenic levels are fixed values of C / fluence (10^4.5 ... 10^3.5 cm^-1)
CURVES = {'B 2.3e13': ('fig1a_B35_2.3e13', 'B', 35, 2.3e13, (17.5, 17.0, 16.5), 102400),
          'B 5.6e15': ('fig1a_B35_5.6e15', 'B', 35, 5.6e15, (20.0, 19.5, 19.0, 18.5, 18.0, 17.5, 17.0), 1638400),
          'As 8.1e10': ('fig1c_As50_8.1e10', 'As', 50, 8.1e10, per(8.1e10, (4.5, 4.25, 4.0)), 102400),
          'As 1.2e12': ('fig1c_As50_1.2e12', 'As', 50, 1.2e12, per(1.2e12, (4.5, 4.25, 4.0, 3.75, 3.5)), 102400),
          'As 1.2e13': ('fig1c_As50_1.2e13', 'As', 50, 1.2e13, per(1.2e13, (4.5, 4.25, 4.0, 3.75, 3.5)), 102400),
          'As 7.6e13': ('fig2a_As50_7.6e13', 'As', 50, 7.6e13, per(7.6e13, (4.5, 4.25, 4.0, 3.75, 3.5)), 409600),
          'As 1.3e14': ('fig2a_As50_1.3e14', 'As', 50, 1.3e14, per(1.3e14, (4.5, 4.25, 4.0, 3.75, 3.5)), 409600)}
STOP = {'B': {'srim': {}, 'preset': dict(preset='boron_imsil')}, 'As': {'srim': {}}}
DMG = {'REF': {}, 'W': dict(rho_dechannel=2 * N_SI), 'none': dict(damage=False)}
ROWS = {'oxide 5 A (nominal)': (5.0, 0.0), 'oxide 0': (0.0, 0.0), 'oxide 15 A': (15.0, 0.0), 'oxide 5 A, divergence 0.5 deg': (5.0, 0.5)}
ZS = (1000.0, 2000.0, 3000.0, 4000.0)
logf = open(os.path.join(here, 'compare_fzr.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def sims(stem):
    d = np.loadtxt(os.path.join(DATA, stem + '_sims.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    return d[:, 0] * 10.0, d[:, 1]


def run(name, stop, dmg, ox, div):
    stem, ion, kev, flu, levels, IONS = CURVES[name]
    f = os.path.join(RUNS, '%s__%s__%s__ox%g__div%g__n%d.npz' % (stem, stop, dmg, ox, div, IONS))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(STOP[ion][stop]); kw.update(DMG[dmg]); t = time.time()
    r = C.implant_si(ion, kev, flu, tilt=0.0, twist=0.0, n_ions=IONS, depth=DEPTH, oxide=ox, divergence=div, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s %s %s ox%g div%g: %.0f s' % (name, stop, dmg, ox, div, time.time() - t), flush=True)
    return x, grp


def analyse(x, grp, flu, levels, sx, sy, IONS):
    edges = np.arange(0.0, DEPTH + 500 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * flu / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        d = [(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0]) for L in levels]
        r = [np.count_nonzero(np.abs(xx - z) <= 100) * flu / (nn * 200e-8) for z in ZS]
        return np.array(d + r)
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0)); n = len(levels)
    nb = [int(np.count_nonzero(x >= q)) if np.isfinite(q) else 0 for q in full[:n]]
    sc = np.array([10 ** sy[np.abs(sx - z) <= 100].mean() for z in ZS])
    return full[:n], err[:n], nb, full[n:] / sc, err[n:] / sc


res = {}
log('Phase 5aj: B 35 keV and As 50 keV along [001] (Posselt et al., FZR-448); depth of each level against SIMS; FITS = every level within 10 %')
for name, (stem, ion, kev, flu, levels, IONS) in CURVES.items():
    sx, sy = sims(stem); sd = np.array([M.deepest_crossing(sx, sy, L)[0] for L in levels])
    log('')
    log('=== %s keV %d, fluence %.1e, %d ions: levels 10^(%s); SIMS %s A' % (name, kev, flu, IONS, ', '.join('%.2f' % L for L in levels), ' '.join('%.0f' % q for q in sd)))
    dmgs = ['REF'] + (['W'] if flu >= 1e13 else []) + (['none'] if flu <= 2.3e13 else [])
    for row, (ox, div) in ROWS.items():
        log('--- %s' % row)
        for stop in STOP[ion]:
            for dmg in dmgs:
                if row != 'oxide 5 A (nominal)' and dmg == 'none':
                    continue
                x, grp = run(name, stop, dmg, ox, div); d, e, nb, cr, ce = analyse(x, grp, flu, levels, sx, sy, IONS); rel = d / sd - 1
                ok = bool(np.all(np.isfinite(d)) and min(nb) >= 20 and np.all(np.abs(rel) <= TOL))
                res['%s|%s|%s|%s' % (name, row, stop, dmg)] = dict(depth=d.tolist(), err=e.tolist(), rel=rel.tolist(), ions=nb, fits=ok, conc_ratio=cr.tolist(), conc_err=ce.tolist())
                log('   %-6s %-4s ' % (stop, dmg) + ' | '.join(('%+.1f +- %.1f %% (%d)' % (100 * r, 100 * b / q, n)) if np.isfinite(a) else 'not crossed' for a, b, r, q, n in zip(d, e, rel, sd, nb)) + ('   FITS' if ok else ''))
                log('               concentration / SIMS at 100, 200, 300, 400 nm: ' + ' | '.join('%.2f +- %.2f' % (a, b) for a, b in zip(cr, ce)))
json.dump(res, open(os.path.join(here, 'compare_fzr.json'), 'w', newline='\n'), indent=1, default=float)
