"""Phase 5e: implant_si(damage_model='tian1997') against the digitised data, nothing fitted.
(a) SIMS curves, Phase 5a metric unchanged (validation/phase5a/METRIC.md), default srim stopping,
    next to the Phase 5a result of the default dose model ('mcimpl', Wittmann Table 3.4);
(b) amorphous layer of As 50 keV 7/30 against the RBS edges of Fig. 2(b), Tian's measure: 100 N/N_alpha,
    edge line 85-25 % extrapolated to 100 % (validation/phase5c).
amorphous_at (fraction of N_alpha at which a bin is amorphous) is not in the paper: 0.90, 0.95, 0.99
are all reported.   usage: python validation/phase5e/tian1997_vs_data.py [ions]   (default 64000)
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
ions = int(sys.argv[1]) if len(sys.argv) > 1 else 64000
AT = (0.90, 0.95, 0.99)
VALID = {'B': 50, 'P': 100, 'As': 150}                    # keV, stated validity of the model
logf = open(os.path.join(here, 'tian1997_vs_data.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

old = {}
for st in ('veto', 'consistency'):
    old.update(json.load(open(os.path.join(here, '..', 'phase5a', 'compare_%s.json' % st))))
log('(a) depth (A) at C_max x 10^(-k/2); z against SIMS in brackets; %d ions; * = energy above the stated validity of the model' % ions)
log('%-19s %2s %14s %22s ' % ('curve', 'k', 'SIMS', 'mcimpl (Phase 5a)') + ' '.join('%22s' % ('tian1997 at %.2f' % a) for a in AT))
zs = {'mcimpl': [], **{a: [] for a in AT}}
for curve, cfg in M.CURVES.items():
    if cfg['role'] not in ('veto', 'consistency'):
        continue
    cmax, dl = M.data_levels(curve); sims = {}
    for a in AT:
        r = implant_si(cfg['ion'], cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=ions, depth=cfg['depth'],
                         damage_model='tian1997', amorphous_at=a)
        ok = r.FIN[:, 4] == 0
        sims[a] = M.sim_levels_err(r.FIN[ok, 0], (np.arange(len(r.FIN)) % 20)[ok], cfg['depth'], sorted(dl))
    star = '*' if cfg['kev'] > VALID[cfg['ion']] else ' '
    for k in sorted(dl):
        if not all(np.isfinite(sims[a][k][0]) and sims[a][k][2] >= M.MIN_IONS for a in AT):
            continue
        dd, ed = dl[k]
        o = old.get(curve + '|stat', {}).get('results', {}).get('nominal|srim', {}).get('levels', {}).get(str(k))
        row = '%-18s%s %2d %7.0f +- %-4.0f ' % (curve, star, k, dd, ed) + ('%7.0f +- %-4.0f (%+5.1f) ' % (o['d_sim'], o['e_sim'], o['z']) if o else '%22s ' % '-')
        for a in AT:
            ds, es, nb = sims[a][k]; z = (ds - dd) / np.hypot(es, ed)
            row += '%7.0f +- %-4.0f (%+5.1f) ' % (ds, es, z)
            if o:
                zs[a].append(z)
        if o:
            zs['mcimpl'].append(o['z'])
        log(row)
log('levels compared with both models: %d; median |z|: mcimpl %.1f; tian1997 %s' % (len(zs['mcimpl']), np.median(np.abs(zs['mcimpl'])),
    ', '.join('%.2f: %.1f' % (a, np.median(np.abs(zs[a]))) for a in AT)))
log('levels with |z| < 3: mcimpl %d; tian1997 %s' % (sum(abs(z) < 3 for z in zs['mcimpl']), ', '.join('%.2f: %d' % (a, sum(abs(z) < 3 for z in zs[a])) for a in AT)))

sys.path.insert(0, os.path.join(here, '..', 'phase5c'))
sys.argv = sys.argv[:1]
import rbs_compare as R                                   # re-prints its own table (unchanged)
log('')
log('(b) As 50 keV 7/30: layer thickness (A) from 100 N/N_alpha, edge 85-25 %% extrapolated to 100 %%; RBS 338 +- 12 (1e14), 562 +- 12 (5e14)')
log('    error = scatter of 5 seeds (one damage profile per run); also the first dose step at which any bin is amorphous')
xc = (np.arange(100) + 0.5) * R.DEPTH / 100
for dose, ref in ((2e13, None), (5e13, None), (1e14, 338.0), (2e14, None), (5e14, 562.0)):
    row = '    %.0e ' % dose
    for a in AT:
        t = []
        for sd in range(5):
            r = implant_si('As', 50, dose, tilt=7, twist=30, n_ions=6400, depth=R.DEPTH, damage_model='tian1997', amorphous_at=a, seed=(sd, sd))
            q = R.thickness(xc, np.minimum(100.0 * r.frenkel / r.n_sat, 100.0))
            t.append(q[0] if q else np.nan)
        t = np.array(t)
        if np.all(np.isfinite(t)):
            e = t.std(ddof=1)
            row += ' | at %.2f: %4.0f +- %-3.0f' % (a, t.mean(), e) + (' (z %+5.1f)' % ((t.mean() - ref) / np.hypot(e, 12.0)) if ref else '%10s' % '')
        else:
            row += ' | at %.2f: none (max %3.0f %%)   ' % (a, 100 * r.frenkel.max() / r.n_sat)
    log(row)
