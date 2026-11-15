"""Phase 5r: dose dependence of the phosphorus channeling tail against Herzog et al. (ESSDERC 95, Fig. 1 a, c),
as fixed in validation/phase5r/METRIC.md.  Runs cached in validation/phase5r/runs (not in git).
usage: python validation/phase5r/compare_doses.py n_batches [ions]     (n_batches from predisclosure.py)
"""
import json, os, sys
import numpy as np
import common as K
nb = int(sys.argv[1]); ions = int(sys.argv[2]) if len(sys.argv) > 2 else 51200
logf = open(os.path.join(K.here, 'compare_doses.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

log('Phase 5r: P 25 keV, IMSIL stopping (P1); %d ions, %d dose steps; ratio = depth of the level / depth of the 1e17 level' % (ions, nb))
log('of the lowest-dose curve of the same panel (SIMS: its own; simulation: its own run).  FITS = every used ratio within 10 %.')
res = {}; fits = {}
for row in K.ROWS:
    log('')
    log('=== row %s (oxide %g A)' % (row, K.ROWS[row]))
    for panel, (role, tilt, twist, doses) in K.PANELS.items():
        sref = K.sims_depths(panel, 'low')[1e17]
        for cand in K.CAND:
            fits[(row, panel, cand)] = True
        for dname in ('mid', 'high'):
            dose, levels = doses[dname]; sd = K.sims_depths(panel, dname); used = [L for L in levels if L in sd]
            log('panel %s (%s), dose %.1e | SIMS d_ref %.0f A | levels %s | SIMS depth (A) %s | SIMS ratio %s'
                % (panel, role, dose, sref, ' '.join('%.0e' % L for L in used), ' '.join('%.0f' % sd[L] for L in used),
                   ' '.join('%.3f' % (sd[L] / sref) for L in used)))
            for cand in K.CAND:
                o, ref = K.ratios(panel, dname, cand, row, ions, nb, log)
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
for cand in K.CAND:
    for row in K.ROWS:
        f = [fits[(row, p, cand)] for p in ('c', 'a')]
        log('%s %-5s %s | %s' % (cand, row, 'Y' if f[0] else 'n', 'Y' if f[1] else 'n'))
        if f[0] and f[1]:
            passed.setdefault(cand, []).append(row)
log('RESULT: ' + ('; '.join('%s passes in row(s) %s' % (c, r) for c, r in passed.items()) if passed else 'no candidate passes in any row'))
res['fits'] = {'%s|%s|%s' % k: v for k, v in fits.items()}; res['passed'] = passed
json.dump(res, open(os.path.join(K.here, 'compare_doses.json'), 'w', newline='\n'), indent=1, default=float)
