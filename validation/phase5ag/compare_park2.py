"""Phase 5ag: boron 35 keV, bare / through 40 nm oxide / preamorphised, against the depths read from Park et al.
1991, Figs. 6 and 8, as fixed in validation/phase5ag/METRIC.md.  Runs cached in validation/phase5ag/runs.
usage: python validation/phase5ag/compare_park2.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
import openimplant as oi
from openimplant import crystal as C
from openimplant.validation import cases
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; DEPTH = 20000; BIN = 100.0; NG = 20; TOL = 0.10
# case: (tilt, twist, oxide nm, {level: SIMS depth A (Fig. 6)}, {level: SIMS depth A (Fig. 8)} or None)
F6 = {'bare 0/0': (0.0, 0.0, 0, {1e17: 4756.0, 3e16: 4951.0}, None), 'bare 7/30': (7.0, 30.0, 0, {1e17: 3718.0, 3e16: 4134.0}, None),
      '40 nm 0/0': (0.0, 0.0, 40, {1e17: 3411.0, 3e16: 3900.0}, {1e18: 2588.0, 1e17: 3625.0, 3e16: 4149.0}),
      '40 nm 7/30': (7.0, 30.0, 40, {1e17: 3411.0, 3e16: 3900.0}, {1e18: 2588.0, 1e17: 3625.0, 3e16: 4149.0})}
AMO = {1e18: 2153.0, 1e17: 2667.0}
CAND = {'srim': {}, 'preset': dict(preset='boron_imsil')}
ROWS = {'nominal': dict(native=0.0, div=0.0), 'native 16 A on bare': dict(native=16.0, div=0.0), 'divergence 0.5 deg': dict(native=0.0, div=0.5)}
logf = open(os.path.join(here, 'compare_park2.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def depths(x, grp, n, levels):
    edges = np.arange(0.0, DEPTH + 500 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * 1e14 / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return [M.deepest_crossing(c, y, np.log10(L))[0] for L in levels]
    full = np.array(one(x, n)); jk = np.array([one(x[grp != g], n * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * ((jk - jk.mean(0)) ** 2).sum(0))


def run(case, cand, native, div):
    tilt, twist, ox_nm = F6[case][:3]; ox = ox_nm * 10.0 if ox_nm else native
    f = os.path.join(RUNS, 'B35_%g_%g_ox%g_%s_div%g.npz' % (tilt, twist, ox, cand, div))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    r = C.implant_si('B', 35, 1e14, tilt=tilt, twist=twist, n_ions=IONS, depth=DEPTH, oxide=ox, divergence=div, **CAND[cand])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    return x, grp


res = {}
log('Phase 5ag: B 35 keV, 1e14, %d ions; depth (A, from the top surface) at the levels; FITS = every Fig. 6 level within 10 %%' % IONS)
keep = {}
for row, rk in ROWS.items():
    log('')
    log('=== row: %s' % row)
    count = {c: 0 for c in CAND}
    for case, (tilt, twist, ox_nm, s6, s8) in F6.items():
        if row == 'native 16 A on bare' and ox_nm:
            continue
        L6 = sorted(s6, reverse=True)
        log('%s | Fig. 6: %s' % (case, ', '.join('%.0e: %.0f A' % (L, s6[L]) for L in L6)) + ('' if s8 is None else ' | Fig. 8: ' + ', '.join('%.0e: %.0f A' % (L, s8[L]) for L in sorted(s8, reverse=True))))
        for c in CAND:
            x, grp = run(case, c, rk['native'], rk['div']); d, e = depths(x, grp, IONS, L6); rel = d / np.array([s6[L] for L in L6]) - 1
            ok = bool(np.all(np.abs(rel) <= TOL)); count[c] += ok
            line = '   %-6s ' % c + ' | '.join('%.0f +- %.0f (%+.1f +- %.1f %%)' % (a, b, 100 * r, 100 * b / s6[L]) for a, b, r, L in zip(d, e, rel, L6)) + ('   FITS' if ok else '')
            if s8 is not None:
                L8 = sorted(s8, reverse=True); d8, e8 = depths(x, grp, IONS, L8)
                line += '   || against Fig. 8: ' + ', '.join('%+.1f %%' % (100 * (a / s8[L] - 1)) for a, L in zip(d8, L8))
                if row == 'nominal':
                    keep[(case, c)] = (d8[L8.index(1e17)], e8[L8.index(1e17)])
            log(line); res['%s|%s|%s' % (row, case, c)] = dict(depth=d.tolist(), err=e.tolist(), rel=rel.tolist(), fits=ok)
            if row == 'nominal':
                keep[(case, c, 'f6')] = (d, e)
    n = 2 if row == 'native 16 A on bare' else 4
    for c in CAND:
        log('%s: fits %d of %d cases%s' % (c, count[c], n, '   PASSES' if row == 'nominal' and count[c] == 4 else '')); res['%s|count|%s' % (row, c)] = count[c]

log('')
log('=== preamorphised silicon (Fig. 8, dotted): the amorphous engine, 200,000 ions')
ti = cases.trim_input('B', 35, ['Si'], 1, 0, 8000); r = oi.simulate(ti, n_ions=200000); xa = r.stopped_positions()[:, 0]; ga = np.arange(len(xa)) % NG
La = sorted(AMO, reverse=True); da, ea = depths(xa, ga, len(r.FIN), La)
log('   ' + ' | '.join('%.0e: %.0f +- %.0f A (SIMS %.0f; %+.1f +- %.1f %%)' % (L, a, b, AMO[L], 100 * (a / AMO[L] - 1), 100 * b / AMO[L]) for L, a, b in zip(La, da, ea)))
res['amorphous'] = dict(depth=da.tolist(), err=ea.tolist(), rel=(da / np.array([AMO[L] for L in La]) - 1).tolist())
log('')
log('=== reported (nominal row)')
for c in CAND:
    a, b = keep[('40 nm 0/0', c, 'f6')], keep[('40 nm 7/30', c, 'f6')]
    log('   %-6s 40 nm oxide, 0/0 minus 7/30: %+.0f +- %.0f A at 1e17, %+.0f +- %.0f A at 3e16 (paper: "almost identical")' % (c, a[0][0] - b[0][0], np.hypot(a[1][0], b[1][0]), a[0][1] - b[0][1], np.hypot(a[1][1], b[1][1])))
    for case in ('40 nm 0/0', '40 nm 7/30'):
        q = keep[(case, c)]
        log('   %-6s residual channeling, D(%s) - D(amorphous engine) at 1e17: %+.0f +- %.0f A (SIMS, Fig. 8: +958 A)' % (c, case, q[0] - da[La.index(1e17)], np.hypot(q[1], ea[La.index(1e17)])))
json.dump(res, open(os.path.join(here, 'compare_park2.json'), 'w', newline='\n'), indent=1, default=float)
