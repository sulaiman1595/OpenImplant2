"""Phase 5ah, further ADDITIONS after the result was seen; cached runs only (compare_bef.py and supplement.py first).
1. how well each SIMS level depth is defined (first and deepest crossing of the digitised curve);
2. simulated / measured concentration at fixed depths on the channeled shoulders of panels e and f (jackknife);
3. integral of the simulated profile over the depth window of the digitised SIMS curve, against the SIMS integral.
usage: python validation/phase5ah/supplement2.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
RUNS = os.path.join(here, 'runs'); DATA = os.path.join(root, 'data', 'herzog1995'); IONS = 102400; NG = 20
PAN = {'b': (1.2e13, (1e18, 3e17, 1e17)), 'e': (1.5e13, (1e18, 3e17, 1e17)), 'f': (1.3e13, (3e17, 1e17, 3e16))}
MOD = {'P1 REF': 'P1_REF__ox%g__dosecorr', 'P1 W': 'P1_W__ox%g__dosecorr', 'P1 no damage': 'P1_no_damage__ox%g'}
logf = open(os.path.join(here, 'supplement2.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def load(panel):
    d = np.loadtxt(os.path.join(DATA, '%s_sims_lowdose.csv' % panel), delimiter=',', skiprows=2); return d[np.argsort(d[:, 0], kind='stable')]


def jack(fun, x, grp):
    full = fun(x, IONS); jk = np.array([fun(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.sum((jk - jk.mean(0)) ** 2, 0))


log('Phase 5ah supplement 2 (additions after the pre-set comparison; cached runs)')
log('')
log('=== 1. SIMS level depths: first and deepest crossing of the digitised curve after its maximum (A)')
for pn, (dose, levels) in PAN.items():
    s = load(pn); x = s[:, 0] * 1e4; y = s[:, 1]; i0 = int(np.argmax(y)); out = []
    for L in levels:
        below = np.nonzero(y[i0:] < np.log10(L))[0]; above = np.nonzero(y >= np.log10(L))[0]
        out.append('%.0e: %.0f to %.0f' % (L, x[i0 + below[0]], x[above[-1]]))
    log('   panel %s: ' % pn + ' | '.join(out))

log('')
log('=== 2. concentration, simulation / SIMS, at fixed depths (window +-100 A; SIMS: mean of log10 of the digitised points in the window)')
for pn, zs in (('e', (1000, 1500, 2000, 2500, 3000)), ('f', (1000, 1500, 2000, 2500, 3000, 3500))):
    dose = PAN[pn][0]; s = load(pn); sx = s[:, 0] * 1e4
    sc = [10 ** s[np.abs(sx - z) <= 100, 1].mean() for z in zs]; ns = [int(np.count_nonzero(np.abs(sx - z) <= 100)) for z in zs]
    log('panel %s: depths %s A | SIMS %s cm^-3 (%s points)' % (pn, ' '.join('%d' % z for z in zs), ' '.join('%.2g' % c for c in sc), ' '.join(str(n) for n in ns)))
    for ox in (0.0, 10.0):
        for m, pat in MOD.items():
            z = np.load(os.path.join(RUNS, ('%s_nominal__' % pn) + (pat % ox) + '.npz'))
            f, e = jack(lambda xx, nn: np.array([np.count_nonzero(np.abs(xx - q) <= 100) * dose / (nn * 200e-8) for q in zs]), z['d'], z['grp'])
            log('   oxide %2g A  %-13s ' % (ox, m) + ' | '.join('%.2f +- %.2f' % (a / c, b / c) for a, b, c in zip(f, e, sc)))

log('')
log('=== 3. integral over the depth window of the digitised SIMS curve: simulation / SIMS')
def window(pn, dose, x0, files):
    s = load(pn); s = s[s[:, 0] * 1e4 >= x0]; x = s[:, 0] * 1e-4; y = 10.0 ** s[:, 1]; I = float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(x))); lo, hi = s[0, 0] * 1e4, s[-1, 0] * 1e4
    log('panel %s: window %.0f to %.0f A; SIMS integral %.3g cm^-2 = %.2f x stated dose; largest gap between digitised points %.0f A' % (pn, lo, hi, I, I / dose, np.diff(s[:, 0]).max() * 1e4))
    for name, f in files:
        z = np.load(os.path.join(RUNS, f)); f1, e1 = jack(lambda xx, nn: np.array([np.count_nonzero((xx >= lo) & (xx <= hi)) * dose / nn]), z['d'], z['grp'])
        log('   %-28s %.3f +- %.3f' % (name, f1[0] / I, e1[0] / I))
window('a', 1.3e13, 600, [('P1 REF twist 0, oxide 0', 'a_twist0.npz'), ('P1 REF twist 45, oxide 0', 'a_twist45.npz')])
for pn in 'bef':
    window(pn, PAN[pn][0], 0, [('%s, oxide %g' % (m, ox), ('%s_nominal__' % pn) + (pat % ox) + '.npz') for ox in (0.0, 10.0) for m, pat in MOD.items()])

log('')
log('=== 4. sensitivity: level depths if the simulated concentrations are multiplied by 0.75 (the integrals of section 3 are 1.23-1.39), relative to SIMS')
sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
def dep(x, n, dose, levels):
    edges = np.arange(0.0, 12000.0, 100.0); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * dose / (n * 100e-8))
    y[~np.isfinite(y)] = -30.0
    return np.array([M.deepest_crossing(c, y, np.log10(L))[0] for L in levels])
for pn, (dose, levels) in PAN.items():
    s = load(pn); sd = np.array([M.deepest_crossing(s[:, 0] * 1e4, s[:, 1], np.log10(L))[0] for L in levels])
    for ox in (0.0, 10.0):
        for m, pat in MOD.items():
            z = np.load(os.path.join(RUNS, ('%s_nominal__' % pn) + (pat % ox) + '.npz'))
            f, e = jack(lambda xx, nn: dep(xx, nn, 0.75 * dose, levels), z['d'], z['grp']); rel = f / sd - 1
            log('   panel %s oxide %2g A  %-13s ' % (pn, ox, m) + ' | '.join('%+.1f +- %.1f %%' % (100 * r, 100 * b / q) for r, b, q in zip(rel, e, sd)) + ('   within 10 % at every level' if np.all(np.abs(rel) <= 0.10) else ''))
