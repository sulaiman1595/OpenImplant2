"""Phase 5am: arsenic stopping candidates with and without the dose model against Cai's five arsenic curves at
absolute levels, as fixed in validation/phase5am/METRIC.md.  Cached runs of validation/phase5x are re-used; new
runs go to validation/phase5am/runs (not in git).
usage: python validation/phase5am/compare_cai_damage.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DATA = os.path.join(root, 'data', 'cai1999'); OLD = os.path.join(here, '..', 'phase5x', 'runs'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; BIN = 50.0; NG = 20; TOL = 0.10; N_SI = 8.0 / C.A_SI ** 3 * 1e24; LEVELS = (3e17, 1e17, 3e16)
AS = {'As 15 keV 0/0': ('fig5_sims_15keV', 15, 0, 0, 6000), 'As 50 keV 0/0': ('fig5_sims_50keV', 50, 0, 0, 12000), 'As 180 keV 0/0': ('fig5_sims_180keV', 180, 0, 0, 30000),
      'As 15 keV 8/30': ('fig6_sims_15keV', 15, 8, 30, 4000), 'As 100 keV 8/30': ('fig6_sims_100keV', 100, 8, 30, 8000)}
V = M.variants('As'); STOP = {k: V[k] for k in ('srim', 'a_keV_H', 'f_eV_W', 'f_keV_W')}
DMG = {'off': dict(damage=False), 'W': dict(rho_dechannel=2 * N_SI), 'REF': {}}
logf = open(os.path.join(here, 'compare_cai_damage.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(curve, stop, dmg):
    csv, kev, tilt, twist, depth = AS[curve]
    old = os.path.join(OLD, '%s__%s__ox16.npz' % (csv, stop if dmg == 'off' else '%s_%s' % (stop, dmg)))
    f = old if os.path.exists(old) else os.path.join(RUNS, '%s__%s__%s__ox16.npz' % (csv, stop, dmg))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(STOP[stop]); kw.update(DMG[dmg]); t = time.time()
    r = C.implant_si('As', kev, 1e13, tilt=tilt, twist=twist, n_ions=IONS, depth=depth, oxide=16.0, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s %s %s: %.0f s' % (curve, stop, dmg, time.time() - t), flush=True)
    return x, grp


def prof(x, n, depth):
    edges = np.arange(0.0, depth + 100 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * 1e13 / (n * BIN * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return c, y


def levels(x, grp, depth):
    c, y = prof(x, IONS, depth); out = []
    for L in LEVELS:
        r = M.deepest_crossing(c, y, np.log10(L))
        if r is None or np.count_nonzero(x >= r[0]) < 20:
            out.append((np.nan, np.nan)); continue
        jk = []
        for g in range(NG):
            cg, yg = prof(x[grp != g], IONS * (NG - 1) / NG, depth); q = M.deepest_crossing(cg, yg, np.log10(L)); jk.append(np.nan if q is None else q[0])
        jk = np.array(jk); out.append((r[0], float(np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk)) ** 2)))))
    return out


res = {}; fits = {}; worst = {}
log('Phase 5am: As 1e13 (Cai et al.), oxide 16 A, %d ions; depth at 3e17, 1e17, 3e16 cm^-3 against SIMS; FITS = every level the SIMS crosses within 10 %%' % IONS)
for curve, (csv, kev, tilt, twist, depth) in AS.items():
    d = np.loadtxt(os.path.join(DATA, csv + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    sd = [M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L)) for L in LEVELS]; sd = [np.nan if q is None else q[0] for q in sd]
    log(''); log('=== %s | SIMS maximum 10^%.2f | SIMS depth (A): %s' % (curve, d[:, 1].max(), ' '.join('%.0f' % q for q in sd)))
    for stop in STOP:
        for dmg in DMG:
            x, grp = run(curve, stop, dmg); lv = levels(x, grp, depth); rel = [(q / s - 1) if np.isfinite(s) else None for (q, e), s in zip(lv, sd)]
            used = [r for r in rel if r is not None]; ok = bool(used) and all(np.isfinite(r) and abs(r) <= TOL for r in used)
            fits[(stop, dmg, curve)] = ok; worst.setdefault((stop, dmg), []).append(max((abs(r) if np.isfinite(r) else np.inf) for r in used))
            res['%s|%s|%s' % (curve, stop, dmg)] = dict(depth=[q for q, e in lv], err=[e for q, e in lv], rel=rel, fits=ok)
            log('   %-8s %-4s ' % (stop, dmg) + ' | '.join('          -' if r is None else ('    no tail' if not np.isfinite(r) else '%+5.1f +- %.1f %%' % (100 * r, 100 * e / s)) for r, (q, e), s in zip(rel, lv, sd)) + ('   FITS' if ok else ''))
log(''); log('=== curves fitted (15 keV 0/0, 50 keV 0/0, 180 keV 0/0, 15 keV 8/30, 100 keV 8/30) and largest absolute deviation')
for stop in STOP:
    for dmg in DMG:
        f = [fits[(stop, dmg, c)] for c in AS]; w = max(worst[(stop, dmg)])
        log('   %-8s %-4s %s   %d of 5%s   largest deviation %s' % (stop, dmg, ' '.join('Y' if q else 'n' for q in f), sum(f), '   PASSES' if all(f) else '', 'no tail' if not np.isfinite(w) else '%.0f %%' % (100 * w)))
f = [fits[('a_keV_H', 'W', c)] for c in AS]
log('THE CHECK of Phase 5al (a_keV_H with the weak rule): %s' % ('CONFIRMED' if all(f) else 'SUPPORTED' if sum(f) >= 4 and fits[('a_keV_H', 'W', 'As 50 keV 0/0')] else 'NOT CONFIRMED'))
json.dump(res, open(os.path.join(here, 'compare_cai_damage.json'), 'w', newline='\n'), indent=1, default=float)
