"""Phase 9a gate: adaptive trajectory splitting, implant_si(split_adaptive=N) (Schmidt's criterion on depth slabs),
must not change the result; and what it gains.  Criteria: validation/phase9a/METRIC.md (fixed before the runs).
The cases, the statistics and the pass marks are those of Phase 6a (validation/phase6a/gate6a.py is imported).
usage: python validation/phase9a/gate9a.py [unbiased] [damage] [determinism]     (no argument: all three)
Runs are cached in validation/phase9a/runs (not in git)."""
import json, os, sys
import numpy as np
from scipy import stats as st
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase6a')); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import gate6a as G
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
NMAX = 10; NP = G.NP; NSUB = G.NSUB; SEED = G.SPLIT_SEED
logf = None


def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(name, kind, n=NP, seed=(0, 0), threads=None, cache=True):
    """kind: 'adaptive' (split_adaptive = NMAX), 'tally' (split_adaptive = 0: nothing split, path-length tally on),
    'unsplit' (the default path), 'fixed' (Phase 6a: three depths x 10) -> dict(x, w, p, seconds, frenkel, gen, ...)"""
    c = G.CASES[name]; f = os.path.join(RUNS, '%s_%s_n%d_s%d_%d.npz' % (name, kind, n, seed[0], seed[1]))
    if cache and os.path.exists(f):
        return dict(np.load(f, allow_pickle=True))
    kw = dict(c['kw'], n_ions=n, seed=seed, threads=threads)
    extra = {}
    if kind in ('adaptive', 'tally'):
        r = C.implant_si(c['ion'], c['kev'], c['dose'], split_adaptive=(NMAX if kind == 'adaptive' else 0), **kw)
        x, w, p = r.stopped_weighted()
        h = r.split_depth_history
        hist = np.full((len(h), NMAX), np.nan)
        for i, q in enumerate(h):
            hist[i, :len(q)] = q
        extra = dict(path=r.path_length, hist=hist, entries=len(r.weights))
    elif kind == 'fixed':
        xref = np.load(os.path.join(here, '..', c['ref'][0], 'runs', c['ref'][1]))['x']
        r = C.implant_si(c['ion'], c['kev'], c['dose'], split_depths=G.planes(xref), split_factor=G.MFAC, **kw)
        x, w, p = r.stopped_weighted()
    else:
        r = C.implant_si(c['ion'], c['kev'], c['dose'], **kw)
        ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; w = np.ones(len(x)); p = np.nonzero(ok)[0]
    d = dict(x=x, w=w, p=p, seconds=r.seconds, frenkel=r.frenkel, gen=r.generated, **extra)
    if cache:
        np.savez_compressed(f, **d)
    print('   run %s: %.0f s' % (os.path.basename(f), r.seconds), flush=True)
    return d


