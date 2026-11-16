"""Phase 5be: the verdict geometry of Phase 5ax with divergence_model='cone' (half angle 0.5 deg) against the cached
Gaussian runs of Phase 5ax (standard deviation 0.25 deg), as fixed in validation/phase5be/METRIC.md.
usage: python validation/phase5be/compare_cone.py
"""
import csv, json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); OLD = os.path.join(here, '..', 'phase5ax', 'runs')
IONS = 409600; NSUB = 8; LEVELS = (17.0, 16.5, 16.0)
DATA = {}
for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'klein1990', 'crossings.csv')) if not l.startswith('#')):
    DATA.setdefault((int(r['kev']), int(r['rotation_deg']), int(r['tilt_deg'])), {})[float(r['log10_conc'])] = (10 * float(r['depth_nm']), 10 * float(r['half_width_nm']))
logf = open(os.path.join(here, 'compare_cone.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def cone(kev, rot, tilt):
    f = os.path.join(RUNS, 'B%d_t%d_r%d_ox10_cone0.5.npz' % (kev, tilt, rot))
    if not os.path.exists(f):
        t = time.time(); r = C.implant_si('B', kev, 1e13, tilt=float(tilt), twist=float(rot), n_ions=IONS, depth=5000 if kev == 15 else 8000, oxide=10.0,
                                          divergence=0.5, divergence_model='cone', preset='boron_imsil')
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']


def depths(x, kev):
    binw = 25.0 if kev == 15 else 50.0; edges = np.arange(0.0, 9000.0 + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, n):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * 1e13 / (n * binw * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0]) for L in LEVELS])
    sub = np.array([one(x[k::NSUB], IONS / NSUB) for k in range(NSUB)])
    return one(x, IONS), np.where(np.isfinite(sub).all(0), sub.std(0, ddof=1) / np.sqrt(NSUB), np.nan)


def state(key, v, h):
    out = border = False
    for L, a, b in zip(LEVELS, v, h):
        m, hw = DATA[key][L]; tol = max(0.10 * m, hw); margin = tol - abs(a - m); bd = (not np.isfinite(b)) or abs(margin) < 2 * b
        border = border or bd; out = out or (margin < 0 and not bd)
    return 'MISSED' if out else 'UNDECIDED' if border else 'FITTED'


res = {}; worst = 0.0; flips = 0; counts = {'cone': [], 'gaussian': []}
log('Phase 5be: boron 1e13, preset, oxide 10 A, %d ions: cone (half angle 0.5 deg) against Gaussian (sd 0.25 deg, Phase 5ax runs)' % IONS)
log('   per level (1e17, 10^16.5, 1e16): deviation from SIMS in % with the cone +- honest error | cone minus Gaussian in % of the depth +- error of the difference')
for kev in (15, 35):
    for rot, tilt in ((0, 0), (0, 4), (0, 9), (30, 4), (30, 9)):
        key = (kev, rot, tilt); vc, hc = depths(cone(kev, rot, tilt), kev); vg, hg = depths(np.load(os.path.join(OLD, 'B%d_t%d_r%d_ox10_div0.250.npz' % (kev, tilt, rot)))['x'], kev)
        m = np.array([DATA[key][L][0] for L in LEVELS]); d = vc / vg - 1; ed = np.hypot(hc, hg) / vg; sc, sg = state(key, vc, hc), state(key, vg, hg)
        worst = max(worst, float(np.max(np.abs(d)))); flips += {sc, sg} == {'FITTED', 'MISSED'}
        if tilt:
            counts['cone'].append(sc); counts['gaussian'].append(sg)
        res['%d|%d|%d' % key] = dict(cone=vc.tolist(), gaussian=vg.tolist(), diff=d.tolist(), state_cone=sc, state_gaussian=sg)
        log('   %2d keV %2d / %d: %s | %s | cone %s, Gaussian %s' % (kev, rot, tilt, '  '.join('%+5.1f +- %.1f' % (100 * (a / b - 1), 100 * e / b) for a, b, e in zip(vc, m, hc)),
                                                               '  '.join('%+5.2f +- %.2f' % (100 * a, 100 * b) for a, b in zip(d, ed)), sc, sg))
log(''); log('largest difference between the models: %.2f %% of the depth; curves changing between FITTED and MISSED: %d' % (100 * worst, flips))
for k, n in counts.items():
    log('   off-axis curves, %s: fitted %d, undecided %d, missed %d of 8' % (k, n.count('FITTED'), n.count('UNDECIDED'), n.count('MISSED')))
log('-> the Gaussian of equal variance %s (rule: every level under 2 %%, no curve between FITTED and MISSED)' % ('was an adequate stand-in' if worst < 0.02 and flips == 0 else 'was NOT an adequate stand-in'))
json.dump(res, open(os.path.join(here, 'compare_cone.json'), 'w', newline='\n'), indent=1, default=float)
