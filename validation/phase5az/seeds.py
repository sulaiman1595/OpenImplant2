"""Phase 5az, step 2 (METRIC.md): independent seeds at 102,400 ions for the two worst cases of Phase 5ay, a damage-free
control, and one very large run for the convergence of the 1,638,400-ion result.  Runs cached in runs/.
usage: python validation/phase5az/seeds.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C, tcad
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); P = os.path.join(here, '..', 'phase5ay', 'runs')
NG = 20; BIN = 25.0; SMALL = 102400; BIG = 1638400; HUGE = 6553600
EDGES = np.arange(0.0, 6000.0 + BIN, BIN); CEN = 0.5 * (EDGES[:-1] + EDGES[1:])
GUPTA = dict(oxide=10.0, divergence=0.25, temperature=253.0, preset='boron_imsil', depth=4000)
E_B = tcad.molecule_energies('BF2', 35.0)['B'][1]
logf = open(os.path.join(here, 'seeds.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def cached(name, fn):
    f = os.path.join(RUNS, name + '.npz')
    if not os.path.exists(f):
        t = time.time(); r = fn(); ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (name, time.time() - t), flush=True)
    return np.load(f)['x']


def depths(x, n, dose, levels):
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, EDGES)[0] * dose / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(CEN, y, L) is None else M.deepest_crossing(CEN, y, L)[0]) for L in levels])
    full = one(x, n); grp = np.arange(len(x)) % NG; jk = np.array([one(x[grp != g], n * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))


def seeds(title, tag, dose, levels, make, big):
    log(''); log('=== ' + title)
    D = []; E = []
    for k in range(8):
        d, e = depths(cached('%s_seed%d' % (tag, k), lambda: make(SMALL, (k, 0))), SMALL, dose, levels); D.append(d); E.append(e)
        log('   seed %d: %s' % (k, ' | '.join('%6.0f +- %4.1f' % (a, b) for a, b in zip(d, e))))
    D = np.array(D); E = np.array(E); sd = D.std(0, ddof=1); m = D.mean(0); out = []
    for i, L in enumerate(levels):
        zm = (m[i] - big[i]) / (sd[i] / np.sqrt(8))
        log('   10^%.1f: mean %6.0f, sd %4.1f (%.1f %% of depth); jackknife of the single runs %.1f ... %.1f (mean %.1f); R = sd / mean jackknife %.1f; large run %6.0f: mean - large = %+.0f A (%+.1f standard errors)'
            % (L, m[i], sd[i], 100 * sd[i] / m[i], E[:, i].min(), E[:, i].max(), E[:, i].mean(), sd[i] / E[:, i].mean(), big[i], m[i] - big[i], zm))
        out.append(dict(level=L, mean=m[i], sd=sd[i], jk_min=E[:, i].min(), jk_max=E[:, i].max(), jk_mean=E[:, i].mean(), large=big[i], z_mean=zm))
    return out


res = {}
log('Phase 5az step 2: eight independent seeds at %d ions; depth (A) +- jackknife error of that run' % SMALL)
lv = (17.5,); big = depths(np.load(os.path.join(P, 'BF2_35_1e13_t0_r0_V_16x.npz'))['x'], BIG, 1e13, lv)[0]
res['A'] = seeds('A: BF2 35 keV, model A, 1e13, 0 / 0 (Phase 5ay setting V); level 10^17.5', 'A', 1e13, lv,
                 lambda n, s: C.implant_si('BF2', 35.0, 1e13, tilt=0.0, twist=0.0, n_ions=n, seed=s, bf2_damage='bohmayr', **GUPTA), big)
lv = (18.5, 18.0, 17.5, 17.0); big = depths(np.load(os.path.join(P, 'BF2_35_1e14_t8_r30_B_16x.npz'))['x'], BIG, 1e14, lv)[0]
res['B'] = seeds('B: boron alone at %.2f keV, 1e14, 8 / 30 (Phase 5ay setting B); levels 10^18.5, 18, 17.5, 17' % E_B, 'B', 1e14, lv,
                 lambda n, s: C.implant_si('B', E_B, 1e14, tilt=8.0, twist=30.0, n_ions=n, seed=s, **GUPTA), big)
ctl = lambda n, s: C.implant_si('B', 15.0, 1e13, tilt=4.0, twist=30.0, n_ions=n, seed=s, depth=5000, oxide=10.0, divergence=0.25, preset='boron_imsil', damage=False)
lv = (17.0, 16.5, 16.0); big = depths(cached('C_big', lambda: ctl(BIG, (0, 0))), BIG, 1e13, lv)[0]
res['C'] = seeds('C: CONTROL without damage: boron 15 keV, 1e13, rotation 30 / tilt 4 (Phase 5ax setting, damage=False); levels 1e17, 10^16.5, 1e16', 'C', 1e13, lv, ctl, big)
log(''); log('=== D: convergence of the large run: BF2 model A, 1e14, 0 / 0 with %d ions (16,384 per dose step) against %d' % (HUGE, BIG))
lv = (18.5, 18.0, 17.5); a, ea = depths(np.load(os.path.join(P, 'BF2_35_1e14_t0_r0_V_16x.npz'))['x'], BIG, 1e14, lv)
b, eb = depths(cached('D_huge', lambda: C.implant_si('BF2', 35.0, 1e14, tilt=0.0, twist=0.0, n_ions=HUGE, bf2_damage='bohmayr', **GUPTA)), HUGE, 1e14, lv)
for L, p, q, s, t in zip(lv, a, b, ea, eb):
    log('   10^%.1f: %6.0f +- %.1f  ->  %6.0f +- %.1f   (%+.2f %%)' % (L, p, s, q, t, 100 * (q / p - 1)))
conv = bool(np.all(np.abs(b / a - 1) <= 0.01)); log('   -> %s (1 %% rule)' % ('converged' if conv else 'NOT converged')); res['D'] = dict(levels=lv, big=a.tolist(), huge=b.tolist(), converged=conv)
json.dump(res, open(os.path.join(here, 'seeds.json'), 'w', newline='\n'), indent=1, default=float)
