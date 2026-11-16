"""Phase 5a, steps 3-6: simulated profiles against the digitised SIMS curves, exactly as fixed
in validation/phase5a/METRIC.md (levels, errors, rows, decision rule).

usage:  python validation/phase5a/compare.py STAGE [--ions N] [--windows W]
        STAGE = decision | veto | consistency | report
Runs are cached in validation/phase5a/runs/<key>.npz (stopped depths, error-group index,
ion count), so stages can be repeated and the report re-made without re-running.
"""
import json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, ROOT)
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)

DATA = os.path.join(ROOT, 'data', 'tian1998'); RUNS = os.path.join(HERE, 'runs')
BINW = 50.0                     # A = 0.005 um (METRIC section 2)
MIN_IONS = 20

# fig5a curves are EXCLUDED: the SIMS peak (about 10^20.4) lies under the UT-MARLOWE histogram and was not
# digitised (largest digitised point 10^19.5), so levels relative to C_max cannot be formed (deviation, see VALIDATION.md).
# curve -> implant, role, CSVs that define C_max, noise floor (log10; None = not reached), depth of the simulated crystal (A)
CURVES = {
    'fig10b_sims_1e13':  dict(ion='B', kev=80, dose=1e13, tilt=0, twist=0, role='decision', cmax=['fig10b_sims_1e13'], floor=15.0, depth=30000),
    'fig10a_sims_5e14':  dict(ion='B', kev=15, dose=5e14, tilt=7, twist=30, role='veto', cmax=['fig10a_sims_5e14'], floor=None, depth=6000),
    'fig10a_sims_2e15':  dict(ion='B', kev=15, dose=2e15, tilt=7, twist=30, role='veto', cmax=['fig10a_sims_2e15'], floor=None, depth=6000),
    'fig10a_sims_8e15':  dict(ion='B', kev=15, dose=8e15, tilt=7, twist=30, role='veto', cmax=['fig10a_sims_8e15'], floor=None, depth=6000),
    'fig1a_sims_7_30':   dict(ion='As', kev=50, dose=1e14, tilt=7, twist=30, role='veto', cmax=['fig1a_sims_peak_shared', 'fig1a_sims_7_30'], floor=None, depth=5000),
    'fig2a_sims_1e14':   dict(ion='As', kev=50, dose=1e14, tilt=7, twist=30, role='veto', cmax=['fig2a_sims_1e14'], floor=15.8, depth=5000),
    'fig4a_sims_7_30':   dict(ion='P', kev=80, dose=5e14, tilt=7, twist=30, role='veto', cmax=['fig4a_sims_peak_unattributed', 'fig4a_sims_7_30'], floor=16.3, depth=8000),
    'fig5a_sims_7_30':   dict(ion='P', kev=50, dose=2e15, tilt=7, twist=30, role='excluded', cmax=['fig5a_sims_peak_unattributed', 'fig5a_sims_7_30'], floor=16.5, depth=6000),
    'fig1a_sims_1_0':    dict(ion='As', kev=50, dose=1e14, tilt=1, twist=0, role='consistency', cmax=['fig1a_sims_peak_shared', 'fig1a_sims_1_0'], floor=None, depth=6000),
    'fig2a_sims_5e14':   dict(ion='As', kev=50, dose=5e14, tilt=7, twist=30, role='consistency', cmax=['fig2a_sims_5e14'], floor=None, depth=5000),
    'fig4a_sims_0_0':    dict(ion='P', kev=80, dose=5e14, tilt=0, twist=0, role='consistency', cmax=['fig4a_sims_peak_unattributed', 'fig4a_sims_0_0'], floor=None, depth=10000),
    'fig5a_sims_0_0':    dict(ion='P', kev=50, dose=2e15, tilt=0, twist=0, role='excluded', cmax=['fig5a_sims_peak_unattributed', 'fig5a_sims_0_0'], floor=None, depth=8000),
    'fig9a_sims_15keV':  dict(ion='B', kev=15, dose=8e15, tilt=1, twist=0, role='consistency', cmax=['fig9a_sims_15keV'], floor=17.0, depth=6000),
    'fig9a_sims_35keV':  dict(ion='B', kev=35, dose=8e15, tilt=1, twist=0, role='consistency', cmax=['fig9a_sims_35keV'], floor=17.0, depth=9000),
    'fig9a_sims_80keV':  dict(ion='B', kev=80, dose=8e15, tilt=1, twist=0, role='consistency', cmax=['fig9a_sims_80keV'], floor=17.0, depth=14000),
}


