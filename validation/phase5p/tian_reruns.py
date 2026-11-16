"""Phase 5p, part A: the boron curves of Tian et al. 1998 (Phase 5a data and metric) with the default srim
stopping (cached runs of Phases 5a / 5b) and with the preset 'boron_imsil' (new runs), for the statistical
dose model and for KADM with amorphous_is_si.  Fixed in validation/phase5p/METRIC.md.
usage: python validation/phase5p/tian_reruns.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
R5A = os.path.join(here, '..', 'phase5a', 'runs'); R5B = os.path.join(here, '..', 'phase5b', 'runs')
IONS, NW = 64000, 32
CURVES = ['fig10b_sims_1e13', 'fig10a_sims_5e14', 'fig10a_sims_2e15', 'fig10a_sims_8e15', 'fig9a_sims_15keV', 'fig9a_sims_35keV', 'fig9a_sims_80keV']
logf = open(os.path.join(here, 'tian_reruns.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def get(curve, model, stop):
    """stopped depths and jackknife groups"""
    cfg = M.CURVES[curve]
    if stop == 'srim':
        f = os.path.join(R5A, '%s__srim__stat__nominal.npz' % curve) if model == 'stat' else os.path.join(R5B, '%s__kadm_si_%d.npz' % (curve, NW))
        if os.path.exists(f):
            z = np.load(f); return z['x'], z['grp'], 'cached'
    f = os.path.join(RUNS, '%s__%s__%s.npz' % (curve, model, stop))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], 'cached here'
    kw = dict(preset='boron_imsil') if stop == 'preset' else {}
    t = time.time()
    if model == 'stat':
        r = implant_si(cfg['ion'], cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=IONS, depth=cfg['depth'], **kw)
        F = r.FIN; grp = np.arange(len(F)) % 20
    else:
        r = C.implant_kadm(cfg['ion'], cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_windows=NW, depth=cfg['depth'], amorphous_is_si=True, **kw)
        F = r.FIN; grp = np.arange(len(F)) // r.ions_per_window
    ok = F[:, 4] == 0
    np.savez_compressed(f, x=F[ok, 0], grp=grp[ok]); log('   run %s %s %s: %.0f s' % (curve, model, stop, time.time() - t))
    return F[ok, 0], grp[ok], 'new'


res = {}
for curve in CURVES:
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve)
    for model in ('stat', 'kadm'):
        if curve == 'fig10b_sims_1e13' and model == 'kadm':
            continue                                              # 1e13: damage negligible; one damage model is enough
        S = {}
        for stop in ('srim', 'preset'):
            x, grp, src = get(curve, model, stop)
            S[stop] = M.sim_levels_err(x, grp, cfg['depth'], sorted(dl))
        log('%s (%s %g keV, %g cm^-2, %g/%g) | %s' % (curve, cfg['ion'], cfg['kev'], cfg['dose'], cfg['tilt'], cfg['twist'], model))
        rows = {}
        for stop in ('srim', 'preset'):
            used = [k for k in sorted(dl) if np.isfinite(S[stop][k][0]) and S[stop][k][2] >= M.MIN_IONS]
            rows[stop] = {k: dict(d=S[stop][k][0], e=S[stop][k][1], rel=S[stop][k][0] / dl[k][0] - 1,
                                  z=(S[stop][k][0] - dl[k][0]) / np.hypot(S[stop][k][1], dl[k][1])) for k in used}
        ks = sorted(set(rows['srim']) | set(rows['preset']))
        log('   level k      ' + ' '.join('%16d' % k for k in ks))
        log('   SIMS (A)     ' + ' '.join('%9.0f +- %-3.0f' % dl[k] for k in ks))
        for stop in ('srim', 'preset'):
            log('   %-12s ' % stop + ' '.join(('%7.0f (%+5.1f %%)' % (rows[stop][k]['d'], 100 * rows[stop][k]['rel'])) if k in rows[stop] else '%16s' % '-' for k in ks))
        common = [k for k in ks if k in rows['srim'] and k in rows['preset']]
        if common:
            rs = np.sqrt(np.mean([rows['srim'][k]['rel'] ** 2 for k in common])); rp = np.sqrt(np.mean([rows['preset'][k]['rel'] ** 2 for k in common]))
            verdict = 'EQUAL' if abs(rs - rp) < 0.01 else ('BETTER' if rp < rs else 'WORSE')
            log('   common levels %s: RMS depth error srim %.1f %%, preset %.1f %% -> preset %s; mean error %+.1f %% -> %+.1f %%; RMS z %.1f -> %.1f'
                % (common, 100 * rs, 100 * rp, verdict, 100 * np.mean([rows['srim'][k]['rel'] for k in common]), 100 * np.mean([rows['preset'][k]['rel'] for k in common]),
                   np.sqrt(np.mean([rows['srim'][k]['z'] ** 2 for k in common])), np.sqrt(np.mean([rows['preset'][k]['z'] ** 2 for k in common]))))
            res['%s|%s' % (curve, model)] = dict(levels=common, rms_srim=rs, rms_preset=rp, verdict=verdict, rows=rows)
json.dump(res, open(os.path.join(here, 'tian_reruns.json'), 'w', newline='\n'), indent=1, default=float)
log('')
log('summary (RMS depth error over common levels, srim -> preset)')
for k, v in res.items():
    log('   %-28s %5.1f %% -> %5.1f %%   %s' % (k, 100 * v['rms_srim'], 100 * v['rms_preset'], v['verdict']))
