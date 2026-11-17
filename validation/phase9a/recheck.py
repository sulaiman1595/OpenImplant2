"""Phase 9a: after the change of implant_si (the kernel was already regressed by regress.sh): the four cached unsplit
runs and the Phase 6a split run, bit for bit.  usage: python validation/phase9a/recheck.py > validation/phase9a/recheck.log"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..')); sys.path.insert(0, os.path.join(here, '..', 'phase6a')); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
from openimplant import crystal as C
import gate6a as G
V = os.path.join(here, '..')


def depths(r):
    return r.FIN[r.FIN[:, 4] == 0, 0]


z = np.load(os.path.join(V, 'phase5ax/runs/B15_t4_r30_ox10_div0.250.npz'))
r = C.implant_si('B', 15, 1e13, tilt=4.0, twist=30.0, n_ions=409600, depth=5000, oxide=10.0, divergence=0.25, preset='boron_imsil')
print('B 15 keV 1e13, 30 / 4, oxide 10 A, divergence 0.25 (Phase 5ax run): identical %s' % np.array_equal(depths(r), z['x']), flush=True)
z = np.load(os.path.join(V, 'phase5bd/runs/B15_8e15_row0.npz'))
r = C.implant_si('B', 15.0, 8e15, twist=0.0, n_ions=819200, depth=5000, preset='boron_imsil', oxide=10.0, divergence=0.25, tilt=0.0)
print('B 15 keV 8e15 on axis, oxide 10 A, damage (Phase 5bd run): identical %s' % np.array_equal(depths(r), z['x']), flush=True)
z = np.load(os.path.join(V, 'phase5ay/runs/BF2_35_1e14_t8_r30_V.npz'))
r = C.implant_si('BF2', 35.0, 1e14, tilt=8.0, twist=30.0, bf2_damage='bohmayr', oxide=10.0, divergence=0.25, temperature=253.0, preset='boron_imsil', n_ions=102400, depth=4000)
print('BF2 35 keV 1e14, 8 / 30, model A, 253 K (Phase 5ay run): identical %s' % np.array_equal(depths(r), z['x']), flush=True)
z = np.load(os.path.join(V, 'phase5ba/runs/As180_t2_r22_P_div0.25.npz'))
r = C.implant_si('As', 180, 1e14, tilt=2.0, twist=22.0, n_ions=819200, depth=16000, oxide=10.0, divergence=0.25, preset='arsenic_weak')
print('As 180 keV 1e14, tilt 2 / rotation 22, preset (Phase 5ba run): identical %s' % np.array_equal(depths(r), z['x']), flush=True)
old = dict(np.load(os.path.join(V, 'phase6a/runs/B15_1e13_t4_split_n102400_s3_4.npz')))
new = G.run('B15_1e13_t4', 'split', seed=G.SPLIT_SEED, cache=False)
print('Phase 6a split run of case 3 (fixed depths x 10) made again: depths, weights, parents, damage identical %s'
      % all(np.array_equal(old[k], new[k]) for k in ('x', 'w', 'p', 'frenkel', 'gen')))
