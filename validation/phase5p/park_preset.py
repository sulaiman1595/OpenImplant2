"""Phase 5p, part B: the Phase 5i screen-oxide tests (validation/phase5i/METRIC.md, unchanged) with the preset boron_imsil, nominal row.
Runs are cached in validation/phase5i/runs (not in git).
usage: python validation/phase5p/park_preset.py [ions]
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C, engine
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
from openimplant.validation import cases
IONS = int(sys.argv[1]) if len(sys.argv) > 1 else 102400
DOSE = 1e14; BIN = 100.0; LEVELS = (1e17, 3e16); NG = 20
DEPTH = {35: 20000, 80: 34000}
RUNS = os.path.join(here, 'runs_park'); os.makedirs(RUNS, exist_ok=True)
logf = open(os.path.join(here, 'park_preset.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(kev, oxide, tilt, twist, row='nominal'):
    """stopped depths (A, from the top surface), jackknife group, ions started"""
    key = 'B%d_ox%d_%g_%g_%s' % (kev, oxide, tilt, twist, row)
    f = os.path.join(RUNS, key + '.npz')
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], int(z['n'])
    t = time.time(); div = 0.5 if row == 'div0.5' else 0.0
    ox = oxide + (16.0 if (row == 'native16' and oxide == 0) else 0.0)
    if oxide < 0:                                   # preamorphised silicon: amorphous TRIM engine
        ti = cases.trim_input('B', kev, ['Si'], 1, tilt, float(DEPTH[kev]))
        F = engine.simulate(ti, n_ions=IONS, twist=twist, divergence=div).FIN
    else:
        F = implant_si('B', kev, DOSE, tilt=tilt, twist=twist, n_ions=IONS, depth=DEPTH[kev], oxide=ox, divergence=div, preset='boron_imsil').FIN
    ok = F[:, 4] == 0; grp = np.arange(len(F)) % NG
    np.savez_compressed(f, x=F[ok, 0], grp=grp[ok], n=len(F))
    log('   run %-34s %6.0f s' % (key, time.time() - t))
    return F[ok, 0], grp[ok], len(F)


def level_depths(x, n, kev):
    edges = np.arange(0.0, DEPTH[kev] + 400 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    conc = np.histogram(x, edges)[0] * DOSE / (n * BIN * 1e-8)
    with np.errstate(divide='ignore'):
        y = np.log10(conc)
    y[~np.isfinite(y)] = -30.0
    out = {}
    for L in LEVELS:
        r = M.deepest_crossing(c, y, np.log10(L))
        out[L] = np.nan if r is None else r[0]
    return out


def D(kev, oxide, tilt, twist, row='nominal'):
    """{level: (depth, jackknife error, ions beyond)}"""
    x, grp, n = run(kev, oxide, tilt, twist, row)
    full = level_depths(x, n, kev); jk = {L: [] for L in LEVELS}
    for g in range(NG):
        m = grp != g
        s = level_depths(x[m], n * (NG - 1) / NG, kev)
        for L in LEVELS:
            jk[L].append(s[L])
    out = {}
    for L in LEVELS:
        v = np.array(jk[L]); err = float(np.sqrt((NG - 1) / NG * ((v - v.mean()) ** 2).sum()))
        out[L] = (full[L], err, int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0)
    return out


def cmp(a, b):
    """'C' confirmed a > b, 'V' violated (b > a), 'T' tied; with the difference and its sigma"""
    d = a[0] - b[0]; s = np.hypot(a[1], b[1])
    return ('C' if d > 2 * s else 'V' if -d > 2 * s else 'T'), d, s


def gate(row):
    res = {}
    ox = (0, 100, 200, 400)
    d80_0 = {o: D(80, o, 0.0, 0.0, row) for o in ox}
    d80_7 = {o: D(80, o, 7.0, 30.0, row) for o in ox}
    d35_0 = {o: D(35, o, 0.0, 0.0, row) for o in (0, 400)}
    d35_7 = {o: D(35, o, 7.0, 30.0, row) for o in (0, 400)}
    am = D(35, -1, 7.0, 30.0, row)
    log('row %s: depth (A, top surface) where C falls below the level; jackknife error; ions beyond' % row)
    for name, dd in (('80 keV 0/0', d80_0), ('80 keV 7/30', d80_7), ('35 keV 0/0', d35_0), ('35 keV 7/30', d35_7)):
        for o, v in dd.items():
            log('   %-12s oxide %3d A  ' % (name, o) + '   '.join('%.0e: %6.0f +- %3.0f (%d)' % (L, *v[L]) for L in LEVELS))
    log('   %-12s amorphous Si  ' % '35 keV 7/30' + '   '.join('%.0e: %6.0f +- %3.0f (%d)' % (L, *am[L]) for L in LEVELS))
    for L in LEVELS:
        few = [k for k, v in [('80/0', d80_0), ('80/7', d80_7), ('35/0', d35_0), ('35/7', d35_7)] for o in v if v[o][L][2] < M.MIN_IONS and k not in []]; few = sorted(set(few))
        # T1: bare > 10 > 20 > 40 at 0/0
        pairs = [cmp(d80_0[a][L], d80_0[b][L]) for a, b in ((0, 100), (100, 200), (200, 400))]; ends = cmp(d80_0[0][L], d80_0[400][L])
        t1 = ends[0] == 'C' and all(p[0] != 'V' for p in pairs)
        # T2: bare < 10 < 20 < 40 at 7/30
        pairs2 = [cmp(d80_7[b][L], d80_7[a][L]) for a, b in ((0, 100), (100, 200), (200, 400))]; ends2 = cmp(d80_7[400][L], d80_7[0][L])
        t2 = ends2[0] == 'C' and all(p[0] != 'V' for p in pairs2)
        # T3: 35 keV through 40 nm angle-independent
        bare3 = cmp(d35_0[0][L], d35_7[0][L]); ox3 = d35_0[400][L][0] - d35_7[400][L][0]
        t3 = bare3[0] == 'C' and abs(ox3) <= abs(bare3[1]) / 3
        # T4: 80 keV through 40 nm still angle-dependent
        bare4 = d80_0[0][L][0] - d80_7[0][L][0]; ox4 = cmp(d80_0[400][L], d80_7[400][L])
        t4 = ox4[0] == 'C' and ox4[1] >= abs(bare4) / 3
        # T5: residual channeling vs amorphous
        t5c = cmp(d35_7[400][L], am[L]); t5 = t5c[0] == 'C' and t5c[1] >= 0.1 * am[L][0]
        log('level %.0e cm^-3:%s' % (L, '  (FEW ions beyond for %s)' % few if few else ''))
        log('   T1 80 keV 0/0, bare>10>20>40 nm: adjacent %s, bare-40 %s %+.0f +- %.0f A -> %s' % (' '.join(p[0] for p in pairs), ends[0], ends[1], ends[2], 'PASS' if t1 else 'FAIL'))
        log('   T2 80 keV 7/30, bare<10<20<40 nm: adjacent %s, 40-bare %s %+.0f +- %.0f A -> %s' % (' '.join(p[0] for p in pairs2), ends2[0], ends2[1], ends2[2], 'PASS' if t2 else 'FAIL'))
        log('   T3 35 keV, 0/0 - 7/30: bare %s %+.0f +- %.0f A, through 40 nm %+.0f A (limit %.0f) -> %s' % (bare3[0], bare3[1], bare3[2], ox3, abs(bare3[1]) / 3, 'PASS' if t3 else 'FAIL'))
        log('   T4 80 keV, 0/0 - 7/30: bare %+.0f A, through 40 nm %s %+.0f +- %.0f A (need >= %.0f) -> %s' % (bare4, ox4[0], ox4[1], ox4[2], abs(bare4) / 3, 'PASS' if t4 else 'FAIL'))
        log('   T5 35 keV 7/30, 40 nm oxide - amorphous Si: %s %+.0f +- %.0f A (need >= %.0f) -> %s' % (t5c[0], t5c[1], t5c[2], 0.1 * am[L][0], 'PASS' if t5 else 'FAIL'))
        res['%s|%.0e' % (row, L)] = dict(T1=bool(t1), T2=bool(t2), T3=bool(t3), T4=bool(t4), T5=bool(t5))
    return res


allres = {}
for row in ('nominal',):
    allres.update(gate(row))
    log('')
json.dump(allres, open(os.path.join(here, 'park_preset.json'), 'w', newline='\n'), indent=1)
nom = [v for k, v in allres.items() if k.startswith('nominal')]
ok = all(all(v.values()) for v in nom)
log('Phase 5i tests with the preset (nominal row, both levels, T1-T5): %s' % ('PASSED' if ok else 'FAILED: ' + '; '.join('%s %s' % (k, [t for t, p in v.items() if not p]) for k, v in allres.items() if k.startswith('nominal') and not all(v.values()))))
