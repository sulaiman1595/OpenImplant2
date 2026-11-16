"""Phase 5k, REPORTED ONLY (METRIC.md): Cai et al. Fig. 2, boron 1e13 cm^-2 along <110>, emulated as in
Phase 5f (beam along [110] of the (100) crystal: tilt 45 / twist 45, oxide 16 A along the beam, depth
taken along the beam).  The emulation has never been verified; this decides nothing.
usage: python validation/phase5k/report_110.py [ions]
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
ions = int(sys.argv[1]) if len(sys.argv) > 1 else 51200
DATA = os.path.join(root, 'data', 'cai1999'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
FLOOR = 16.0; C45 = np.cos(np.pi / 4)
DEPTH = {15: 12000, 35: 20000, 80: 34000}
CAND = {'srim': {},
        'theses_f_eV': dict(stopping='hobler', hobler_column='f', hobler_energy_unit='eV', hobler_table='wittmann'),
        'K1_imsil': dict(stopping='hobler', hobler_table='imsil'),
        'K2_imsil_srim': dict(stopping='hobler_srim', hobler_table='imsil')}
logf = open(os.path.join(here, 'report_110.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(kev, cand):
    f = os.path.join(RUNS, 'fig2_%d_%s.npz' % (kev, cand))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    t = time.time()
    r = implant_si('B', kev, 1e13, tilt=45.0, twist=45.0, n_ions=ions, depth=DEPTH[kev], oxide=16.0 * C45, damage=False, **CAND[cand])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0] / C45; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run fig2 %d keV %-16s %.0f s' % (kev, cand, time.time() - t))
    return x, grp


for kev in (15, 35, 80):
    d = np.loadtxt(os.path.join(DATA, 'fig2_sims_%dkeV.csv' % kev), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    cmax = d[:, 1].max(); dl = {}
    for k in range(1, 9):
        if cmax - 0.5 * k < FLOOR:
            break
        r = M.deepest_crossing(d[:, 0], d[:, 1], cmax - 0.5 * k)
        if r is not None:
            dl[k] = r[0] * 1e4
    sims = {c: M.sim_levels_err(*run(kev, c), DEPTH[kev] / C45, sorted(dl)) for c in CAND}
    used = [k for k in sorted(dl) if all(np.isfinite(sims[c][k][0]) and sims[c][k][2] >= M.MIN_IONS for c in CAND)]
    log('fig2 reported only, B %d keV <110> (emulated) | levels used %s | SIMS depth (A): %s' % (kev, used, ' '.join('%.0f' % dl[k] for k in used)))
    for c in CAND:
        log('   %-16s ' % c + ' '.join('%6.0f +- %-3.0f (%+5.1f %%)' % (sims[c][k][0], sims[c][k][1], 100 * (sims[c][k][0] / dl[k] - 1)) for k in used))
