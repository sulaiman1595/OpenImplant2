"""Phase 5bd: boron 15 keV on axis at 1e13, 5e14, 2e15, 8e15 (Klein, Park, Tasch 1991, Fig. 3a; profiles normalised to 5e14;
data/klein1991/fig3a_crossings.csv) against the preset 'boron_imsil', as fixed in validation/phase5bd/METRIC.md.
usage: python validation/phase5bd/compare_klein91.py        (runs cached in runs/)
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 819200; NSUB = 8; BIN = 25.0; NORM = 5e14; N_SI = 8.0 / C.A_SI ** 3 * 1e24
DOSES = {'1e13': 1e13, '5e14': 5e14, '2e15': 2e15, '8e15': 8e15}
ROWS = {'VERDICT: oxide 10 A, divergence 0.25': dict(oxide=10.0, divergence=0.25, tilt=0.0),
        'row: bare surface': dict(oxide=0.0, divergence=0.25, tilt=0.0),
        'row: tilt 1 instead of 0': dict(oxide=10.0, divergence=0.25, tilt=1.0),
        'row: weak rule (rho_dechannel = 2 N_Si)': dict(oxide=10.0, divergence=0.25, tilt=0.0, rho_dechannel=2 * N_SI)}
DATA = {}
for l in open(os.path.join(root, 'data', 'klein1991', 'fig3a_crossings.csv')):
    q = l.strip().split(',')
    if not l.startswith('#') and q[0] != 'dose':
        DATA.setdefault(q[0], {})[float(q[1])] = (10 * float(q[2]), 10 * float(q[3]))
logf = open(os.path.join(here, 'compare_klein91.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(dose, k, kw):
    f = os.path.join(RUNS, 'B15_%s_row%d.npz' % (dose, k))
    if not os.path.exists(f):
        t = time.time(); r = C.implant_si('B', 15.0, DOSES[dose], twist=0.0, n_ions=IONS, depth=5000, preset='boron_imsil', **kw)
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']


EDGES = np.arange(0.0, 6000.0 + BIN, BIN); CEN = 0.5 * (EDGES[:-1] + EDGES[1:])
def depths(x, levels):
    """depth (A) where the profile normalised to 5e14 falls through each level; honest error from 8 disjoint subsets"""
    def one(xx, n):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, EDGES)[0] * NORM / (n * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(CEN, y, L) is None else M.deepest_crossing(CEN, y, L)[0]) for L in levels])
    full = one(x, IONS); full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    sub = np.array([one(x[k::NSUB], IONS / NSUB) for k in range(NSUB)])
    return full, np.where(np.isfinite(sub).all(0), sub.std(0, ddof=1) / np.sqrt(NSUB), np.nan)


res = {}
log('Phase 5bd: boron 15 keV, tilt 0 / rotation 0, preset boron_imsil, 300 K, %d ions; depth where the profile normalised to 5e14 falls' % IONS)
log('   through 10^18.5, 1e18, 10^17.5: deviation from SIMS in %% +- honest error; ? = borderline')
for k, (name, kw) in enumerate(ROWS.items()):
    log(''); log('=== ' + name); states = {}; D = {}
    for dose in DOSES:
        lv = sorted(DATA[dose], reverse=True); v, h = depths(run(dose, k, kw), lv); D[dose] = dict(zip(lv, v)); out = border = False; cells = []; rel = []
        for L, a, b in zip(lv, v, h):
            m, hw = DATA[dose][L]; tol = max(0.10 * m, hw)
            if not np.isfinite(a):
                out = True; cells.append('10^%.1f: no tail' % L); rel.append(np.nan); continue
            margin = tol - abs(a - m); bd = (not np.isfinite(b)) or abs(margin) < 2 * b; border = border or bd; out = out or (margin < 0 and not bd); rel.append(a / m - 1)
            cells.append('10^%.1f: %5.0f A (%+5.1f +- %.1f %%)%s' % (L, a, 100 * (a / m - 1), 100 * b / m if np.isfinite(b) else float('nan'), '?' if bd else ' '))
        states[dose] = 'MISSED' if out else 'UNDECIDED' if border else 'FITTED'
        res['%d|%s' % (k, dose)] = dict(levels=lv, depth=v.tolist(), err=h.tolist(), rel=rel, state=states[dose])
        log('   %s: SIMS %s A | %s   %s' % (dose, ' '.join('%.0f' % DATA[dose][L][0] for L in lv), ' | '.join(cells), states[dose]))
    n = list(states.values())
    log('   -> fitted %d, undecided %d, missed %d of 4; the two new curves: 5e14 %s, 2e15 %s' % (n.count('FITTED'), n.count('UNDECIDED'), n.count('MISSED'), states['5e14'], states['2e15']))
    cells = []
    for dose in ('5e14', '2e15', '8e15'):
        r = []; ok = True
        for L in (18.5, 18.0):
            m = DATA[dose][L][0] / DATA['1e13'][L][0]; s = D[dose][L] / D['1e13'][L]; ok = ok and bool(abs(s / m - 1) <= 0.10); r.append('%.3f against %.3f' % (s, m))
        cells.append('%s: %s%s' % (dose, ', '.join(r), '' if ok else ' NOT reproduced'))
    log('   dose effect, depth(dose) / depth(1e13) at 10^18.5 and 1e18, simulated against measured: ' + ' ; '.join(cells))
json.dump(res, open(os.path.join(here, 'compare_klein91.json'), 'w', newline='\n'), indent=1, default=float)
