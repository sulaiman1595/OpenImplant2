"""Phase 5ao Part D (METRIC.md, Addition 2): the arsenic set printed in Bohmayr's dissertation (hobler_table='imsil') against srim
at the fluences with a dose effect, default and weak de-channeling rule; a copy of compare_fig.py with other sets and curves.
Original header: Phase 5ao: sensitivity of arsenic profiles to the inputs that Hobler and Murthy 2000 do not state (q, E1, f), with
the values read off their figures (hobler_table='hobler_murthy_fig'), as fixed in validation/phase5ao/METRIC.md.
Runs cached in runs/ (not in git).   usage: python validation/phase5ao/lowdose.py   (ADDITION after the result was seen: the two lowest fluences with the dose model)
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
NG = 20; TOL = 0.10; N_SI = 8.0 / C.A_SI ** 3 * 1e24
H = dict(stopping='hobler', hobler_table='hobler_murthy_fig')
SETS = {'srim': {}, 'imsil': dict(stopping='hobler', hobler_table='imsil')}
DMG = {'off': dict(damage=False), 'W': dict(rho_dechannel=2 * N_SI), 'REF': {}}
P = ('posselt2005', 100.0); K = ('cai1999', 50.0); A3 = (3e17, 1e17, 3e16)
# name: (data set and bin, csv, keV, fluence, tilt, twist, depth A, oxide A, damage, levels as C (cm^-3))
OFF = (4.5, 4.25, 4.0, 3.75, 3.5)
CURVES = {}
for flu, stem, n in ((8.1e10, 'fig1c_As50_8.1e10_sims', 102400), (1.2e12, 'fig1c_As50_1.2e12_sims', 102400)):
    for dmg, lab in (('REF', 'default rule'), ('W', 'weak rule')):
        CURVES['D Posselt 50 keV [001] %.1e %s' % (flu, lab)] = (P, stem, 50, flu, 0, 0, 12000, 5.0, dmg, tuple(flu * 10 ** o for o in (OFF[:3] if flu < 1e11 else OFF)), n)
logf = open(os.path.join(here, 'lowdose.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(key, name, cv):
    (ds, binw), csv, kev, flu, tilt, twist, depth, ox, dmg, lv, IONS = cv
    f = os.path.join(RUNS, '%s__%s__%s__ox%g__n%d.npz' % (csv, name, dmg, ox, IONS))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(SETS[name]); kw.update(DMG[dmg]); t = time.time()
    r = C.implant_si('As', kev, flu, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=depth, oxide=ox, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s %s: %.0f s' % (key, name, time.time() - t), flush=True)
    return x, grp


def depths(x, grp, flu, depth, binw, lv, IONS):
    edges = np.arange(0.0, depth + 500 + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * flu / (nn * binw * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in lv])
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))
    full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    return full, err


res = {}; matters = []
log('Phase 5ao Part D, ADDITION (lowest fluences): arsenic, the set of Table 2.5 of the Bohmayr dissertation (imsil) and srim with the dose model; deviation in depth from SIMS (%)')
for key, cv in CURVES.items():
    (ds, binw), csv, kev, flu, tilt, twist, depth, ox, dmg, lv, IONS = cv
    d = np.loadtxt(os.path.join(root, 'data', ds, csv + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    sx = d[:, 0] * (10.0 if ds == 'posselt2005' else 1e4)
    sd = np.array([(np.nan if M.deepest_crossing(sx, d[:, 1], np.log10(L)) is None else M.deepest_crossing(sx, d[:, 1], np.log10(L))[0]) for L in lv])
    use = np.isfinite(sd)
    log(''); log('=== %s (oxide %g A) | levels %s cm^-3 | SIMS %s A' % (key, ox, ' '.join('%.1e' % L for L in lv), ' '.join('%.0f' % q if np.isfinite(q) else '-' for q in sd)))
    rels = []
    for name in SETS:
        x, grp = run(key, name, cv); dd, ee = depths(x, grp, flu, depth, binw, lv, IONS); rel = dd / sd - 1
        ok = bool(np.all(np.isfinite(rel[use])) and np.all(np.abs(rel[use]) <= TOL))
        res['%s|%s' % (key, name)] = dict(depth=dd.tolist(), err=ee.tolist(), rel=rel.tolist(), within=ok)
        log('   %-6s ' % name + ' | '.join('          -' if not u else ('    no tail' if not np.isfinite(r) else '%+5.1f +- %.1f' % (100 * r, 100 * e / s)) for r, e, s, u in zip(rel, ee, sd, use))
            + ('   every level within 10 %' if ok else ''))
json.dump(res, open(os.path.join(here, 'lowdose.json'), 'w', newline='\n'), indent=1, default=float)
