"""Phase 5u: the Phase 5r comparison (Herzog et al., Fig. 1 a, c, three doses) for the added-interstitial
mode, as fixed in validation/phase5u/METRIC.md.  Uses validation/phase5r/common.py (levels, runs, ratios);
runs are cached in validation/phase5r/runs (not in git), where D0 and D3 already are.
usage: python validation/phase5u/compare_inter.py steps | compare [n_batches]
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'phase5r'))
import common as K
K.CAND['I1'] = dict(f_rec=0.8, n_sat=K.N_SI, dechanneling='interstitial', vacancy_sites='keep')
K.CAND['I2'] = dict(f_rec=0.8, n_sat=K.N_SI, dechanneling='interstitial', vacancy_sites='remove')
SHOW = ('D0', 'D3', 'I1', 'I2'); NEW = ('I1', 'I2'); IONS = 204800
stage = sys.argv[1]
logf = open(os.path.join(here, '%s.log' % ('steps' if stage == 'steps' else 'compare_inter')), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

if stage == 'steps':
    log('dose steps 400 against 800 (panel c, 1.5e15, oxide 10 A, %d ions): ratio to the own lowest-dose 1e17 depth' % IONS)
    for cand in NEW:
        prev = None
        for nb in (400, 800):
            o, ref = K.ratios('c', 'high', cand, 'ox10', IONS, nb, log)
            line = '   %s %3d steps: d_ref %.0f A; ' % (cand, nb, ref) + '  '.join('%.0e: %.3f +- %.3f' % (L, o[L][0], o[L][1]) for L in o)
            if prev is not None:
                ok = all(abs(o[L][0] / prev[L][0] - 1) <= 0.03 or abs(o[L][0] - prev[L][0]) <= 2 * np.hypot(o[L][1], prev[L][1]) for L in o)
                line += '   | ' + ('AGREES' if ok else 'DIFFERS') + ' (%s)' % ', '.join('%+.1f %%' % (100 * (o[L][0] / prev[L][0] - 1)) for L in o)
            log(line); prev = o
    sys.exit()

nb = int(sys.argv[2]) if len(sys.argv) > 2 else 400
log('Phase 5u: P 25 keV, IMSIL stopping; %d ions, %d dose steps; ratio = depth of the level / depth of the 1e17 level of the' % (IONS, nb))
log('lowest-dose curve of the same panel (SIMS: its own; simulation: its own run).  FITS = every used ratio within 10 %.')
log('D0, D3: Phase 5r (shown for comparison, 400 steps); I1 = added interstitials, lattice kept; I2 = added interstitials, vacant sites removed.')
res = {}; fits = {}
for row in K.ROWS:
    log('')
    log('=== row %s (oxide %g A)' % (row, K.ROWS[row]))
    for panel, (role, tilt, twist, doses) in K.PANELS.items():
        sref = K.sims_depths(panel, 'low')[1e17]
        for cand in SHOW:
            fits[(row, panel, cand)] = True
        for dname in ('mid', 'high'):
            dose, levels = doses[dname]; sd = K.sims_depths(panel, dname); used = [L for L in levels if L in sd]
            log('panel %s (%s), dose %.1e | SIMS d_ref %.0f A | levels %s | SIMS depth (A) %s | SIMS ratio %s'
                % (panel, role, dose, sref, ' '.join('%.0e' % L for L in used), ' '.join('%.0f' % sd[L] for L in used),
                   ' '.join('%.3f' % (sd[L] / sref) for L in used)))
            for cand in SHOW:
                o, ref = K.ratios(panel, dname, cand, row, IONS, nb if cand in NEW else 400, log)
                cells = []; rel = []; ab = []
                for L in used:
                    q, e, d, nbeyond = o[L]
                    if not np.isfinite(q) or nbeyond < K.MIN_IONS:
                        cells.append('   (tail missing: %d ions)' % nbeyond); rel.append(None); ab.append(None); fits[(row, panel, cand)] = False
                        continue
                    rr = q / (sd[L] / sref) - 1; rel.append(rr); ab.append(d / sd[L] - 1)
                    if abs(rr) > K.TOL:
                        fits[(row, panel, cand)] = False
                    cells.append('%.3f +- %.3f (%+5.1f %%; abs %+5.1f %%)' % (q, e, 100 * rr, 100 * (d / sd[L] - 1)))
                res['%s|%s|%s|%s' % (row, panel, dname, cand)] = dict(levels=used, ratio=[o[L][0] for L in used], err=[o[L][1] for L in used],
                                                                    rel=rel, abs=ab, d_ref=ref, sims_ratio=[sd[L] / sref for L in used])
                log('   %s (d_ref %.0f A, %+5.1f %%): ' % (cand, ref, 100 * (ref / sref - 1)) + ' | '.join(cells))
log('')
log('fits per row: panel c (decision) | panel a (veto)')
passed = {}
for cand in SHOW:
    for row in K.ROWS:
        f = [fits[(row, p, cand)] for p in ('c', 'a')]
        log('%s %-5s %s | %s' % (cand, row, 'Y' if f[0] else 'n', 'Y' if f[1] else 'n'))
        if f[0] and f[1] and cand in NEW:
            passed.setdefault(cand, []).append(row)
log('RESULT (candidates I1, I2): ' + ('; '.join('%s passes in row(s) %s' % (c, r) for c, r in passed.items()) if passed else 'no candidate passes in any row'))
res['fits'] = {'%s|%s|%s' % k: v for k, v in fits.items()}; res['passed'] = passed
json.dump(res, open(os.path.join(here, 'compare_inter.json'), 'w', newline='\n'), indent=1, default=float)
