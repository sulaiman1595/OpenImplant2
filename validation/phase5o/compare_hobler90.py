"""Phase 5o: boron <100> channeling edges of Hobler et al. (ESSDERC 90, Fig. 6) against this code, as fixed
in validation/phase5o/METRIC.md.  Runs cached in validation/phase5o/runs (not in git).
usage: python validation/phase5o/compare_hobler90.py [ions]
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
DATA = os.path.join(root, 'data', 'hobler1990'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
TOL = 0.10; BIN = 100.0; NG = 20; LEVELS = (1e4, 1e3)
DEPTH = {17: 12000, 45: 22000, 100: 34000, 150: 45000}
CAND = {'srim': {}, 'K1_preset': dict(preset='boron_imsil'), 'K2_imsil_srim': dict(stopping='hobler_srim', hobler_table='imsil')}
ROWS = {'nominal': dict(oxide=20.0, tilt=0.0, divergence=0.0), 'oxide10': dict(oxide=10.0, tilt=0.0, divergence=0.0),
        'tilt0.1': dict(oxide=20.0, tilt=0.1, divergence=0.0), 'div0.5': dict(oxide=20.0, tilt=0.0, divergence=0.5)}
logf = open(os.path.join(here, 'compare_hobler90.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
meta = json.load(open(os.path.join(DATA, 'digitise.json')))
SIMS = {kev: {1e4: meta['panels'][str(kev)]['edge_1e4_um'] * 1e4, 1e3: meta['panels'][str(kev)]['edge_1e3_um'] * 1e4} for kev in DEPTH}


def run(kev, cand, row):
    f = os.path.join(RUNS, 'B%d_%s_%s.npz' % (kev, cand, row))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], int(z['n'])
    t = time.time(); kw = dict(ROWS[row]); kw.update(CAND[cand])
    r = implant_si('B', kev, 1e13, twist=0.0, n_ions=ions, depth=DEPTH[kev], damage=False, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, x=x, grp=grp, n=len(r.FIN)); log('   run B %d keV %-14s %-8s %.0f s' % (kev, cand, row, time.time() - t))
    return x, grp, len(r.FIN)


def level_depths(x, n, kev):
    edges = np.arange(0.0, DEPTH[kev] + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    y = np.histogram(x, edges)[0] / (n * BIN * 1e-8)                 # concentration / dose, cm^-1
    with np.errstate(divide='ignore'):
        ly = np.log10(y)
    ly[~np.isfinite(ly)] = -30.0
    out = {}
    for L in LEVELS:
        r = M.deepest_crossing(c, ly, np.log10(L)); out[L] = np.nan if r is None else r[0]
    return out


def sim(kev, cand, row):
    x, grp, n = run(kev, cand, row); full = level_depths(x, n, kev); jk = {L: [] for L in LEVELS}
    for g in range(NG):
        s = level_depths(x[grp != g], n * (NG - 1) / NG, kev)
        for L in LEVELS:
            jk[L].append(s[L])
    out = {}
    for L in LEVELS:
        v = np.array(jk[L]); err = float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2)))
        out[L] = (full[L], err, int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0)
    return out


res = {}
for row in ROWS:
    log('=== row %s %s' % (row, ROWS[row]))
    for kev in (17, 45, 100, 150):
        S = {c: sim(kev, c, row) for c in CAND}
        used = [L for L in LEVELS if all(np.isfinite(S[c][L][0]) and S[c][L][2] >= M.MIN_IONS for c in CAND)]
        log('B %d keV | levels used %s | SIMS edge (A): %s' % (kev, ['%.0e' % L for L in used], ' '.join('%.0f' % SIMS[kev][L] for L in used)))
        for c in CAND:
            rel = [S[c][L][0] / SIMS[kev][L] - 1 for L in used]; fits = len(used) == len(LEVELS) and all(abs(q) <= TOL for q in rel)
            res['%s|%d|%s' % (row, kev, c)] = dict(rel=rel, fits=fits, depth=[S[c][L][0] for L in used], err=[S[c][L][1] for L in used])
            log('   %-14s ' % c + ' '.join('%6.0f +- %-3.0f (%+5.1f %%)' % (S[c][L][0], S[c][L][1], 100 * q) for L, q in zip(used, rel)) + ('   FITS' if fits else ''))
json.dump(res, open(os.path.join(here, 'compare_hobler90.json'), 'w', newline='\n'), indent=1, default=float)
log('')
log('fits per row at 17 / 45 / 100 / 150 keV')
for c in CAND:
    for row in ROWS:
        log('%-14s %-8s %s' % (c, row, ' '.join('Y' if res['%s|%d|%s' % (row, k, c)]['fits'] else 'n' for k in (17, 45, 100, 150))))
ok = [c for c in CAND if all(res['nominal|%d|%s' % (k, c)]['fits'] for k in (17, 45, 100, 150))]
log('RESULT (nominal row, all four energies): ' + (', '.join(ok) + ' pass' if ok else 'no candidate passes'))
