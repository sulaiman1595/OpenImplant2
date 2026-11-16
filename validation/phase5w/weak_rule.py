"""Phase 5w, addition beyond METRIC.md (made after the result was seen): REF and I2 differ in the rule AND in
f_rec / N_sat.  W = the old rule with rho_dechannel = 2 N_Si and REF's numbers (f_rec 1.0, N_sat 2e22), on the
two on-axis RT curves, oxide 15 A, both stoppings: shows what the strength of the rule alone does at 140 keV.
usage: python validation/phase5w/weak_rule.py
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DATA = os.path.join(root, 'data', 'posselt2003'); RUNS = os.path.join(here, 'runs')
IONS = 409600; DEPTH = 20000; BIN = 200.0; NG = 20; N_SI = 8.0 / C.A_SI ** 3 * 1e24
META = json.load(open(os.path.join(DATA, 'digitise.json')))['curves']
LEVELS = {'fig1a_0deg_RT': (3e17, 1e17, 3e16), 'fig2a_0deg_RT': (1e19, 3e18, 1e18, 3e17, 1e17)}
STOP = {'srim': {}, 'imsil': dict(stopping='hobler', hobler_table='imsil')}
logf = open(os.path.join(here, 'weak_rule.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def depths(x, n, dose, levels):
    edges = np.arange(0.0, DEPTH + 400 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * dose / (n * BIN * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return [(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in levels]


log('W = old rule, rho_dechannel = 2 N_Si, f_rec 1.0, N_sat 2e22; oxide 15 A; depth error per level against SIMS (REF and I2: compare_posselt.log)')
for curve, levels in LEVELS.items():
    m = META[curve]; d = np.loadtxt(os.path.join(DATA, curve + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    sd = [M.deepest_crossing(d[:, 0] * 10.0, d[:, 1], np.log10(L))[0] for L in levels]
    for stop, kw in STOP.items():
        f = os.path.join(RUNS, '%s__%s__W__ox15__b400.npz' % (curve, stop))
        if os.path.exists(f):
            z = np.load(f); x, grp = z['x'], z['grp']
        else:
            r = C.implant_si('P', 140, m['dose'], tilt=m['tilt'], twist=m['twist'], n_ions=IONS, depth=DEPTH, oxide=15.0, temperature=300.0, rho_dechannel=2 * N_SI, **kw)
            ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
        full = np.array(depths(x, IONS, m['dose'], levels)); jk = np.array([depths(x[grp != g], IONS * (NG - 1) / NG, m['dose'], levels) for g in range(NG)])
        err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0)); nbey = [int(np.count_nonzero(x >= q)) if np.isfinite(q) else 0 for q in full]
        log('%-14s %-5s W: ' % (curve, stop) + ' | '.join(('%.0e: %.0f +- %.0f (%+.1f %%)' % (L, q, e, 100 * (q / s - 1))) if n >= 20 else ('%.0e: tail missing (%d ions)' % (L, n))
                                                         for L, q, e, s, n in zip(levels, full, err, sd, nbey)))
