"""Phase 6a gate: trajectory splitting (implant_si(split_depths=, split_factor=)) must not change the result, and what
it gains.  Criteria: validation/phase6a/METRIC.md (fixed before the runs).
usage: python validation/phase6a/gate6a.py [unbiased] [damage] [determinism]     (no argument: all three)
Runs are cached in validation/phase6a/runs (not in git)."""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
NSUB = 8; NP = 102400; MFAC = 10; SPLIT_SEED = (3, 4)          # the split runs use a seed of their own: independent of the reference
CASES = {
 'B15_8e15_axis': dict(ref=('phase5bd', 'B15_8e15_row0.npz', 819200), ion='B', kev=15.0, dose=8e15,
                       kw=dict(tilt=0.0, twist=0.0, depth=5000, oxide=10.0, divergence=0.25, preset='boron_imsil')),
 'As180_1e14_t2': dict(ref=('phase5ba', 'As180_t2_r22_P_div0.25.npz', 819200), ion='As', kev=180.0, dose=1e14,
                       kw=dict(tilt=2.0, twist=22.0, depth=16000, oxide=10.0, divergence=0.25, preset='arsenic_weak')),
 'B15_1e13_t4': dict(ref=('phase5ax', 'B15_t4_r30_ox10_div0.250.npz', 409600), ion='B', kev=15.0, dose=1e13,
                     kw=dict(tilt=4.0, twist=30.0, depth=5000, oxide=10.0, divergence=0.25, preset='boron_imsil'))}
logf = None
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

