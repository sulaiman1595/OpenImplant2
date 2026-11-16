"""Phase 5am, ADDITION after the result was seen: Cai's three on-axis arsenic curves with a 5 A oxide (the value assumed
for Posselt's samples) instead of the 16 A the paper states for its simulations; srim and a_keV_H; damage off and weak rule.
usage: python validation/phase5am/addition.py
"""
import os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'compare_cai_damage.py'), encoding='utf-8').read()
g = {'__file__': os.path.join(here, 'compare_cai_damage.py'), '__name__': 'addition'}
exec(compile(src[:src.index("res = {}; fits = {}; worst = {}")].replace("'compare_cai_damage.log'", "'addition.log'"), 'compare_cai_damage.py', 'exec'), g)
log, AS, STOP, DMG, levels, M, C, LEVELS, DATA, RUNS, IONS, NG = (g[k] for k in ('log', 'AS', 'STOP', 'DMG', 'levels', 'M', 'C', 'LEVELS', 'DATA', 'RUNS', 'IONS', 'NG'))
log('Phase 5am addition: Cai on-axis arsenic, 1e13, oxide 5 A; depth at 3e17, 1e17, 3e16 cm^-3 against SIMS')
for curve in ('As 15 keV 0/0', 'As 50 keV 0/0', 'As 180 keV 0/0'):
    csv, kev, tilt, twist, depth = AS[curve]
    d = np.loadtxt(os.path.join(DATA, csv + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    sd = [M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L)) for L in LEVELS]; sd = [np.nan if q is None else q[0] for q in sd]
    log(''); log('=== %s | SIMS depth (A): %s' % (curve, ' '.join('%.0f' % q for q in sd)))
    for stop in ('srim', 'a_keV_H'):
        for dmg in ('off', 'W'):
            f = os.path.join(RUNS, '%s__%s__%s__ox5.npz' % (csv, stop, dmg))
            if os.path.exists(f):
                z = np.load(f); x, grp = z['x'], z['grp']
            else:
                kw = dict(STOP[stop]); kw.update(DMG[dmg]); r = C.implant_si('As', kev, 1e13, tilt=0, twist=0, n_ions=IONS, depth=depth, oxide=5.0, **kw)
                ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
            lv = levels(x, grp, depth)
            log('   %-8s %-4s ' % (stop, dmg) + ' | '.join('          -' if not np.isfinite(s) else ('    no tail' if not np.isfinite(q) else '%+5.1f +- %.1f %%' % (100 * (q / s - 1), 100 * e / s)) for (q, e), s in zip(lv, sd)))
