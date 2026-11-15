"""Phase 5b: implant_kadm with amorphous_is_si=True against (a) the digitised SIMS curves, with the
unchanged Phase 5a metric (validation/phase5a/METRIC.md, default srim stopping only), next to the
Phase 5a results of the model as first coded and of the statistical dose model; (b) the amorphous
layer depth versus dose (the Gate 4c series) with and without the option.
usage: python validation/phase5b/kadm_vs_sims.py [windows]      (default 32)
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
from openimplant.validation.compare import amorph_err
nw = int(sys.argv[1]) if len(sys.argv) > 1 else 32
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
logf = open(os.path.join(here, 'kadm_vs_sims.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

def run_si(curve):
    cfg = M.CURVES[curve]; f = os.path.join(RUNS, '%s__kadm_si_%d.npz' % (curve, nw))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    r = C.implant_kadm(cfg['ion'], cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_windows=nw, depth=cfg['depth'], amorphous_is_si=True)
    ok = r.FIN[:, 4] == 0; grp = np.arange(len(r.FIN)) // r.ions_per_window
    np.savez_compressed(f, x=r.FIN[ok, 0], grp=grp[ok]); log('   run %s kadm amorphous_is_si %d windows %.0f s' % (curve, nw, r.seconds))
    return r.FIN[ok, 0], grp[ok]

old = {}
for st in ('veto', 'consistency'):
    old.update(json.load(open(os.path.join(here, '..', 'phase5a', 'compare_%s.json' % st))))
log('(a) depth (A) at C_max x 10^(-k/2), default srim stopping; z against SIMS in brackets')
log('%-18s %2s %14s %22s %22s %22s' % ('curve', 'k', 'SIMS', 'KADM as first coded', 'KADM amorphous_is_si', 'statistical model'))
summary = {}
for curve, cfg in M.CURVES.items():
    if cfg['role'] not in ('veto', 'consistency'):
        continue
    cmax, dl = M.data_levels(curve); x, grp = run_si(curve)
    sim = M.sim_levels_err(x, grp, cfg['depth'], sorted(dl))
    for k in sorted(dl):
        ds, es, nb = sim[k]; dd, ed = dl[k]
        if not (np.isfinite(ds) and nb >= M.MIN_IONS):
            continue
        cell = lambda q: '%7.0f +- %-4.0f (%+5.1f)' % (q['d_sim'], q['e_sim'], q['z']) if q else '%22s' % '-'
        o = old.get(curve + '|kadm', {}).get('results', {}).get('nominal|srim', {}).get('levels', {}).get(str(k))
        s = old.get(curve + '|stat', {}).get('results', {}).get('nominal|srim', {}).get('levels', {}).get(str(k))
        z = (ds - dd) / np.hypot(es, ed)
        log('%-18s %2d %7.0f +- %-4.0f %s %s %s' % (curve, k, dd, ed, cell(o), '%7.0f +- %-4.0f (%+5.1f)' % (ds, es, z), cell(s)))
        summary.setdefault(curve, []).append(dict(k=k, z_new=z, z_old=o['z'] if o else None, z_stat=s['z'] if s else None, rel_new=ds / dd - 1, rel_old=(o['d_sim'] / dd - 1) if o else None))
both = [(q['z_old'], q['z_new']) for v in summary.values() for q in v if q['z_old'] is not None]
log('levels compared with both KADM versions: %d; |z| smaller with the option in %d; median |z| %.1f -> %.1f; median depth error %+.0f %% -> %+.0f %%'
    % (len(both), sum(abs(b) < abs(a) for a, b in both), np.median([abs(a) for a, b in both]), np.median([abs(b) for a, b in both]),
       100 * np.median([q['rel_old'] for v in summary.values() for q in v if q['rel_old'] is not None]),
       100 * np.median([q['rel_new'] for v in summary.values() for q in v if q['rel_old'] is not None])))

log('(b) amorphous layer depth (A), 50 % level, bin = depth/100; Tian 1998 text: As onset about 1e14, 5e14: 600 A (model) / 650 A (reflectometry); P onset about 3e14; B about 7e15')
for ion, kev, depth, doses, w in (('As', 50, 3000, (3e13, 5e13, 1e14, 2e14, 5e14), 32), ('P', 80, 6000, (1e14, 2e14, 3e14, 6e14, 1e15), 16), ('B', 15, 3000, (1e15, 3e15, 7e15), 8)):
    for d in doses:
        out = []
        for opt in (False, True):
            r = C.implant_kadm(ion, kev, d, n_windows=w, depth=depth, amorphous_is_si=opt)
            v = r.amorphous_depth(); out.append('%5.0f +- %-3.0f' % (v, amorph_err(r.T, r.n_windows, r.binw, v)))
        log('   %-2s %3g keV %8.0e   as first coded %s   amorphous_is_si %s' % (ion, kev, d, out[0], out[1]))
json.dump(summary, open(os.path.join(here, 'kadm_vs_sims.json'), 'w', newline='\n'), indent=1, default=float)
