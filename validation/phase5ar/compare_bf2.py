"""Phase 5ar: BF2, model A (boron at E0 m_B / m_BF2 with the damage numbers of the molecule), against Bohmayr's Fig. 6.8
and Tian's Fig. 7(a), as fixed in validation/phase5ar/METRIC.md.  Runs cached in runs/ (not in git).
usage: python validation/phase5ar/compare_bf2.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C, tcad
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NG = 20; TOL = 0.10; BIN = 25.0; N_SI = 8.0 / C.A_SI ** 3 * 1e24
DMG = {'boron alone': None, 'model A': dict(bf2_damage='bohmayr'), 'model A, weak rule': dict(bf2_damage='bohmayr', rho_dechannel=2 * N_SI)}
STOP = {'default': {}, 'boron_imsil': dict(preset='boron_imsil')}
# name: (file, keV of the molecule, dose, tilt, twist, oxide A, crystal depth A, kind, levels or depths, verdict?)
CURVES = {'Bohmayr BF2 40 keV 5e13': (('bohmayr1995', 'BF2_40_sims'), 40, 5e13, 7, 63, 100.0, 3000, 'depth', (3e18, 1e18, 3e17, 1e17, 3e16), True),
          'Tian BF2 65 keV 1e13': (('tian1998', 'fig7a_sims_1e13'), 65, 1e13, 1, 0, 0.0, 4000, 'conc', (600.0, 1000.0, 1250.0), True),
          'Tian BF2 65 keV 5e14': (('tian1998', 'fig7a_sims_5e14'), 65, 5e14, 1, 0, 0.0, 4000, 'depth', (3e19, 2e19), True),
          'Tian BF2 65 keV 2e15': (('tian1998', 'fig7a_sims_2e15'), 65, 2e15, 1, 0, 0.0, 4000, 'depth', (1e20, 5e19), True),
          'Tian BF2 65 keV 8e15': (('tian1998', 'fig7a_sims_8e15'), 65, 8e15, 1, 0, 0.0, 4000, 'depth', (3e20,), False)}
logf = open(os.path.join(here, 'compare_bf2.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(name, dmg, stop, oxide):
    _, kev, dose, tilt, twist, _, depth, _, _, _ = CURVES[name]
    f = os.path.join(RUNS, '%s__%s__%s__ox%g.npz' % (name.replace(' ', '_'), dmg.replace(' ', '_').replace(',', ''), stop, oxide))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(STOP[stop]); t = time.time()
    if DMG[dmg] is None:
        r = C.implant_si('B', tcad.molecule_energies('BF2', kev)['B'][1], dose, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=depth, oxide=oxide, **kw)
    else:
        r = C.implant_si('BF2', kev, dose, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=depth, oxide=oxide, **DMG[dmg], **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s | %s | %s | oxide %g: %.0f s' % (name, dmg, stop, oxide, time.time() - t), flush=True)
    return x, grp


def measure(x, grp, dose, depth, kind, lv):
    edges = np.arange(0.0, depth + 500 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        if kind == 'conc':
            return np.array([np.count_nonzero(np.abs(xx - z) <= 50.0) * dose / (nn * 100e-8) for z in lv])
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * dose / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in lv])
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))
    if kind == 'depth':
        full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    return full, err


res = {}; fits = {}
log('Phase 5ar: BF2, boron atom at E0 m_B / m_BF2 = %.4f E0; %d ions; depth rows: deviation in depth (%%); concentration rows: simulated / measured' % (tcad.molecule_energies('BF2', 1.0)['B'][1], IONS))
for name, ((ds, fn), kev, dose, tilt, twist, oxide, depth, kind, lv, judged) in CURVES.items():
    d = np.loadtxt(os.path.join(root, 'data', ds, fn + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]; sx = d[:, 0] * 1e4
    if kind == 'depth':
        ref = np.array([(np.nan if M.deepest_crossing(sx, d[:, 1], np.log10(L)) is None else M.deepest_crossing(sx, d[:, 1], np.log10(L))[0]) for L in lv])
        head = 'levels %s cm^-3 | SIMS %s A' % (' '.join('%.0e' % L for L in lv), ' '.join('%.0f' % q if np.isfinite(q) else '-' for q in ref))
    else:
        ref = 10 ** np.interp(lv, sx, d[:, 1]); head = 'depths %s A | SIMS %s cm^-3' % (' '.join('%.0f' % z for z in lv), ' '.join('%.2e' % q for q in ref))
    log(''); log('=== %s, tilt %g, twist %g | %s%s' % (name, tilt, twist, head, '' if judged else '   (no verdict, METRIC.md)'))
    for ox in ([oxide] if ds == 'bohmayr1995' else [0.0, 16.0]):
        log('   -- oxide %g A%s' % (ox, '' if ox == oxide else ' (SENSITIVITY)'))
        for stop in STOP:
            for dmg in DMG:
                x, grp = run(name, dmg, stop, ox); v, e = measure(x, grp, dose, depth, kind, lv)
                if kind == 'depth':
                    rel = v / ref - 1; ok = bool(np.all(np.isfinite(rel)) and np.all(np.abs(rel) <= TOL))
                    cells = ' | '.join('    no tail' if not np.isfinite(r) else '%+5.1f +- %.1f' % (100 * r, 100 * b / s) for r, b, s in zip(rel, e, ref))
                else:
                    rel = v / ref; ok = bool(np.all((rel >= 0.80) & (rel <= 1.25)))
                    cells = ' | '.join('%.2f +- %.2f' % (r, b / s) for r, b, s in zip(rel, e, ref))
                res['%s|ox%g|%s|%s' % (name, ox, stop, dmg)] = dict(value=v.tolist(), err=e.tolist(), rel=rel.tolist(), fits=ok)
                if ox == oxide and judged:
                    fits[(name, stop, dmg)] = ok
                log('   %-12s %-19s %s%s' % (stop, dmg, cells, '   FITS' if ok else ''))
log(''); log('=== nominal rows, curves fitted (Bohmayr; Tian 1e13, 5e14, 2e15)')
names = [n for n in CURVES if CURVES[n][-1]]
for stop in STOP:
    for dmg in DMG:
        f = [fits[(n, stop, dmg)] for n in names]; log('   %-12s %-19s %s   %d of 4' % (stop, dmg, ' '.join('Y' if q else 'n' for q in f), sum(f)))
a = [fits[(n, 'boron_imsil', 'model A')] for n in names]; b = [fits[(n, 'boron_imsil', 'boron alone')] for n in names]
log('THE VERDICT (model A with boron_imsil): fits %d of 4 curves; needed on %d (fits where boron alone does not), does harm on %d'
    % (sum(a), sum(p and not q for p, q in zip(a, b)), sum(q and not p for p, q in zip(a, b))))
json.dump(res, open(os.path.join(here, 'compare_bf2.json'), 'w', newline='\n'), indent=1, default=float)
