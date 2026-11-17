"""Phase 5bh: diagnosis of the failed check 4, as fixed in the addendum of validation/phase5bh/METRIC.md (D1, D2, D3).
Boron 45 keV, perfect crystal, preset 'boron_imsil', 4 seeds x 51,200 ions each way; positions kept.
usage: python validation/phase5bh/diagnose.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
NS = 4; IONS = 51200; KEV = 45.0; THICK = 30000.0; A = C.A_SI; R2 = 1.0 / np.sqrt(2.0)
XS = np.array([1.0, 0.0, 0.0]); YS = np.array([0.0, R2, -R2]); ZS = np.array([0.0, R2, R2])
logf = open(os.path.join(here, 'diagnose.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def cached(name, fn):
    f = os.path.join(RUNS, name + '.npy')
    if not os.path.exists(f):
        np.save(f, fn())
    return np.load(f)


def emul(seed, n, b):
    """-> rows (status, depth along n from the entry point) of the emulation on the (100) crystal"""
    bs = np.array([b @ XS, b @ YS, b @ ZS]); ns = np.array([n @ XS, n @ YS, n @ ZS])
    tilt = float(np.degrees(np.arccos(bs[0]))); twist = float(np.degrees(np.arctan2(bs[2], bs[1])))
    F = C.simulate_si('B', KEV, tilt=tilt, twist=twist, n_ions=IONS, thickness=THICK / bs[0] + 2000.0, preset='boron_imsil', seed=(seed, 0)).FIN
    disp = np.column_stack([F[:, 0] + 0.5 * A, F[:, 1], F[:, 2]]) - bs * (0.5 * A / bs[0])
    return np.column_stack([F[:, 4], disp @ ns])


def real(seed, tilt, wafer, flat, n, yw, zw):
    """-> rows (status, depth, x of the resting place in the emulated (100) frame, relative to the entry point)"""
    F = C.simulate_si('B', KEV, tilt=tilt, twist=0.0, n_ions=IONS, thickness=THICK, preset='boron_imsil', seed=(seed + 10, 0), wafer=wafer, flat=flat).FIN
    t = np.radians(tilt); b = np.cos(t) * n + np.sin(t) * yw
    # entry point: the ion starts at depth -a/2 and meets the surface after a flight of (a/2) / cos(tilt); FIN y, z are relative to the start
    r = np.outer(F[:, 0], n) + np.outer(F[:, 1], yw) + np.outer(F[:, 2], zw) - np.outer(np.full(len(F), 0.5 * A * np.tan(t)), yw)
    return np.column_stack([F[:, 4], F[:, 0], r @ XS])


for title, tag, tilt, wafer, flat, n, depths in (("(110) wafer, flat (0,0,1), tilt 7 / twist 0", '110', 7.0, '110', (0, 0, 1), np.array([1.0, 1.0, 0.0]) * R2, (1500.0, 2500.0, 3500.0)),
                                                  ("(111) wafer, flat (1,-1,0), normal incidence", '111', 0.0, '111', (1, -1, 0), np.array([1.0, 1.0, 1.0]) / np.sqrt(3.0), (3000.0, 4000.0, 4500.0))):
    zw = np.array(flat, dtype=float); zw /= np.linalg.norm(zw); yw = np.cross(zw, n); t = np.radians(tilt); b = np.cos(t) * n + np.sin(t) * yw
    E = [cached('emul_%s_s%d' % (tag, s), lambda: emul(s, n, b)) for s in range(NS)]
    R = [cached('real_%s_s%d' % (tag, s), lambda: real(s, tilt, wafer, flat, n, yw, zw)) for s in range(NS)]
    log(''); log('=== ' + title + ': emulation | rotated wafer')
    def pair(fe, fr):
        a = np.array([fe(q) for q in E]); c = np.array([fr(q) for q in R]); d = c.mean() - a.mean(); se = np.sqrt(a.var(ddof=1) / NS + c.var(ddof=1) / NS)
        return a.mean(), c.mean(), d, se
    a, c, d, se = pair(lambda q: np.mean(q[:, 0] == 1), lambda q: np.mean(q[:, 0] == 1))
    log('   D1 back-scattered fraction: %.4f | %.4f (difference %+.4f, %.1f standard errors) -> %s' % (a, c, d, abs(d) / se, 'larger in the emulation, as predicted' if d < 0 else 'NOT as predicted'))
    ok2 = True
    for dd in depths:
        a, c, d, se = pair(lambda q: np.mean((q[:, 0] == 0) & (q[:, 1] > dd)), lambda q: np.mean((q[:, 0] == 0) & (q[:, 1] > dd)))
        ok = abs(d) < 3 * se or abs(d) < 0.005 * a; ok2 = ok2 and ok
        log('   D2 ions stopping deeper than %4.0f A per incident ion: %.4f | %.4f (%+.2f %%, %.1f standard errors)%s' % (dd, a, c, 100 * d / a, abs(d) / se, '' if ok else '   DIFFERENT'))
    log('   D2 -> %s' % ('holds at every depth' if ok2 else 'does NOT hold'))
    for name, f in (('mean', np.mean), ('50 %', lambda v: np.percentile(v, 50))):
        a, c, d, se = pair(lambda q: f(q[q[:, 0] == 0, 1]), lambda q: f(q[(q[:, 0] == 0) & (q[:, 2] >= 0.0), 1]))
        a0, c0, d0, se0 = pair(lambda q: f(q[q[:, 0] == 0, 1]), lambda q: f(q[q[:, 0] == 0, 1]))
        log('   D3 %s depth of the stopped ions: emulation %.1f | rotated wafer %.1f (%+.2f %%) | rotated wafer without the ions resting in front of the emulated face %.1f (%+.2f %%, %.1f standard errors)'
            % (name, a0, c0, 100 * d0 / a0, c, 100 * d / a, abs(d) / se))
    a, c, d, se = pair(lambda q: 0.0, lambda q: np.mean((q[:, 0] == 0) & (q[:, 2] < 0.0)))
    log('   (fraction of the rotated-wafer ions resting in front of the emulated face: %.4f)' % c)
