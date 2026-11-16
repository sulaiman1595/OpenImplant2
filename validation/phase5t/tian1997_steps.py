"""Phase 5t: the Phase 5e comparison of implant_si(damage_model='tian1997') with 50 and 400 dose steps
(validation/phase5t/METRIC.md).  Runs cached in validation/phase5t/runs (not in git); the default model
('mcimpl') at 50 / 400 steps comes from the Phase 5a / 5s runs.
usage: python validation/phase5t/tian1997_steps.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
R5A = os.path.join(here, '..', 'phase5a', 'runs'); R5S = os.path.join(here, '..', 'phase5s', 'runs')
IONS = 64000; AT = (0.90, 0.95, 0.99)
VALID = {'B': 50, 'P': 100, 'As': 150}
logf = open(os.path.join(here, 'tian1997_steps.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def tian(curve, a, nb):
    cfg = M.CURVES[curve]; f = os.path.join(RUNS, '%s__tian%.2f__b%d.npz' % (curve, a, nb))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    t = time.time()
    r = C.implant_si(cfg['ion'], cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=IONS, depth=cfg['depth'],
                     damage_model='tian1997', amorphous_at=a, n_batches=nb)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run %s tian1997 at %.2f, %d steps: %.0f s' % (curve, a, nb, time.time() - t))
    return x, grp


def mcimpl(curve, nb):
    f = os.path.join(R5A, '%s__srim__stat__nominal.npz' % curve) if nb == 50 else os.path.join(R5S, '%s__srim__b%d.npz' % (curve, nb))
    z = np.load(f); return z['x'], z['grp']


res = {}
curves = [c for c, cfg in M.CURVES.items() if cfg['role'] in ('veto', 'consistency')]
near = [c for c in curves if M.CURVES[c]['tilt'] <= 1]
for nb in (50, 400):
    log('')
    log('=== %d dose steps: depth (A) at C_max x 10^(-k/2); z against SIMS in brackets; %d ions; * = energy above the stated validity of the model' % (nb, IONS))
    log('%-19s %2s %14s %22s ' % ('curve', 'k', 'SIMS', 'mcimpl') + ' '.join('%22s' % ('tian1997 at %.2f' % a) for a in AT))
    zs = {'mcimpl': [], **{a: [] for a in AT}}; rel = {'mcimpl': [], **{a: [] for a in AT}}
    for curve in curves:
        cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
        S = {a: M.sim_levels_err(*tian(curve, a, nb), cfg['depth'], ks) for a in AT}
        S['mcimpl'] = M.sim_levels_err(*mcimpl(curve, nb), cfg['depth'], ks)
        star = '*' if cfg['kev'] > VALID[cfg['ion']] else ' '
        for k in ks:
            if not all(np.isfinite(S[m][k][0]) and S[m][k][2] >= M.MIN_IONS for m in S):
                continue
            dd, ed = dl[k]; row = '%-18s%s %2d %7.0f +- %-4.0f ' % (curve, star, k, dd, ed)
            for m in ('mcimpl',) + AT:
                ds, es, _ = S[m][k]; z = (ds - dd) / np.hypot(es, ed); zs[m].append(z)
                row += '%7.0f +- %-4.0f (%+5.1f) ' % (ds, es, z)
                if curve in near:
                    rel[m].append(ds / dd - 1)
            log(row)
    out = {str(m): dict(median_abs_z=float(np.median(np.abs(zs[m]))), within3=int(sum(abs(z) < 3 for z in zs[m])), n=len(zs[m]),
                        near_axis_mean_rel=float(np.mean(rel[m])), near_axis_n=len(rel[m])) for m in zs}
    res[str(nb)] = out
    log('levels compared with all models: %d; median |z|: ' % len(zs['mcimpl']) + ', '.join('%s %.1f' % (m, out[str(m)]['median_abs_z']) for m in zs))
    log('levels with |z| < 3: ' + ', '.join('%s %d' % (m, out[str(m)]['within3']) for m in zs))
    log('near-axis curves (%d levels), mean relative depth error: ' % len(rel['mcimpl']) + ', '.join('%s %+.1f %%' % (m, 100 * out[str(m)]['near_axis_mean_rel']) for m in zs))
o = res['400']
worse = all(o[str(a)]['median_abs_z'] > o['mcimpl']['median_abs_z'] for a in AT); better = all(o[str(a)]['median_abs_z'] < o['mcimpl']['median_abs_z'] for a in AT)
log('')
log("STATEMENT (400 steps): 'tian1997' is %s than the default dose model" % ('WORSE' if worse else 'BETTER' if better else 'UNDECIDED (neither better nor worse for all three amorphous_at)'))

log('')
log('=== convergence check, tian1997 at 0.95, near-axis curves: 400 against 800 steps')
for curve in near:
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
    a4 = M.sim_levels_err(*tian(curve, 0.95, 400), cfg['depth'], ks); a8 = M.sim_levels_err(*tian(curve, 0.95, 800), cfg['depth'], ks)
    use = [k for k in ks if all(np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS for s in (a4, a8))]
    log('%-18s ' % curve + '  '.join('k%d: %.0f +- %.0f / %.0f +- %.0f (%+.1f %%)' % (k, a4[k][0], a4[k][1], a8[k][0], a8[k][1], 100 * (a8[k][0] / a4[k][0] - 1)) for k in use))

sys.path.insert(0, os.path.join(here, '..', 'phase5c'))
sys.argv = sys.argv[:1]
import rbs_compare as R                                   # re-prints its own table (unchanged)
xc = (np.arange(100) + 0.5) * R.DEPTH / 100
for nb in (50, 400):
    log('')
    log('=== (b) %d dose steps. As 50 keV 7/30: layer thickness (A) from 100 N/N_alpha, edge 85-25 %% extrapolated to 100 %%; RBS 338 +- 12 (1e14), 562 +- 12 (5e14); 5 seeds' % nb)
    for dose, ref in ((2e13, None), (5e13, None), (1e14, 338.0), (2e14, None), (5e14, 562.0)):
        row = '    %.0e ' % dose
        for a in AT:
            t = []
            for sd in range(5):
                r = C.implant_si('As', 50, dose, tilt=7, twist=30, n_ions=6400, depth=R.DEPTH, damage_model='tian1997', amorphous_at=a, seed=(sd, sd), n_batches=nb)
                q = R.thickness(xc, np.minimum(100.0 * r.frenkel / r.n_sat, 100.0))
                t.append(q[0] if q else np.nan)
            t = np.array(t)
            if np.all(np.isfinite(t)):
                e = t.std(ddof=1)
                row += ' | at %.2f: %4.0f +- %-3.0f' % (a, t.mean(), e) + (' (z %+5.1f)' % ((t.mean() - ref) / np.hypot(e, 12.0)) if ref else '%10s' % '')
                res.setdefault('rbs', {})['%d|%g|%.2f' % (nb, dose, a)] = (float(t.mean()), float(e))
            else:
                row += ' | at %.2f: none (max %3.0f %%)   ' % (a, 100 * r.frenkel.max() / r.n_sat)
        log(row)
json.dump(res, open(os.path.join(here, 'tian1997_steps.json'), 'w', newline='\n'), indent=1, default=float)
