"""Phase 5bi: Phases 5ac ((111), boron) and 5ah ((110), phosphorus) again with the real wafer option, against the logged
emulation results, as fixed in validation/phase5bi/METRIC.md.  Runs cached in runs/.
usage: python validation/phase5bi/rerun_wafers.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); V = os.path.join(here, '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(V, 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NSUB = 8; TOL = 0.10; N_SI = 8.0 / C.A_SI ** 3 * 1e24; R2 = 1 / np.sqrt(2.0)
logf = open(os.path.join(here, 'rerun_wafers.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def cached(name, fn):
    f = os.path.join(RUNS, name + '.npy')
    if not os.path.exists(f):
        t = time.time(); r = fn(); np.save(f, r.FIN[r.FIN[:, 4] == 0, 0]); print('   run %s: %.0f s' % (name, time.time() - t), flush=True)
    return np.load(f)


def levels(x, norm, binw, lv, xmax):
    """depth (A) at which norm x histogram falls through each level (deepest crossing); honest error from 8 subsets"""
    edges = np.arange(0.0, xmax + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, n):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * norm / (n * binw * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in lv])
    full = one(x, IONS); sub = np.array([one(x[k::NSUB], IONS / NSUB) for k in range(NSUB)])
    nb = np.array([np.count_nonzero(x >= q) if np.isfinite(q) else 0 for q in full])
    return full, np.where(np.isfinite(sub).all(0), sub.std(0, ddof=1) / np.sqrt(NSUB), np.nan), nb


changed = []; res = {}
# ------------------------------------------------------------------ Phase 5ac
old = json.load(open(os.path.join(V, 'phase5ac', 'compare_111.json'))); meta = json.load(open(os.path.join(root, 'data', 'hobler1990', 'digitise_fig5.json')))
DEPTH = {17: 12000, 45: 22000, 100: 34000, 150: 45000}
CAND = {'srim': {}, 'K1': dict(preset='boron_imsil'), 'H91': dict(stopping='hobler', hobler_table='hobler1991')}
log("Phase 5bi, part 1 (Phase 5ac): boron along [111], 1e13, no damage, wafer='111' at normal incidence; %d ions" % IONS)
log('   depth (A) where concentration / dose = 1e4 and 1e3 cm^-1: deviation from the SIMS edge THEN (emulation) -> NOW (+- honest error)')
for row, ox in (('oxide 20 A (nominal)', 20.0), ('oxide 10 A', 10.0)):
    log(''); log('=== ' + row)
    for kev in DEPTH:
        sd = {1e4: meta['panels'][str(kev)]['edge_1e4_um'] * 1e4, 1e3: meta['panels'][str(kev)]['edge_1e3_um'] * 1e4}
        for c, kw in CAND.items():
            x = cached('5ac_B%d_%s_ox%g' % (kev, c, ox), lambda: C.implant_si('B', kev, 1e13, tilt=0.0, twist=0.0, n_ions=IONS, depth=DEPTH[kev], oxide=ox, damage=False, wafer='111', flat=(1, -1, 0), **kw))
            d, e, nb = levels(x, 1.0, 100.0, (1e4, 1e3), DEPTH[kev] + 2000.0); cells = []; ok = True; was = old['fits']['%s|%d|%s' % (row, kev, c)]
            for L, a, b, n in zip((1e4, 1e3), d, e, nb):
                o = old.get('%s|%d|%s|%g' % (row, kev, c, L))
                if n < 20 or not np.isfinite(a):
                    cells.append('%.0e: no tail' % L); ok = False; continue
                rel = a / sd[L] - 1; ok = ok and abs(rel) <= TOL
                cells.append('%.0e: %s -> %+.1f +- %.1f %%' % (L, 'no tail' if o is None else '%+.1f' % (100 * o['rel']), 100 * rel, 100 * b / sd[L]))
            res['5ac|%s|%d|%s' % (row, kev, c)] = dict(depth=d.tolist(), fits_then=bool(was), fits_now=bool(ok))
            if bool(was) != bool(ok):
                changed.append('5ac %s, %d keV, %s: %s -> %s' % (row, kev, c, 'fits' if was else 'no fit', 'fits' if ok else 'no fit'))
            log('   B %3d keV %-5s %s   %s -> %s' % (kev, c, ' | '.join(cells), 'fits' if was else 'no fit', 'fits' if ok else 'no fit'))

# ------------------------------------------------------------------ Phase 5ah
old = json.load(open(os.path.join(V, 'phase5ah', 'compare_bef.json'))); DATA = os.path.join(root, 'data', 'herzog1995'); N110 = np.array([1, 1, 0]) * R2
def unit(v):
    v = np.array(v, float); return v / np.linalg.norm(v)
PAN = {'b': (1.2e13, 38.0, (1e18, 3e17, 1e17), {'nominal': unit([1, -1, 0]), 'alternative': unit([1, -1, -1])}),
       'e': (1.5e13, 10.0, (1e18, 3e17, 1e17), {'nominal': unit([1, -1, 2]), 'alternative': unit([0, 0, 1])}),
       'f': (1.3e13, 30.0, (3e17, 1e17, 3e16), {'nominal': unit([1, -1, 2]), 'alternative': unit([0, 0, 1])})}
P1 = dict(stopping='hobler', hobler_table='imsil')
MODELS = {'P1 REF': dict(P1), 'P1 W': dict(P1, rho_dechannel=2 * N_SI), 'P1 no damage': dict(P1, damage=False), 'srim no damage': dict(damage=False)}
log(''); log("Phase 5bi, part 2 (Phase 5ah): phosphorus 25 keV, wafer='110', tilt = angle from [110] towards the direction used then; %d ions" % IONS)
log('   depth (A, along the wafer normal) at the absolute levels: deviation from SIMS THEN (emulation) -> NOW (+- honest error)')
for reading in ('nominal', 'alternative'):
    for ox in (0.0, 10.0):
        if reading == 'alternative' and ox:
            continue
        log(''); log('=== %s beam directions, oxide %g A' % (reading, ox))
        for pn, (dose, th, lv, dirs) in PAN.items():
            d0 = np.loadtxt(os.path.join(DATA, '%s_sims_lowdose.csv' % pn), delimiter=',', skiprows=2); d0 = d0[np.argsort(d0[:, 0], kind='stable')]
            sd = np.array([M.deepest_crossing(d0[:, 0] * 1e4, d0[:, 1], np.log10(L))[0] for L in lv]); flat = np.cross(N110, dirs[reading])
            for m, kw in MODELS.items():
                if reading == 'alternative' and m not in ('P1 REF', 'P1 no damage'):
                    continue
                x = cached('5ah_%s_%s_%s_ox%g' % (pn, reading, m.replace(' ', '_'), ox), lambda: C.implant_si('P', 25, dose, tilt=th, twist=0.0, n_ions=IONS, depth=9000, oxide=ox, wafer='110', flat=tuple(flat), **kw))
                d, e, nb = levels(x, dose, 100.0, lv, 12000.0); rel = d / sd - 1; o = old['%s|%g|%s|%s' % (reading, ox, pn, m)]
                ok = bool(np.all(np.isfinite(d)) and nb.min() >= 20 and np.all(np.abs(rel) <= TOL))
                res['5ah|%s|%g|%s|%s' % (reading, ox, pn, m)] = dict(depth=d.tolist(), rel=rel.tolist(), fits_then=bool(o['fits']), fits_now=ok)
                if bool(o['fits']) != ok:
                    changed.append('5ah %s, oxide %g, panel %s, %s: %s -> %s' % (reading, ox, pn, m, 'fits' if o['fits'] else 'no fit', 'fits' if ok else 'no fit'))
                log('   panel %s (%2.0f deg) %-15s %s   %s -> %s' % (pn, th, m, ' | '.join('%.0e: %s -> %s' % (L, 'not crossed' if p is None or p != p else '%+.1f' % (100 * p),
                    'not crossed' if not np.isfinite(q) else '%+.1f +- %.1f %%' % (100 * q, 100 * s / t)) for L, p, q, s, t in zip(lv, o['rel'], rel, e, sd)), 'FITS' if o['fits'] else 'no fit', 'FITS' if ok else 'no fit'))
log(''); log('rows changing between fits and not fits: %d' % len(changed))
for c in changed:
    log('   ' + c)
log('-> %s' % ('the verdicts of Phases 5ac and 5ah STAND' if not changed else 'verdict rows changed: see the list'))
json.dump(res, open(os.path.join(here, 'rerun_wafers.json'), 'w', newline='\n'), indent=1, default=float)
