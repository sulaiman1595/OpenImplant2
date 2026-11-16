"""Phase 5v: implant_si(dechanneling='interstitial', vacancy_sites='remove') on the Tian 1998 SIMS curves
(validation/phase5v/METRIC.md).  Runs cached in validation/phase5v/runs (not in git); REF for boron and
arsenic from the Phase 5s runs.
usage: python validation/phase5v/tian_inter.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
R5S = os.path.join(here, '..', 'phase5s', 'runs')
IONS = 64000; N_SI = 8.0 / C.A_SI ** 3 * 1e24
STOP = {'B': dict(preset='boron_imsil'), 'P': dict(stopping='hobler', hobler_table='imsil'), 'As': {}}
INTER = dict(dechanneling='interstitial', vacancy_sites='remove')
J2 = {'B': (0.3, 4e21), 'P': (0.8, N_SI), 'As': (2.0, 5e22)}
logf = open(os.path.join(here, 'tian_inter.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def get(curve, model, nb=400):
    cfg = M.CURVES[curve]; ion = cfg['ion']
    if model == 'REF' and ion in ('B', 'As') and nb == 400:
        z = np.load(os.path.join(R5S, '%s__%s__b400.npz' % (curve, 'preset' if ion == 'B' else 'srim'))); return z['x'], z['grp']
    f = os.path.join(RUNS, '%s__%s__b%d.npz' % (curve, model, nb))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(STOP[ion])
    if model in ('J1', 'J2'):
        kw.update(INTER)
    if model == 'J2':
        kw.update(f_rec=J2[ion][0], n_sat=J2[ion][1])
    t = time.time()
    r = C.implant_si(ion, cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=IONS, depth=cfg['depth'], n_batches=nb, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run %s %s %d steps: %.0f s' % (curve, model, nb, time.time() - t))
    return x, grp


res = {}
curves = [c for c, cfg in M.CURVES.items() if cfg['role'] != 'excluded']
for curve in curves:
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
    S = {}
    for m in ('REF', 'J1', 'J2'):
        s = M.sim_levels_err(*get(curve, m), cfg['depth'], ks)
        S[m] = {k: s[k] for k in ks if np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS}
    log('%s (%s %g keV, %g cm^-2, %g/%g)' % (curve, cfg['ion'], cfg['kev'], cfg['dose'], cfg['tilt'], cfg['twist']))
    log('   level k   ' + ' '.join('%18d' % k for k in ks))
    log('   SIMS (A)  ' + ' '.join('%11.0f +- %-3.0f' % dl[k] for k in ks))
    out = {}
    for m in ('REF', 'J1', 'J2'):
        rel = {k: S[m][k][0] / dl[k][0] - 1 for k in S[m]}
        log('   %-9s ' % m + ' '.join(('%6.0f +- %-3.0f(%+5.1f%%)' % (S[m][k][0], S[m][k][1], 100 * rel[k])) if k in S[m] else '%18s' % '-' for k in ks))
        out[m] = dict(depth={k: S[m][k][0] for k in S[m]}, err={k: S[m][k][1] for k in S[m]}, rel=rel)
    for m in ('J1', 'J2'):
        common = [k for k in ks if k in S['REF'] and k in S[m]]
        rr = float(np.sqrt(np.mean([out['REF']['rel'][k] ** 2 for k in common]))); rm = float(np.sqrt(np.mean([out[m]['rel'][k] ** 2 for k in common])))
        v = 'EQUAL' if abs(rr - rm) < 0.01 else ('BETTER' if rm < rr else 'WORSE')
        out[m].update(common=common, rms_ref=rr, rms=rm, verdict=v, mean_ref=float(np.mean([out['REF']['rel'][k] for k in common])),
                      mean=float(np.mean([out[m]['rel'][k] for k in common])))
        log('   %s against REF on levels %s: RMS %.1f %% -> %.1f %% %s; mean %+.1f %% -> %+.1f %%' % (m, common, 100 * rr, 100 * rm, v, 100 * out[m]['mean_ref'], 100 * out[m]['mean']))
    res[curve] = out
log('')
log('summary: curve | RMS depth error against SIMS: REF -> J1, REF -> J2')
for curve in curves:
    o = res[curve]; cfg = M.CURVES[curve]
    log('   %-18s %-2s %2g keV %5.0e %g/%g | %5.1f %% -> %5.1f %% %-6s | %5.1f %% -> %5.1f %% %-6s' % (curve, cfg['ion'], cfg['kev'], cfg['dose'], cfg['tilt'], cfg['twist'],
        100 * o['J1']['rms_ref'], 100 * o['J1']['rms'], o['J1']['verdict'], 100 * o['J2']['rms_ref'], 100 * o['J2']['rms'], o['J2']['verdict']))
for ion in ('B', 'P', 'As'):
    cs = [c for c in curves if M.CURVES[c]['ion'] == ion]
    log('   %-2s: ' % ion + '; '.join('%s BETTER %d / EQUAL %d / WORSE %d' % (m, *(sum(res[c][m]['verdict'] == v for c in cs) for v in ('BETTER', 'EQUAL', 'WORSE'))) for m in ('J1', 'J2')))
near = [c for c in curves if M.CURVES[c]['tilt'] <= 1 and M.CURVES[c]['dose'] > 1e13]
log('   near-axis high-dose curves, mean depth error REF / J1 / J2: ' + '; '.join('%s %+.1f / %+.1f / %+.1f %%' % (c, 100 * res[c]['J1']['mean_ref'], 100 * res[c]['J1']['mean'], 100 * res[c]['J2']['mean']) for c in near))
log('')
log('convergence, 400 against 800 dose steps, J2, near-axis high-dose curves (levels used at both)')
for curve in near:
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
    a = M.sim_levels_err(*get(curve, 'J2', 400), cfg['depth'], ks); b = M.sim_levels_err(*get(curve, 'J2', 800), cfg['depth'], ks)
    use = [k for k in ks if all(np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS for s in (a, b))]
    ok = all(abs(b[k][0] / a[k][0] - 1) <= 0.03 or abs(b[k][0] - a[k][0]) <= 2 * np.hypot(a[k][1], b[k][1]) for k in use)
    log('   %-18s %s: ' % (curve, 'AGREE' if ok else 'DIFFER') + '  '.join('k%d %.0f +- %.0f / %.0f +- %.0f (%+.1f %%)' % (k, a[k][0], a[k][1], b[k][0], b[k][1], 100 * (b[k][0] / a[k][0] - 1)) for k in use))
    res[curve]['steps800'] = dict(agree=bool(ok))
json.dump(res, open(os.path.join(here, 'tian_inter.json'), 'w', newline='\n'), indent=1, default=float)