def unbiased(seed=SEED, only=None):
    C.implant_si('B', 15.0, 1e13, n_ions=400, depth=5000, preset='boron_imsil', split_adaptive=2)       # compile
    res = {}; zs = []
    for name, c in G.CASES.items():
        if only and name != only:
            continue
        depth = c['kw']['depth'] + 2000.0; nref = c['ref'][2]
        xr = np.load(os.path.join(here, '..', c['ref'][0], 'runs', c['ref'][1]))['x']
        one = np.ones(len(xr))
        ks = [k for k in range(1, 13) if np.isfinite(G.levels(xr, one, depth, [k])[k][0]) and G.levels(xr, one, depth, [k])[k][1] >= 40]
        fr, er, cr = G.stats(xr, one, np.arange(len(xr)) % NSUB, nref, depth, ks)
        er[0] = np.sqrt(fr[0] * (1 - fr[0]) / nref)
        # all three kinds are run NOW, one after the other, so that their times can be compared (same PC, same hour)
        u = run(name, 'unsplit'); fx = run(name, 'fixed', seed=G.SPLIT_SEED); a = run(name, 'adaptive', seed=seed)
        fa, ea, ca = G.stats(a['x'], a['w'], a['p'] % NSUB, NP, depth, ks)
        fu, eu, cu = G.stats(u['x'], u['w'], u['p'] % NSUB, NP, depth, ks)
        ff, ef, cf = G.stats(fx['x'], fx['w'], fx['p'] % NSUB, NP, depth, ks)
        z = (fa - fr) / np.sqrt(ea ** 2 + er ** 2)
        same = np.abs(fa - fr) <= 1e-9 * np.abs(fr)          # as in Phase 6a: equal to rounding (As: every ion stops) -> z = 0
        z = np.where(same, 0.0, z)
        hist = a['hist']; ncall = 1 + np.sum(np.isfinite(hist), axis=1)
        last = hist[-1][np.isfinite(hist[-1])]
        log(''); log('=== %s: split_adaptive = %d; reference %d ions; adaptive, fixed (Phase 6a: %s A x %d) and unsplit: %d primary ions each'
                     % (name, NMAX, nref, G.planes(xr), G.MFAC, NP))
        log('   time: unsplit %.0f s, fixed %.0f s, adaptive %.0f s; entries: adaptive %d, fixed %d' % (u['seconds'], fx['seconds'], a['seconds'], int(a['entries']), len(fx['x'])))
        log('   engine calls per dose step (adaptive): mean %.1f, largest %d; depths of the last dose step (A): %s' % (ncall.mean(), ncall.max(), [int(round(v)) for v in last]))
        log('   quantity            reference          adaptive           difference    z     | entries: unsplit, fixed, adaptive | gain at equal time against unsplit, against fixed')
        names = ['stopped fraction', 'mean depth (A)', 'sd of depth (A)'] + ['level %d (A)' % k for k in ks]
        deepest = None
        for i, nm in enumerate(names):
            def gain(eo, to):
                return (eo / ea[i]) ** 2 * to / a['seconds'] if ea[i] > 0 and np.isfinite(eo) and np.isfinite(ea[i]) and eo > 0 else np.nan
            gu, gf = gain(eu[i], u['seconds']), gain(ef[i], fx['seconds'])
            fmt = lambda g: 'n/a' if not np.isfinite(g) else '%.1f' % g
            tail = '' if i < 3 else '%6d %6d %6d | %6s %6s' % (cu[i - 3], cf[i - 3], ca[i - 3], fmt(gu), fmt(gf))
            if i >= 3 and np.isfinite(gu):
                deepest = (nm, gu, gf)
            log('   %-18s %10.4f +- %-7.4f %10.4f +- %-7.4f %+7.2f %%  %+5.2f | %s' % (nm, fr[i], er[i], fa[i], ea[i], 100 * (fa[i] / fr[i] - 1), z[i],
                                                                                 ('equal to 1e-9 ' if same[i] else '') + tail))
            zs.append((name, nm, float(z[i])))
        if deepest:
            log('   deepest level that all runs reach with an error: %s: gain %.1f against unsplit%s, %s against fixed depths%s'
                % (deepest[0], deepest[1], ' (NO USE HERE)' if deepest[1] < 1 else '', 'n/a' if not np.isfinite(deepest[2]) else '%.1f' % deepest[2],
                   ' (fixed depths are better here)' if np.isfinite(deepest[2]) and deepest[2] < 1 else ''))
        res[name] = dict(names=names, ref=fr.tolist(), ref_err=er.tolist(), adaptive=fa.tolist(), adaptive_err=ea.tolist(), z=z.tolist(), unsplit_err=eu.tolist(),
                         fixed_err=ef.tolist(), t_unsplit=float(u['seconds']), t_fixed=float(fx['seconds']), t_adaptive=float(a['seconds']), calls_mean=float(ncall.mean()))
    big = [q for q in zs if not abs(q[2]) <= 3.0]; huge = [q for q in zs if not abs(q[2]) <= 4.0]
    log(''); log('UNBIASED: %d quantities; |z| > 3: %d %s; |z| > 4: %d' % (len(zs), len(big), [(a_, b, round(c_, 2)) for a_, b, c_ in big], len(huge)))
    verdict = 'PASS' if not big else 'REPEAT %s with seed (1, 2)' % big[0][0] if len(big) == 1 and not huge else 'FAIL'
    log('   -> %s' % verdict); res['verdict'] = verdict
    json.dump(res, open(os.path.join(here, 'gate9a_unbiased%s.json' % ('' if not only else '_repeat')), 'w', newline='\n'), indent=1, default=float)


