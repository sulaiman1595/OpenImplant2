"""Phase 5w: P 140 keV against the digitised SIMS curves of Posselt et al. 2003, as fixed in
validation/phase5w/METRIC.md.  Runs cached in validation/phase5w/runs (not in git).
usage: python validation/phase5w/compare_posselt.py steps | compare
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DATA = os.path.join(root, 'data', 'posselt2003'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 409600; DEPTH = 20000; BIN = 200.0; NG = 20; TOL = 0.10; MIN_IONS = 20
N_SI = 8.0 / C.A_SI ** 3 * 1e24
META = json.load(open(os.path.join(DATA, 'digitise.json')))['curves']
LEVELS = {'fig1a_0deg_RT': (3e17, 1e17, 3e16), 'fig1a_7deg_RT': (3e17, 1e17, 3e16), 'fig1b_0deg_350C': (3e17, 1e17, 3e16), 'fig1b_7deg_350C': (3e17, 1e17, 3e16),
          'fig2a_0deg_RT': (1e19, 3e18, 1e18, 3e17, 1e17), 'fig2a_7deg_RT': (1e19, 3e18), 'fig2b_0deg_300C': (3e19, 1e19, 3e18), 'fig2b_7deg_350C': (3e19, 1e19, 3e18, 1e18)}
HOT = ['fig1b_0deg_350C', 'fig1b_7deg_350C', 'fig2b_0deg_300C', 'fig2b_7deg_350C']; RT = ['fig1a_0deg_RT', 'fig1a_7deg_RT', 'fig2a_0deg_RT', 'fig2a_7deg_RT']
STOP = {'srim': {}, 'imsil': dict(stopping='hobler', hobler_table='imsil')}
DAMAGE = {'none': dict(damage=False), 'REF': {}, 'I2': dict(f_rec=0.8, n_sat=N_SI, dechanneling='interstitial', vacancy_sites='remove')}
ROWS = {'ox15': 15.0, 'ox0': 0.0}
stage = sys.argv[1]
logf = open(os.path.join(here, '%s.log' % ('steps' if stage == 'steps' else 'compare_posselt')), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def sims(curve):
    d = np.loadtxt(os.path.join(DATA, curve + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    out = {}
    for L in LEVELS[curve]:
        r = M.deepest_crossing(d[:, 0] * 10.0, d[:, 1], np.log10(L))
        if r is not None:
            out[L] = r[0]
    return out


def run(curve, stop, dmg, row, nb=400):
    m = META[curve]; f = os.path.join(RUNS, '%s__%s__%s__%s__b%d.npz' % (curve, stop, dmg, row, nb))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(STOP[stop]); kw.update(DAMAGE[dmg]); t = time.time()
    r = C.implant_si('P', 140, m['dose'], tilt=m['tilt'], twist=m['twist'], n_ions=IONS, depth=DEPTH, oxide=ROWS[row], temperature=float(m['temperature_K']),
                     n_batches=nb, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run %s %s %s %s b%d: %.0f s' % (curve, stop, dmg, row, nb, time.time() - t))
    return x, grp


def depths(x, n, dose, levels):
    edges = np.arange(0.0, DEPTH + 400 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * dose / (n * BIN * 1e-8))
    y[~np.isfinite(y)] = -30.0
    out = {}
    for L in levels:
        r = M.deepest_crossing(c, y, np.log10(L)); out[L] = np.nan if r is None else r[0]
    return out


def sim(curve, stop, dmg, row, nb=400):
    dose = META[curve]['dose']; levels = LEVELS[curve]; x, grp = run(curve, stop, dmg, row, nb)
    full = depths(x, IONS, dose, levels); jk = {L: [] for L in levels}
    for g in range(NG):
        s = depths(x[grp != g], IONS * (NG - 1) / NG, dose, levels)
        for L in levels:
            jk[L].append(s[L])
    out = {}
    for L in levels:
        v = np.array(jk[L]); err = float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2)))
        out[L] = (full[L], err, int(np.count_nonzero(x >= full[L])) if np.isfinite(full[L]) else 0)
    return out


if stage == 'steps':
    log('dose steps 400 against 800, fig2a_0deg_RT (P 140 keV, 4.8e15, [001], RT), oxide 15 A, %d ions: depth (A) per level' % IONS)
    for stop in STOP:
        for dmg in ('REF', 'I2'):
            a = sim('fig2a_0deg_RT', stop, dmg, 'ox15', 400); b = sim('fig2a_0deg_RT', stop, dmg, 'ox15', 800)
            Ls = [L for L in a if np.isfinite(a[L][0]) and np.isfinite(b[L][0]) and min(a[L][2], b[L][2]) >= MIN_IONS]
            ok = all(abs(b[L][0] / a[L][0] - 1) <= 0.03 or abs(b[L][0] - a[L][0]) <= 2 * np.hypot(a[L][1], b[L][1]) for L in Ls)
            log('   %-5s %-3s %s: ' % (stop, dmg, 'AGREE' if ok else 'DIFFER') + '  '.join('%.0e: %.0f +- %.0f / %.0f +- %.0f (%+.1f %%)' % (L, a[L][0], a[L][1], b[L][0], b[L][1], 100 * (b[L][0] / a[L][0] - 1)) for L in Ls))
    sys.exit()

res = {}; fits = {}
def block(title, curves, models):
    for row in ROWS:
        log('')
        log('=== %s | row %s (oxide %g A)' % (title, row, ROWS[row]))
        for curve in curves:
            sd = sims(curve); used = [L for L in LEVELS[curve] if L in sd]
            log('%s (%s) | levels %s | SIMS depth (A) %s' % (curve, META[curve]['what'], ' '.join('%.0e' % L for L in used), ' '.join('%.0f' % sd[L] for L in used)))
            for stop, dmg in models:
                o = sim(curve, stop, dmg, row); cells = []; rel = []; ok = bool(used)
                for L in used:
                    d, e, nbey = o[L]
                    if not np.isfinite(d) or nbey < MIN_IONS:
                        cells.append('(tail missing: %d ions)' % nbey); rel.append(None); ok = False; continue
                    r = d / sd[L] - 1; rel.append(r); ok = ok and abs(r) <= TOL
                    cells.append('%6.0f +- %-3.0f (%+5.1f %%)' % (d, e, 100 * r))
                fits[(row, curve, stop, dmg)] = ok
                res['%s|%s|%s|%s' % (row, curve, stop, dmg)] = dict(levels=used, sims=[sd[L] for L in used], depth=[o[L][0] for L in used], err=[o[L][1] for L in used], rel=rel, fits=ok)
                log('   %-5s %-4s ' % (stop, dmg) + ' | '.join(cells) + ('   FITS' if ok else ''))

log('Phase 5w: P 140 keV, Posselt et al. 2003; %d ions, 400 dose steps, 200 A bins; depth error per level; FITS = every used level within 10 %%' % IONS)
block('Part A: 300 / 350 C, no damage', HOT, [(s, 'none') for s in STOP])
block('Part B: room temperature, with damage', RT, [(s, d) for s in STOP for d in ('REF', 'I2')])
log('')
log('fits (Y / n) per curve: Part A hot curves %s | Part B RT curves %s' % (' '.join(HOT), ' '.join(RT)))
passed = []
for row in ROWS:
    for s in STOP:
        fa = [fits[(row, c, s, 'none')] for c in HOT]
        log('%-4s Part A %-5s        %s%s' % (row, s, ' '.join('Y' if q else 'n' for q in fa), '   PASSES Part A' if all(fa) else ''))
        if all(fa):
            passed.append('A:%s:%s' % (row, s))
        for d in ('REF', 'I2'):
            fb = [fits[(row, c, s, d)] for c in RT]
            log('%-4s Part B %-5s %-4s   %s%s' % (row, s, d, ' '.join('Y' if q else 'n' for q in fb), '   PASSES Part B' if all(fb) else ''))
            if all(fb):
                passed.append('B:%s:%s:%s' % (row, s, d))
log('RESULT: ' + ('; '.join(passed) if passed else 'nothing passes'))
log('')
log('diagnostic, temperature effect on axis: depth(RT) - depth(hot) in A (SIMS, then each model, row ox15)')
for lo, (crt, chot, L) in (('low dose, 1e17', ('fig1a_0deg_RT', 'fig1b_0deg_350C', 1e17)), ('high dose, 3e18', ('fig2a_0deg_RT', 'fig2b_0deg_300C', 3e18))):
    a = sims(crt).get(L); b = sims(chot).get(L)
    line = '   %-16s SIMS %s' % (lo, '%+.0f' % (a - b) if a and b else 'n/a')
    for s in STOP:
        for d in ('REF', 'I2'):
            x1 = sim(crt, s, d, 'ox15')[L]; x2 = sim(chot, s, 'none', 'ox15')[L]
            line += ' | %s %s %+.0f +- %.0f' % (s, d, x1[0] - x2[0], np.hypot(x1[1], x2[1]))
    log(line)
res['passed'] = passed
json.dump(res, open(os.path.join(here, 'compare_posselt.json'), 'w', newline='\n'), indent=1, default=float)
