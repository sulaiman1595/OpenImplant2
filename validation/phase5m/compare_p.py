"""Phase 5m: phosphorus with the IMSIL set against the SIMS curves of Cai et al. (arXiv physics/9901057),
as fixed in validation/phase5m/METRIC.md.  Runs cached in validation/phase5m/runs (not in git).
usage: python validation/phase5m/compare_p.py [ions]
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
ions = int(sys.argv[1]) if len(sys.argv) > 1 else 51200
DATA = os.path.join(root, 'data', 'cai1999p'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
TOL = 0.10
# curve: (role, energy keV, tilt, twist, csv)
CURVES = {'fig1 15 keV 0/0 1e13': ('decision', 15, 0.0, 0.0, 'fig1_sims.csv'),
          'fig2 50 keV 0/0 1e13': ('decision', 50, 0.0, 0.0, 'fig2_sims.csv'),
          'fig3 100 keV 0/0 1e13': ('decision', 100, 0.0, 0.0, 'fig3_sims.csv'),
          'fig6 100 keV 10/15 1e13': ('veto', 100, 10.0, 15.0, 'fig6_sims.csv'),
          'fig2 50 keV 0/0 3e13': ('reported', 50, 0.0, 0.0, 'fig2_sims3e13.csv'),
          'fig3 100 keV 0/0 3e13': ('reported', 100, 0.0, 0.0, 'fig3_sims3e13.csv'),
          'fig4 200 keV 0/0 3e13': ('reported', 200, 0.0, 0.0, 'fig4_sims.csv'),
          'fig7 200 keV 8/18 3e13': ('reported', 200, 8.0, 18.0, 'fig7_sims.csv')}
DEPTH = {15: 8000, 50: 16000, 100: 26000, 200: 40000}
CAND = {'srim': {}, 'P1_imsil': dict(stopping='hobler', hobler_table='imsil'),
        'P2_imsil_srim': dict(stopping='hobler_srim', hobler_table='imsil')}
ROWS = (0.0, 0.5, 1.0)
logf = open(os.path.join(here, 'compare_p.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def data_levels(csv):
    d = np.loadtxt(os.path.join(DATA, csv), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    cmax = d[:, 1].max(); out = {}
    for k in range(1, 9):
        r = M.deepest_crossing(d[:, 0], d[:, 1], cmax - 0.5 * k)
        if r is not None:
            out[k] = r[0]
    return out


def run(kev, tilt, twist, cand, div):
    f = os.path.join(RUNS, 'P%d_%g_%g_%s_div%g.npz' % (kev, tilt, twist, cand, div))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    t = time.time()
    r = implant_si('P', kev, 1e13, tilt=tilt, twist=twist, n_ions=ions, depth=DEPTH[kev], oxide=16.0, damage=False, divergence=div, **CAND[cand])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run P %d keV %g/%g %-14s div %g: %.0f s' % (kev, tilt, twist, cand, div, time.time() - t))
    return x, grp


res = {}
for div in ROWS:
    log('=== row: divergence %g deg' % div)
    for name, (role, kev, tilt, twist, csv) in CURVES.items():
        dl = data_levels(csv)
        sims = {c: M.sim_levels_err(*run(kev, tilt, twist, c, div), DEPTH[kev], sorted(dl)) for c in CAND}
        used = [k for k in sorted(dl) if all(np.isfinite(sims[c][k][0]) and sims[c][k][2] >= M.MIN_IONS for c in CAND)]
        log('%s (%s) | levels used %s of %s | SIMS depth (A): %s' % (name, role, used, sorted(dl), ' '.join('%.0f' % dl[k] for k in used)))
        for c in CAND:
            rel = [sims[c][k][0] / dl[k] - 1 for k in used]; fits = bool(used) and all(abs(q) <= TOL for q in rel)
            res['%g|%s|%s' % (div, name, c)] = dict(role=role, rel=rel, fits=fits, depth=[sims[c][k][0] for k in used], err=[sims[c][k][1] for k in used])
            log('   %-14s ' % c + ' '.join('%6.0f +- %-3.0f (%+5.1f %%)' % (sims[c][k][0], sims[c][k][1], 100 * q) for k, q in zip(used, rel)) + ('   FITS' if fits else ''))
json.dump(res, open(os.path.join(here, 'compare_p.json'), 'w', newline='\n'), indent=1, default=float)
log('')
log('fits per row (decision: 15 / 50 / 100 keV on axis | veto: 100 keV 10/15)')
passed = {}
for c in CAND:
    for div in ROWS:
        d = [res['%g|%s|%s' % (div, n, c)]['fits'] for n, v in CURVES.items() if v[0] == 'decision']
        v = [res['%g|%s|%s' % (div, n, c)]['fits'] for n, vv in CURVES.items() if vv[0] == 'veto']
        log('%-14s div %g: %s | %s' % (c, div, ''.join('Y' if q else 'n' for q in d), ''.join('Y' if q else 'n' for q in v)))
        if all(d) and all(v):
            passed.setdefault(c, []).append(div)
log('RESULT: ' + ('; '.join('%s passes in row(s) divergence %s' % (c, r) for c, r in passed.items()) if passed else 'no candidate passes in any row'))
