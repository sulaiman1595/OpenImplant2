"""Phase 5l, step (a): shapes of the <110> profiles.  Cai et al. Fig. 2 (SIMS, and the paper's own
simulation) against this code's emulated <110> runs of Phase 5k (cached), as log10 concentration at
fixed depths.  Simulation normalised to the dose 1e13 cm^-2 (depth along the beam, 100 A bins).
usage: python validation/phase5l/shapes.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
DATA = os.path.join(root, 'data', 'cai1999'); RUNS = os.path.join(root, 'validation', 'phase5k', 'runs')
out = open(os.path.join(here, 'shapes.log'), 'w', newline='\n')
def log(s):
    print(s); out.write(s + '\n')
IONS = 51200; DOSE = 1e13; BIN = 100.0
def curve(name):
    d = np.loadtxt(os.path.join(DATA, name), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    return d[:, 0] * 1e4, d[:, 1]
for kev, grid in ((15, range(250, 6001, 500)), (35, range(500, 9001, 750)), (80, range(500, 12501, 1000))):
    xs, ys = curve('fig2_sims_%dkeV.csv' % kev); xc, yc = curve('fig2_sim_%dkeV.csv' % kev)
    log('B %d keV <110>: SIMS peak 10^%.2f at %.0f A, ends at %.0f A | Cai simulation peak 10^%.2f at %.0f A' % (kev, ys.max(), xs[ys.argmax()], xs.max(), yc.max(), xc[yc.argmax()]))
    rows = {}
    for cand in ('srim', 'K1_imsil', 'K2_imsil_srim'):
        z = np.load(os.path.join(RUNS, 'fig2_%d_%s.npz' % (kev, cand))); x = z['x']
        edges = np.arange(0, 40000 + BIN, BIN); h = np.histogram(x, edges)[0] * DOSE / (IONS * BIN * 1e-8); c = 0.5 * (edges[:-1] + edges[1:])
        rows[cand] = (c, h); i = h.argmax()
        log('   %-14s peak 10^%.2f at %.0f A; median depth %.0f A; 99 %% depth %.0f A' % (cand, np.log10(h.max()), c[i], np.median(x), np.percentile(x, 99)))
    log('   depth (A)      ' + ' '.join('%6d' % g for g in grid))
    log('   SIMS           ' + ' '.join('%6.2f' % np.interp(g, xs, ys) if xs.min() <= g <= xs.max() else '     -' for g in grid))
    log('   Cai simulation ' + ' '.join('%6.2f' % np.interp(g, xc, yc) if xc.min() <= g <= xc.max() else '     -' for g in grid))
    for cand, (c, h) in rows.items():
        log('   %-14s ' % cand + ' '.join(('%6.2f' % np.log10(np.interp(g, c, h))) if np.interp(g, c, h) > 0 else '     -' for g in grid))
