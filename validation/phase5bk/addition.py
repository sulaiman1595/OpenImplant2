"""Phase 5bk, ADDITIONS AFTER THE RESULT (not in METRIC.md; no verdict changes):
A1  the four 1e14 curves with 819,200 ions (levels that had too few ions with 102,400);
A2  the damage mechanism of the paper as far as this code has it: displaced atoms as added collision partners at random
    positions (dechanneling='interstitial', Phase 5u) with the paper's numbers f_rec = 1/8, N_sat = 4e21; what happens to
    the vacated sites is not stated (vacancy_sites 'keep' and 'remove' both run); the five curves at 1e15 / 1e16;
A3  the weak rule (rho_dechannel = 2 N_Si) on the [110] and [100] curves at 1e15.
Same quantity, levels, geometry, oxide as compare_hobler95.py.       usage: python validation/phase5bk/addition.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); NSUB = 8; BIN = 50.0; DEPTH = 9000.0; N_SI = 8.0 / C.A_SI ** 3 * 1e24
W110 = dict(wafer='110', flat=(1, -1, 1))
GEO = {'fig3': dict(tilt=0.0, twist=0.0, oxide=10.0, **W110), 'fig4': dict(tilt=0.0, twist=0.0, oxide=15.0),
       'fig5': dict(tilt=10.0, twist=0.0, oxide=10.0, **W110), 'fig6': dict(tilt=30.0, twist=0.0, oxide=10.0, **W110),
       'fig7': dict(tilt=0.0, twist=0.0, oxide=10.0, **W110)}
LEVELS = {('fig3', '1e14'): (1, 2, 3, 4), ('fig3', '1e15'): (2, 3, 4, 5), ('fig4', '1e14'): (1, 2, 3, 4, 5), ('fig4', '1e15'): (1, 2, 3, 4, 5),
          ('fig5', '1e14'): (2, 3, 4, 5), ('fig5', '1e15'): (3, 4, 5), ('fig6', '1e14'): (2, 3, 4, 5), ('fig6', '1e15'): (3, 4, 5), ('fig7', '1e16'): (3, 4, 5)}
SPLIT = {'fig3': 0.25, 'fig4': 0.20, 'fig5': 0.20, 'fig6': 0.20, 'fig7': 0.25}
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(fig, dose, tag, ions, kw):
    f = os.path.join(RUNS, '%s_%s_%s.npz' % (fig, dose, tag))
    if not os.path.exists(f):
        t = time.time(); g = dict(GEO[fig]); g.update(kw)
        r = C.implant_si('B', 20.0, float(dose), n_ions=ions, depth=DEPTH, preset='boron_imsil', **g)
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0], n=ions); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']


def line(fig, dose, x):
    a = np.loadtxt(os.path.join(root, 'data', 'hobler1995', '%s_%s.csv' % (fig, dose)), delimiter=',', skiprows=2)
    ks = LEVELS[(fig, dose)]; S = {k: M.deepest_crossing(a[:, 0], a[:, 1], a[:, 1].max() - 0.5 * k)[0] * 1e4 for k in ks}
    full = M.sim_levels(x, DEPTH + 2000.0, ks); sub = [M.sim_levels(x[i::NSUB], DEPTH + 2000.0, ks) for i in range(NSUB)]
    h = np.histogram(x, np.arange(0.0, DEPTH + 2000.0 + BIN, BIN))[0]; cells = []; devs = []
    for k in ks:
        v = full[k]; s = np.array([q[k] for q in sub]); e = s.std(ddof=1) / np.sqrt(NSUB) if np.isfinite(s).all() else np.nan
        if not np.isfinite(v) or h[min(len(h) - 1, int(v // BIN))] < 40:
            cells.append('%d: too few ions' % k); devs.append(np.nan); continue
        devs.append(v / S[k] - 1); cells.append('%d: %4.0f A %+5.1f +- %.1f %%' % (k, v, 100 * (v / S[k] - 1), 100 * e / S[k]))
    w = 10.0 ** a[:, 1]; m = a[:, 0] >= SPLIT[fig]; sp = float(np.trapezoid(w[m], a[m, 0]) / np.trapezoid(w, a[:, 0])); xs = x[x >= a[:, 0].min() * 1e4]
    return devs, ' | '.join(cells) + ' | share beyond %.2f um: %.3f (SIMS %.3f)' % (SPLIT[fig], float(np.mean(xs >= SPLIT[fig] * 1e4)), sp)


res = {}
log('Phase 5bk, ADDITIONS AFTER THE RESULT; boron 20 keV, preset boron_imsil; deviation from SIMS of the level depths +- honest error')
log(''); log('=== A1: the 1e14 curves with 819,200 ions (default damage numbers and rule)')
for fig in ('fig3', 'fig4', 'fig5', 'fig6'):
    d, t = line(fig, '1e14', run(fig, '1e14', 'A1', 819200, {})); res['A1|' + fig] = d; ok = np.array(d)
    log('   %s 1e14: %s   %s' % (fig, t, 'all levels within 10 %' if np.isfinite(ok).all() and (np.abs(ok) <= 0.10).all() else 'NOT all within 10 %'))
log(''); log("=== A2: displaced atoms as added collision partners at random positions (dechanneling='interstitial'), f_rec 1/8, N_sat 4e21")
for fig, dose in (('fig3', '1e15'), ('fig7', '1e16'), ('fig4', '1e15'), ('fig5', '1e15'), ('fig6', '1e15')):
    for vs in ('keep', 'remove'):
        d, t = line(fig, dose, run(fig, dose, 'A2' + vs, 409600, dict(dechanneling='interstitial', vacancy_sites=vs, f_rec=0.125, n_sat=4e21)))
        res['A2|%s|%s|%s' % (fig, dose, vs)] = d; log('   %s %s, vacated sites %-6s: %s' % (fig, dose, vs, t))
log(''); log('=== A3: weak rule (rho_dechannel = 2 N_Si), default damage numbers')
for fig in ('fig3', 'fig4'):
    d, t = line(fig, '1e15', run(fig, '1e15', 'A3', 409600, dict(rho_dechannel=2 * N_SI))); res['A3|' + fig] = d; log('   %s 1e15: %s' % (fig, t))
json.dump(res, open(os.path.join(here, 'addition.json'), 'w', newline='\n'), indent=1, default=float)
