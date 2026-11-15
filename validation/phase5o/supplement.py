"""Phase 5o, SUPPLEMENT (computed after the comparison; does not change the result of the pre-set rule):
the 1e3 cm^-1 level for K1 and K2 judged on their own ion counts.  In compare_hobler90.py a level was
used only if EVERY candidate, the default srim included, had >= 20 ions beyond it; the srim profile
ends abruptly, so the 1e3 level was dropped at 17, 45 and 100 keV for all candidates.
usage: python validation/phase5o/supplement.py
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
meta = json.load(open(os.path.join(root, 'data', 'hobler1990', 'digitise.json')))
out = open(os.path.join(here, 'supplement.log'), 'w', newline='\n')
def log(s):
    print(s); out.write(s + '\n')
DEPTH = {17: 12000, 45: 22000, 100: 34000, 150: 45000}; BIN = 100.0; NG = 20
log('depth error at 1e4 / 1e3 cm^-1 (ions beyond the 1e3 level in brackets); rows nominal (oxide 20 A) and oxide10')
for row in ('nominal', 'oxide10'):
    for cand in ('srim', 'K1_preset', 'K2_imsil_srim'):
        line = '%-8s %-14s' % (row, cand)
        for kev in (17, 45, 100, 150):
            z = np.load(os.path.join(here, 'runs', 'B%d_%s_%s.npz' % (kev, cand, row))); x, n = z['x'], int(z['n'])
            edges = np.arange(0.0, DEPTH[kev] + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
            with np.errstate(divide='ignore'):
                ly = np.log10(np.histogram(x, edges)[0] / (n * BIN * 1e-8))
            ly[~np.isfinite(ly)] = -30.0
            r = []
            for L, key in ((1e4, 'edge_1e4_um'), (1e3, 'edge_1e3_um')):
                d = M.deepest_crossing(c, ly, np.log10(L)); s = meta['panels'][str(kev)][key] * 1e4
                r.append((100 * (d[0] / s - 1), int(np.count_nonzero(x >= d[0]))) if d is not None else (np.nan, 0))
            line += ' | %3d keV %+6.1f %% %+6.1f %% (%d)' % (kev, r[0][0], r[1][0], r[1][1])
        log(line)
