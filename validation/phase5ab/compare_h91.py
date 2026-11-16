"""Phase 5ab: the Hobler-Poetzl 1991 boron sets against the Cai boron SIMS (Figs. 1-4) and the Hobler 1990 <100>
edges, as fixed in validation/phase5ab/METRIC.md.  Runs cached in validation/phase5ab/runs (not in git).
usage: python validation/phase5ab/compare_h91.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
CAI = os.path.join(root, 'data', 'cai1999'); H90 = os.path.join(root, 'data', 'hobler1990')
TOL = 0.10; NG = 20; C45 = np.cos(np.pi / 4)
CAND = {'K1': dict(preset='boron_imsil'), 'H91c': dict(stopping='hobler', hobler_table='hobler1991_const'), 'H91': dict(stopping='hobler', hobler_table='hobler1991')}
logf = open(os.path.join(here, 'compare_h91.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(key, cand, kev, tilt, twist, depth, oxide, ions):
    f = os.path.join(RUNS, '%s__%s.npz' % (key, cand))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], int(z['n'])
    t = time.time()
    r = C.implant_si('B', kev, 1e13, tilt=tilt, twist=twist, n_ions=ions, depth=depth, oxide=oxide, damage=False, **CAND[cand])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, x=x, grp=grp, n=len(r.FIN)); log('   run %s %s: %.0f s' % (key, cand, time.time() - t))
    return x, grp, len(r.FIN)


res = {}
# ---------------------------------------------------------------- A: Cai
DEPTH = {5: 6000, 15: 12000, 35: 20000, 80: 34000}
FIGS = [('fig1', 'DECISION', 0.0, 0.0, 16.0, 1.0, (15, 35, 80), lambda k: 'fig1_sims_%dkeV' % k),
        ('fig3', 'VETO', 7.0, 30.0, 16.0, 1.0, (15, 35, 80), lambda k: 'fig3_sims_%dkeV' % k),
        ('fig2', 'DIAGNOSTIC <110> (emulated)', 45.0, 45.0, 16.0 * C45, C45, (15, 35, 80), lambda k: 'fig2_sims_%dkeV' % k),
        ('fig4a', 'REPORTED 5 keV 0/0', 0.0, 0.0, 16.0, 1.0, (5,), lambda k: 'fig4_sims_0_0'),
        ('fig4b', 'REPORTED 5 keV 7/7', 7.0, 7.0, 16.0, 1.0, (5,), lambda k: 'fig4_sims_7_7')]
def data_levels(name):
    d = np.loadtxt(os.path.join(CAI, name + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    cmax = d[:, 1].max(); out = {}
    for k in range(1, 9):
        L = cmax - 0.5 * k
        if L < 16.0:
            break
        r = M.deepest_crossing(d[:, 0], d[:, 1], L)
        if r is not None:
            out[k] = r[0] * 1e4
    return out
log('Phase 5ab, part A: Cai boron SIMS, 1e13, damage off, 102,400 ions; depth error per level k (C_max x 10^(-k/2)) +- jackknife error; FITS = all within 10 %')
fitsA = {c: {} for c in CAND}
for fig, role, tilt, twist, ox, fac, kevs, nm in FIGS:
    for kev in kevs:
        dl = data_levels(nm(kev))
        log('%s %s, B %g keV | levels k = %s | SIMS depth (A): %s' % (fig, role, kev, sorted(dl), ' '.join('%.0f' % dl[k] for k in sorted(dl))))
        for c in CAND:
            x, grp, n = run('%s_%d' % (fig, kev), c, kev, tilt, twist, DEPTH[kev], ox, 102400)
            s = M.sim_levels_err(x / fac, grp, DEPTH[kev] / fac + 20, sorted(dl)); ok = True; cells = []; rel = {}
            for k in sorted(dl):
                d, e, nb = s[k]
                if not np.isfinite(d) or nb < M.MIN_IONS:
                    cells.append('(no tail)'); ok = False; rel[k] = None; continue
                r = d / dl[k] - 1; rel[k] = r; ok = ok and abs(r) <= TOL; cells.append('%+5.1f+-%.1f%%' % (100 * r, 100 * e / dl[k]))
            fitsA[c]['%s_%d' % (fig, kev)] = ok; res['A|%s|%d|%s' % (fig, kev, c)] = dict(fits=ok, rel=rel)
            log('   %-5s ' % c + ' '.join(cells) + ('   FITS' if ok else ''))
log('')
for c in CAND:
    dec = [fitsA[c]['fig1_%d' % k] for k in (15, 35, 80)]; vet = [fitsA[c]['fig3_%d' % k] for k in (15, 35, 80)]
    log('%-5s decision (fig1 15/35/80) %s | veto (fig3) %s | <110> (fig2) %s | 5 keV (0/0, 7/7) %s%s' % (
        c, ' '.join('Y' if q else 'n' for q in dec), ' '.join('Y' if q else 'n' for q in vet),
        ' '.join('Y' if fitsA[c]['fig2_%d' % k] else 'n' for k in (15, 35, 80)), ' '.join('Y' if fitsA[c][k] else 'n' for k in ('fig4a_5', 'fig4b_5')),
        '   PASSES part A' if all(dec) and all(vet) else ''))
res['A_pass'] = [c for c in CAND if all(fitsA[c]['fig1_%d' % k] and fitsA[c]['fig3_%d' % k] for k in (15, 35, 80))]

# ---------------------------------------------------------------- B: Hobler 1990 edges
meta = json.load(open(os.path.join(H90, 'digitise.json')))
D90 = {17: 12000, 45: 22000, 100: 34000, 150: 45000}; BIN = 100.0
log('')
log('part B: Hobler et al. 1990, <100> edges, 1e13, damage off, 51,200 ions; depth error at concentration / dose = 1e4, 1e3 cm^-1')
for row, ox in (('oxide 20 A (nominal)', 20.0), ('oxide 10 A', 10.0)):
    log(row)
    for c in CAND:
        cells = []
        for kev in D90:
            x, grp, n = run('h90_%d_ox%g' % (kev, ox), c, kev, 0.0, 0.0, D90[kev], ox, 51200)
            edges = np.arange(0.0, D90[kev] + BIN, BIN); cc = 0.5 * (edges[:-1] + edges[1:])
            with np.errstate(divide='ignore'):
                ly = np.log10(np.histogram(x, edges)[0] / (n * BIN * 1e-8))
            ly[~np.isfinite(ly)] = -30.0; out = []
            for L, key in ((1e4, 'edge_1e4_um'), (1e3, 'edge_1e3_um')):
                q = M.deepest_crossing(cc, ly, np.log10(L)); sd = meta['panels'][str(kev)][key] * 1e4
                if q is None or np.count_nonzero(x >= q[0]) < 20:
                    out.append('n/a')
                else:
                    jk = []
                    for g in range(NG):
                        with np.errstate(divide='ignore'):
                            lg = np.log10(np.histogram(x[grp != g], edges)[0] / (n * (NG - 1) / NG * BIN * 1e-8))
                        lg[~np.isfinite(lg)] = -30.0; qq = M.deepest_crossing(cc, lg, np.log10(L)); jk.append(np.nan if qq is None else qq[0])
                    jk = np.array(jk); e = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk)) ** 2))
                    out.append('%+.1f+-%.1f (%d ions)' % (100 * (q[0] / sd - 1), 100 * e / sd, np.count_nonzero(x >= q[0]))); res['B|%s|%d|%g|%s' % (c, kev, ox, key)] = q[0] / sd - 1
            cells.append('%d keV: %s %%' % (kev, ', '.join(out)))
        log('   %-5s ' % c + ' | '.join(cells))
json.dump(res, open(os.path.join(here, 'compare_h91.json'), 'w', newline='\n'), indent=1, default=float)
