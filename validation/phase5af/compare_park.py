"""Phase 5af: boron 80 keV through screen oxides against the depths read from Park et al. 1991, Figs. 2 and 3,
as fixed in validation/phase5af/METRIC.md.  Runs cached in validation/phase5af/runs (not in git).
usage: python validation/phase5af/compare_park.py
"""
import csv, json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; DEPTH = 34000; BIN = 100.0; NG = 20; TOL = 0.10; LEVELS = (3e17, 1e17)
DATA = {}
for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'park1991', 'fig2_fig3_levels.csv')) if not l.startswith('#')):
    DATA[(r['figure'], int(r['oxide_nm']), float(r['level_cm3']))] = float(r['depth_um']) * 1e4
FIG = {'fig2': (0.0, 0.0), 'fig3': (7.0, 30.0)}
CAND = {'srim': {}, 'preset': dict(preset='boron_imsil')}
ROWS = {'nominal': dict(native=0.0, div=0.0), 'native 16 A on bare': dict(native=16.0, div=0.0), 'divergence 0.5 deg': dict(native=0.0, div=0.5)}
logf = open(os.path.join(here, 'compare_park.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(fig, ox_nm, cand, native, div):
    ox = ox_nm * 10.0 if ox_nm else native
    f = os.path.join(RUNS, '%s_ox%g_%s_div%g.npz' % (fig, ox, cand, div))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    t = time.time(); tilt, twist = FIG[fig]
    r = C.implant_si('B', 80, 1e14, tilt=tilt, twist=twist, n_ions=IONS, depth=DEPTH, oxide=ox, divergence=div, **CAND[cand])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run %s oxide %g A %s div %g: %.0f s' % (fig, ox, cand, div, time.time() - t))
    return x, grp


def depths(x, grp):
    edges = np.arange(0.0, DEPTH + 500 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * 1e14 / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return [M.deepest_crossing(c, y, np.log10(L))[0] for L in LEVELS]
    full = np.array(one(x, IONS)); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * ((jk - jk.mean(0)) ** 2).sum(0)), [int(np.count_nonzero(x >= q)) for q in full]


res = {}
log('Phase 5af: B 80 keV, 1e14, %d ions; depth (A, from the top surface) at 3e17 and 1e17 cm^-3; error against the SIMS reading; FITS = both within 10 %%' % IONS)
for row, rk in ROWS.items():
    log('')
    log('=== row: %s' % row)
    count = {c: 0 for c in CAND}; shift = {c: {} for c in CAND}
    for fig in FIG:
        for ox in (0, 10, 20, 40):
            if row == 'native 16 A on bare' and ox != 0:
                continue
            sd = [DATA[(fig, ox, L)] for L in LEVELS]
            log('%s (%g/%g), oxide %d nm | SIMS %.0f, %.0f A' % (fig, FIG[fig][0], FIG[fig][1], ox, sd[0], sd[1]))
            for c in CAND:
                d, e, nb = depths(*run(fig, ox, c, rk['native'], rk['div'])); rel = d / np.array(sd) - 1
                ok = bool(np.all(np.abs(rel) <= TOL) and min(nb) >= 20); count[c] += ok; shift[c][(fig, ox)] = (d[1], e[1])
                res['%s|%s|%d|%s' % (row, fig, ox, c)] = dict(depth=d.tolist(), err=e.tolist(), rel=rel.tolist(), fits=ok)
                log('   %-6s %.0f +- %.0f (%+.1f +- %.1f %%) | %.0f +- %.0f (%+.1f +- %.1f %%)%s' % (c, d[0], e[0], 100 * rel[0], 100 * e[0] / sd[0], d[1], e[1], 100 * rel[1], 100 * e[1] / sd[1], '   FITS' if ok else ''))
    n = 2 if row == 'native 16 A on bare' else 8
    for c in CAND:
        line = '%s: fits %d of %d curves%s' % (c, count[c], n, '   PASSES' if row == 'nominal' and count[c] == 8 else '')
        if n == 8:
            for fig, sref in (('fig2', DATA[('fig2', 40, 1e17)] - DATA[('fig2', 0, 1e17)]), ('fig3', DATA[('fig3', 40, 1e17)] - DATA[('fig3', 0, 1e17)])):
                a, b = shift[c][(fig, 40)], shift[c][(fig, 0)]
                line += ' | %s D(40 nm) - D(bare) at 1e17: %+.0f +- %.0f A (SIMS %+.0f A)' % (fig, a[0] - b[0], np.hypot(a[1], b[1]), sref)
        log(line); res['%s|count|%s' % (row, c)] = count[c]
json.dump(res, open(os.path.join(here, 'compare_park.json'), 'w', newline='\n'), indent=1, default=float)
