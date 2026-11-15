"""Phase 5q, DIAGNOSTIC (not a model, nothing is fitted or chosen): is KADM's too-shallow boron tail at
8e15 cm^-2 caused by its early amorphisation?  Tian et al. 1998 place the boron amorphisation at about
7e15 cm^-2 (medium beam current); implant_kadm amorphises boron between 1e15 and 3e15 (onset_flux.log).
Here the amorphisation criterion (10 % of the atom density per cell, Tian sect. II-D) is varied by
wrapping kadm.geometry (no change of the package): 0.10 (the model), 0.30, and switched off (1e9).
Cases: the three Fig. 9(a) curves (B 15 / 35 / 80 keV, 8e15, tilt 1 / twist 0), preset 'boron_imsil',
amorphous_is_si=True, 32 windows; quantities of the Phase 5a metric, ion count per candidate.
If the tails come back when amorphisation is delayed or off, the remaining 7-13 % deficit of Phase 5p is
a consequence of the early amorphisation (too much damage retained for boron), not of the dechanneling
rules.  usage: python validation/phase5q/amorph_switch.py
"""
import functools, json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
from openimplant.kernels import kadm as KD
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
logf = open(os.path.join(here, 'amorph_switch.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
GEOM = KD.geometry; NW = 32
FRACS = (0.10, 0.30, 1e9)


def run(curve, frac):
    cfg = M.CURVES[curve]; f = os.path.join(RUNS, '%s__frac%g.npz' % (curve, frac))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], float(z['thick']), float(z['amax'])
    KD.geometry = functools.partial(GEOM, amorph_fraction=frac)
    t = time.time()
    try:
        r = C.implant_kadm(cfg['ion'], cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_windows=NW, depth=cfg['depth'],
                           amorphous_is_si=True, preset='boron_imsil')
    finally:
        KD.geometry = GEOM
    af = r.amorphous_fraction(); z = (np.arange(len(af)) + 0.5) * r.binw
    thick = float(z[af >= 0.5].max() + 0.5 * r.binw) if (af >= 0.5).any() else 0.0
    ok = r.FIN[:, 4] == 0; grp = np.arange(len(r.FIN)) // r.ions_per_window
    np.savez_compressed(f, x=r.FIN[ok, 0], grp=grp[ok], thick=thick, amax=float(af.max()))
    log('   run %s criterion %g: %.0f s' % (curve, frac, time.time() - t))
    return r.FIN[ok, 0], grp[ok], thick, float(af.max())


res = {}
for curve in ('fig9a_sims_15keV', 'fig9a_sims_35keV', 'fig9a_sims_80keV'):
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve)
    log('%s (B %g keV, 8e15, 1/0), preset stopping' % (curve, cfg['kev']))
    log('   level k                         ' + ' '.join('%16d' % k for k in sorted(dl)))
    log('   SIMS (A)                        ' + ' '.join('%9.0f +- %-3.0f' % dl[k] for k in sorted(dl)))
    for frac in FRACS:
        x, grp, thick, amax = run(curve, frac)
        S = M.sim_levels_err(x, grp, cfg['depth'], sorted(dl))
        used = [k for k in sorted(dl) if np.isfinite(S[k][0]) and S[k][2] >= M.MIN_IONS]
        rel = {k: S[k][0] / dl[k][0] - 1 for k in used}
        name = 'criterion %s (layer %4.0f A)' % ('off ' if frac > 1e6 else '%.2f' % frac, thick)
        log('   %-31s ' % name + ' '.join(('%7.0f (%+5.1f %%)' % (S[k][0], 100 * rel[k])) if k in rel else '%16s' % '-' for k in sorted(dl))
            + '   mean %+.1f %%' % (100 * np.mean(list(rel.values()))))
        res['%s|%g' % (curve, frac)] = dict(rel=rel, thick=thick, amax=amax)
json.dump(res, open(os.path.join(here, 'amorph_switch.json'), 'w', newline='\n'), indent=1, default=float)
