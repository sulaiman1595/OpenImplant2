"""Phase 5bb: boron concentration at a fixed depth against tilt and rotation, BF2 35 keV (1500 A) and 65 keV (2000 A), 1e13
(Gupta et al. 1992, Fig. 4; data/gupta1992/fig4_contours.csv) against model A and boron alone, as fixed in
validation/phase5bb/METRIC.md.  Runs cached in runs/.          usage: python validation/phase5bb/compare_contours.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root)
from openimplant import crystal as C, tcad
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 409600; NSUB = 8; DOSE = 1e13; HALF = 50.0; TILTS = np.arange(0.0, 10.01, 0.5); JUDGED = 20
COMMON = dict(oxide=10.0, divergence=0.25, temperature=253.0, preset='boron_imsil', n_ions=IONS, depth=5000)
SET = {'V': 'model A', 'B': 'boron alone'}
DATA = {}
for l in open(os.path.join(root, 'data', 'gupta1992', 'fig4_contours.csv')):
    q = l.strip().split(',')
    if not l.startswith('#') and q[0] != 'bf2_kev':
        DATA.setdefault((int(q[0]), int(q[1])), []).append((int(q[2]), int(q[3]), float(q[4]), float(q[5])))
logf = open(os.path.join(here, 'compare_contours.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(kev, tilt, rot, s):
    if tilt == 0.0:
        rot = 0
    f = os.path.join(RUNS, 'BF2_%d_t%.1f_r%d_%s.npz' % (kev, tilt, rot, s))
    if not os.path.exists(f):
        t = time.time()
        if s == 'V':
            r = C.implant_si('BF2', float(kev), DOSE, tilt=float(tilt), twist=float(rot), bf2_damage='bohmayr', **COMMON)
        else:
            r = C.implant_si('B', tcad.molecule_energies('BF2', float(kev))['B'][1], DOSE, tilt=float(tilt), twist=float(rot), **COMMON)
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']


def conc(x, depth):
    """log10 concentration at the depth and its honest error (in log10)"""
    one = lambda xx, n: np.count_nonzero(np.abs(xx - depth) <= HALF) * DOSE / (n * 2 * HALF * 1e-8)
    full = one(x, IONS); sub = np.array([one(x[k::NSUB], IONS / NSUB) for k in range(NSUB)])
    return np.log10(max(full, 1.0)), (sub.std(ddof=1) / np.sqrt(NSUB)) / max(full, 1.0) / np.log(10.0)


res = {}; T = {}
for (kev, depth), pts in DATA.items():
    log(''); log('=== BF2 %d keV (boron at %.2f keV), 1e13, concentration at %d A; %d ions' % (kev, tcad.molecule_energies('BF2', float(kev))['B'][1], depth, IONS))
    G = {}
    for s in SET:
        for rot in (0, 45):
            for d in (0.9 * depth, depth, 1.1 * depth):
                G[(s, rot, d)] = np.array([conc(run(kev, t, rot, s), d) for t in TILTS])
        log('   %s %-11s rotation 0 : %s' % (s, SET[s], ' '.join('%.1f:%.2e' % (t, 10 ** v) for t, v in zip(TILTS[::2], G[(s, 0, depth)][::2, 0]))))
        log('   %s %-11s rotation 45: %s' % (s, SET[s], ' '.join('%.1f:%.2e' % (t, 10 ** v) for t, v in zip(TILTS[::2], G[(s, 45, depth)][::2, 0]))))
    at = lambda s, rot, d, tilt: float(np.interp(tilt, TILTS, G[(s, rot, d)][:, 0]))
    er = lambda s, rot, d, tilt: float(np.interp(tilt, TILTS, G[(s, rot, d)][:, 1]))
    log('   point: rotation, contour (1e15), read tilt | R = sim / contour (range over the tilt uncertainty) +- error | class | simulated tilt for that concentration')
    for s in SET:
        lo = []; hi = []
        for rot, val, tilt, unc in sorted(pts, key=lambda q: (q[0], -q[1])):
            L = np.log10(val * 1e15); r = at(s, rot, depth, tilt) - L; rr = sorted((at(s, rot, depth, max(tilt - unc, 0.0)) - L, at(s, rot, depth, min(tilt + unc, 10.0)) - L))
            e = er(s, rot, depth, tilt); dv = sorted((at(s, rot, 0.9 * depth, tilt), at(s, rot, 1.1 * depth, tilt)))
            judged = val >= JUDGED
            cls = 'CONSISTENT' if abs(r) <= np.log10(1.5) else 'WITHIN THE DEPTH SCALE' if dv[0] <= L <= dv[1] else 'OUTSIDE'
            y = G[(s, rot, depth)][:, 0]; k = np.flatnonzero((y[:-1] >= L) & (y[1:] < L))
            tsim = '%.1f' % (TILTS[k[0]] + (y[k[0]] - L) / (y[k[0]] - y[k[0] + 1]) * 0.5) if len(k) else ('> 10' if y[-1] >= L else '< 0')
            res['%d|%s|%d|%d' % (kev, s, rot, val)] = dict(tilt=tilt, log10R=r, range=rr, err=e, cls=cls, judged=judged, tilt_sim=tsim)
            log('   %s rot %2d  %3d  at %.2f | R = %.2f (%.2f ... %.2f) +- %.0f %% | %s%s | %s' % (s, rot, val, tilt, 10 ** r, 10 ** rr[0], 10 ** rr[1], 100 * e * np.log(10), cls, '' if judged else ' (not judged)', tsim))
            if judged and tilt <= 2.5:
                lo.append((r, e))
            if judged and tilt >= 5.0:
                hi.append((r, e))
        t = np.mean([q[0] for q in lo]) - np.mean([q[0] for q in hi]); te = np.hypot(np.sqrt(sum(q[1] ** 2 for q in lo)) / len(lo), np.sqrt(sum(q[1] ** 2 for q in hi)) / len(hi))
        T[(kev, s)] = (t, te); n = [v['cls'] for k, v in res.items() if k.startswith('%d|%s|' % (kev, s)) and v['judged']]
        log('   %s: judged points: %d consistent, %d within the depth scale, %d outside of %d; T = %+.2f +- %.2f (factor %.2f; %d points at low tilt, %d at high tilt)'
            % (s, n.count('CONSISTENT'), n.count('WITHIN THE DEPTH SCALE'), n.count('OUTSIDE'), len(n), t, te, 10 ** t, len(lo), len(hi)))
    v = at('V', 0, depth, 0.5) - np.log10([q[1] for q in pts if q[2] == 0.0][0] * 1e15)
    log('   sensitivity (V): at tilt 0.5 instead of 0, R on axis = %.2f' % 10 ** v)
log('')
for s in SET:
    a, b = T[(35, s)][0], T[(65, s)][0]
    log('%s %s: T = %+.2f (35 keV), %+.2f (65 keV) -> %s' % ('THE VERDICT,' if s == 'V' else 'row,', SET[s], a, b,
        'the simulation exaggerates the fall of the concentration with tilt' if min(a, b) > 0.18 else 'it does not exaggerate the fall with tilt' if max(abs(a), abs(b)) <= 0.18 else 'mixed'))
res['T'] = {'%d|%s' % k: v for k, v in T.items()}
json.dump(res, open(os.path.join(here, 'compare_contours.json'), 'w', newline='\n'), indent=1, default=float)
