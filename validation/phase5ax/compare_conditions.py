"""Phase 5ax: boron 15 and 35 keV, 1e13, tilt 0 / 4 / 9 deg at rotation 0 / 30 deg (Klein, Park, Tasch, IEDM 1990, Figs. 3, 4;
data/klein1990/crossings.csv of Phase 5aw) against the preset 'boron_imsil' with a 10 A oxide (INFERRED) and the stated beam
divergence (0.5 deg half angle -> Gaussian standard deviation 0.25 deg; sensitivity 0.167 deg), as fixed in
validation/phase5ax/METRIC.md.  Runs cached in runs/.
usage: python validation/phase5ax/compare_conditions.py
"""
import csv, json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 409600; NG = 20; DOSE = 1e13; LEVELS = (17.0, 16.5, 16.0); OXIDE = 10.0
DATA = {}
for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'klein1990', 'crossings.csv')) if not l.startswith('#')):
    DATA.setdefault((int(r['kev']), int(r['rotation_deg']), int(r['tilt_deg'])), {})[float(r['log10_conc'])] = (float(r['depth_nm']), float(r['half_width_nm']), int(r['merged_4_and_9']))
logf = open(os.path.join(here, 'compare_conditions.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(kev, rot, tilt, div):
    f = os.path.join(RUNS, 'B%d_t%d_r%d_ox10_div%.3f.npz' % (kev, tilt, rot, div))
    if not os.path.exists(f):
        t = time.time()
        r = C.implant_si('B', kev, DOSE, tilt=float(tilt), twist=float(rot), n_ions=IONS, depth=5000 if kev == 15 else 8000,
                         oxide=OXIDE, divergence=div, preset='boron_imsil')
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0], grp=(np.arange(len(r.FIN)) % NG)[ok]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    z = np.load(f); x, grp = z['x'], z['grp']; binw = 25.0 if kev == 15 else 50.0
    edges = np.arange(0.0, 9000.0 + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * DOSE / (nn * binw * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0] / 10.0) for L in LEVELS])
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))
    full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= 10 * q) >= 20 else np.nan for q in full])
    return full, err


def judge(kev, rot, tilt, d, e):
    """-> state ('FITTED' / 'UNDECIDED' / 'MISSED'), cells, relative deviations"""
    cells = []; rels = []; out = False; border = False
    for L, v, s in zip(LEVELS, d, e):
        m, hw, merged = DATA[(kev, rot, tilt)][L]; tol = max(0.10 * m, hw)
        if not np.isfinite(v):
            out = True; rels.append(np.nan); cells.append('no tail'); continue
        margin = tol - abs(v - m)                      # > 0 inside
        b = abs(margin) < 2.0 * s
        border = border or b; out = out or (margin < 0 and not b); rels.append(v / m - 1)
        cells.append('%6.1f +- %4.1f (%+5.1f %%)%s%s' % (v, s, 100 * (v / m - 1), '~' if merged else ' ', '?' if b else ' '))
    return ('MISSED' if out else 'UNDECIDED' if border else 'FITTED'), cells, rels


res = {}
log('Phase 5ax: boron 1e13, (100) Si, preset boron_imsil, oxide %.0f A (INFERRED), %d ions; depth (nm) +- jackknife error at 1e17, 10^16.5, 1e16' % (OXIDE, IONS))
log('   and deviation from SIMS; ~ = the 4 and 9 deg SIMS curves are one band there; ? = borderline (within 2 errors of the tolerance line)')
for div, name in ((0.25, 'VERDICT SETTING: divergence 0.25 deg (cone of half angle 0.5 deg, same variance)'),
                  (0.167, 'SENSITIVITY: divergence 0.167 deg (three sigma = 0.5 deg)')):
    log(''); log('##### ' + name); states = []; low = []
    for kev in (15, 35):
        for rot in (0, 30):
            log('=== %d keV, rotation %d deg' % (kev, rot))
            for tilt in ((0, 4, 9) if (rot == 0 and div == 0.25) else (4, 9)):
                m = [DATA[(kev, rot, tilt)][L] for L in LEVELS]
                d, e = run(kev, rot, tilt, div); st, cells, rels = judge(kev, rot, tilt, d, e)
                res['%d|%d|%d|div%.3f' % (kev, rot, tilt, div)] = dict(depth=d.tolist(), err=e.tolist(), rel=rels, state=st)
                log('   tilt %d: SIMS %s nm' % (tilt, ' | '.join('%.1f +- %.1f' % (a, b) for a, b, c in m)))
                log('      %s   %s%s' % (' | '.join(cells), st, '   (on axis: reported separately)' if tilt == 0 else ''))
                if tilt != 0:
                    states.append(((kev, rot, tilt), st))
                    if kev == 15:
                        low.append((st, all(np.isfinite(q) and q < 0 for q in rels)))
    n = {s: sum(1 for _, t in states if t == s) for s in ('FITTED', 'UNDECIDED', 'MISSED')}
    log('%s (off axis, oxide 10 A, divergence %.3f): fitted %d, undecided %d, missed %d of 8: %s'
        % ('VERDICT' if div == 0.25 else 'SENSITIVITY', div, n['FITTED'], n['UNDECIDED'], n['MISSED'], ', '.join('%d keV %d/%d %s' % (k + (t[0],)) for k, t in states)))
    nfit = sum(s == 'FITTED' for s, _ in low); nshallow = sum(s == 'MISSED' and neg for s, neg in low)
    if div == 0.25:
        log('PHASE 5av QUESTION (15 keV off axis): %s (%d of 4 fitted; %d of 4 missed with every level negative)'
            % ('this code is too shallow off axis at low energy' if nshallow >= 3 else 'it is NOT too shallow off axis at low energy' if nfit >= 3 else 'undecided', nfit, nshallow))
        log('ON AXIS (two curves): 15 keV %s, 35 keV %s' % (res['15|0|0|div0.250']['state'], res['35|0|0|div0.250']['state']))
json.dump(res, open(os.path.join(here, 'compare_conditions.json'), 'w', newline='\n'), indent=1, default=float)
