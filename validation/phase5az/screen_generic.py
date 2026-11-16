"""Phase 5az, step 4 (METRIC.md, addendum): GENERIC screen of the phases whose quantities differ from script to script
(5af, 5ag, 5p, 5s, 5n, 5r, 5w, 5aj, 5am), without new simulations and without re-doing their comparisons.
(1) For every cached run: honest relative error of level depths (levels half decades below the run's own maximum, 50 A
bins; standard deviation of 8 disjoint subsets / sqrt(8); levels reached by all subsets with at least 20 ions beyond).
(2) From the phase's result files: every number stored under a key 'rel' (relative deviation from SIMS, a fraction);
counted as NEAR THE LINE if | |rel| - 0.10 | < 2 x the phase's 90th-percentile honest error.
This is approximate: it assumes a 10 % tolerance and that 'rel' is a depth deviation; it tells where to look, not a verdict.
usage: python validation/phase5az/screen_generic.py
"""
import glob, json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(here, '..')
sys.path.insert(0, os.path.join(V, 'phase5a'))
import compare as M
NSUB = 8
logf = open(os.path.join(here, 'screen_generic.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')


def levels(x):
    ks = range(1, 9); d = float(x.max()) + 100.0
    return np.array([M.sim_levels(x, d, ks)[k] for k in ks])


def rels(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'rel':
                for q in (v if isinstance(v, list) else [v]):
                    if isinstance(q, (int, float)) and q == q and abs(q) < 1.0:
                        out.append(float(q))
            else:
                rels(v, out)
    elif isinstance(o, list):
        for v in o:
            rels(v, out)


log('phase | cached runs | ions (median) | honest error of level depths, % of depth: median, 90th percentile, maximum | rel values in the result files | near the 10 % line')
res = {}
for p in ('5af', '5ag', '5p', '5s', '5n', '5r', '5w', '5aj', '5am'):
    E = []; N = []
    for f in sorted(glob.glob(os.path.join(V, 'phase' + p, 'runs', '*.npz'))):
        z = np.load(f)
        if 'x' not in z.files or len(z['x']) < 8000:
            continue
        x = z['x']; N.append(len(x)); full = levels(x); sub = np.array([levels(x[k::NSUB]) for k in range(NSUB)])
        ok = np.isfinite(sub).all(0) & np.isfinite(full) & np.array([np.isfinite(q) and np.count_nonzero(x[::NSUB] >= q) >= 20 for q in full])
        E.extend((sub.std(0, ddof=1) / np.sqrt(NSUB) / full)[ok])
    E = np.array(E); p90 = float(np.percentile(E, 90)); R = []
    for f in sorted(glob.glob(os.path.join(V, 'phase' + p, '*.json'))):
        rels(json.load(open(f)), R)
    R = np.array(R); near = int((np.abs(np.abs(R) - 0.10) < 2 * p90).sum()) if len(R) else 0
    res[p] = dict(runs=len(N), ions=float(np.median(N)), median=float(np.median(E)), p90=p90, max=float(E.max()), rel=len(R), near=near)
    log('   %-4s | %3d | %7.0f | %.2f, %.2f, %.2f | %4d | %3d (%.0f %%)' % (p, len(N), np.median(N), 100 * np.median(E), 100 * p90, 100 * E.max(), len(R), near, 100 * near / max(len(R), 1)))
json.dump(res, open(os.path.join(here, 'screen_generic.json'), 'w', newline='\n'), indent=1)
