"""Phase 5bh: checks 2-4 of validation/phase5bh/METRIC.md: the rotated-lattice path of the kernel against the default path
(same (100) wafer) and against the emulations of Phases 5ac / 5ah.  Boron 45 keV, perfect crystal, preset 'boron_imsil'.
usage: python validation/phase5bh/verify_wafer.py
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
NS = 4; IONS = 51200; KEV = 45.0; THICK = 30000.0; A = C.A_SI; R2 = 1.0 / np.sqrt(2.0)
logf = open(os.path.join(here, 'verify_wafer.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
YS = np.array([0.0, R2, -R2]); ZS = np.array([0.0, R2, R2]); XS = np.array([1.0, 0.0, 0.0])        # simulation axes of the (100) wafer in cubic axes


def stats(d):
    return np.array([d.mean(), np.percentile(d, 50), np.percentile(d, 90), np.percentile(d, 99)])


def direct(seed, tilt, twist, **kw):
    r = C.simulate_si('B', KEV, tilt=tilt, twist=twist, n_ions=IONS, thickness=THICK, preset='boron_imsil', seed=(seed, 0), **kw)
    F = r.FIN; return stats(F[F[:, 4] == 0, 0])


def emulated(seed, n_cubic, b_cubic):
    """beam along b (cubic axes) in the (100) crystal; depth = projection of the path from the entry point on n (cubic axes)"""
    b = np.array([b_cubic @ XS, b_cubic @ YS, b_cubic @ ZS]); n = np.array([n_cubic @ XS, n_cubic @ YS, n_cubic @ ZS])
    tilt = float(np.degrees(np.arccos(b[0]))); twist = float(np.degrees(np.arctan2(b[2], b[1])))
    r = C.simulate_si('B', KEV, tilt=tilt, twist=twist, n_ions=IONS, thickness=THICK / b[0] + 2000.0, preset='boron_imsil', seed=(seed, 0))
    F = r.FIN; ok = F[:, 4] == 0
    # the ion starts at x = -a/2 and reaches the (100) face after a flight of (a/2) / b_x; FIN y, z are relative to the start
    disp = np.column_stack([F[ok, 0] + 0.5 * A, F[ok, 1], F[ok, 2]]) - b * (0.5 * A / b[0])
    return stats(disp @ n), tilt, twist


res = {}; allok = True
def compare(name, one, two):
    global allok
    a = np.array(one); b = np.array(two); d = b.mean(0) - a.mean(0); se = np.sqrt(a.var(0, ddof=1) / NS + b.var(0, ddof=1) / NS)
    ok = (np.abs(d) < 3 * se) | (np.abs(d) < 0.005 * a.mean(0)); allok = allok and bool(ok.all())
    log('   %s' % name)
    for q, x, y, dd, s, o in zip(('mean', '50 %', '90 %', '99 %'), a.mean(0), b.mean(0), d, se, ok):
        log('      %-5s %9.1f | %9.1f | difference %+7.1f A = %+.2f %% = %.1f standard errors%s' % (q, x, y, dd, 100 * dd / x, abs(dd) / s, '' if o else '   NOT EQUIVALENT'))
    res[name] = dict(a=a.mean(0).tolist(), b=b.mean(0).tolist(), se=se.tolist(), ok=bool(ok.all()))


log('Phase 5bh: boron %.0f keV, perfect crystal, %d seeds x %d ions each; depth in A: first way | second way' % (KEV, NS, IONS))
log(''); log('Check 2: default (100) path | rotated path with wafer=(1,0,0), flat=(0,1,1); tilt 7 / twist 30')
compare('(100), tilt 7 / twist 30', [direct(s, 7.0, 30.0) for s in range(NS)], [direct(s + 10, 7.0, 30.0, wafer=(1, 0, 0), flat=(0, 1, 1)) for s in range(NS)])
compare('(100), tilt 0', [direct(s, 0.0, 0.0) for s in range(NS)], [direct(s + 10, 0.0, 0.0, wafer=(1, 0, 0), flat=(0, 1, 1)) for s in range(NS)])
log(''); log('Check 3: (111) wafer, normal incidence: emulation on the (100) crystal (Phase 5ac) | wafer=\'111\', flat=(1,-1,0)')
n111 = np.array([1.0, 1.0, 1.0]) / np.sqrt(3.0); em = [emulated(s, n111, n111) for s in range(NS)]
log('   (emulation: tilt %.4f, twist %.1f)' % (em[0][1], em[0][2]))
compare('(111), normal incidence', [e[0] for e in em], [direct(s + 10, 0.0, 0.0, wafer='111', flat=(1, -1, 0)) for s in range(NS)])
log(''); log("Check 4: (110) wafer, flat (0,0,1), tilt 7 / twist 0: emulation (Phase 5ah manner) | wafer='110', flat=(0,0,1)")
n110 = np.array([1.0, 1.0, 0.0]) * R2; yw = np.cross(np.array([0.0, 0.0, 1.0]), n110); t = np.radians(7.0); b = np.cos(t) * n110 + np.sin(t) * yw
em = [emulated(s, n110, b) for s in range(NS)]
log('   (emulation: tilt %.4f, twist %.4f)' % (em[0][1], em[0][2]))
compare('(110), tilt 7 / twist 0', [e[0] for e in em], [direct(s + 10, 7.0, 0.0, wafer='110', flat=(0, 0, 1)) for s in range(NS)])
log(''); log('-> %s' % ('ALL EQUIVALENT' if allok else 'NOT ALL EQUIVALENT: the option is not to be merged as it is'))
json.dump(res, open(os.path.join(here, 'verify_wafer.json'), 'w', newline='\n'), indent=1)
