"""Phase 5k: Hobler-Murthy channel stopping candidates against the Cai et al. boron SIMS curves, as fixed
in validation/phase5k/METRIC.md (metric of Phase 5f).  usage: python validation/phase5k/compare_hobler.py [ions] [row]
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
ions = int(sys.argv[1]) if len(sys.argv) > 1 else 51200
DATA = os.path.join(root, 'data', 'cai1999'); RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
FLOOR = 16.0; TOL = 0.10
FIGS = {'fig1': dict(role='decision', tilt=0.0, twist=0.0), 'fig3': dict(role='veto', tilt=7.0, twist=30.0)}
ROW = sys.argv[2] if len(sys.argv) > 2 else 'nominal'      # nominal | div0.5 | div1.0 | tilt0.5 (on-axis figure only)
DEPTH = {15: 12000, 35: 20000, 80: 34000}
CAND = {'srim': {},
        'theses_f_eV': dict(stopping='hobler', hobler_column='f', hobler_energy_unit='eV', hobler_table='wittmann'),
        'K1_imsil': dict(stopping='hobler', hobler_table='imsil'),
        'K2_imsil_srim': dict(stopping='hobler_srim', hobler_table='imsil')}
SUF = '' if ROW == 'nominal' else '_' + ROW
logf = open(os.path.join(here, 'compare_hobler%s.log' % SUF), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def data_levels(fig, kev):
    d = np.loadtxt(os.path.join(DATA, '%s_sims_%dkeV.csv' % (fig, kev)), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    cmax = d[:, 1].max(); out = {}
    for k in range(1, 9):
        L = cmax - 0.5 * k
        if L < FLOOR:
            break
        r = M.deepest_crossing(d[:, 0], d[:, 1], L)
        if r is not None:
            out[k] = r[0] * 1e4
    return out


def run(fig, kev, cand):
    f = os.path.join(RUNS, '%s_%d_%s%s.npz' % (fig, kev, cand, '' if ROW == 'nominal' else '_' + ROW))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    cfg = dict(FIGS[fig]); t = time.time(); div = float(ROW[3:]) if ROW.startswith('div') else 0.0
    if ROW.startswith('tilt') and fig == 'fig1':
        cfg['tilt'] = float(ROW[4:])
    r = implant_si('B', kev, 1e13, tilt=cfg['tilt'], twist=cfg['twist'], n_ions=ions, depth=DEPTH[kev], oxide=16.0, damage=False, divergence=div, **CAND[cand])
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % 20)[ok]
    np.savez_compressed(f, x=x, grp=grp); log('   run %s %d keV %-16s %.0f s' % (fig, kev, cand, time.time() - t))
    return x, grp


res = {}
for fig, cfg in FIGS.items():
    for kev in (15, 35, 80):
        dl = data_levels(fig, kev); sims = {c: M.sim_levels_err(*run(fig, kev, c), DEPTH[kev], sorted(dl)) for c in CAND}
        used = [k for k in sorted(dl) if all(np.isfinite(sims[c][k][0]) and sims[c][k][2] >= M.MIN_IONS for c in CAND)]
        log('%s %s B %d keV | levels used %s of %s | SIMS depth (A): %s' % (fig, cfg['role'], kev, used, sorted(dl), ' '.join('%.0f' % dl[k] for k in used)))
        for c in CAND:
            rel = [sims[c][k][0] / dl[k] - 1 for k in used]; fits = bool(used) and all(abs(q) <= TOL for q in rel)
            res['%s|%d|%s' % (fig, kev, c)] = dict(rel=rel, fits=fits, depth=[sims[c][k][0] for k in used], err=[sims[c][k][1] for k in used])
            log('   %-16s ' % c + ' '.join('%6.0f +- %-3.0f (%+5.1f %%)' % (sims[c][k][0], sims[c][k][1], 100 * q) for k, q in zip(used, rel)) + ('   FITS' if fits else ''))
json.dump(res, open(os.path.join(here, 'compare_hobler%s.json' % SUF), 'w', newline='\n'), indent=1, default=float)
log('')
log('fits (every level within +-10 %): on axis 15/35/80 keV | 7/30 15/35/80 keV | mean and worst depth error on axis, off axis')
ok = []
for c in CAND:
    d = [res['fig1|%d|%s' % (k, c)] for k in (15, 35, 80)]; v = [res['fig3|%d|%s' % (k, c)] for k in (15, 35, 80)]
    ra = np.array([q for x in d for q in x['rel']]); rv = np.array([q for x in v for q in x['rel']])
    if all(x['fits'] for x in d + v):
        ok.append(c)
    log('%-16s %s | %s | on axis mean %+5.1f %% worst %+5.1f %% | off axis mean %+5.1f %% worst %+5.1f %%' % (c, ''.join('Y' if x['fits'] else 'n' for x in d),
        ''.join('Y' if x['fits'] else 'n' for x in v), 100 * ra.mean(), 100 * ra[np.argmax(abs(ra))], 100 * rv.mean(), 100 * rv[np.argmax(abs(rv))]))
log('candidates fitting all six curves in the nominal row: %s' % (ok or 'none'))
log(('ROW %s: fits all six curves: %s' % (ROW, ok or 'none')) if ROW != 'nominal' else
    'DECISION: ' + ('sensitivity rows needed for %s' % ok if ok else 'no candidate chosen; defaults unchanged'))
