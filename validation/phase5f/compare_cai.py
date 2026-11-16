"""Phase 5f: stopping candidates against the Cai et al. boron SIMS curves, exactly as fixed in
validation/phase5f/METRIC.md.   usage: python validation/phase5f/compare_cai.py [ions]
Runs are cached in validation/phase5f/runs (not in git).  Output: compare_cai.log, compare_cai.json.
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
ions = int(sys.argv[1]) if len(sys.argv) > 1 else 102400
DATA = os.path.join(root, 'data', 'cai1999'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
FLOOR = 16.0; TOL = 0.10; C45 = np.cos(np.pi / 4)
FIGS = {'fig1': dict(role='decision', tilt=0.0, twist=0.0, oxide=16.0, along_beam=1.0, rows=('nominal', 'div0.5', 'div1.0', 'tilt0.5')),
        'fig3': dict(role='veto', tilt=7.0, twist=30.0, oxide=16.0, along_beam=1.0, rows=('nominal', 'div0.5', 'div1.0')),
        'fig2': dict(role='reported', tilt=45.0, twist=45.0, oxide=16.0 * C45, along_beam=C45, rows=('nominal',))}
DEPTH = {15: 12000, 35: 20000, 80: 34000}
CAND = M.variants('B')
logf = open(os.path.join(here, 'compare_cai.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

def data_levels(fig, kev):
    d = np.loadtxt(os.path.join(DATA, '%s_sims_%dkeV.csv' % (fig, kev)), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    cmax = d[:, 1].max(); out = {}
    for k in range(1, 9):
        L = cmax - 0.5 * k
        if L < FLOOR:
            break
        r = M.deepest_crossing(d[:, 0], d[:, 1], L)
        if r is None:
            continue
        dk, i = r; slope = abs((d[i + 1, 1] - d[i, 1]) / max(d[i + 1, 0] - d[i, 0], 1e-9))
        out[k] = (dk * 1e4, np.hypot(d[i, 2], d[i, 3] / max(slope, 1e-9)) * 1e4)
    return cmax, out

def run(fig, kev, cand, row):
    cfg = FIGS[fig]; tilt, div = cfg['tilt'], 0.0
    if row.startswith('div'):
        div = float(row[3:])
    elif row.startswith('tilt'):
        tilt = float(row[4:])
    f = os.path.join(RUNS, '%s_%d_%s_%s.npz' % (fig, kev, cand, row))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], float(z['sec'])
    t = time.time()
    r = implant_si('B', kev, 1e13, tilt=tilt, twist=cfg['twist'], n_ions=ions, depth=DEPTH[kev] * (1.0 if fig != 'fig2' else 1.0),
                     oxide=cfg['oxide'], damage=False, divergence=div, **CAND[cand])
    ok = r.FIN[:, 4] == 0
    x = r.FIN[ok, 0] / cfg['along_beam']; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp, sec=time.time() - t)
    return x, grp, time.time() - t

res = {}
for fig, cfg in FIGS.items():
    for kev in (15, 35, 80):
        cmax, dl = data_levels(fig, kev)
        for row in cfg['rows']:
            sims = {}
            for cand in CAND:
                x, grp, sec = run(fig, kev, cand, row)
                sims[cand] = M.sim_levels_err(x, grp, DEPTH[kev] / cfg['along_beam'], sorted(dl))
            used = [k for k in sorted(dl) if all(np.isfinite(sims[c][k][0]) and sims[c][k][2] >= M.MIN_IONS for c in CAND)]
            log('%s %s B %d keV | %s | peak 10^%.2f | levels used %s (of %s)' % (fig, cfg['role'], kev, row, cmax, used, sorted(dl)))
            if used:
                log('   %-7s ' % 'SIMS' + ' '.join('%7.0f %15s' % (dl[k][0], '') for k in used))
            for cand in CAND:
                lv = {}
                for k in used:
                    ds, es, nb = sims[cand][k]; dd, ed = dl[k]
                    lv[k] = dict(d_sim=ds, e_sim=es, d_data=dd, e_data=ed, rel=ds / dd - 1, z=(ds - dd) / np.hypot(es, ed), beyond=nb)
                fits = bool(used) and all(abs(q['rel']) <= TOL for q in lv.values())
                res['%s|%d|%s|%s' % (fig, kev, row, cand)] = dict(levels=lv, fits=fits, role=cfg['role'])
                log('   %-7s ' % cand + ' '.join('%7.0f +- %-3.0f (%+5.1f %%)' % (lv[k]['d_sim'], lv[k]['e_sim'], 100 * lv[k]['rel']) for k in used)
                    + ('   FITS' if fits else '   -') + '   chi2 %.0f' % sum(q['z'] ** 2 for q in lv.values()))
json.dump(res, open(os.path.join(here, 'compare_cai.json'), 'w', newline='\n'), indent=1, default=float)

log('')
log('Decision (METRIC section 4): candidate fits = every used level within +-10 %% in depth')
def fits_all(cand, row, roles):
    return all(res['%s|%d|%s|%s' % (f, kev, row, cand)]['fits'] for f, c in FIGS.items() if c['role'] in roles and row in c['rows'] for kev in (15, 35, 80))
log('%-7s %-28s %-28s %s' % ('', 'nominal: decision / veto', 'fits all six (nominal)', 'sensitivity rows: decision+veto fit'))
ok1 = []
for cand in CAND:
    d = [res['fig1|%d|nominal|%s' % (kev, cand)]['fits'] for kev in (15, 35, 80)]; v = [res['fig3|%d|nominal|%s' % (kev, cand)]['fits'] for kev in (15, 35, 80)]
    allsix = all(d) and all(v)
    if allsix:
        ok1.append(cand)
    sens = {row: fits_all(cand, row, ('decision', 'veto')) for row in ('div0.5', 'div1.0')}
    sens['tilt0.5'] = all(res['fig1|%d|tilt0.5|%s' % (kev, cand)]['fits'] for kev in (15, 35, 80))
    log('%-7s %-28s %-28s %s' % (cand, '%s / %s' % (''.join('Y' if q else 'n' for q in d), ''.join('Y' if q else 'n' for q in v)), 'YES' if allsix else 'no', sens))
log('DECISION: ' + ('candidate %s is the only one fitting all decision and veto curves in the nominal row (rule 3, sensitivity, to be read from the table above)' % ok1[0]
                    if len(ok1) == 1 else 'no candidate chosen (%d candidates fit all six curves in the nominal row)' % len(ok1)))