def levels(x, w, depth, ks):
    """depths (A) at which the weighted profile falls k half-decades below its own maximum; entries in the crossing bin"""
    edges = np.arange(0.0, depth + M.BINW, M.BINW)
    h = np.histogram(x, edges, weights=w)[0]; cnt = np.histogram(x, edges)[0]
    with np.errstate(divide='ignore'):
        y = np.log10(h)
    y[~np.isfinite(y)] = -30.0
    c = 0.5 * (edges[:-1] + edges[1:]); out = {}
    for k in ks:
        r = M.deepest_crossing(c, y, y.max() - 0.5 * k)
        out[k] = (np.nan, 0) if r is None else (r[0], int(cnt[min(len(cnt) - 1, int(r[0] // M.BINW))]))
    return out

def stats(x, w, grp, n, depth, ks):
    """value and error (NSUB subsets of primary ions) of: stopped fraction, mean, sd, level depths"""
    def one(xx, ww, nn):
        m = (xx * ww).sum() / ww.sum(); lv = levels(xx, ww, depth, ks)
        return [ww.sum() / nn, m, np.sqrt((ww * (xx - m) ** 2).sum() / ww.sum())] + [lv[k][0] for k in ks]
    full = np.array(one(x, w, n)); sub = np.array([one(x[grp == i], w[grp == i], n / NSUB) for i in range(NSUB)])
    return full, sub.std(axis=0, ddof=1) / np.sqrt(NSUB), [levels(x, w, depth, ks)[k][1] for k in ks]

def planes(xref):
    return [float(np.round(np.quantile(xref, 1.0 - f), -1)) for f in (0.1, 0.01, 0.001)]

def run(name, kind, n=NP, seed=(0, 0), threads=None, cache=True):
    """kind: 'split' or 'unsplit' -> dict(x, w, p, seconds, frenkel, gen)"""
    c = CASES[name]; f = os.path.join(RUNS, '%s_%s_n%d_s%d_%d.npz' % (name, kind, n, seed[0], seed[1]))
    if cache and os.path.exists(f):
        return dict(np.load(f))
    kw = dict(c['kw'], n_ions=n, seed=seed, threads=threads)
    if kind == 'split':
        xref = np.load(os.path.join(here, '..', c['ref'][0], 'runs', c['ref'][1]))['x']
        r = C.implant_si(c['ion'], c['kev'], c['dose'], split_depths=planes(xref), split_factor=MFAC, **kw)
        x, w, p = r.stopped_weighted()
    else:
        r = C.implant_si(c['ion'], c['kev'], c['dose'], **kw)
        ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; w = np.ones(len(x)); p = np.nonzero(ok)[0]
    d = dict(x=x, w=w, p=p, seconds=r.seconds, frenkel=r.frenkel, gen=r.generated)
    if cache:
        np.savez_compressed(f, **d)
    print('   run %s: %.0f s' % (os.path.basename(f), r.seconds), flush=True)
    return d

def unbiased():
    C.implant_si('B', 15.0, 1e13, n_ions=400, depth=5000, preset='boron_imsil', split_depths=[1000.0], split_factor=2)   # compile
    res = {}; zs = []
    for name, c in CASES.items():
        depth = c['kw']['depth'] + 2000.0; nref = c['ref'][2]
        xr = np.load(os.path.join(here, '..', c['ref'][0], 'runs', c['ref'][1]))['x']
        ks = [k for k in range(1, 13) if np.isfinite(levels(xr, np.ones(len(xr)), depth, [k])[k][0]) and levels(xr, np.ones(len(xr)), depth, [k])[k][1] >= 40]
        fr, er, cr = stats(xr, np.ones(len(xr)), np.arange(len(xr)) % NSUB, nref, depth, ks)
        er[0] = np.sqrt(fr[0] * (1 - fr[0]) / nref)                 # stopped fraction of the reference: binomial
        s = run(name, 'split', seed=SPLIT_SEED); u = run(name, 'unsplit')
        fs, es, cs = stats(s['x'], s['w'], s['p'] % NSUB, NP, depth, ks)
        fu, eu, cu = stats(u['x'], u['w'], u['p'] % NSUB, NP, depth, ks)
        z = (fs - fr) / np.sqrt(es ** 2 + er ** 2)
        # ADDED AFTER THE FIRST RUN (gate6a_unbiased_first.log, kept): where both runs give the same value to 1e-9 the
        # difference is rounding of the weight sums (As 180 keV: every ion stops in both, fraction exactly 1, errors zero)
        # and z is 0 / 0; such a quantity is printed with z = 0 and marked 'equal'
        same = np.abs(fs - fr) <= 1e-9 * np.abs(fr)
        z = np.where(same, 0.0, z)
        log(''); log('=== %s: split depths %s A, %d copies; reference %d ions; split and unsplit %d primary ions' % (name, planes(xr), MFAC, nref, NP))
        log('   time: unsplit %.0f s, split %.0f s (ratio %.2f); entries of the split run: %d' % (u['seconds'], s['seconds'], s['seconds'] / u['seconds'], len(s['x'])))
        log('   quantity            reference          split              difference    z     | unsplit 102400: error, entries | split: entries | gain')
        names = ['stopped fraction', 'mean depth (A)', 'sd of depth (A)'] + ['level %d (A)' % k for k in ks]
        for i, nm in enumerate(names):
            gain = (eu[i] / es[i]) ** 2 * u['seconds'] / s['seconds'] if es[i] > 0 and np.isfinite(eu[i]) and np.isfinite(es[i]) else np.nan
            tail = '' if i < 3 else '%8.1f %6d | %6d | %s' % (eu[i], cu[i - 3], cs[i - 3], 'n/a' if not np.isfinite(gain) else '%.1f' % gain)
            log('   %-18s %10.4f +- %-7.4f %10.4f +- %-7.4f %+7.2f %%  %+5.2f | %s' % (nm, fr[i], er[i], fs[i], es[i], 100 * (fs[i] / fr[i] - 1), z[i], ('equal to 1e-9 (difference %.1e) ' % (fs[i] - fr[i]) if same[i] else '') + tail))
            zs.append((name, nm, float(z[i])))
        res[name] = dict(names=names, ref=fr.tolist(), ref_err=er.tolist(), split=fs.tolist(), split_err=es.tolist(), z=z.tolist(),
                         unsplit_err=eu.tolist(), t_unsplit=float(u['seconds']), t_split=float(s['seconds']), planes=planes(xr))
    big = [q for q in zs if not abs(q[2]) <= 3.0]; huge = [q for q in zs if not abs(q[2]) <= 4.0]
    log(''); log('UNBIASED: %d quantities; |z| > 3: %d %s; |z| > 4: %d' % (len(zs), len(big), [(a, b, round(c_, 2)) for a, b, c_ in big], len(huge)))
    verdict = 'PASS' if not big else 'REPEAT %s with seed (1, 2)' % big[0][0] if len(big) == 1 and not huge else 'FAIL'
    log('   -> %s' % verdict); res['verdict'] = verdict
    json.dump(res, open(os.path.join(here, 'gate6a_unbiased.json'), 'w', newline='\n'), indent=1, default=float)

def damage():
    name = 'B15_8e15_axis'; d = []
    for j in range(1, 9):
        s = run(name, 'split', n=51200, seed=(j, j + 1)); u = run(name, 'unsplit', n=51200, seed=(j, j + 1))
        d.append((s['gen'].sum() / u['gen'].sum() - 1, s['frenkel'].max() / u['frenkel'].max() - 1))
    d = np.array(d); t = d.mean(0) / (d.std(0, ddof=1) / np.sqrt(len(d)))
    log(''); log('DAMAGE (%s, 8 seeds, 51,200 ions each; split / unsplit - 1):' % name)
    log('   total of generated defects: mean %+.4f %%, t = %+.2f' % (100 * d[:, 0].mean(), t[0]))
    log('   maximum of the Frenkel-pair profile: mean %+.4f %%, t = %+.2f' % (100 * d[:, 1].mean(), t[1]))
    log('   -> %s' % ('PASS' if np.all(np.abs(t) < 3) else 'FAIL'))

def determinism():
    name = 'B15_1e13_t4'; out = [run(name, 'split', n=12800, seed=SPLIT_SEED, threads=th, cache=False) for th in (1, 4, 16)]
    same = all(np.array_equal(out[0][k], o[k]) for o in out[1:] for k in ('x', 'w', 'p', 'frenkel'))
    log(''); log('DETERMINISM (%s, 12,800 ions; 1, 4, 16 threads): depths, weights, parents, damage identical: %s -> %s' % (name, same, 'PASS' if same else 'FAIL'))

if __name__ == '__main__':
    what = sys.argv[1:] or ['unbiased', 'damage', 'determinism']
    logf = open(os.path.join(here, 'gate6a_%s.log' % '_'.join(what)), 'w', newline='\n')
    log('Phase 6a gate: trajectory splitting (Yang et al. 1995); criteria in METRIC.md')
    for wh in what:
        dict(unbiased=unbiased, damage=damage, determinism=determinism)[wh]()
