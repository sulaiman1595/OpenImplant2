"""Speed of the fast engine against the reference engine on this machine.
usage: python benchmarks/bench.py [threads ...]     (default: 1 and all cores)
The reference (lunasrim, pure Python, one core) is timed on a small number
of ions; the fast engine on enough ions to run for about a second or more."""
import sys, os, time, platform
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, root)
import numba
import openimplant as oi
from openimplant.validation import cases, reference

CASES = [  # name, ion, keV, layers, type, angle, width, reference ions, fast ions
    ('B 30 keV Si, quick (KP)', 'B', 30, ['Si'], 1, 0, 4000, 2000, 400000),
    ('As 50 keV Si 7 deg, quick (KP)', 'As', 50, ['Si'], 1, 7, 1500, 1000, 200000),
    ('P 20 keV Si, full cascades', 'P', 20, ['Si'], 2, 0, 1200, 150, 30000),
    ('As 100 keV Si, full cascades', 'As', 100, ['Si'], 2, 0, 2500, 50, 8000),
    ('Ar 2 keV Si 45 deg, monolayer', 'Ar', 2, ['Si'], 3, 45, 200, 400, 60000),
]
threads = [int(a) for a in sys.argv[1:]] or sorted({1, numba.config.NUMBA_NUM_THREADS})
print('machine:', platform.processor() or platform.machine(), '| logical cores:', os.cpu_count(),
      '| numba', numba.__version__)
oi.simulate(cases.trim_input('B', 1, ['Si'], 2, 0, 300), n_ions=64)          # compile
oi.simulate(cases.trim_input('B', 1, ['Si'], 1, 0, 300), n_ions=64, sequential=True)
print('%-34s %14s %s' % ('case', 'reference', '  '.join('fast %2d thr (speed-up)' % t for t in threads)))
for name, ion, kev, layers, calc, ang, width, nref, nfast in CASES:
    ti = cases.trim_input(ion, kev, layers, calc, ang, width)
    ref = reference.run_reference(ti, nref, unit=nref)
    rr = nref / ref.seconds
    cols = []
    for t in threads:
        best = 0.0
        for _ in range(2):
            r = oi.simulate(ti, n_ions=nfast, threads=t)
            best = max(best, nfast / r.seconds)
        cols.append('%9.0f ions/s (x%5.0f)' % (best, best / rr))
    print('%-34s %8.1f ions/s %s' % (name, rr, '  '.join(cols)), flush=True)
