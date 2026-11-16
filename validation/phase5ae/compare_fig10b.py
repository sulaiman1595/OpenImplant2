"""Phase 5ae: boron 80 keV on axis at 2e15 and 5e15 (Tian 1998, Fig. 10(b)), default against weak de-channeling rule,
as fixed in validation/phase5ae/METRIC.md.  Runs cached in validation/phase5ae/runs (not in git).
usage: python validation/phase5ae/compare_fig10b.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
DATA = os.path.join(root, 'data', 'tian1998'); N_SI = 8.0 / C.A_SI ** 3 * 1e24
IONS = 204800; DEPTH = 14000; BIN = 100.0; NG = 20; TOL = 0.10; GAP = 0.05
LEVELS = (1e19, 3e18, 1e18, 3e17, 1e17, 3e16)
CURVES = {'5e15 (upper)': ('fig10b_sims_hidose_upper', 5e15), '2e15 (lower)': ('fig10b_sims_hidose_lower', 2e15)}
DMG = {'REF': {}, 'W': dict(rho_dechannel=2 * N_SI), 'none': dict(damage=False)}
logf = open(os.path.join(here, 'compare_fig10b.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def sims(name):
    d = np.loadtxt(os.path.join(DATA, name + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    out = {}; skipped = []
    for L in LEVELS:
        r = M.deepest_crossing(d[:, 0], d[:, 1], np.log10(L))
        if r is None:
            continue
        gap = d[r[1] + 1, 0] - d[r[1], 0]
        if gap > GAP:
            skipped.append('%.0e (gap %.2f um)' % (L, gap)); continue
        out[L] = r[0] * 1e4
    return out, skipped, float(np.trapezoid(10 ** d[:, 1], d[:, 0] * 1e-4))


def run(dose, dmg, ox, nb=400):
    f = os.path.join(RUNS, 'B80_%g_%s_ox%g_b%d.npz' % (dose, dmg, ox, nb))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    t = time.time()
    r = C.implant_si('B', 80, dose, tilt=0, twist=0, n_ions=IONS, depth=DEPTH, oxide=ox, n_batches=nb, preset='boron_imsil', **DMG[dmg])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run %g %s ox%g b%d: %.0f s' % (dose, dmg, ox, nb, time.time() - t))
    return x, grp


def depths(x, grp, dose, levels):
    edges = np.arange(0.0, DEPTH + 100 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * dose / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return {L: (np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in levels}
    full = one(x, IONS); jk = [one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)]; out = {}
    for L in levels:
        v = np.array([j[L] for j in jk]); out[L] = (full[L], float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2))),
                                                    int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0)
    return out


res = {}; fits = {}
log('Phase 5ae: B 80 keV, 0/0, preset stopping, %d ions, 400 dose steps; depth (A) at absolute levels; FITS = every used level within 10 %%' % IONS)
log('dose steps 400 against 800 (5e15, oxide 16 A):')
for dmg in ('REF', 'W'):
    a = depths(*run(5e15, dmg, 16.0, 400), 5e15, LEVELS); b = depths(*run(5e15, dmg, 16.0, 800), 5e15, LEVELS)
    log('   %-4s ' % dmg + '  '.join('%.0e: %.0f +- %.0f / %.0f +- %.0f (%+.1f %%)' % (L, a[L][0], a[L][1], b[L][0], b[L][1], 100 * (b[L][0] / a[L][0] - 1))
                                        for L in LEVELS if np.isfinite(a[L][0]) and np.isfinite(b[L][0]) and min(a[L][2], b[L][2]) >= 20))
for ox in (16.0, 0.0):
    log('')
    log('=== oxide %g A' % ox)
    for cname, (csv, dose) in CURVES.items():
        sd, skipped, integ = sims(csv); used = sorted(sd, reverse=True)
        log('%s | integral of the digitised curve %.2e cm^-2 | levels used %s | not used: %s | SIMS depth (A): %s'
            % (cname, integ, ' '.join('%.0e' % L for L in used), ', '.join(skipped) or '-', ' '.join('%.0f' % sd[L] for L in used)))
        for dmg in DMG:
            o = depths(*run(dose, dmg, ox), dose, used); cells = []; ok = True; rel = {}
            for L in used:
                d, e, nb = o[L]
                if not np.isfinite(d) or nb < 20:
                    cells.append('(no tail: %d)' % nb); ok = False; rel[L] = None; continue
                r = d / sd[L] - 1; rel[L] = r; ok = ok and abs(r) <= TOL
                cells.append('%5.0f +- %-3.0f (%+5.1f +- %.1f %%)' % (d, e, 100 * r, 100 * e / sd[L]))
            fits[(ox, cname, dmg)] = ok; res['%g|%s|%s' % (ox, cname, dmg)] = dict(rel=rel, fits=ok)
            log('   %-4s ' % dmg + ' | '.join(cells) + ('   FITS' if ok else ''))
log('')
for ox in (16.0, 0.0):
    for dmg in ('REF', 'W'):
        f = [fits[(ox, c, dmg)] for c in CURVES]
        log('oxide %2g A, %-3s: 5e15 %s, 2e15 %s%s' % (ox, dmg, 'Y' if f[0] else 'n', 'Y' if f[1] else 'n', '   FITS BOTH' if all(f) else ''))
res['fits'] = {'%g|%s|%s' % k: v for k, v in fits.items()}
json.dump(res, open(os.path.join(here, 'compare_fig10b.json'), 'w', newline='\n'), indent=1, default=float)
