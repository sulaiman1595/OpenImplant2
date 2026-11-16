"""Phase 5ap: the SIMS profiles of Bohmayr's dissertation (data/bohmayr1995, validation/phase5ap/digitise.py) against the
default and the presets, as fixed in validation/phase5ap/METRIC.md.  Runs cached in runs/ (not in git).
usage: python validation/phase5ap/compare_bohmayr.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); DATA = os.path.join(root, 'data', 'bohmayr1995')
IONS = 102400; NG = 20; TOL = 0.10; N_SI = 8.0 / C.A_SI ** 3 * 1e24
SET = {'B': {'default': {}, 'boron_imsil': dict(preset='boron_imsil')},
       'P': {'default': {}, 'phosphorus_imsil': dict(preset='phosphorus_imsil')},
       'As': {'default': {}, 'arsenic_weak': dict(preset='arsenic_weak'),
              'imsil+weak': dict(stopping='hobler', hobler_table='imsil', rho_dechannel=2 * N_SI, amorphous_density=2e22)}}
# name: (ion, keV, dose, tilt, twist as printed -> used, oxide A, crystal depth A, bin A, levels cm^-3, verdict?)
CURVES = {'B40': ('B', 40, 5e13, 7, 0, 100.0, 6000, 50.0, (1e18, 3e17, 1e17, 3e16, 1e16), True),
          'B280': ('B', 280, 5e13, 7, 63, 100.0, 16000, 200.0, (1e18, 3e17, 1e17, 3e16, 1e16), False),
          'P50': ('P', 50, 3e14, 7, 0, 100.0, 6000, 50.0, (1e19, 3e18, 1e18, 3e17, 1e17, 3e16), True),
          'As50': ('As', 50, 1e14, 7, 0, 100.0, 2500, 25.0, (1e19, 3e18, 1e18), True),
          'As30': ('As', 30, 1e14, 30, 0, 100.0, 1500, 25.0, (1e19, 3e18), True),
          'B5': ('B', 5, 5e13, 7, 22, 0.0, 2000, 25.0, (1e19, 3e18, 1e18, 3e17, 1e17), False),
          'B10': ('B', 10, 5e13, 7, 22, 0.0, 2500, 25.0, (3e18, 1e18, 3e17, 1e17), False)}
# rows: nominal, and the sensitivity rows of METRIC.md (twist 45 for the curves printed with 180; 15 A oxide for "0 nm")
ROWS = {'nominal': {}, 'SENSITIVITY twist 45': dict(twist=45), 'SENSITIVITY oxide 15 A': dict(oxide=15.0)}
APPLIES = {'SENSITIVITY twist 45': ('B40', 'P50', 'As50', 'As30'), 'SENSITIVITY oxide 15 A': ('B5', 'B10')}
logf = open(os.path.join(here, 'compare_bohmayr.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(name, setting, kw, twist, oxide):
    ion, kev, dose, tilt, _, _, depth, binw, lv, _ = CURVES[name]
    f = os.path.join(RUNS, '%s__%s__tw%g__ox%g.npz' % (name, setting.replace('+', '_'), twist, oxide))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    t = time.time()
    r = C.implant_si(ion, kev, dose, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=depth, oxide=oxide, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s %s twist %g oxide %g: %.0f s' % (name, setting, twist, oxide, time.time() - t), flush=True)
    return x, grp


def depths(x, grp, dose, depth, binw, lv):
    edges = np.arange(0.0, depth + 500 + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * dose / (nn * binw * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in lv])
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))
    full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    return full, err


res = {}; verdict = {}
log('Phase 5ap: SIMS profiles of Bohmayr (1995), %d ions; deviation in depth from SIMS (%%) at the fixed levels; depth from the oxide surface' % IONS)
for name, (ion, kev, dose, tilt, twist, oxide, depth, binw, lv, judged) in CURVES.items():
    d = np.loadtxt(os.path.join(DATA, name + '_sims.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    sx = d[:, 0] * 1e4
    sd = np.array([(np.nan if M.deepest_crossing(sx, d[:, 1], np.log10(L)) is None else M.deepest_crossing(sx, d[:, 1], np.log10(L))[0]) for L in lv])
    log(''); log('=== %s: %s %g keV, %.0e cm^-2, tilt %g, twist %g, oxide %g A | levels %s | SIMS %s A%s'
                 % (name, ion, kev, dose, tilt, twist, oxide, ' '.join('%.0e' % L for L in lv), ' '.join('%.0f' % q if np.isfinite(q) else '-' for q in sd), '' if judged else '   (no verdict, METRIC.md)'))
    use = np.isfinite(sd)
    for row, change in ROWS.items():
        if row != 'nominal' and name not in APPLIES[row]:
            continue
        tw = change.get('twist', twist); ox = change.get('oxide', oxide)
        if row != 'nominal':
            log('   -- %s' % row)
        for setting, kw in SET[ion].items():
            try:
                x, grp = run(name, setting, kw, tw, ox)
            except ValueError as e:
                log('   %-16s REFUSED: %s' % (setting, str(e)[:150])); res['%s|%s|%s' % (name, row, setting)] = dict(refused=str(e)); continue
            dd, ee = depths(x, grp, dose, depth, binw, lv); rel = dd / sd - 1
            ok = bool(np.all(np.isfinite(rel[use])) and np.all(np.abs(rel[use]) <= TOL))
            res['%s|%s|%s' % (name, row, setting)] = dict(depth=dd.tolist(), err=ee.tolist(), rel=rel.tolist(), fits=ok)
            if row == 'nominal' and judged:
                verdict.setdefault(setting, []).append((name, ok))
            log('   %-16s ' % setting + ' | '.join('          -' if not u else ('    no tail' if not np.isfinite(r) else '%+5.1f +- %.1f' % (100 * r, 100 * e / s)) for r, e, s, u in zip(rel, ee, sd, use))
                + ('   FITS' if ok else ''))
log(''); log('=== verdicts (nominal rows; B40 / P50 / As50, As30)')
for setting, v in verdict.items():
    log('   %-16s %s' % (setting, ', '.join('%s %s' % (n, 'fits' if ok else 'does not fit') for n, ok in v)))
log('Nothing is adopted (METRIC.md).')
json.dump(res, open(os.path.join(here, 'compare_bohmayr.json'), 'w', newline='\n'), indent=1, default=float)
