"""(order-statistic version: percentiles get compare.order_stat_err, as used by the gates)
Check of the single-run errors added to the crystal gates (rule R7): for each quantity,
run n_seeds independent seeds; compare the scatter of the value over the seeds (sd, the true
error of one run) with the jackknife error computed inside each run (mean over seeds).
ratio = mean jackknife error / seed sd should be about 1 (the sd from 10 seeds itself is
uncertain by about +-24 %).   usage: python validation/pc_run/error_check.py [n_seeds]
"""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
from openimplant.validation.compare import jackknife, interleaved_groups, window_groups, mean_pct, order_stat_err

ns = int(sys.argv[1]) if len(sys.argv) > 1 else 10
seeds = [(0, 0)] + [(101 + k, 202 + k) for k in range(ns - 1)]


def amorph_depth(frac_rows, binw, level=0.5):
    f = frac_rows.mean(axis=0)
    if f[0] < level:
        return 0.0
    k = 0
    while k < 100 and f[k] >= level:
        k += 1
    return k * binw


def ion_stats(x, qs):
    return [order_stat_err(x, q) if q is not None else jackknife(mean_pct(q), interleaved_groups(x)) for q in qs]


def kadm_stats(r, qs):
    out = [order_stat_err(r.stopped_depths(), q) for q in qs]
    rows = [r.T[w:w + 1, 8, :] for w in range(r.n_windows)]
    out.append(jackknife(lambda a: amorph_depth(a, r.binw), rows))
    return out


QS = (None, 99, 99.9)
cases = [
    ('simulate_si B 15 keV tilt 0 (gate3 scan)', QS, lambda s: ion_stats(C.simulate_si('B', 15, tilt=0, twist=30, n_ions=3000, thickness=20000, seed=s).stopped()[:, 0], QS)),
    ('simulate_si B 80 keV tilt 0 (gate3 Hobler)', (50, 90, 99.9), lambda s: ion_stats(C.simulate_si('B', 80, tilt=0, n_ions=4000, thickness=60000, seed=s).stopped()[:, 0], (50, 90, 99.9))),
    ('implant_si As 50 keV 1e12 (gate4)', QS, lambda s: ion_stats(implant_si('As', 50, 1e12, tilt=7, twist=30, n_ions=6400, depth=4000, seed=s).stopped_depths(), QS)),
    ('implant_si As 50 keV 1e13 (gate4)', QS, lambda s: ion_stats(implant_si('As', 50, 1e13, tilt=7, twist=30, n_ions=6400, depth=4000, seed=s).stopped_depths(), QS)),
    ('implant_si As 50 keV 5e14 (gate4)', QS, lambda s: ion_stats(implant_si('As', 50, 5e14, tilt=7, twist=30, n_ions=6400, depth=4000, seed=s).stopped_depths(), QS)),
    ('implant_kadm As 50 keV 1e13 (gate_kadm)', (99,), lambda s: kadm_stats(C.implant_kadm('As', 50, 1e13, n_windows=32, depth=3000, seed=s), (99,))),
    ('implant_kadm As 50 keV 3e13 (gate_kadm)', (99,), lambda s: kadm_stats(C.implant_kadm('As', 50, 3e13, n_windows=32, depth=3000, seed=s), (99,))),
    ('implant_kadm As 50 keV 5e14 (gate_kadm)', (99,), lambda s: kadm_stats(C.implant_kadm('As', 50, 5e14, n_windows=32, depth=3000, seed=s), (99,))),
    ('implant_kadm P 80 keV 2e14 (gate_kadm, 16 windows)', (99,), lambda s: kadm_stats(C.implant_kadm('P', 80, 2e14, n_windows=16, depth=6000, seed=s), (99,))),
    ('implant_kadm B 15 keV 3e15 (gate_kadm, 8 windows)', (99,), lambda s: kadm_stats(C.implant_kadm('B', 15, 3e15, n_windows=8, depth=3000, seed=s), (99,))),
]
print('seeds:', len(seeds))
print('%-50s %-12s %9s %9s %9s %7s' % ('case', 'quantity', 'mean', 'seed sd', 'mean jk', 'ratio'), flush=True)
allr = []
for label, qs, f in cases:
    t = time.time()
    res = [f(s) for s in seeds]                      # [seed][quantity] -> (value, err)
    names = ['mean' if q is None else '%g %%' % q for q in qs] + (['amorph. to'] if 'kadm' in label else [])
    for j, nm in enumerate(names):
        v = np.array([r[j][0] for r in res]); e = np.array([r[j][1] for r in res])
        sd = v.std(ddof=1)
        ratio = e.mean() / sd if sd > 0 else float('nan')
        allr.append(ratio)
        print('%-50s %-12s %9.1f %9.1f %9.1f %7.2f' % (label, nm, v.mean(), sd, e.mean(), ratio), flush=True)
    print('    (%.0f s)' % (time.time() - t), flush=True)
a = np.array(allr); a = a[np.isfinite(a)]
print('ratio jackknife / seed sd: median %.2f, range %.2f - %.2f over %d quantities' % (np.median(a), a.min(), a.max(), len(a)))
