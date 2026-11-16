"""Speed of the crystal engine on this machine (no reference engine exists for it: ions per second only).
usage: python benchmarks/bench_crystal.py [threads ...]     (default: 1, 8, 16)
Each case is run once to compile / load the numba cache (reported as 'first call'), then REPEATS times per
thread count; the best and the worst rate are printed.  Results do not depend on the number of threads."""
import os, platform, sys, time
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, root)
import numba, numpy as np
from openimplant import crystal as C
REPEATS = 3
N_SI = 8.0 / C.A_SI ** 3 * 1e24
CASES = [  # name, function, ions, keyword arguments
    ('B 15 keV, perfect crystal, 0/0, srim', C.simulate_si, 102400, dict(ion='B', energy_kev=15, tilt=0, twist=0, thickness=8000)),
    ('B 15 keV, perfect crystal, 0/0, preset', C.simulate_si, 102400, dict(ion='B', energy_kev=15, tilt=0, twist=0, thickness=8000, preset='boron_imsil')),
    ('B 80 keV, perfect crystal, 7/30, srim', C.simulate_si, 51200, dict(ion='B', energy_kev=80, tilt=7, twist=30, thickness=20000)),
    ('As 50 keV 5e14 7/30, dose model (400 steps)', C.implant_si, 102400, dict(ion='As', energy_kev=50, dose=5e14, tilt=7, twist=30, depth=4000)),
    ('P 140 keV 5e15 0/0, dose model, IMSIL stopping', C.implant_si, 102400, dict(ion='P', energy_kev=140, dose=5e15, tilt=0, twist=0, depth=20000, oxide=15,
                                                                                 stopping='hobler', hobler_table='imsil')),
    ('the same, interstitial mode', C.implant_si, 102400, dict(ion='P', energy_kev=140, dose=5e15, tilt=0, twist=0, depth=20000, oxide=15, stopping='hobler',
                                                               hobler_table='imsil', f_rec=0.8, n_sat=N_SI, dechanneling='interstitial', vacancy_sites='remove')),
    ('B 15 keV 8e15 1/0, dose model, preset', C.implant_si, 102400, dict(ion='B', energy_kev=15, dose=8e15, tilt=1, twist=0, depth=6000, preset='boron_imsil')),
]
threads = [int(a) for a in sys.argv[1:]] or [1, 8, 16]
print('machine:', platform.processor() or platform.machine(), '| logical cores:', os.cpu_count(), '| numba', numba.__version__, '| python', platform.python_version())
print('%-48s %10s  %s' % ('case', 'first call', '  '.join('%2d threads: best (worst) ions/s' % t for t in threads)))
for name, fun, n, kw in CASES:
    t0 = time.perf_counter(); fun(n_ions=6400, threads=threads[-1], **kw); first = time.perf_counter() - t0
    cols = []; ref = None
    for t in threads:
        rates = []
        for _ in range(REPEATS):
            t0 = time.perf_counter(); r = fun(n_ions=n, threads=t, **kw); rates.append(n / (time.perf_counter() - t0))
        h = float(np.sum(r.FIN))
        if ref is None:
            ref = h
        same = '' if h == ref else '  RESULT DIFFERS'
        cols.append('%9.0f (%8.0f)%s' % (max(rates), min(rates), same))
    print('%-48s %8.1f s  %s' % (name, first, '  '.join(cols)), flush=True)
