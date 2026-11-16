"""Phase 5ba: arsenic 15 / 50 / 180 keV, 1e14, tilt 0 / 2 / 10 deg at rotations 0 / 22 / 45 deg (Yang et al. 1992, Fig. 1;
data/yang1992/fig1_crossings.csv) against the preset 'arsenic_weak' (P), the optional channel stopping (H) and the
default (D), as fixed in validation/phase5ba/METRIC.md.  Runs cached in runs/.
usage: python validation/phase5ba/compare_yang.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 819200; NSUB = 8; DOSE = 1e14; N_SI = 8.0 / C.A_SI ** 3 * 1e24
BINW = {15: 50.0, 50: 100.0, 180: 200.0}; DEPTH = {15: 4000, 50: 8000, 180: 16000}
SET = {'P': dict(preset='arsenic_weak'), 'H': dict(stopping='hobler', hobler_table='imsil', rho_dechannel=2 * N_SI), 'D': {}}
NAME = {'P': "preset 'arsenic_weak'", 'H': 'channel stopping + weak rule', 'D': 'default'}
CURVES = ('t0', 't2', 't10r0', 't10r'); GEOM = {'t0': ((0.0, 0),), 't2': ((2.0, 0), (2.0, 22), (2.0, 45)), 't10r0': ((10.0, 0),), 't10r': ((10.0, 22), (10.0, 45))}
DATA = {}
for l in open(os.path.join(root, 'data', 'yang1992', 'fig1_crossings.csv')):
    q = l.strip().split(',')
    if not l.startswith('#') and q[0] != 'kev' and not (q[1] == 't0' and q[5] == '1'):          # merged tilt-0 levels are not counted
        DATA.setdefault((int(q[0]), q[1]), {})[float(q[2])] = (1e4 * float(q[3]), 1e4 * float(q[4]))
logf = open(os.path.join(here, 'compare_yang.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(kev, tilt, rot, s, div=0.25):
    f = os.path.join(RUNS, 'As%d_t%g_r%d_%s_div%g.npz' % (kev, tilt, rot, s, div))
    if not os.path.exists(f):
        t = time.time(); r = C.implant_si('As', kev, DOSE, tilt=float(tilt), twist=float(rot), n_ions=IONS, depth=DEPTH[kev], oxide=10.0, divergence=div, **SET[s])
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']


def depths(x, kev, levels):
    """depth (A) at each level and honest error (8 disjoint subsets / sqrt 8; nan where a subset does not reach the level)"""
    edges = np.arange(0.0, DEPTH[kev] + 2000.0, BINW[kev]); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, n):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * DOSE / (n * BINW[kev] * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0]) for L in levels])
    full = one(x, IONS); full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    sub = np.array([one(x[k::NSUB], IONS / NSUB) for k in range(NSUB)])
    return full, np.where(np.isfinite(sub).all(0), sub.std(0, ddof=1) / np.sqrt(NSUB), np.nan)


def curve(kev, name, s, geom=None, div=0.25):
    lv = sorted(DATA[(kev, name)], reverse=True); V = []; H = []
    for tilt, rot in (geom or GEOM[name]):
        v, h = depths(run(kev, tilt, rot, s, div), kev, lv); V.append(v); H.append(h)
    V = np.array(V); H = np.array(H)
    return lv, V.mean(0), np.sqrt((H ** 2).sum(0)) / len(V), V


def judge(kev, name, lv, v, h):
    out = border = False; wide = True; cells = []; rel = []
    for L, a, b in zip(lv, v, h):
        m, hw = DATA[(kev, name)][L]; tol = max(0.10 * m, hw)
        if not np.isfinite(a):
            out = True; wide = False; cells.append('no tail'); rel.append(np.nan); continue
        margin = tol - abs(a - m); bd = (not np.isfinite(b)) or abs(margin) < 2 * b
        border = border or bd; out = out or (margin < 0 and not bd); wide = wide and abs(a - m) <= max(0.20 * m, hw); rel.append(a / m - 1)
        cells.append('%+5.1f +- %.1f%s' % (100 * (a / m - 1), 100 * b / m if np.isfinite(b) else float('nan'), '?' if bd else ' '))
    st = 'MISSED' if out else 'UNDECIDED' if border else 'FITTED'
    return (st + ', within 20 %' if st == 'MISSED' and wide else st), cells, rel


res = {}; state = {}
log('Phase 5ba: arsenic 1e14, oxide 10 A, divergence 0.25 deg, 300 K, %d ions; deviation of the depth from SIMS in %% +- honest error at the' % IONS)
log('   levels of each curve (1e18, 10^17.5, 1e17, 10^16.5, 1e16 unless left out); ? = borderline')
for kev in (15, 50, 180):
    for name in CURVES:
        lv = sorted(DATA[(kev, name)], reverse=True)
        log(''); log('=== %d keV, %s | levels %s | SIMS (A): %s' % (kev, name, ' '.join('%.1f' % L for L in lv), ' '.join('%.0f' % DATA[(kev, name)][L][0] for L in lv)))
        for s in SET:
            lv, v, h, V = curve(kev, name, s); st, cells, rel = judge(kev, name, lv, v, h); state[(kev, name, s)] = st
            res['%d|%s|%s' % (kev, name, s)] = dict(levels=lv, depth=v.tolist(), err=h.tolist(), rel=rel, state=st, single=V.tolist())
            log('   %s %-30s %s   %s' % (s, NAME[s], ' | '.join(cells), st))
log(''); log('STATES by tilt group (15 / 50 / 180 keV)')
for s in SET:
    log('   %s %-30s %s' % (s, NAME[s], ' ; '.join('%s: %s' % (n, ' / '.join(state[(k, n, s)] for k in (15, 50, 180))) for n in CURVES)))
for s in SET:
    n = [state[(k, c, s)] for k in (15, 50, 180) for c in CURVES]
    log('   %s: fitted %d, undecided %d, missed within 20 %% %d, missed %d of 12' % (s, n.count('FITTED'), n.count('UNDECIDED'), n.count('MISSED, within 20 %'), n.count('MISSED')))
log('THE VERDICT is the line of P.  H against P: helps on %d curves, harms on %d' % (sum(state[(k, c, 'H')] == 'FITTED' and state[(k, c, 'P')] != 'FITTED' for k in (15, 50, 180) for c in CURVES),
                                                                            sum(state[(k, c, 'P')] == 'FITTED' and state[(k, c, 'H')] != 'FITTED' for k in (15, 50, 180) for c in CURVES)))

log(''); log('ROTATION at tilt 10: depth(rotation 0) / depth(rotations 22, 45): measured | P | H | D ; then simulated rotation 45 / rotation 22 (P)')
for kev in (15, 50, 180):
    lv = sorted(set(DATA[(kev, 't10r0')]) & set(DATA[(kev, 't10r')]), reverse=True); ok = {s: True for s in SET}
    for L in lv:
        m = DATA[(kev, 't10r0')][L][0] / DATA[(kev, 't10r')][L][0]; cells = []
        for s in SET:
            a = depths(run(kev, 10.0, 0, s), kev, [L])[0][0]; b = np.mean([depths(run(kev, 10.0, r, s), kev, [L])[0][0] for r in (22, 45)]); q = a / b
            ok[s] = ok[s] and bool(abs(q / m - 1) <= 0.10); cells.append('%.2f' % q); res['ratio|%d|%.1f|%s' % (kev, L, s)] = dict(measured=m, simulated=q)
        c = depths(run(kev, 10.0, 45, 'P'), kev, [L])[0][0] / depths(run(kev, 10.0, 22, 'P'), kev, [L])[0][0]
        log('   %3d keV 10^%.1f: %.2f | %s ; %.3f' % (kev, L, m, ' | '.join(cells), c))
    log('   %3d keV: reproduced (every ratio within 10 %%): %s' % (kev, ', '.join('%s %s' % (s, 'yes' if ok[s] else 'NO') for s in SET)))

log(''); log('SENSITIVITY rows (preset P only; fixed in the METRIC): deviation in % at the levels of the curve')
for kev in (15, 50, 180):
    for name, geom, div, label in (('t0', ((0.5, 0),), 0.25, 'tilt 0.5 instead of 0'), ('t0', ((0.0, 0),), 0.0, 'tilt 0, divergence 0'),
                                   ('t2', ((1.5, 0),), 0.25, 'tilt 1.5, rotation 0'), ('t2', ((2.0, 0),), 0.25, 'tilt 2.0, rotation 0 (for reference)'), ('t2', ((2.5, 0),), 0.25, 'tilt 2.5, rotation 0')):
        lv, v, h, V = curve(kev, name, 'P', geom, div); st, cells, rel = judge(kev, name, lv, v, h)
        res['sens|%d|%s|%s' % (kev, name, label)] = dict(levels=lv, depth=v.tolist(), rel=rel, state=st)
        log('   %3d keV %-3s %-38s %s   %s' % (kev, name, label, ' | '.join(cells), st))
json.dump(res, open(os.path.join(here, 'compare_yang.json'), 'w', newline='\n'), indent=1, default=float)
