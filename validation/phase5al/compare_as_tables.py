"""Phase 5al: the eight readings of the TU Wien arsenic stopping table (and srim) against the low-dose As 50 keV [001]
curves of Posselt et al. 2005, damage off, as fixed in validation/phase5al/METRIC.md.  Runs cached in runs/ (not in git).
usage: python validation/phase5al/compare_as_tables.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); DATA = os.path.join(root, 'data', 'posselt2005')
N_SI = 8.0 / C.A_SI ** 3 * 1e24; DEPTH = 12000; BIN = 100.0; NG = 20; TOL = 0.10; ZS = (3000.0, 4000.0, 4500.0)
CURVES = {'As 8.1e10': ('fig1c_As50_8.1e10', 8.1e10, (4.5, 4.25, 4.0), 102400), 'As 1.2e12': ('fig1c_As50_1.2e12', 1.2e12, (4.5, 4.25, 4.0, 3.75, 3.5), 102400)}
PART2 = {'As 1.2e13': ('fig1c_As50_1.2e13', 1.2e13, (4.5, 4.25, 4.0, 3.75, 3.5), 102400), 'As 7.6e13': ('fig2a_As50_7.6e13', 7.6e13, (4.5, 4.25, 4.0, 3.75, 3.5), 409600),
         'As 1.3e14': ('fig2a_As50_1.3e14', 1.3e14, (4.5, 4.25, 4.0, 3.75, 3.5), 409600)}
CAND = M.variants('As')
logf = open(os.path.join(here, 'compare_as_tables.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(stem, flu, n, cand, ox, dmg):
    f = os.path.join(RUNS, '%s__%s__%s__ox%g__n%d.npz' % (stem, cand, dmg, ox, n))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(CAND[cand]); kw.update({'none': dict(damage=False), 'REF': {}, 'W': dict(rho_dechannel=2 * N_SI)}[dmg]); t = time.time()
    r = C.implant_si('As', 50, flu, tilt=0.0, twist=0.0, n_ions=n, depth=DEPTH, oxide=ox, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s %s %s ox%g: %.0f s' % (stem, cand, dmg, ox, time.time() - t), flush=True)
    return x, grp


def analyse(x, grp, n, flu, offs, sx, sy):
    edges = np.arange(0.0, DEPTH + 500 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:]); levels = [np.log10(flu) + o for o in offs]
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * flu / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0]) for L in levels] + [np.count_nonzero(np.abs(xx - z) <= 100) * flu / (nn * 200e-8) for z in ZS])
    full = one(x, n); jk = np.array([one(x[grp != g], n * (NG - 1) / NG) for g in range(NG)]); err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0)); k = len(offs)
    sc = np.array([10 ** sy[np.abs(sx - z) <= 100].mean() for z in ZS])
    return full[:k], err[:k], [int(np.count_nonzero(x >= q)) if np.isfinite(q) else 0 for q in full[:k]], full[k:] / sc


def sims(stem, flu, offs):
    d = np.loadtxt(os.path.join(DATA, stem + '_sims.csv'), delimiter=',', skiprows=2); sx = d[:, 0] * 10.0; sy = d[:, 1]
    return sx, sy, np.array([M.deepest_crossing(sx, sy - np.log10(flu), o)[0] for o in offs])


res = {}; fit = {}
log('Phase 5al: As 50 keV [001], damage off, 102,400 ions; depth at fixed C / fluence against SIMS (Posselt et al. 2005); FITS = every level within 10 %')
for row, ox in (('oxide 5 A (nominal)', 5.0), ('oxide 0', 0.0), ('oxide 15 A', 15.0)):
    for name, (stem, flu, offs, n) in CURVES.items():
        sx, sy, sd = sims(stem, flu, offs)
        log(''); log('=== %s | %s: C / fluence 10^(%s); SIMS %s A' % (row, name, ', '.join('%.2f' % o for o in offs), ' '.join('%.0f' % q for q in sd)))
        for cand in CAND:
            x, grp = run(stem, flu, n, cand, ox, 'none'); d, e, nb, cr = analyse(x, grp, n, flu, offs, sx, sy); rel = d / sd - 1
            ok = bool(np.all(np.isfinite(d)) and min(nb) >= 20 and np.all(np.abs(rel) <= TOL)); fit[(row, name, cand)] = ok
            res['%s|%s|%s' % (row, name, cand)] = dict(depth=d.tolist(), err=e.tolist(), rel=rel.tolist(), ions=nb, fits=ok, conc_ratio=cr.tolist())
            log('   %-9s ' % cand + ' | '.join(('%+.1f +- %.1f %%' % (100 * r, 100 * b / q)) if np.isfinite(a) else 'not crossed' for a, b, r, q in zip(d, e, rel, sd))
                + '   || C / SIMS at 300, 400, 450 nm: ' + ' '.join('%.2f' % v for v in cr) + ('   FITS' if ok else ''))
log(''); log('=== fits per candidate (8.1e10, 1.2e12) in the rows 5 A / 0 / 15 A')
passed = []
for cand in CAND:
    s = ['%s%s' % tuple('Y' if fit[(row, name, cand)] else 'n' for name in CURVES) for row in ('oxide 5 A (nominal)', 'oxide 0', 'oxide 15 A')]
    p = all(fit[('oxide 5 A (nominal)', name, cand)] for name in CURVES); passed += [cand] if p else []
    log('   %-9s %s / %s / %s%s' % (cand, s[0], s[1], s[2], '   PASSES' if p else ''))
log('PART 1 RESULT: %s' % ('passes: ' + ', '.join(passed) if passed else 'no candidate passes'))
for cand in passed:
    log(''); log('=== Part 2: %s with dose effect (oxide 5 A)' % cand)
    for name, (stem, flu, offs, n) in PART2.items():
        sx, sy, sd = sims(stem, flu, offs)
        log('%s: SIMS %s A' % (name, ' '.join('%.0f' % q for q in sd)))
        for dmg in ('REF', 'W'):
            x, grp = run(stem, flu, n, cand, 5.0, dmg); d, e, nb, cr = analyse(x, grp, n, flu, offs, sx, sy); rel = d / sd - 1
            res['part2|%s|%s|%s' % (name, cand, dmg)] = dict(depth=d.tolist(), err=e.tolist(), rel=rel.tolist(), ions=nb, conc_ratio=cr.tolist())
            log('   %-4s ' % dmg + ' | '.join('%+.1f +- %.1f %%' % (100 * r, 100 * b / q) for b, r, q in zip(e, rel, sd)) + '   || C / SIMS at 300, 400, 450 nm: ' + ' '.join('%.2f' % v for v in cr)
                + ('   within 10 % at every level' if np.all(np.abs(rel) <= TOL) else ''))
json.dump(res, open(os.path.join(here, 'compare_as_tables.json'), 'w', newline='\n'), indent=1, default=float)
