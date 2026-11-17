"""Phase 9a, ADDITION after the gate (not in METRIC.md): the gate's damage part passed, but one number that was no
criterion stood out: the TOTAL weighted path length, adaptive against unsplit, was -0.084 % with t = -3.31 over 8
seeds (and the total of generated defects +0.059 %, t = +2.34).  Chance, or a small real difference?  Here: 16 more
seeds of the same pair of runs (seeds (j, j + 1), j = 9 .. 24), then all 24 together.
usage: python validation/phase9a/addition.py [NUMBER_OF_SEEDS, default 24] > validation/phase9a/addition.log   (addition64.log: 64 seeds)
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import gate9a as G9

name = 'B15_8e15_axis'
rows = []
NSEED = int(sys.argv[1]) if len(sys.argv) > 1 else 24
for j in range(1, NSEED + 1):
    a = G9.run(name, 'adaptive', n=51200, seed=(j, j + 1)); u = G9.run(name, 'tally', n=51200, seed=(j, j + 1))
    xa, wa = a['x'], a['w']; xu = u['x']
    rows.append((a['path'].sum() / u['path'].sum() - 1, a['gen'].sum() / u['gen'].sum() - 1, a['frenkel'].max() / u['frenkel'].max() - 1,
                 (xa * wa).sum() / wa.sum() / xu.mean() - 1, wa.sum() / len(xu) - 1))
r = np.array(rows)
names = ['total path length', 'total of generated defects', 'maximum of the Frenkel-pair profile', 'mean depth of the stopped ions', 'number of stopped ions']
print('%s, 51,200 ions per run; adaptive (N = 10) / unsplit - 1, in per cent; t = mean / (standard deviation / sqrt(number of seeds))' % name)
for lab, sl in [('seeds 1-8 (the gate)', slice(0, 8)), ('seeds 9-24 (first addition)', slice(8, 24))] + ([('seeds 25-%d (second addition)' % NSEED, slice(24, NSEED))] if NSEED > 24 else []) + [('all %d' % NSEED, slice(0, NSEED))]:
    print(lab)
    for i, nm in enumerate(names):
        v = r[sl, i]
        print('   %-38s %+8.4f %%   t = %+5.2f' % (nm, 100 * v.mean(), v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))))
