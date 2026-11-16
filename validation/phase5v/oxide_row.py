"""Phase 5v, addition beyond METRIC.md (made after tian_inter.log was read): the five near-axis high-dose
curves with a 16 A surface oxide, the thickness Cai et al. state for the UT Austin boron samples
(Phase 5f); Tian et al. 1998 do not state an oxide for these curves, so this is a sensitivity row,
not a nominal condition.  REF and J2 as in tian_inter.py, 400 dose steps, 64,000 ions.
usage: python validation/phase5v/oxide_row.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); IONS = 64000; N_SI = 8.0 / C.A_SI ** 3 * 1e24; OX = 16.0
STOP = {'B': dict(preset='boron_imsil'), 'P': dict(stopping='hobler', hobler_table='imsil'), 'As': {}}
J2 = {'B': (0.3, 4e21), 'P': (0.8, N_SI), 'As': (2.0, 5e22)}
logf = open(os.path.join(here, 'oxide_row.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def get(curve, model):
    cfg = M.CURVES[curve]; ion = cfg['ion']; f = os.path.join(RUNS, '%s__%s__ox16__b400.npz' % (curve, model))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(STOP[ion])
    if model == 'J2':
        kw.update(dechanneling='interstitial', vacancy_sites='remove', f_rec=J2[ion][0], n_sat=J2[ion][1])
    r = C.implant_si(ion, cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=IONS, depth=cfg['depth'], oxide=OX, n_batches=400, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp)
    return x, grp


log('near-axis high-dose curves with %g A oxide (sensitivity row): depth error per level against SIMS' % OX)
for curve in [c for c, cfg in M.CURVES.items() if cfg['role'] != 'excluded' and cfg['tilt'] <= 1 and cfg['dose'] > 1e13]:
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
    log('%s (%s %g keV, %g cm^-2, %g/%g)' % (curve, cfg['ion'], cfg['kev'], cfg['dose'], cfg['tilt'], cfg['twist']))
    for m in ('REF', 'J2'):
        s = M.sim_levels_err(*get(curve, m), cfg['depth'] + OX, ks)
        use = [k for k in ks if np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS]
        rel = [s[k][0] / dl[k][0] - 1 for k in use]
        log('   %-4s ' % m + ' '.join('k%d %6.0f +- %-3.0f(%+5.1f%%)' % (k, s[k][0], s[k][1], 100 * r) for k, r in zip(use, rel))
            + '   RMS %.1f %%, mean %+.1f %%' % (100 * np.sqrt(np.mean(np.square(rel))), 100 * np.mean(rel)))