def damage():
    name = 'B15_8e15_axis'; d = []; pa = []; pu = []
    for j in range(1, 9):
        a = run(name, 'adaptive', n=51200, seed=(j, j + 1)); u = run(name, 'tally', n=51200, seed=(j, j + 1))
        d.append((a['gen'].sum() / u['gen'].sum() - 1, a['frenkel'].max() / u['frenkel'].max() - 1))
        pa.append(a['path'] / 51200.0); pu.append(u['path'] / 51200.0)
    d = np.array(d); t = d.mean(0) / (d.std(0, ddof=1) / np.sqrt(len(d)))
    log(''); log('DAMAGE (%s, 8 seeds, 51,200 ions each; adaptive / unsplit - 1; the unsplit runs are split_adaptive = 0):' % name)
    log('   total of generated defects: mean %+.4f %%, t = %+.2f' % (100 * d[:, 0].mean(), t[0]))
    log('   maximum of the Frenkel-pair profile: mean %+.4f %%, t = %+.2f' % (100 * d[:, 1].mean(), t[1]))
    log('   -> %s' % ('PASS' if np.all(np.abs(t) < 3) else 'FAIL'))
    # f. the quantity the rule steers by: weighted path length per slab and ion; the 8 seeds are the 8 subsets
    pa = np.array(pa); pu = np.array(pu)
    ma, mu = pa.mean(0), pu.mean(0); se = np.sqrt(pa.var(0, ddof=1) / 8 + pu.var(0, ddof=1) / 8)
    use = (mu > 0) & (se > 0)
    chi = float((((ma - mu) / se)[use] ** 2).sum()); dof = int(use.sum()); p = float(st.chi2.sf(chi, dof))
    tot = pa.sum(1) / pu.sum(1) - 1; tt = tot.mean() / (tot.std(ddof=1) / np.sqrt(8))
    log(''); log('PATH LENGTH (the same 16 runs): weighted path length of the ion per slab, adaptive against unsplit')
    log('   total over all slabs: adaptive / unsplit - 1 = %+.4f %%, t over the 8 seeds = %+.2f' % (100 * tot.mean(), tt))
    log('   chi-square over %d slabs (errors from the 8 seeds): %.1f, probability %.3g; largest |difference| / error in a slab: %.2f' % (dof, chi, p, float(np.abs((ma - mu) / se)[use].max())))
    log('   -> %s' % ('PASS' if p > 0.001 else 'FAIL'))


def determinism():
    name = 'B15_1e13_t4'; out = [run(name, 'adaptive', n=12800, seed=SEED, threads=th, cache=False) for th in (1, 4, 16)]
    same = all(np.array_equal(out[0][k], o[k], equal_nan=(k == 'hist')) for o in out[1:] for k in ('x', 'w', 'p', 'frenkel', 'hist', 'path'))
    log(''); log('DETERMINISM (%s, 12,800 ions; 1, 4, 16 threads): depths, weights, parents, damage, the depths chosen in every dose step and the '
                 'path-length profile identical: %s -> %s' % (name, same, 'PASS' if same else 'FAIL'))


if __name__ == '__main__':
    what = sys.argv[1:] or ['unbiased', 'damage', 'determinism']
    if what[0] == 'repeat':
        logf = open(os.path.join(here, 'gate9a_repeat.log'), 'w', newline='\n')
        log('Phase 9a gate, the one repeat that METRIC.md allows: case %s with seed (1, 2)' % what[1])
        unbiased(seed=(1, 2), only=what[1])
    else:
        logf = open(os.path.join(here, 'gate9a_%s.log' % '_'.join(what)), 'w', newline='\n')
        log('Phase 9a gate: adaptive trajectory splitting (Schmidt et al., FZR-212, on depth slabs); criteria in METRIC.md')
        for wh in what:
            dict(unbiased=unbiased, damage=damage, determinism=determinism)[wh]()
