"""Phase 5ad: B 150 keV near <111>, tilt series (Hobler et al., ESSDERC 90, Fig. 4), as fixed in
validation/phase5ad/METRIC.md.  Runs cached in validation/phase5ad/runs (not in git).
usage: python validation/phase5ad/compare_tilt.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
T0 = float(np.degrees(np.arccos(1.0 / np.sqrt(3.0)))); P0 = 90.0; IONS = 102400; NG = 20
SIMS = {float(l.split(',')[0]): float(l.split(',')[2]) - float(l.split(',')[1])
        for l in open(os.path.join(root, 'data', 'hobler1990', 'fig4_tilt_points.csv')) if l[0].isdigit()}
CAND = {'K1': dict(preset='boron_imsil'), 'H91': dict(stopping='hobler', hobler_table='hobler1991')}
logf = open(os.path.join(here, 'compare_tilt.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(cand, row, d, div=0.0):
    f = os.path.join(RUNS, '%s_%s_%.1f_div%.1f.npz' % (cand, row, d, div))
    if os.path.exists(f):
        z = np.load(f); return z['depth'], z['grp']
    tilt, twist = (T0 + d, P0) if row == 'A' else (T0, P0 + d / np.sin(np.radians(T0)))
    t = time.time()
    r = C.implant_si('B', 150, 1e13, tilt=tilt, twist=twist, n_ions=IONS, depth=45000, oxide=20.0 * np.cos(np.radians(tilt)), damage=False,
                     divergence=div, **CAND[cand])
    ok = r.FIN[:, 4] == 0; F = r.FIN[ok]; t0, p0 = np.radians(T0), np.radians(P0)
    depth = F[:, 0] * np.cos(t0) + (F[:, 1] * np.cos(p0) + F[:, 2] * np.sin(p0)) * np.sin(t0)          # projection on [111]
    grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, depth=depth, grp=grp); log('   run %s row %s %.1f deg div %.1f: %.0f s' % (cand, row, d, div, time.time() - t))
    return depth, grp


def ratio(depth, grp):
    def rr(x):
        a = np.count_nonzero((x >= 4750) & (x < 5250)); b = np.count_nonzero((x >= 8250) & (x < 8750))
        return np.log10(b / a) if a > 0 and b > 0 else np.nan
    full = rr(depth); jk = np.array([rr(depth[grp != g]) for g in range(NG)])
    return full, float(np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk)) ** 2))), int(np.count_nonzero((depth >= 4750) & (depth < 5250))), int(np.count_nonzero((depth >= 8250) & (depth < 8750)))


res = {}
log('Phase 5ad: B 150 keV, 1e13, (111) wafer emulated, oxide 20 A, damage off, %d ions; R = log10[C(0.85 um) / C(0.50 um)]' % IONS)
log('SIMS: ' + ', '.join('%.1f deg %+.2f' % (t, v) for t, v in sorted(SIMS.items())) + '; zero crossing at %.2f deg' % np.interp(0.0, [SIMS[1.2], SIMS[0.8]], [1.2, 0.8]))
passed = []
for c in CAND:
    for row in ('A', 'B'):
        vals = []; cells = []; ok = True
        for d in sorted(SIMS):
            q, e, na, nb = ratio(*run(c, row, d)); vals.append(q); ag = abs(q - SIMS[d]) <= 0.15; ok = ok and ag
            cells.append('%.1f deg: %+.3f +- %.3f (SIMS %+.2f, diff %+.2f%s; %d / %d ions)' % (d, q, e, SIMS[d], q - SIMS[d], ' AGREES' if ag else '', na, nb))
            res['%s|%s|%.1f' % (c, row, d)] = dict(R=q, err=e, diff=q - SIMS[d], agrees=bool(ag))
        ts = sorted(SIMS); mono = all(vals[i] > vals[i + 1] for i in range(len(vals) - 1))
        zc = np.nan
        for i in range(len(vals) - 1):
            if vals[i] > 0 >= vals[i + 1]:
                zc = ts[i] + vals[i] / (vals[i] - vals[i + 1]) * (ts[i + 1] - ts[i])
        log('%s, azimuth row %s:' % (c, row))
        for s_ in cells:
            log('   ' + s_)
        log('   monotonic: %s; zero crossing at %s deg%s' % (mono, '%.2f' % zc if np.isfinite(zc) else 'beyond 1.2', '   PASSES' if ok else ''))
        res['%s|%s' % (c, row)] = dict(monotonic=bool(mono), zero=float(zc) if np.isfinite(zc) else None, passes=bool(ok))
        if ok:
            passed.append('%s row %s' % (c, row))
log('RESULT: ' + ('; '.join(passed) if passed else 'no candidate passes in any azimuth row'))
log('')
log('sensitivity: beam divergence 0.2 deg (K1, row A)')
for d in (0.0, 0.4):
    q0, e0, _, _ = ratio(*run('K1', 'A', d)); q, e, _, _ = ratio(*run('K1', 'A', d, 0.2))
    log('   %.1f deg: R %+.3f +- %.3f without, %+.3f +- %.3f with divergence 0.2 deg (change %+.3f)' % (d, q0, e0, q, e, q - q0))
    res['div|%.1f' % d] = dict(R=q, err=e, change=q - q0)
res['passed'] = passed
json.dump(res, open(os.path.join(here, 'compare_tilt.json'), 'w', newline='\n'), indent=1, default=float)
