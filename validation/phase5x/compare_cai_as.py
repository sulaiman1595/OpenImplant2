"""Phase 5x: arsenic and 5 keV boron against the Cai et al. SIMS curves of Figs. 4-6, as fixed in
validation/phase5x/METRIC.md.  Runs cached in validation/phase5x/runs (not in git).
usage: python validation/phase5x/compare_cai_as.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DATA = os.path.join(root, 'data', 'cai1999'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; FLOOR = 16.0; TOL = 0.10; N_SI = 8.0 / C.A_SI ** 3 * 1e24
# curve -> (csv, ion, keV, tilt, twist, crystal depth A)
AS = {'As 15 keV 0/0': ('fig5_sims_15keV', 'As', 15, 0, 0, 6000), 'As 50 keV 0/0': ('fig5_sims_50keV', 'As', 50, 0, 0, 12000),
      'As 180 keV 0/0': ('fig5_sims_180keV', 'As', 180, 0, 0, 30000), 'As 15 keV 8/30': ('fig6_sims_15keV', 'As', 15, 8, 30, 4000),
      'As 100 keV 8/30': ('fig6_sims_100keV', 'As', 100, 8, 30, 8000)}
B5 = {'B 5 keV 0/0': ('fig4_sims_0_0', 'B', 5, 0, 0, 6000), 'B 5 keV 7/7': ('fig4_sims_7_7', 'B', 5, 7, 7, 6000)}
CURVES = dict(AS); CURVES.update(B5)
logf = open(os.path.join(here, 'compare_cai_as.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def data_levels(curve):
    d = np.loadtxt(os.path.join(DATA, CURVES[curve][0] + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    cmax = d[:, 1].max(); out = {}
    for k in range(1, 9):
        L = cmax - 0.5 * k
        if L < FLOOR:
            break
        r = M.deepest_crossing(d[:, 0], d[:, 1], L)
        if r is not None:
            out[k] = r[0] * 1e4
    return cmax, out


def sim(curve, name, kw, oxide=16.0):
    csv, ion, kev, tilt, twist, depth = CURVES[curve]
    f = os.path.join(RUNS, '%s__%s__ox%g.npz' % (csv, name, oxide))
    if os.path.exists(f):
        z = np.load(f); x, grp = z['x'], z['grp']
    else:
        t = time.time()
        r = C.implant_si(ion, kev, 1e13, tilt=tilt, twist=twist, n_ions=IONS, depth=depth, oxide=oxide, **kw)
        ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % 20)[ok]
        np.savez_compressed(f, x=x, grp=grp); log('   run %s %s ox%g: %.0f s' % (curve, name, oxide, time.time() - t))
    cmax, dl = data_levels(curve)
    return M.sim_levels_err(x, grp, depth + oxide, sorted(dl)), dl


def line(curve, name, kw, oxide=16.0):
    s, dl = sim(curve, name, kw, oxide); cells = []; rel = {}; ok = bool(dl)
    for k in sorted(dl):
        d, e, nb = s[k]
        if not np.isfinite(d) or nb < M.MIN_IONS:
            cells.append('%18s' % ('(no tail: %d)' % nb)); ok = False; rel[k] = None; continue
        r = d / dl[k] - 1; rel[k] = r; ok = ok and abs(r) <= TOL
        cells.append('%6.0f+-%-3.0f(%+5.1f%%)' % (d, e, 100 * r))
    log('   %-12s ' % name + ' '.join(cells) + ('   FITS' if ok else ''))
    return ok, rel


res = {}
NOD = dict(damage=False)
cands = {'srim': {}}
for n, kw in M.variants('As').items():
    if n != 'srim':
        cands[n] = kw
log('Phase 5x: Cai et al. Figs. 4-6; %d ions, oxide 16 A, 50 A bins; depth (A) at C_max x 10^(-k/2) and error against SIMS; FITS = all within 10 %%' % IONS)
log('')
log('=== Part 1: arsenic, damage off: stopping candidates')
fit1 = {c: [] for c in cands}
for curve in AS:
    cmax, dl = data_levels(curve)
    log('%s | SIMS peak 10^%.2f | levels k = %s | SIMS depth (A): %s' % (curve, cmax, sorted(dl), ' '.join('%.0f' % dl[k] for k in sorted(dl))))
    for c, kw in cands.items():
        k2 = dict(kw); k2.update(NOD)
        try:
            ok, rel = line(curve, c, k2)
        except Exception as ex:                                  # a reading the code refuses at this energy
            log('   %-12s refused: %s' % (c, str(ex)[:120])); ok, rel = False, {}
        fit1[c].append(ok); res['1|%s|%s' % (curve, c)] = dict(fits=ok, rel=rel)
passed = [c for c in cands if all(fit1[c])]
log('Part 1 fits per curve (%s):' % ', '.join(AS))
for c in cands:
    log('   %-12s %s%s' % (c, ' '.join('Y' if q else 'n' for q in fit1[c]), '   PASSES' if all(fit1[c]) else ''))
log('PART 1 RESULT: ' + (', '.join(passed) + ' pass(es)' if passed else 'no candidate passes'))
log('')
log('=== Part 2: arsenic, damage at 1e13: none / REF (default dose model) / W (rho_dechannel = 2 N_Si)')
for stop in ['srim'] + [c for c in passed if c != 'srim']:
    for curve in AS:
        cmax, dl = data_levels(curve)
        log('%s, stopping %s | SIMS depth (A): %s' % (curve, stop, ' '.join('%.0f' % dl[k] for k in sorted(dl))))
        for dn, dk in (('none', NOD), ('REF', {}), ('W', dict(rho_dechannel=2 * N_SI))):
            k2 = dict(cands[stop]); k2.update(dk)
            ok, rel = line(curve, stop + ('' if dn == 'none' else '_' + dn), k2); res['2|%s|%s|%s' % (curve, stop, dn)] = dict(fits=ok, rel=rel)
log('')
log('=== Part 3: boron 5 keV, damage off')
for ox in (16.0, 3.0):
    for curve in B5:
        cmax, dl = data_levels(curve)
        log('%s, oxide %g A | SIMS peak 10^%.2f | levels k = %s | SIMS depth (A): %s' % (curve, ox, cmax, sorted(dl), ' '.join('%.0f' % dl[k] for k in sorted(dl))))
        for c, kw in (('srim', {}), ('preset', dict(preset='boron_imsil'))):
            k2 = dict(kw); k2.update(NOD)
            ok, rel = line(curve, c, k2, ox); res['3|%s|%s|ox%g' % (curve, c, ox)] = dict(fits=ok, rel=rel)
res['part1_passed'] = passed
json.dump(res, open(os.path.join(here, 'compare_cai_as.json'), 'w', newline='\n'), indent=1, default=float)
