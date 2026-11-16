"""Phase 5bd, ADDITIONS after the result (not judged; no new runs): cross-checks of the reading against data used before,
and the absolute scale.                                        usage: python validation/phase5bd/addition.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
K = {}
for l in open(os.path.join(root, 'data', 'klein1991', 'fig3a_crossings.csv')):
    q = l.strip().split(',')
    if not l.startswith('#') and q[0] != 'dose':
        K.setdefault(q[0], {})[float(q[1])] = float(q[2])
log('(1) the 1e13 chain against Klein 1990 Fig. 3 (Phase 5aw: 15 keV, tilt 0: 253.3 / 280.3 / 296.0 nm at 1e17 / 10^16.5 / 1e16)')
for L in (18.5, 18.0):
    a = L + np.log10(1e13 / 5e14); d = float(np.interp(-a, [-17.0, -16.5, -16.0], [253.3, 280.3, 296.0]))
    log('    normalised 10^%.1f = absolute 10^%.2f: this figure %.1f nm, Klein 1990 interpolated %.1f nm (%+.1f %%)' % (L, a, K['1e13'][L], d, 100 * (K['1e13'][L] / d - 1)))
log('    -> the same curve within 1.3 %: the 1e13 curve of this phase is NOT independent of Phases 5aw / 5ax; calibration and normalisation confirmed')
d = np.loadtxt(os.path.join(root, 'data', 'tian1998', 'fig9a_sims_15keV.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
log('(2) the 8e15 chain against Tian 1998 Fig. 9(a) (boron 15 keV, 8e15, labelled 1 / 0; used in Phases 5p, 5s on a bare surface at tilt 1)')
for L in (18.5, 18.0, 17.5):
    a = L + np.log10(8e15 / 5e14); t = M.deepest_crossing(d[:, 0], d[:, 1], a)[0] * 1000.0
    log('    normalised 10^%.1f = absolute 10^%.2f: this figure %.1f nm, Tian %.1f nm (%+.1f %%)' % (L, a, K['8e15'][L], t, 100 * (K['8e15'][L] / t - 1)))
log('    -> Tian\'s curve is 3-5 % shallower: the same implant condition, probably the same or a sister measurement (SIMS depth within 5 %): not independent')
x = np.load(os.path.join(here, 'runs', 'B15_8e15_row0.npz'))['x']; h = np.histogram(x, np.arange(0, 6000, 25.0))[0] * 5e14 / (819200 * 25e-8); hs = np.convolve(h, np.ones(3) / 3, mode='same')
log('(3) absolute scale, 8e15: simulated maximum of the normalised profile (verdict setting, three-bin mean) %.2e at %.0f A; the top of the 8e15 SIMS chain in the figure is at about 10^19.84 = 6.9e19 near 60 nm (read from the frame and the 1e19 tick; by eye)' % (hs.max(), 25.0 * hs.argmax() + 12.5))
