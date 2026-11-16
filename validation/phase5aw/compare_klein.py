"""Phase 5aw: boron 15 and 35 keV, 1e13, tilt 0 / 4 / 9 deg at rotation 0 / 30 deg (Klein, Park, Tasch, IEDM 1990, Figs. 3, 4)
against the default and the preset 'boron_imsil', as fixed in validation/phase5aw/METRIC.md.  Runs cached in runs/.
usage: python validation/phase5aw/compare_klein.py
"""
import csv, json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NG = 20; DOSE = 1e13; LEVELS = (17.0, 16.5, 16.0)
DATA = {}
for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'klein1990', 'crossings.csv')) if not l.startswith('#')):
    DATA.setdefault((int(r['kev']), int(r['rotation_deg']), int(r['tilt_deg'])), {})[float(r['log10_conc'])] = (float(r['depth_nm']), float(r['half_width_nm']), int(r['merged_4_and_9']))
SET = {'default': {}, 'boron_imsil': dict(preset='boron_imsil')}
logf = open(os.path.join(here, 'compare_klein.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(kev, rot, tilt, sname, tag='', **extra):
    f = os.path.join(RUNS, 'B%d_t%d_r%d_%s%s.npz' % (kev, tilt, rot, sname, tag))
    if not os.path.exists(f):
        kw = dict(SET[sname]); kw.update(extra); t = time.time()
        r = C.implant_si('B', kev, DOSE, tilt=float(tilt), twist=float(rot), n_ions=IONS, depth=5000 if kev == 15 else 8000, **kw)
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


def judge(kev, rot, tilt, d):
    cells = []; ok = True; rels = []
    for L, v in zip(LEVELS, d):
        m, hw, merged = DATA[(kev, rot, tilt)][L]; tol = max(0.10 * m, hw)
        good = bool(np.isfinite(v) and abs(v - m) <= tol); ok = ok and good; rels.append((v / m - 1) if np.isfinite(v) else np.nan)
        cells.append('no tail' if not np.isfinite(v) else '%6.1f (%+5.1f %%)%s' % (v, 100 * (v / m - 1), '~' if merged else ' '))
    return ok, cells, rels


res = {}; verdict = []; low = []
log('Phase 5aw: boron 1e13, (100) Si, %d ions; depth (nm) at 1e17, 10^16.5, 1e16 and deviation from SIMS; ~ = the 4 and 9 deg SIMS curves are one band there' % IONS)
for kev in (15, 35):
    for rot in (0, 30):
        log(''); log('=== %d keV, rotation %d deg' % (kev, rot))
        for tilt in (0, 4, 9):
            m = [DATA[(kev, rot, tilt)][L] for L in LEVELS]
            log('   tilt %d: SIMS %s nm' % (tilt, ' | '.join('%.1f +- %.1f' % (a, b) for a, b, c in m)))
            for sname in SET:
                d, e = run(kev, rot, tilt, sname); ok, cells, rels = judge(kev, rot, tilt, d)
                res['%d|%d|%d|%s' % (kev, rot, tilt, sname)] = dict(depth=d.tolist(), err=e.tolist(), rel=rels, fitted=ok)
                log('      %-12s %s   (errors %s)%s' % (sname, ' | '.join(cells), ' '.join('%.1f' % q for q in e), '   FITTED' if ok else ''))
                if sname == 'boron_imsil' and tilt != 0:
                    verdict.append(((kev, rot, tilt), ok))
                    if kev == 15:
                        low.append((ok, all(np.isfinite(q) and q < 0 for q in rels)))
            if tilt != 0:
                for tag, extra in (('_ox15', dict(oxide=15.0)), ('_div0.5', dict(divergence=0.5))):
                    d, e = run(kev, rot, tilt, 'boron_imsil', tag, **extra); ok, cells, rels = judge(kev, rot, tilt, d)
                    res['%d|%d|%d|boron_imsil%s' % (kev, rot, tilt, tag)] = dict(depth=d.tolist(), rel=rels, fitted=ok)
                    log('      SENSITIVITY %-10s %s%s' % ({'_ox15': '15 A oxide', '_div0.5': 'div. 0.5'}[tag], ' | '.join(cells), '   FITTED' if ok else ''))
log(''); log('VERDICT (preset, off axis, bare): fitted %d of 8 curves: %s' % (sum(o for _, o in verdict), ', '.join('%d keV %d/%d %s' % (k + ('Y' if o else 'n',)) for k, o in verdict)))
nfit = sum(o for o, _ in low); nshallow = sum((not o) and neg for o, neg in low)
log('PHASE 5av QUESTION (15 keV off axis, preset): %s (%d of 4 fitted; %d of 4 miss with every level negative)'
    % ('this code is too shallow off axis at low energy' if nshallow >= 3 else 'it is NOT too shallow off axis at low energy' if nfit >= 3 else 'undecided', nfit, nshallow))
json.dump(res, open(os.path.join(here, 'compare_klein.json'), 'w', newline='\n'), indent=1, default=float)
