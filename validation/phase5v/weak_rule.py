"""Phase 5v, second addition beyond METRIC.md (made after the result was seen): is the behaviour of the
interstitial mode a property of the mechanism or only of its strength?  With vacant sites removed, a lattice
partner is dropped with probability C / N_Si and random atoms are added at density C: in expectation the old
rule with rho_a = 2 N_Si.  W = old rule, rho_dechannel = 2 N_Si, default f_rec / N_sat (the numbers of J1, so
only the rule differs from J1).  Also: J2 with 1600 dose steps on the two boron curves where 400 and 800 differ.
usage: python validation/phase5v/weak_rule.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); IONS = 64000; N_SI = 8.0 / C.A_SI ** 3 * 1e24
STOP = {'B': dict(preset='boron_imsil'), 'P': dict(stopping='hobler', hobler_table='imsil'), 'As': {}}
J2 = {'B': (0.3, 4e21), 'P': (0.8, N_SI), 'As': (2.0, 5e22)}
logf = open(os.path.join(here, 'weak_rule.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def cached(name, fun):
    f = os.path.join(RUNS, name + '.npz')
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    r = fun(); ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp)
    return x, grp


log('W = old rule with rho_a = 2 N_Si against J1 = interstitial mode, vacant sites removed (same f_rec, N_sat, stopping; 400 steps)')
log('%-18s %-22s | RMS depth error against SIMS: W, J1 | mean: W, J1 | largest difference W - J1 over the levels' % ('curve', ''))
for curve, cfg in M.CURVES.items():
    if cfg['role'] == 'excluded':
        continue
    ion = cfg['ion']; cmax, dl = M.data_levels(curve); ks = sorted(dl)
    w = cached('%s__W__b400' % curve, lambda: C.implant_si(ion, cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=IONS, depth=cfg['depth'],
                                                          rho_dechannel=2 * N_SI, **STOP[ion]))
    z = np.load(os.path.join(RUNS, '%s__J1__b400.npz' % curve))
    sw = M.sim_levels_err(*w, cfg['depth'], ks); sj = M.sim_levels_err(z['x'], z['grp'], cfg['depth'], ks)
    use = [k for k in ks if all(np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS for s in (sw, sj))]
    rw = np.array([sw[k][0] / dl[k][0] - 1 for k in use]); rj = np.array([sj[k][0] / dl[k][0] - 1 for k in use])
    dmax = max(use, key=lambda k: abs(sw[k][0] / sj[k][0] - 1))
    log('%-18s %-2s %2g keV %5.0e %g/%-3g | %5.1f %%, %5.1f %% | %+5.1f %%, %+5.1f %% | k%d: %+.1f +- %.1f %%'
        % (curve, ion, cfg['kev'], cfg['dose'], cfg['tilt'], cfg['twist'], 100 * np.sqrt(np.mean(rw ** 2)), 100 * np.sqrt(np.mean(rj ** 2)), 100 * rw.mean(), 100 * rj.mean(),
           dmax, 100 * (sw[dmax][0] / sj[dmax][0] - 1), 100 * np.hypot(sw[dmax][1], sj[dmax][1]) / sj[dmax][0]))

log('')
log('J2, dose steps 400 / 800 / 1600 on the two boron curves where 400 and 800 differ')
for curve in ('fig9a_sims_35keV', 'fig9a_sims_80keV'):
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
    for nb in (400, 800, 1600):
        if nb == 1600:
            x, grp = cached('%s__J2__b1600' % curve, lambda: C.implant_si('B', cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=IONS, depth=cfg['depth'],
                                                                         n_batches=1600, dechanneling='interstitial', vacancy_sites='remove', f_rec=0.3, n_sat=4e21, preset='boron_imsil'))
        else:
            z = np.load(os.path.join(RUNS, '%s__J2__b%d.npz' % (curve, nb))); x, grp = z['x'], z['grp']
        s = M.sim_levels_err(x, grp, cfg['depth'], ks); use = [k for k in ks if np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS]
        rel = [s[k][0] / dl[k][0] - 1 for k in use]
        log('   %-17s %4d steps: ' % (curve, nb) + ' '.join('k%d %6.0f +- %-3.0f(%+5.1f%%)' % (k, s[k][0], s[k][1], 100 * r) for k, r in zip(use, rel)) + '   mean %+.1f %%' % (100 * np.mean(rel)))
