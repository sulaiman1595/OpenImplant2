"""Phase 5ac, additions beyond METRIC.md (made after the result was seen):
 1. Depth definition of the emulated wafer.  The scripts take depth = x / cos(tilt) (x: depth below the (100)
    surface), which is the depth below the emulated surface only for an ion that stayed on the beam axis.  The
    exact depth below a surface perpendicular to the beam is the projection of the ion's position on the beam
    direction, r . d = x cos(tilt) + (y cos(twist) + z sin(twist)) sin(tilt).  One case re-run with the lateral
    positions kept (B 150 keV along [111], preset, oxide 20 A): both edge depths.
 2. Cai Fig. 2 (<110>, "zero tilt and rotation angles": a (110) wafer by the caption).  The ratios simulation / SIMS
    of Phase 5ab (1.31-1.66) are close to sqrt 2 = 1 / cos 45.  The cached Phase 5ab runs are re-read with the three
    depth definitions: along the beam (as used), exact projection (not available from the cache: x only), and
    depth below the (100) surface (x itself), i.e. as if the samples had been (100) wafers tilted by 45 deg with
    the SIMS depth normal to the surface.  The paper does not say that; this only records the numbers.
usage: python validation/phase5ac/additions.py
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
logf = open(os.path.join(here, 'additions.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

# ---- 1
TILT = np.arccos(1.0 / np.sqrt(3.0)); TW = np.pi / 2; BIN = 100.0
meta = json.load(open(os.path.join(root, 'data', 'hobler1990', 'digitise_fig5.json')))
r = C.implant_si('B', 150, 1e13, tilt=float(np.degrees(TILT)), twist=90.0, n_ions=102400, depth=45000, oxide=20.0 * np.cos(TILT), damage=False, preset='boron_imsil')
F = r.FIN[r.FIN[:, 4] == 0]; n = len(r.FIN)
d_axis = F[:, 0] / np.cos(TILT)
d_proj = F[:, 0] * np.cos(TILT) + (F[:, 1] * np.cos(TW) + F[:, 2] * np.sin(TW)) * np.sin(TILT)
def edge(x, L):
    edges = np.arange(0.0, 80000.0, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        ly = np.log10(np.histogram(x, edges)[0] / (n * BIN * 1e-8))
    ly[~np.isfinite(ly)] = -30.0
    return M.deepest_crossing(c, ly, np.log10(L))[0]
log('1. B 150 keV along [111], preset, oxide 20 A, 102,400 ions: edge depth (A) at concentration / dose = 1e4, 1e3 cm^-1')
for name, x in (('depth = x / cos(tilt) (as used)', d_axis), ('depth = projection on the beam direction (exact)', d_proj)):
    e4, e3 = edge(x, 1e4), edge(x, 1e3)
    log('   %-50s %.0f, %.0f A (SIMS %.0f, %.0f: %+.1f, %+.1f %%)' % (name, e4, e3, meta['panels']['150']['edge_1e4_um'] * 1e4, meta['panels']['150']['edge_1e3_um'] * 1e4,
        100 * (e4 / (meta['panels']['150']['edge_1e4_um'] * 1e4) - 1), 100 * (e3 / (meta['panels']['150']['edge_1e3_um'] * 1e4) - 1)))
log('   mean of (exact - as used) over the stopped ions: %.1f A; over the ions beyond the 1e4 edge: %.1f A' % (np.mean(d_proj - d_axis), np.mean((d_proj - d_axis)[d_axis >= edge(d_axis, 1e4)])))

# ---- 2
log('')
log('2. Cai Fig. 2 (<110>), cached Phase 5ab runs: depth error per level k with depth along the beam (x / cos 45, as used) and with depth = x')
CAI = os.path.join(root, 'data', 'cai1999'); R5 = os.path.join(here, '..', 'phase5ab', 'runs'); C45 = np.cos(np.pi / 4)
for kev, depth in ((15, 12000), (35, 20000), (80, 34000)):
    d = np.loadtxt(os.path.join(CAI, 'fig2_sims_%dkeV.csv' % kev), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    cmax = d[:, 1].max(); dl = {}
    for k in range(1, 9):
        if cmax - 0.5 * k < 16.0:
            break
        q = M.deepest_crossing(d[:, 0], d[:, 1], cmax - 0.5 * k)
        if q is not None:
            dl[k] = q[0] * 1e4
    log('B %d keV | levels k = %s | SIMS depth (A): %s' % (kev, sorted(dl), ' '.join('%.0f' % dl[k] for k in sorted(dl))))
    for c in ('K1', 'H91c', 'H91'):
        z = np.load(os.path.join(R5, 'fig2_%d__%s.npz' % (kev, c))); cells = []
        for name, x, dd in (('along beam', z['x'] / C45, depth / C45), ('depth = x', z['x'], depth)):
            s = M.sim_levels_err(x, z['grp'], dd + 20, sorted(dl))
            cells.append(name + ': ' + ' '.join(('%+.0f%%' % (100 * (s[k][0] / dl[k] - 1))) if np.isfinite(s[k][0]) and s[k][2] >= 20 else 'n/a' for k in sorted(dl)))
        log('   %-5s ' % c + ' | '.join(cells))
