"""Phase 5ac: boron along <111> (Hobler et al., ESSDERC 90, Fig. 5 edges) with the (111) wafer emulated on the
(100) crystal, as fixed in validation/phase5ac/METRIC.md.  Runs cached in validation/phase5ac/runs (not in git).
usage: python validation/phase5ac/compare_111.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
meta = json.load(open(os.path.join(root, 'data', 'hobler1990', 'digitise_fig5.json')))
TILT = float(np.degrees(np.arccos(1.0 / np.sqrt(3.0)))); TWIST = 90.0; FAC = 1.0 / np.sqrt(3.0)
IONS = 102400; NG = 20; BIN = 100.0; TOL = 0.10
DEPTH = {17: 12000, 45: 22000, 100: 34000, 150: 45000}                 # crystal thickness along the normal (A)
CAND = {'srim': {}, 'K1': dict(preset='boron_imsil'), 'H91': dict(stopping='hobler', hobler_table='hobler1991')}
logf = open(os.path.join(here, 'compare_111.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

log('Phase 5ac: B along [111] (tilt %.4f, twist %g on the (100) crystal; depth along the beam), 1e13, damage off, %d ions' % (TILT, TWIST, IONS))
log('depth (A) where concentration / dose = 1e4 and 1e3 cm^-1; error against the SIMS edge; ions beyond the level')
res = {}; fits = {}
for row, ox in (('oxide 20 A (nominal)', 20.0), ('oxide 10 A', 10.0)):
    log('')
    log('=== ' + row)
    for kev in DEPTH:
        sd = {1e4: meta['panels'][str(kev)]['edge_1e4_um'] * 1e4, 1e3: meta['panels'][str(kev)]['edge_1e3_um'] * 1e4}
        log('B %d keV | SIMS edge: %.0f, %.0f A' % (kev, sd[1e4], sd[1e3]))
        for c, kw in CAND.items():
            f = os.path.join(RUNS, 'B%d_%s_ox%g.npz' % (kev, c, ox))
            if os.path.exists(f):
                z = np.load(f); x, grp, n = z['x'], z['grp'], int(z['n'])
            else:
                t = time.time()
                r = C.implant_si('B', kev, 1e13, tilt=TILT, twist=TWIST, n_ions=IONS, depth=DEPTH[kev], oxide=ox * FAC, damage=False, **kw)
                ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0] / FAC; grp = (np.arange(len(r.FIN)) % NG)[ok]; n = len(r.FIN)
                np.savez_compressed(f, x=x, grp=grp, n=n, transmitted=int((r.FIN[:, 4] == 2).sum())); log('   run B %d %s ox%g: %.0f s' % (kev, c, ox, time.time() - t))
            edges = np.arange(0.0, DEPTH[kev] / FAC + BIN, BIN); cc = 0.5 * (edges[:-1] + edges[1:])
            def lev(xx, nn):
                with np.errstate(divide='ignore'):
                    ly = np.log10(np.histogram(xx, edges)[0] / (nn * BIN * 1e-8))
                ly[~np.isfinite(ly)] = -30.0; out = {}
                for L in (1e4, 1e3):
                    q = M.deepest_crossing(cc, ly, np.log10(L)); out[L] = np.nan if q is None else q[0]
                return out
            full = lev(x, n); jk = [lev(x[grp != g], n * (NG - 1) / NG) for g in range(NG)]; cells = []; ok = True
            for L in (1e4, 1e3):
                v = np.array([j[L] for j in jk]); e = np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2))
                nb = int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0
                if nb < 20:
                    cells.append('%.0e: no tail (%d ions)' % (L, nb)); ok = False; continue
                rel = full[L] / sd[L] - 1; ok = ok and abs(rel) <= TOL
                cells.append('%.0e: %.0f +- %.0f (%+.1f +- %.1f %%; %d ions)' % (L, full[L], e, 100 * rel, 100 * e / sd[L], nb))
                res['%s|%d|%s|%g' % (row, kev, c, L)] = dict(depth=float(full[L]), err=float(e), rel=float(rel), ions=nb)
            fits[(row, kev, c)] = ok
            log('   %-5s ' % c + ' | '.join(cells) + ('   fits' if ok else ''))
log('')
for row in ('oxide 20 A (nominal)', 'oxide 10 A'):
    for c in CAND:
        f = [fits[(row, kev, c)] for kev in DEPTH]
        log('%-22s %-5s 17 / 45 / 100 / 150 keV: %s%s' % (row, c, ' '.join('Y' if q else 'n' for q in f), '   FITS all four' if all(f) else ''))
res['fits'] = {'%s|%d|%s' % k: v for k, v in fits.items()}
json.dump(res, open(os.path.join(here, 'compare_111.json'), 'w', newline='\n'), indent=1, default=float)