def variants(ion):
    """candidate stopping models (METRIC section 4): default + column x unit (x table for P, As)"""
    out = {'srim': dict()}
    for col in 'fa':
        for unit in ('eV', 'keV'):
            for tab in (('wittmann',) if ion == 'B' else ('wittmann', 'hoessinger')):
                name = '%s_%s' % (col, unit) + ('' if ion == 'B' else '_' + tab[0].upper())
                out[name] = dict(stopping='hobler', hobler_column=col, hobler_energy_unit=unit, hobler_table=tab)
    return out


def load(name):
    a = np.loadtxt(os.path.join(DATA, name + '.csv'), delimiter=',', skiprows=2, ndmin=2)
    return a[np.argsort(a[:, 0])]            # depth_um, log10 C, err_depth_um, err_log10


# ---------------------------------------------------------------- level depths
def deepest_crossing(x, y, L):
    """deepest x at which the curve (x increasing, y = log10 C) is still >= L, linear interpolation
    to the next point; None if never >= L or if the last point is still >= L (not crossed)"""
    idx = np.where(y >= L)[0]
    if len(idx) == 0 or idx[-1] == len(x) - 1:
        return None
    i = idx[-1]
    return x[i] + (y[i] - L) / (y[i] - y[i + 1]) * (x[i + 1] - x[i]), i


def data_levels(curve):
    cfg = CURVES[curve]; d = load(curve)
    cmax = max(load(n)[:, 1].max() for n in cfg['cmax'])
    out = {}
    for k in range(1, 13):
        L = cmax - 0.5 * k
        if cfg['floor'] is not None and L < cfg['floor'] + 0.5:
            break
        r = deepest_crossing(d[:, 0], d[:, 1], L)
        if r is None:
            continue
        dk, i = r
        slope = abs((d[i + 1, 1] - d[i, 1]) / (d[i + 1, 0] - d[i, 0]))
        err = np.hypot(d[i, 2], d[i, 3] / slope)             # um
        out[k] = (dk * 1e4, err * 1e4)                       # A
    return cmax, out


def sim_levels(x, depth, ks):
    """level depths (A) of a sample of stopped depths x (A): histogram with BINW bins, own maximum"""
    edges = np.arange(0.0, depth + BINW, BINW)
    h = np.histogram(x, edges)[0].astype(float)
    with np.errstate(divide='ignore'):
        y = np.log10(h)
    y[~np.isfinite(y)] = -30.0
    c = 0.5 * (edges[:-1] + edges[1:]); ymax = y.max()
    out = {}
    for k in ks:
        r = deepest_crossing(c, y, ymax - 0.5 * k)
        out[k] = np.nan if r is None else r[0]
    return out


def sim_levels_err(x, grp, depth, ks):
    full = sim_levels(x, depth, ks)
    g = np.unique(grp); jk = {k: [] for k in ks}
    for q in g:
        s = sim_levels(x[grp != q], depth, ks)
        for k in ks:
            jk[k].append(s[k])
    out = {}
    for k in ks:
        v = np.array(jk[k]); n = len(v)
        out[k] = (full[k], float(np.sqrt((n - 1) / n * ((v - v.mean()) ** 2).sum())), int(np.count_nonzero(x >= full[k])) if np.isfinite(full[k]) else 0)
    return out


# ---------------------------------------------------------------- runs (cached)
def run(curve, vname, model, row='nominal', ions=None, windows=16, seed=(0, 0)):
    """model: 'perfect' (simulate_si), 'stat' (implant_si), 'kadm' (implant_kadm).  row: sensitivity row."""
    cfg = CURVES[curve]; kw = dict(variants(cfg['ion'])[vname])
    tilt, twist, div = cfg['tilt'], cfg['twist'], 0.0
    if row.startswith('div'):
        div = float(row[3:])
    elif row.startswith('tilt'):
        tilt = float(row[4:])
    key = '%s__%s__%s__%s' % (curve, vname, model, row)
    f = os.path.join(RUNS, key + '.npz'); os.makedirs(RUNS, exist_ok=True)
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp'], float(z['n']), float(z['seconds'])
    t0 = time.time()
    if model == 'perfect':
        r = C.simulate_si(cfg['ion'], cfg['kev'], tilt=tilt, twist=twist, n_ions=ions, thickness=cfg['depth'], divergence=div, seed=seed, **kw)
        F = r.FIN; grp = np.arange(len(F)) % 20
    elif model == 'stat':
        r = implant_si(cfg['ion'], cfg['kev'], cfg['dose'], tilt=tilt, twist=twist, n_ions=ions, depth=cfg['depth'], divergence=div, seed=seed, **kw)
        F = r.FIN; grp = np.arange(len(F)) % 20
    else:
        r = C.implant_kadm(cfg['ion'], cfg['kev'], cfg['dose'], tilt=tilt, twist=twist, n_windows=windows, depth=cfg['depth'], divergence=div, seed=seed, **kw)
        F = r.FIN; grp = np.arange(len(F)) // r.ions_per_window
    ok = F[:, 4] == 0
    sec = time.time() - t0
    np.savez_compressed(f, x=F[ok, 0], grp=grp[ok], n=len(F), seconds=sec)
    return F[ok, 0], grp[ok], float(len(F)), sec


