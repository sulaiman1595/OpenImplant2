"""Phase 6a, ADDITION after the gate (labelled as such; nothing of the gate is changed): from the cached runs only.
1. Weights of each stage: the weighted share of ions that stop beyond each split depth, split run against the
   reference (binomial error for the reference, 32 groups of primary ions for the split run).
2. Gain with an error: the error of each level depth by a delete-one-group jackknife over 32 groups (the gate used 8
   subsets, which makes a gain uncertain by far more than the factor 2 written at first).  The error of an unsplit run
   of 102,400 ions is taken from the large reference run (jackknife error x sqrt(n_ref / 102,400)), which is better
   determined than that of the 102,400-ion run itself; the latter is printed beside it.
   gain = (error unsplit / error split)^2 x (time unsplit / time split); its own relative error is about
   sqrt(2 / 31 + 2 / 31) x 2 = 0.5 for the squared ratio of two errors with 31 degrees of freedom each (stated, not fitted).
usage: python validation/phase6a/addition.py"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import gate6a as G
NG = 32
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

def jk(x, w, grp, depth, ks):
    """level depths and their delete-one-group jackknife errors (NG groups)"""
    full = np.array([G.levels(x, w, depth, ks)[k][0] for k in ks])
    d = np.array([[G.levels(x[grp != g], w[grp != g], depth, ks)[k][0] for k in ks] for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * ((d - d.mean(0)) ** 2).sum(0))

log('Phase 6a addition (after the gate): weights of each stage, and gains with errors; cached runs only')
for name, c in G.CASES.items():
    depth = c['kw']['depth'] + 2000.0; nref = c['ref'][2]
    xr = np.load(os.path.join(here, '..', c['ref'][0], 'runs', c['ref'][1]))['x']; wr = np.ones(len(xr))
    s = G.run(name, 'split', seed=G.SPLIT_SEED); u = G.run(name, 'unsplit')
    log(''); log('=== %s' % name)
    log('   share of the ions that stop beyond a split depth (weighted):   reference            split            z')
    for d in G.planes(xr):
        pr = np.count_nonzero(xr >= d) / nref; er = np.sqrt(pr * (1 - pr) / nref)
        g = np.array([s['w'][(s['x'] >= d) & (s['p'] % NG == i)].sum() / (G.NP / NG) for i in range(NG)])
        ps = s['w'][s['x'] >= d].sum() / G.NP; es = g.std(ddof=1) / np.sqrt(NG)
        log('      beyond %6.0f A: %.6f +- %.6f   %.6f +- %.6f   %+.2f   (entries of the split run: %d)' % (d, pr, er, ps, es, (ps - pr) / np.hypot(er, es), np.count_nonzero(s['x'] >= d)))
    ks = [k for k in range(1, 13) if np.isfinite(G.levels(xr, wr, depth, [k])[k][0]) and G.levels(xr, wr, depth, [k])[k][1] >= 40]
    fr, er = jk(xr, wr, np.arange(len(xr)) % NG, depth, ks)
    fs, es = jk(s['x'], s['w'], s['p'] % NG, depth, ks)
    fu, eu = jk(u['x'], u['w'], u['p'] % NG, depth, ks)
    tr = float(u['seconds']) / float(s['seconds'])
    log('   level: error of the depth (A), 32-group jackknife: unsplit 102,400 from the reference | from the 102,400 run itself | split 102,400 | gain +- about 50 %%  (time ratio unsplit / split %.2f)' % tr)
    for i, k in enumerate(ks):
        e_un = er[i] * np.sqrt(nref / G.NP)
        log('      level %d: %7.1f | %7.1f | %7.1f | %5.1f' % (k, e_un, eu[i], es[i], (e_un / es[i]) ** 2 * tr))

# 3. Gain measured on a quantity with an exact unsplit error: the share of the ions that stop beyond a depth
#    (unsplit: binomial, p (1 - p) / n; split: 32 groups of primary ions).  The level-depth errors above scatter too
#    much to carry a gain (the deepest crossing is not a smooth quantity: values between 0.3 and 83 in one case).
#    gain = binomial variance at 102,400 ions / split variance x (time unsplit / time split); the split variance from
#    32 groups is known to about 25 %.
log(''); log('GAIN ON THE TAIL SHARE (exact unsplit error): depth beyond which the given share of the reference ions stops')
from openimplant import crystal as C
import time
for name, c in G.CASES.items():
    nref = c['ref'][2]; xr = np.load(os.path.join(here, '..', c['ref'][0], 'runs', c['ref'][1]))['x']
    s = G.run(name, 'split', seed=G.SPLIT_SEED); u = G.run(name, 'unsplit'); tr = float(u['seconds']) / float(s['seconds'])
    row = []
    for f in (0.1, 0.01, 0.001, 1e-4, 3e-5):
        d = float(np.quantile(xr, 1.0 - f)); p = np.count_nonzero(xr >= d) / nref
        g = np.array([s['w'][(s['x'] >= d) & (s['p'] % NG == i)].sum() / (G.NP / NG) for i in range(NG)])
        row.append('%g: %.1f' % (f, p * (1 - p) / G.NP / (g.std(ddof=1) ** 2 / NG) * tr))
    log('   %-14s gain at share %s' % (name, '; '.join(row)))
# exploration, labelled: other settings on one case (B 15 keV 1e13, 4 / 30), not part of the gate
name = 'B15_1e13_t4'; c = G.CASES[name]; nref = c['ref'][2]
xr = np.load(os.path.join(here, '..', c['ref'][0], 'runs', c['ref'][1]))['x']; u = G.run(name, 'unsplit')
log(''); log('EXPLORATION (%s only, 102,400 primary ions, seed (3, 4); not part of the gate): other depths / numbers of copies' % name)
for m, fr in ((4, [0.25 ** k for k in range(1, 7)]), (2, [0.5 ** k for k in range(1, 13)]), (10, [0.03, 0.003, 0.0003])):
    pl = sorted(set(float(np.round(np.quantile(xr, 1.0 - f), -1)) for f in fr))
    r = C.implant_si(c['ion'], c['kev'], c['dose'], split_depths=pl, split_factor=m, n_ions=G.NP, seed=G.SPLIT_SEED, **c['kw'])
    x, w, p_ = r.stopped_weighted(); tr = float(u['seconds']) / r.seconds; row = []
    for f in (0.1, 0.01, 0.001, 1e-4, 3e-5):
        d = float(np.quantile(xr, 1.0 - f)); p = np.count_nonzero(xr >= d) / nref
        g = np.array([w[(x >= d) & (p_ % NG == i)].sum() / (G.NP / NG) for i in range(NG)])
        row.append('%g: %.1f' % (f, p * (1 - p) / G.NP / (g.std(ddof=1) ** 2 / NG) * tr))
    log('   %d copies at %d depths (%s A), %.0f s, %d entries: gain at share %s' % (m, len(pl), ', '.join('%.0f' % v for v in pl), r.seconds, len(x), '; '.join(row)))
