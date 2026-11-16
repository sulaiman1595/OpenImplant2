"""Phase 5ae, addition beyond METRIC.md (made after the result was seen): the levels that the pre-set run marked
"no tail" had been crossed, with 1-16 ions beyond them (204,800 ions give 3-12 ions per 100 A bin at those levels).
 1. the suppressed depths printed with their ion counts, from the cached 204,800-ion runs;
 2. REF and W, oxide 16 A, both doses, re-run with 1,638,400 ions (8 times more); same levels, same rule.
usage: python validation/phase5ae/more_ions.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); DATA = os.path.join(root, 'data', 'tian1998'); N_SI = 8.0 / C.A_SI ** 3 * 1e24
DEPTH = 14000; BIN = 100.0; NG = 20; BIG = 1638400
SIMS = {5e15: {3e18: 6316, 1e18: 6954, 3e17: 7383, 1e17: 7678}, 2e15: {1e18: 6461, 3e17: 6865, 1e17: 7098, 3e16: 7346}}     # compare_fig10b.log
DMG = {'REF': {}, 'W': dict(rho_dechannel=2 * N_SI)}
logf = open(os.path.join(here, 'more_ions.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def depths(x, grp, dose, n, levels):
    edges = np.arange(0.0, DEPTH + 100 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * dose / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return {L: (np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in levels}
    full = one(x, n); jk = [one(x[grp != g], n * (NG - 1) / NG) for g in range(NG)]; out = {}
    for L in levels:
        v = np.array([j[L] for j in jk]); out[L] = (full[L], float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2))),
                                                    int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0)
    return out


def show(o, dose):
    return ' | '.join('%.0e: %.0f +- %.0f (%+.1f +- %.1f %%; %d ions)' % (L, o[L][0], o[L][1], 100 * (o[L][0] / s - 1), 100 * o[L][1] / s, o[L][2]) if np.isfinite(o[L][0])
                      else '%.0e: not crossed' % L for L, s in SIMS[dose].items())


log('1. the pre-set runs (204,800 ions, oxide 16 A): every level, with the ions beyond it')
for dose in SIMS:
    for dmg in DMG:
        z = np.load(os.path.join(RUNS, 'B80_%g_%s_ox16_b400.npz' % (dose, dmg)))
        log('   %g %-3s ' % (dose, dmg) + show(depths(z['x'], z['grp'], dose, 204800, SIMS[dose]), dose))
log('')
log('2. %d ions, oxide 16 A; FITS = every level within 10 %% with at least 20 ions beyond it' % BIG)
for dose in SIMS:
    for dmg, kw in DMG.items():
        f = os.path.join(RUNS, 'B80_%g_%s_ox16_b400_big.npz' % (dose, dmg))
        if os.path.exists(f):
            z = np.load(f); x, grp = z['x'], z['grp']
        else:
            t = time.time()
            r = C.implant_si('B', 80, dose, tilt=0, twist=0, n_ions=BIG, depth=DEPTH, oxide=16.0, preset='boron_imsil', **kw)
            ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
            log('   (run %g %s: %.0f s)' % (dose, dmg, time.time() - t))
        o = depths(x, grp, dose, BIG, SIMS[dose])
        fit = all(np.isfinite(o[L][0]) and o[L][2] >= 20 and abs(o[L][0] / s - 1) <= 0.10 for L, s in SIMS[dose].items())
        log('   %g %-3s ' % (dose, dmg) + show(o, dose) + ('   FITS' if fit else ''))