def compare(curve, model, rows=('nominal',), vnames=None, ions=None, windows=16, log=print):
    """METRIC sections 2, 3, 6 for one curve and damage model: z_k and chi2 per variant and row"""
    cfg = CURVES[curve]; cmax, dl = data_levels(curve)
    vnames = vnames or list(variants(cfg['ion']))
    res = {}
    for row in rows:
        sims = {}
        for v in vnames:
            x, grp, n, sec = run(curve, v, model, row, ions=ions, windows=windows)
            sims[v] = sim_levels_err(x, grp, cfg['depth'], sorted(dl))
            log('   run %-44s %-9s %-11s %8d ions %6.0f s' % (curve, model, v + ' ' + row, n, sec))
        # a level is used only if every variant has it with >= MIN_IONS at or beyond it (METRIC 2c)
        used = [k for k in sorted(dl) if all(np.isfinite(sims[v][k][0]) and sims[v][k][2] >= MIN_IONS for v in vnames)]
        for v in vnames:
            zs = {}
            for k in used:
                ds, es, nb = sims[v][k]; dd, ed = dl[k]
                zs[k] = dict(d_sim=ds, e_sim=es, beyond=nb, d_data=dd, e_data=ed, z=(ds - dd) / np.hypot(es, ed))
            res[(row, v)] = dict(levels=zs, chi2=float(sum(q['z'] ** 2 for q in zs.values())), used=used,
                                 dropped=[k for k in sorted(dl) if k not in used])
    return cmax, res


def table(curve, model, cmax, res, log=print):
    rows = sorted({r for r, _ in res}, key=lambda r: (r != 'nominal', r))
    for row in rows:
        vs = [v for r, v in res if r == row]
        used = res[(row, vs[0])]['used']
        log('%s | %s | %s | log10 C_max(data) %.2f | levels k (C_max x 10^-k/2) used %s, dropped %s' % (curve, model, row, cmax, used, res[(row, vs[0])]['dropped']))
        if not used:
            continue
        q0 = res[(row, vs[0])]['levels']
        log('   %-10s ' % 'data (A)' + ' '.join('%7.0f +- %-4.0f' % (q0[k]['d_data'], q0[k]['e_data']) for k in used))
        for v in vs:
            q = res[(row, v)]['levels']
            log('   %-10s ' % v + ' '.join('%7.0f +- %-4.0f' % (q[k]['d_sim'], q[k]['e_sim']) for k in used)
                + '   z ' + ' '.join('%+6.1f' % q[k]['z'] for k in used) + '   chi2 %8.1f   ions beyond deepest level %d' % (res[(row, v)]['chi2'], q[used[-1]]['beyond']))


def save(name, allres):
    out = {}
    for (curve, model), (cmax, res) in allres.items():
        out['%s|%s' % (curve, model)] = dict(cmax=cmax, results={'%s|%s' % rv: r for rv, r in res.items()})
    json.dump(out, open(os.path.join(HERE, name), 'w', newline='\n'), indent=1, default=float)


if __name__ == '__main__':
    stage = sys.argv[1]
    arg = lambda flag, d: int(sys.argv[sys.argv.index(flag) + 1]) if flag in sys.argv else d
    logf = open(os.path.join(HERE, 'compare_%s.log' % stage), 'w', newline='\n')
    def log(s):
        print(s, flush=True); logf.write(s + '\n'); logf.flush()
    allres = {}
    if stage == 'decision':
        c = 'fig10b_sims_1e13'; n = arg('--ions', 200000)
        allres[(c, 'perfect')] = compare(c, 'perfect', rows=('nominal', 'div0.5', 'div1.0', 'tilt0.5'), ions=n, log=log)
        allres[(c, 'stat')] = compare(c, 'stat', rows=('nominal',), ions=arg('--ions-stat', 64000), log=log)
    elif stage in ('veto', 'consistency'):
        for c, cfg in CURVES.items():
            if cfg['role'] != stage:
                continue
            rows = ('nominal', 'div0.5', 'div1.0') if stage == 'veto' else ('nominal',)
            if stage == 'consistency' and cfg['ion'] == 'P':
                rows = ('nominal', 'tilt1')
            allres[(c, 'stat')] = compare(c, 'stat', rows=rows, ions=arg('--ions', 64000), log=log)
            allres[(c, 'kadm')] = compare(c, 'kadm', rows=('nominal',), windows=arg('--windows', 16), log=log)
    for (c, m), (cmax, res) in allres.items():
        table(c, m, cmax, res, log)
    save('compare_%s.json' % stage, allres)
