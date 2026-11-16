"""Phase 5ah: P 25 keV into (110) wafers off the [110] axis (Herzog et al. 1995, panels b, e, f, lowest dose),
as fixed in validation/phase5ah/METRIC.md.  Runs cached in validation/phase5ah/runs (not in git).
usage: python validation/phase5ah/compare_bef.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
DATA = os.path.join(root, 'data', 'herzog1995'); N_SI = 8.0 / C.A_SI ** 3 * 1e24
IONS = 102400; DEPTH = 9000; BIN = 100.0; NG = 20; TOL = 0.10
R2 = 1 / np.sqrt(2.0); YS = np.array([0, R2, -R2]); ZS = np.array([0, R2, R2]); N110 = np.array([1, 1, 0]) * R2
def unit(v):
    v = np.array(v, float); return v / np.linalg.norm(v)
# panel: dose, angle from [110], levels, {reading: in-plane direction of the tilt}
PAN = {'b': (1.2e13, 38.0, (1e18, 3e17, 1e17), {'nominal': unit([1, -1, 0]), 'alternative': unit([1, -1, -1])}),
       'e': (1.5e13, 10.0, (1e18, 3e17, 1e17), {'nominal': unit([1, -1, 2]), 'alternative': unit([0, 0, 1])}),
       'f': (1.3e13, 30.0, (3e17, 1e17, 3e16), {'nominal': unit([1, -1, 2]), 'alternative': unit([0, 0, 1])})}
P1 = dict(stopping='hobler', hobler_table='imsil')
MODELS = {'P1 REF': dict(P1), 'P1 W': dict(P1, rho_dechannel=2 * N_SI), 'P1 no damage': dict(P1, damage=False), 'srim no damage': dict(damage=False)}
logf = open(os.path.join(here, 'compare_bef.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def angles(dv):
    return float(np.degrees(np.arccos(dv[0]))), float(np.degrees(np.arctan2(dv @ ZS, dv @ YS)))


def sims(panel, levels):
    d = np.loadtxt(os.path.join(DATA, '%s_sims_lowdose.csv' % panel), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    return [M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L))[0] for L in levels]


def run(key, dose, tilt, twist, theta_w, ox, model):
    f = os.path.join(RUNS, '%s__%s__ox%g.npz' % (key, model.replace(' ', '_'), ox))
    if os.path.exists(f):
        z = np.load(f); return z['d'], z['grp']
    r = C.implant_si('P', 25, dose, tilt=tilt, twist=twist, n_ions=IONS, depth=DEPTH, oxide=ox * np.cos(np.radians(tilt)) / np.cos(np.radians(theta_w)), **MODELS[model])
    ok = r.FIN[:, 4] == 0; F = r.FIN[ok]
    d = F[:, 0] * R2 + (F[:, 1] * R2 + F[:, 2] * R2) * R2            # projection on [110]: the wafer normal is tilt 45 / twist 45 in this frame
    grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, d=d, grp=grp)
    return d, grp


def depths(x, grp, dose, levels):
    edges = np.arange(0.0, 12000.0, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * dose / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return [(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in levels]
    full = np.array(one(x, IONS)); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0)), [int(np.count_nonzero(x >= q)) if np.isfinite(q) else 0 for q in full]


res = {}
log('Phase 5ah: P 25 keV, (110) wafer emulated, %d ions; depth (A, normal to (110)) at absolute levels; FITS = every level within 10 %%' % IONS)
for reading in ('nominal', 'alternative'):
    for ox in (0.0, 10.0):
        if reading == 'alternative' and ox:
            continue
        log('')
        log('=== %s beam directions, oxide %g A' % (reading, ox))
        fitc = {m: [] for m in MODELS}
        for pn, (dose, th, levels, dirs) in PAN.items():
            dv = np.cos(np.radians(th)) * N110 + np.sin(np.radians(th)) * dirs[reading]; tilt, twist = angles(dv); sd = sims(pn, levels)
            log('panel %s: direction (%.3f, %.3f, %.3f), this code: tilt %.3f / twist %.3f | levels %s | SIMS %s A'
                % (pn, dv[0], dv[1], dv[2], tilt, twist, ' '.join('%.0e' % L for L in levels), ' '.join('%.0f' % q for q in sd)))
            for m in MODELS:
                if reading == 'alternative' and m not in ('P1 REF', 'P1 no damage'):
                    continue
                d, e, nb = depths(*run('%s_%s' % (pn, reading), dose, tilt, twist, th, ox, m), dose, levels)
                rel = d / np.array(sd) - 1; ok = bool(np.all(np.isfinite(d)) and min(nb) >= 20 and np.all(np.abs(rel) <= TOL)); fitc[m].append(ok)
                res['%s|%g|%s|%s' % (reading, ox, pn, m)] = dict(depth=d.tolist(), err=e.tolist(), rel=rel.tolist(), ions=nb, fits=ok)
                log('   %-15s ' % m + ' | '.join(('%.0f +- %.0f (%+.1f +- %.1f %%; %d)' % (a, b, 100 * r, 100 * b / s, n)) if np.isfinite(a) else 'not crossed' for a, b, r, s, n in zip(d, e, rel, sd, nb)) + ('   FITS' if ok else ''))
        for m in MODELS:
            if fitc[m]:
                log('%-15s panels b e f: %s' % (m, ' '.join('Y' if q else 'n' for q in fitc[m])))

log('')
log('=== side check of Phase 5n: panel a (tilt 7, 1.3e13), P1 REF, oxide 0, twist 0 (as Phase 5n) against twist 45')
da = np.loadtxt(os.path.join(DATA, 'a_sims_lowdose.csv'), delimiter=',', skiprows=2); da = da[np.argsort(da[:, 0], kind='stable')]
la = (3e17, 1e17, 3e16); sa = [M.deepest_crossing(da[:, 0] * 1e4, da[:, 1], np.log10(L))[0] for L in la]
for tw in (0.0, 45.0):
    f = os.path.join(RUNS, 'a_twist%g.npz' % tw)
    if os.path.exists(f):
        z = np.load(f); x, grp = z['d'], z['grp']
    else:
        r = C.implant_si('P', 25, 1.3e13, tilt=7.0, twist=tw, n_ions=IONS, depth=DEPTH, **P1); ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
        np.savez_compressed(f, d=x, grp=grp)
    d, e, nb = depths(x, grp, 1.3e13, la)
    log('   twist %2g: ' % tw + ' | '.join('%.0e: %.0f +- %.0f (%+.1f %%)' % (L, a, b, 100 * (a / s - 1)) for L, a, b, s in zip(la, d, e, sa)))
json.dump(res, open(os.path.join(here, 'compare_bef.json'), 'w', newline='\n'), indent=1, default=float)
