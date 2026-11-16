"""Phase 5ai: Herzog et al. 1995, panel a at three wafer rotations (Part B) and the SIMS integrals of panels a and c
against the stated dose (Part A), as fixed in validation/phase5ai/METRIC.md.  Runs cached in validation/phase5ai/runs.
usage: python validation/phase5ai/twist_scale.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, os.path.join(here, '..', 'phase5r'))
import common as K
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NG = 20; TOL = 0.10; PXERR = 5.0
CAL = json.load(open(os.path.join(here, 'calib.json')))['panels']
LEV = {'low': (3e17, 1e17, 3e16), 'mid': (3e18, 1e18, 3e17, 1e17), 'high': (3e19, 1e19, 3e18, 1e18, 3e17, 1e17)}
DOSE = {'a': {'low': 1.3e13, 'mid': 1.2e14, 'high': 1.2e15}, 'c': {'low': 1.5e13, 'mid': 1.5e14, 'high': 1.5e15}}
TILT = {'a': 7.0, 'c': 0.0}
logf = open(os.path.join(here, 'twist_scale.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(panel, dname, cand, ox, twist):
    f = os.path.join(RUNS, '%s_%s_%s_ox%g_tw%g.npz' % (panel, dname, cand, ox, twist))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(K.STOP); kw.update(K.CAND[cand]); t = time.time()
    r = C.implant_si('P', 25, DOSE[panel][dname], tilt=TILT[panel], twist=twist, n_ions=IONS, depth=K.DEPTH, oxide=ox, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s %s %s ox%g tw%g: %.0f s' % (panel, dname, cand, ox, twist, time.time() - t), flush=True)
    return x, grp


def sims_levels(dname):
    d = np.loadtxt(os.path.join(K.DATA, 'a_sims_%sdose.csv' % dname), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    if dname == 'low':
        d = d[d[:, 0] > 0.02]
    out = {}
    for L in LEV[dname]:
        r = K.M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L))
        if r is not None:
            out[L] = r[0]
    return out


def depths(x, grp, dose, levels, scale=1.0):
    def one(xx, nn):
        q = K.level_depths(xx, nn, dose * scale, levels); return np.array([q[L] for L in levels])
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0)), [int(np.count_nonzero(x >= q)) if np.isfinite(q) else 0 for q in full]


res = {}
log('Phase 5ai, Part B: panel a (tilt 7), P 25 keV, %d ions, IMSIL P stopping; D0 = default dose model, D3 = weak rule; difference from SIMS at absolute levels' % IONS)
for dname in ('low', 'mid', 'high'):
    sd = sims_levels(dname); log('SIMS %s dose (%.1e): ' % (dname, DOSE['a'][dname]) + ', '.join('%.0e: %.0f A' % (L, sd[L]) for L in sd))
count = {}
for twist in (0.0, 22.5, 45.0):
    log('')
    log('=== twist %g' % twist)
    for ox in (0.0, 10.0):
        for cand in ('D0', 'D3'):
            for dname in ('low', 'mid', 'high'):
                sd = sims_levels(dname); levels = tuple(sd); x, grp = run('a', dname, cand, ox, twist)
                d, e, nb = depths(x, grp, DOSE['a'][dname], levels); rel = d / np.array([sd[L] for L in levels]) - 1
                ok = [bool(np.isfinite(a) and n >= 20 and abs(r) <= TOL) for a, r, n in zip(d, rel, nb)]
                count[(twist, ox, cand, dname)] = (sum(ok), len(ok))
                res['%g|%g|%s|%s' % (twist, ox, cand, dname)] = dict(levels=list(levels), depth=d.tolist(), err=e.tolist(), rel=rel.tolist(), ions=nb)
                log('   oxide %2g A %s %-4s ' % (ox, cand, dname) + ' | '.join(('%+.1f +- %.1f %%' % (100 * r, 100 * b / sd[L])) if np.isfinite(a) else 'not crossed' for a, b, r, L in zip(d, e, rel, levels))
                    + '   [%d of %d within 10 %%]' % count[(twist, ox, cand, dname)])
log('')
log('=== statements')
robust = True
for twist in (0.0, 22.5, 45.0):
    holds = True
    for ox in (0.0, 10.0):
        n0 = count[(twist, ox, 'D0', 'mid')][0] + count[(twist, ox, 'D0', 'high')][0]; n3 = count[(twist, ox, 'D3', 'mid')][0] + count[(twist, ox, 'D3', 'high')][0]
        holds = holds and n3 > n0
        log('   twist %4g oxide %2g A: mid + high dose levels within 10 %%: D0 %d, D3 %d of 10' % (twist, ox, n0, n3))
    comp = [(ox, c) for ox in (0.0, 10.0) for c in ('D0', 'D3') if count[(twist, ox, c, 'low')][0] == count[(twist, ox, c, 'low')][1]]
    log('   twist %4g: "weak rule closer at the higher doses" %s; lowest dose %s' % (twist, 'HOLDS' if holds else 'does not hold', ('COMPATIBLE (%s)' % ', '.join('%s oxide %g' % (c, ox) for ox, c in comp)) if comp else 'not compatible'))
    robust = robust and holds; res['holds|%g' % twist] = holds; res['compatible|%g' % twist] = bool(comp)
log('   ROBUST over the three twists: %s' % ('yes' if robust else 'no'))

log('')
log('Phase 5ai, Part A: SIMS integral (read surface part + digitised part) against the stated dose and against the simulation (P1 D0, twist 0)')
pk = [l.strip().split(',') for l in open(os.path.join(K.DATA, 'peak_points.csv')) if l[0] in 'ac' and l[1] == ',']
for panel in ('a', 'c'):
    cal = CAL[panel]
    for dname in ('low', 'mid', 'high'):
        dose = DOSE[panel][dname]
        p = np.array([(float(q[2]), float(q[3])) for q in pk if q[0] == panel and q[1] == dname]); px = cal['kx'] * p[:, 0] + cal['cx']; py = cal['ky'] * p[:, 1] + cal['cy']
        d = np.loadtxt(os.path.join(K.DATA, '%s_sims_%sdose.csv' % (panel, dname)), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
        if (panel, dname) == ('a', 'low'):
            d = d[d[:, 0] > 0.02]
        if (panel, dname) == ('c', 'low'):                    # the read points fill the part hidden under the staircase
            d = d[(d[:, 0] > px[2]) & ((d[:, 0] < px[3]) | (d[:, 0] > px[-1]))]; allx = np.concatenate([px, d[:, 0]]); ally = np.concatenate([py, d[:, 1]])
        else:
            d = d[d[:, 0] > px[-1]]; allx = np.concatenate([px, d[:, 0]]); ally = np.concatenate([py, d[:, 1]])
        o = np.argsort(allx, kind='stable'); allx = allx[o]; ally = ally[o]; isread = np.concatenate([np.ones(len(px), bool), np.zeros(len(d), bool)])[o]
        def integ(shift):
            y = 10.0 ** (ally + shift * isread); return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(allx * 1e-4)))
        I = integ(0.0); dI = 0.5 * (integ(abs(cal['ky']) * PXERR) - integ(-abs(cal['ky']) * PXERR)); lo, hi = allx[0] * 1e4, allx[-1] * 1e4
        log('panel %s %-4s dose %.1e: window %.0f-%.0f A; maximum 10^%.2f; SIMS integral / dose = %.3f +- %.3f (reading); read part = %.0f %% of the integral'
            % (panel, dname, dose, lo, hi, ally.max(), I / dose, dI / dose, 100 * (integ(0.0) - float(np.sum((0.5 * (10.0 ** ally[1:] + 10.0 ** ally[:-1]) * np.diff(allx * 1e-4))[~(isread[1:] | isread[:-1])]))) / I))
        for ox in (0.0, 10.0):
            x, grp = run(panel, dname, 'D0', ox, 0.0)
            fr = np.count_nonzero((x >= lo) & (x <= hi)) / IONS; jk = np.array([np.count_nonzero((x[grp != g] >= lo) & (x[grp != g] <= hi)) / (IONS * (NG - 1) / NG) for g in range(NG)])
            efr = np.sqrt((NG - 1) / NG * np.sum((jk - jk.mean()) ** 2)); S = I / dose / fr
            res['scale|%s|%s|%g' % (panel, dname, ox)] = dict(sims_fraction=I / dose, reading=dI / dose, sim_fraction=fr, sim_err=float(efr), S=S)
            log('     oxide %2g A: simulation holds %.3f +- %.3f of the dose in the window; S = SIMS / simulation = %.3f +- %.3f   %s'
                % (ox, fr, efr, S, S * np.hypot(dI / I, efr / fr), 'agree' if 0.85 <= S <= 1.15 else 'DO NOT AGREE'))
json.dump(res, open(os.path.join(here, 'twist_scale.json'), 'w', newline='\n'), indent=1, default=float)
