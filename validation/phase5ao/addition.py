"""Phase 5ao ADDITION (METRIC.md, "Addition after the web search"): two sets bracketing what IMSIL's default rule for the exponent
would give, same curves and analysis as compare_fig.py (of which this is a copy with other sets).
Original header: Phase 5ao: sensitivity of arsenic profiles to the inputs that Hobler and Murthy 2000 do not state (q, E1, f), with
the values read off their figures (hobler_table='hobler_murthy_fig'), as fixed in validation/phase5ao/METRIC.md.
Runs cached in runs/ (not in git).   usage: python validation/phase5ao/addition.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NG = 20; TOL = 0.10; N_SI = 8.0 / C.A_SI ** 3 * 1e24
H = dict(stopping='hobler', hobler_table='hobler_murthy_fig')
SETS = {'srim': {}, 'e0': dict(H, hobler_f='eq6', hobler_q=0.0), 'i15': dict(H, hobler_f='eq6', hobler_q=0.18, hobler_e_ref=1.5e5),
        'i87': dict(H, hobler_f='eq6', hobler_q=0.245, hobler_e_ref=8.73e5)}
DMG = {'off': dict(damage=False), 'W': dict(rho_dechannel=2 * N_SI)}
P = ('posselt2005', 100.0); K = ('cai1999', 50.0); A3 = (3e17, 1e17, 3e16)
# name: (data set and bin, csv, keV, fluence, tilt, twist, depth A, oxide A, damage, levels as C (cm^-3))
CURVES = {'A Posselt 50 keV [001] 8.1e10': (P, 'fig1c_As50_8.1e10_sims', 50, 8.1e10, 0, 0, 12000, 5.0, 'off', tuple(8.1e10 * 10 ** o for o in (4.5, 4.25, 4.0))),
          'A Posselt 50 keV [001] 1.2e12': (P, 'fig1c_As50_1.2e12_sims', 50, 1.2e12, 0, 0, 12000, 5.0, 'off', tuple(1.2e12 * 10 ** o for o in (4.5, 4.25, 4.0, 3.75, 3.5))),
          'B Cai 15 keV 8/30': (K, 'fig6_sims_15keV', 15, 1e13, 8, 30, 4000, 16.0, 'off', A3), 'B Cai 100 keV 8/30': (K, 'fig6_sims_100keV', 100, 1e13, 8, 30, 8000, 16.0, 'off', A3),
          'C Cai 50 keV 0/0 no damage': (K, 'fig5_sims_50keV', 50, 1e13, 0, 0, 12000, 16.0, 'off', A3), 'C Cai 50 keV 0/0 weak rule': (K, 'fig5_sims_50keV', 50, 1e13, 0, 0, 12000, 16.0, 'W', A3),
          'C Cai 180 keV 0/0 no damage': (K, 'fig5_sims_180keV', 180, 1e13, 0, 0, 30000, 16.0, 'off', A3), 'C Cai 180 keV 0/0 weak rule': (K, 'fig5_sims_180keV', 180, 1e13, 0, 0, 30000, 16.0, 'W', A3)}
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(key, name, cv):
    (ds, binw), csv, kev, flu, tilt, twist, depth, ox, dmg, lv = cv
    f = os.path.join(RUNS, '%s__%s__%s__ox%g.npz' % (csv, name, dmg, ox))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(SETS[name]); kw.update(DMG[dmg]); t = time.time()
    r = C.implant_si('As', kev, flu, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=depth, oxide=ox, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    print('   run %s %s: %.0f s' % (key, name, time.time() - t), flush=True)
    return x, grp


def depths(x, grp, flu, depth, binw, lv):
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
log('Phase 5ao: arsenic, ADDITION: exponent as the default rule of IMSIL would give it (i15, i87), e0 and srim for reference; %d ions; deviation in depth from SIMS (%%)' % IONS)
for key, cv in CURVES.items():
    (ds, binw), csv, kev, flu, tilt, twist, depth, ox, dmg, lv = cv
    d = np.loadtxt(os.path.join(root, 'data', ds, csv + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    sx = d[:, 0] * (10.0 if ds == 'posselt2005' else 1e4)
    sd = np.array([(np.nan if M.deepest_crossing(sx, d[:, 1], np.log10(L)) is None else M.deepest_crossing(sx, d[:, 1], np.log10(L))[0]) for L in lv])
    use = np.isfinite(sd)
    log(''); log('=== %s (oxide %g A) | levels %s cm^-3 | SIMS %s A' % (key, ox, ' '.join('%.1e' % L for L in lv), ' '.join('%.0f' % q if np.isfinite(q) else '-' for q in sd)))
    rels = []
    for name in SETS:
        x, grp = run(key, name, cv); dd, ee = depths(x, grp, flu, depth, binw, lv); rel = dd / sd - 1
        ok = bool(np.all(np.isfinite(rel[use])) and np.all(np.abs(rel[use]) <= TOL))
        res['%s|%s' % (key, name)] = dict(depth=dd.tolist(), err=ee.tolist(), rel=rel.tolist(), within=ok)
        if name != 'srim':
            rels.append(rel)
        log('   %-6s ' % name + ' | '.join('          -' if not u else ('    no tail' if not np.isfinite(r) else '%+5.1f +- %.1f' % (100 * r, 100 * e / s)) for r, e, s, u in zip(rel, ee, sd, use))
            + ('   every level within 10 %' if ok else ''))
    rels = np.array(rels)[:, use]; nt = np.any(~np.isfinite(rels), 0); lo = np.nanmin(rels, 0); hi = np.nanmax(rels, 0)
    log('   spread of the three sets (e0, i15, i87): ' + ' | '.join('%+.0f to %+.0f%s' % (100 * a, 100 * b, ' (some: no tail)' if n else '') for a, b, n in zip(lo, hi, nt)))
    res['%s|spread' % key] = dict(lo=lo.tolist(), hi=hi.tolist())
    if np.any(hi - lo > 0.10) or np.any(nt):
        matters.append(key)
log(''); log('THE UNSTATED INPUTS %s' % ('MATTER (spread above 10 points) on: ' + '; '.join(matters) if matters else 'do not matter at the 10-point level on these curves'))
log('No winner is named; nothing is adopted (METRIC.md).')
json.dump(res, open(os.path.join(here, 'addition.json'), 'w', newline='\n'), indent=1, default=float)
