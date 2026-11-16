"""Phase 5s, addition beyond METRIC.md (made after steps.py was read): 800 dose steps on the four curves
where 200 and 400 steps differ by more than 3 % at some level and agree only through the 2-sigma clause.
Imports steps.py for its run cache (that re-reads the cached runs and rewrites steps.log identically).
usage: python validation/phase5s/steps800.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
import steps as S
logf = open(os.path.join(here, 'steps800.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

for curve, stop in (('fig1a_sims_1_0', 'srim'), ('fig9a_sims_15keV', 'preset'), ('fig9a_sims_35keV', 'preset'), ('fig9a_sims_80keV', 'preset')):
    cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
    log('%s | %s' % (curve, stop))
    for nb in (200, 400, 800):
        x, grp = S.get(curve, stop, nb); s = M.sim_levels_err(x, grp, cfg['depth'], ks)
        use = [k for k in ks if np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS]
        rel = [s[k][0] / dl[k][0] - 1 for k in use]
        log('   %3d steps: ' % nb + ' '.join('%6.0f +- %-3.0f(%+5.1f%%)' % (s[k][0], s[k][1], 100 * (s[k][0] / dl[k][0] - 1)) for k in use)
            + '   RMS %.1f %%, mean %+.1f %%' % (100 * np.sqrt(np.mean(np.square(rel))), 100 * np.mean(rel)))
