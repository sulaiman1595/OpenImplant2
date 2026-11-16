"""PC run: spread over random seeds of the crystal-gate numbers that changed most between
the cloud machine and this PC (channeling-tail percentiles, which the gate logs print without
an error). If the cloud and PC values both lie inside the seed spread, the difference is
statistical (trajectories diverge after last-bit floating-point differences), not a change
of physics.  usage: python validation/pc_run/seed_spread.py [n_seeds]   (default 10)
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)

ns = int(sys.argv[1]) if len(sys.argv) > 1 else 10
seeds = [(0, 0)] + [(101 + k, 202 + k) for k in range(ns - 1)]

# (label, function returning the value, cloud value, PC value from the gate logs)
cases = [
    ('gate4 implant_si As 50 keV 1e12, 99 % depth', lambda s: np.percentile(implant_si('As', 50, 1e12, tilt=7, twist=30, n_ions=6400, depth=4000, seed=s).stopped_depths(), 99), 1228, 1267),
    ('gate4 implant_si As 50 keV 1e12, 99.9 % depth', lambda s: np.percentile(implant_si('As', 50, 1e12, tilt=7, twist=30, n_ions=6400, depth=4000, seed=s).stopped_depths(), 99.9), 2259, 2134),
    ('gate4 implant_si As 50 keV 1e13, 99.9 % depth', lambda s: np.percentile(implant_si('As', 50, 1e13, tilt=7, twist=30, n_ions=6400, depth=4000, seed=s).stopped_depths(), 99.9), 2390, 2070),
    ('gate_kadm As 50 keV 1e13, 99 % depth', lambda s: np.percentile(C.implant_kadm('As', 50, 1e13, n_windows=32, depth=3000, seed=s).stopped_depths(), 99), 823, 1097),
    ('gate_kadm As 50 keV 3e13, 99 % depth', lambda s: np.percentile(C.implant_kadm('As', 50, 3e13, n_windows=32, depth=3000, seed=s).stopped_depths(), 99), 924, 1334),
    ('gate3 simulate_si B 15 keV tilt 0, mean depth', lambda s: C.simulate_si('B', 15, tilt=0, twist=30, n_ions=3000, thickness=20000, seed=s).stopped()[:, 0].mean(), 1384, 1387),
]
print('seeds:', seeds)
print('%-48s %8s %8s %8s %8s   %8s %8s  %s' % ('quantity', 'mean', 'sd', 'min', 'max', 'cloud', 'PC', 'z(cloud-PC)/(sd*sqrt2)'), flush=True)
for label, f, cloud, pc in cases:
    v = np.array([f(s) for s in seeds])
    sd = v.std(ddof=1)
    print('%-48s %8.0f %8.0f %8.0f %8.0f   %8.0f %8.0f  %+.2f' % (label, v.mean(), sd, v.min(), v.max(), cloud, pc, (cloud - pc) / (sd * 2 ** .5)), flush=True)
