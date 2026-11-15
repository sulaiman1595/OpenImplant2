"""Phase 5r preconditions (METRIC.md), no SIMS data involved:
 1. de-channeling probability against dose for the candidates, from the generated-defect profile of a
    damage-free run (the feedback of the damage on the ions is left out: an orientation, not a result);
 2. dose-step check: panel c, 1.5e15, oxide 0, D1 and D3 with 50 / 200 / 400 steps.
usage: python validation/phase5r/predisclosure.py [ions]
"""
import json, os, sys
import numpy as np
import common as K
from openimplant import crystal as C
ions = int(sys.argv[1]) if len(sys.argv) > 1 else 51200
logf = open(os.path.join(K.here, 'predisclosure.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

log('1. De-channeling probability against dose (P 25 keV, [100], oxide 0, P1 stopping; generation profile of a')
log('   damage-free run of 12,800 ions; C = N_sat (1 - exp(-f_rec G / N_sat)); PD = min(2 C / rho, 1))')
r = C.implant_si('P', 25, 1.5e13, tilt=0, twist=0, n_ions=12800, depth=K.DEPTH, damage=False, n_batches=50, **K.STOP)
# generated pairs per cm^3 per unit dose in each 80 A bin
g1 = r.T[:, 2, :].sum(axis=0) / 12800 / (r.binw * 1e-8)
ipk = int(np.argmax(g1)); z = r.depth_grid
log('   generated pairs per ion: %.0f; peak of the generation profile at %.0f A: %.3g cm^-3 per (ion cm^-2)' % (g1.sum() * r.binw * 1e-8, z[ipk], g1[ipk]))
sets = {'D0': (1.0, 2e22, 2e22), 'D1': (0.8, K.N_SI, 2e22), 'D2': (0.8, K.N_SI, K.N_SI), 'D3': (0.8, K.N_SI, 2 * K.N_SI)}
tab = {}
for where, i in (('at the damage peak', ipk), ('at 1000 A', int(np.argmin(abs(z - 1000)))), ('at 2000 A', int(np.argmin(abs(z - 2000))))):
    log('   %s (%.0f A):' % (where, z[i]))
    log('   dose      ' + ''.join('%8s' % c for c in sets))
    for dose in (1.5e13, 5e13, 1.5e14, 5e14, 1.5e15):
        row = []
        for c, (fr, ns, rho) in sets.items():
            cc = ns * (1 - np.exp(-fr * g1[i] * dose / ns)); row.append(min(2 * cc / rho, 1.0))
        tab['%s|%g' % (where, dose)] = row
        log('   %-9.1e ' % dose + ''.join('%8.3f' % v for v in row))

log('')
log('2. Dose steps (panel c, 1.5e15, oxide 0): ratio to the own lowest-dose 1e17 depth, %d ions' % ions)
res = {}
for cand in ('D1', 'D3'):
    prev = None
    for nb in (50, 200, 400):
        o, ref = K.ratios('c', 'high', cand, 'ox0', ions, nb, log)
        res['%s|%d' % (cand, nb)] = {('%g' % L): o[L][:2] for L in o}
        line = '   %s  %3d steps: d_ref %.0f A; ' % (cand, nb, ref) + '  '.join('%.0e: %.3f +- %.3f' % (L, o[L][0], o[L][1]) for L in o)
        if prev is not None:
            ok = all(abs(o[L][0] / prev[L][0] - 1) <= 0.03 or abs(o[L][0] - prev[L][0]) <= 2 * np.hypot(o[L][1], prev[L][1]) for L in (3e18, 3e17)
                     if np.isfinite(o[L][0]) and np.isfinite(prev[L][0]))
            line += '   | against the previous step number: ' + ('AGREES' if ok else 'DIFFERS') + ' (%s)' % ', '.join(
                '%.0e %+.1f %%' % (L, 100 * (o[L][0] / prev[L][0] - 1)) for L in (3e18, 3e17))
        log(line); prev = o
json.dump(dict(pd=tab, steps=res), open(os.path.join(K.here, 'predisclosure.json'), 'w', newline='\n'), indent=1, default=float)
