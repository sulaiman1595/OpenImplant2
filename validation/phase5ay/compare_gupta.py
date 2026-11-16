"""Phase 5ay: BF2 35 keV at 1e13, 1e14, 8e15, tilt / rotation 0 / 0 and 8 / 30 (Gupta et al. 1992, Fig. 3a;
data/gupta1992/fig3a_crossings.csv) against model A (bf2_damage='bohmayr'), boron alone, and model A with the weak rule,
all with the preset 'boron_imsil', oxide 10 A, divergence 0.25 deg, 253 K, as fixed in validation/phase5ay/METRIC.md.
usage: python validation/phase5ay/compare_gupta.py     (runs cached in runs/)
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C, tcad
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NG = 20; BIN = 25.0; KEV = 35.0; N_SI = 8.0 / C.A_SI ** 3 * 1e24
COMMON = dict(oxide=10.0, divergence=0.25, temperature=253.0, preset='boron_imsil', n_ions=IONS, depth=4000)
SET = {'V model A': dict(bf2_damage='bohmayr'), 'B boron alone': None, 'W model A, weak rule': dict(bf2_damage='bohmayr', rho_dechannel=2 * N_SI)}
DOSES = {'1e13': 1e13, '1e14': 1e14, '8e15': 8e15}; ORI = ((0, 0), (8, 30))
DATA = {}; PEAK = {}
for l in open(os.path.join(root, 'data', 'gupta1992', 'fig3a_crossings.csv')):
    q = l.strip().split(',')
    if l.startswith('#peak'):
        PEAK[q[1]] = 10 ** float(q[2])
    elif not l.startswith('#') and q[0] != 'dose':
        DATA.setdefault((q[0], int(q[1]), int(q[2])), {})[float(q[3])] = (float(q[4]), float(q[5]))
logf = open(os.path.join(here, 'compare_gupta.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(dose, tilt, rot, sname):
    f = os.path.join(RUNS, 'BF2_35_%s_t%d_r%d_%s.npz' % (dose, tilt, rot, sname.split()[0]))
    if not os.path.exists(f):
        t = time.time(); kw = dict(COMMON)
        if SET[sname] is None:
            r = C.implant_si('B', tcad.molecule_energies('BF2', KEV)['B'][1], DOSES[dose], tilt=float(tilt), twist=float(rot), **kw)
        else:
            r = C.implant_si('BF2', KEV, DOSES[dose], tilt=float(tilt), twist=float(rot), **SET[sname], **kw)
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0], grp=(np.arange(len(r.FIN)) % NG)[ok]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    z = np.load(f); return z['x'], z['grp']


EDGES = np.arange(0.0, 4500.0 + BIN, BIN); CEN = 0.5 * (EDGES[:-1] + EDGES[1:])
def depths(x, grp, dose, levels):
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, EDGES)[0] * DOSES[dose] / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(CEN, y, L) is None else M.deepest_crossing(CEN, y, L)[0]) for L in levels])
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))
    full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    return full, err


def judge(key, d, e):
    cells = []; rels = []; out = False; border = False; wide = True
    for L, v, s in zip(sorted(DATA[key], reverse=True), d, e):
        m, hw = DATA[key][L]; tol = max(0.10 * m, hw)
        if not np.isfinite(v):
            out = True; wide = False; rels.append(np.nan); cells.append('10^%.1f: no tail' % L); continue
        margin = tol - abs(v - m); b = abs(margin) < 2.0 * s
        border = border or b; out = out or (margin < 0 and not b); wide = wide and abs(v - m) <= max(0.20 * m, hw); rels.append(v / m - 1)
        cells.append('10^%.1f: %6.0f +- %2.0f (%+5.1f %%)%s' % (L, v, s, 100 * (v / m - 1), '?' if b else ' '))
    st = 'MISSED' if out else 'UNDECIDED' if border else 'FITTED'
    if st == 'MISSED' and wide:
        st = "MISSED (within the data's error, 20 %)"
    return st, cells, rels


res = {}; state = {}; D = {}
log('Phase 5ay: BF2 %.0f keV (boron at %.2f keV), preset boron_imsil, oxide 10 A, divergence 0.25 deg, 253 K, %d ions' % (KEV, tcad.molecule_energies('BF2', KEV)['B'][1], IONS))
log('   depth (A) +- jackknife error at each level and deviation from SIMS; ? = borderline')
for dose in DOSES:
    for tilt, rot in ORI:
        key = (dose, tilt, rot); lv = sorted(DATA[key], reverse=True)
        log(''); log('=== %s cm^-2, tilt %d / rotation %d | SIMS: %s' % (dose, tilt, rot, '  '.join('10^%.1f: %.0f +- %.0f' % (L, DATA[key][L][0], DATA[key][L][1]) for L in lv)))
        for sname in SET:
            x, grp = run(dose, tilt, rot, sname); d, e = depths(x, grp, dose, lv); st, cells, rels = judge(key, d, e)
            state[(key, sname)] = st; D[(key, sname)] = (x, grp)
            res['%s|%d|%d|%s' % (dose, tilt, rot, sname)] = dict(levels=lv, depth=d.tolist(), err=e.tolist(), rel=rels, state=st)
            log('   %-21s %s   %s' % (sname, ' | '.join(cells), st))

log(''); log('VERDICT 1 (BF2 damage option, setting V, the four curves at 1e14 and 8e15):')
keys = [(d, t, r) for d in ('1e14', '8e15') for t, r in ORI]
for sname in SET:
    log('   %-21s %s' % (sname, '; '.join('%s %d/%d %s' % (k + (state[(k, sname)],)) for k in keys)))
fv = [state[(k, 'V model A')] == 'FITTED' for k in keys]; fb = [state[(k, 'B boron alone')] == 'FITTED' for k in keys]
log('   model A fits %d of 4; needed on %d (fits where boron alone does not), does harm on %d' % (sum(fv), sum(p and not q for p, q in zip(fv, fb)), sum(q and not p for p, q in zip(fv, fb))))
log('VERDICT 2 (low-energy boron at 1e13, setting V): 0/0 %s; 8/30 %s   (boron alone: %s; %s)'
    % (state[(('1e13', 0, 0), 'V model A')], state[(('1e13', 8, 30), 'V model A')], state[(('1e13', 0, 0), 'B boron alone')], state[(('1e13', 8, 30), 'B boron alone')]))

log(''); log('SCALE-FREE 1: depth(8/30) / depth(0/0) at shared levels, measured | simulated (V) +- error | relative difference')
ok1 = True
for dose, lv in (('1e13', (17.5,)), ('1e14', (18.5, 18.0, 17.5)), ('8e15', (18.5, 18.0))):
    a, ea = depths(*D[((dose, 0, 0), 'V model A')], dose, lv); b, eb = depths(*D[((dose, 8, 30), 'V model A')], dose, lv)
    for L, p, q, sp, sq in zip(lv, a, b, ea, eb):
        m = DATA[(dose, 8, 30)][L][0] / DATA[(dose, 0, 0)][L][0]; s = q / p; es = s * np.hypot(sp / p, sq / q); good = abs(s / m - 1) <= 0.10; ok1 = ok1 and good
        res['ratio|%s|%.1f' % (dose, L)] = dict(measured=m, simulated=s, err=es)
        log('   %s 10^%.1f: %.2f | %.2f +- %.2f | %+5.1f %%%s' % (dose, L, m, s, es, 100 * (s / m - 1), '' if good else '   OUT'))
log('   -> %s' % ('reproduced at all six levels' if ok1 else 'NOT reproduced at every level'))
log('SCALE-FREE 2: 8e15, simulated depth at 8/30 against 0/0 at 10^20.5 ... 10^19 (measured: one curve)')
lv = (20.5, 20.0, 19.5, 19.0); ok2 = True
for sname in SET:
    a, ea = depths(*D[(('8e15', 0, 0), sname)], '8e15', lv); b, eb = depths(*D[(('8e15', 8, 30), sname)], '8e15', lv); r = b / a - 1
    if sname.startswith('V'):
        ok2 = bool(np.all(np.abs(r) < 0.05))
    log('   %-21s %s' % (sname, ' | '.join('10^%.1f: %+5.1f %%' % (L, 100 * q) for L, q in zip(lv, r))))
log('   -> %s (setting V, 5 %% rule)' % ('reproduced' if ok2 else 'NOT reproduced'))
log('MAXIMA of the 0/0 curves: simulated (three-bin mean) / measured; consistent within a factor 1.5')
for dose in DOSES:
    for sname in ('V model A', 'B boron alone'):
        x, grp = D[((dose, 0, 0), sname)]; h = np.convolve(np.histogram(x, EDGES)[0] * DOSES[dose] / (IONS * BIN * 1e-8), np.ones(3) / 3, mode='same'); r = h.max() / PEAK[dose]
        res['peak|%s|%s' % (dose, sname)] = dict(simulated=float(h.max()), measured=PEAK[dose], at_A=float(CEN[h.argmax()]))
        log('   %s %-14s %.2e at %4.0f A / %.2e = %.2f%s' % (dose, sname, h.max(), CEN[h.argmax()], PEAK[dose], r, '' if 1 / 1.5 <= r <= 1.5 else '   NOT consistent'))
json.dump(res, open(os.path.join(here, 'compare_gupta.json'), 'w', newline='\n'), indent=1, default=float)
