"""Phase 5ak: implant sequences along [001] (B 35 keV then As 50 keV; As then B) against Posselt et al., FZR-448 (2005),
as fixed in validation/phase5ak/METRIC.md.  Runs cached in validation/phase5ak/runs (not in git).
usage: python validation/phase5ak/compare_seq.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); DATA = os.path.join(root, 'data', 'posselt2005')
N_SI = 8.0 / C.A_SI ** 3 * 1e24; DEPTH = 12000; BIN = 100.0; NG = 20; TOL = 0.10
ION = {'B': dict(energy=35, kw=dict(preset='boron_imsil')), 'As': dict(energy=50, kw={})}
RULE = {'REF': {}, 'W': dict(rho_dechannel=2 * N_SI)}
# sequence curve: (second ion, its fluence, SIMS file, first ion, its fluence, reference fluence of the second ion alone, reference SIMS file, C / fluence levels)
SEQ = {'As 1.3e11 after B 5.6e15': ('As', 1.3e11, 'fig1b_As50_1.3e11_afterB5.6e15', 'B', 5.6e15, 8.1e10, 'fig1c_As50_8.1e10', (4.5, 4.25, 4.0)),
       'As 1.0e12 after B 5.6e15': ('As', 1.0e12, 'fig1b_As50_1.0e12_afterB5.6e15', 'B', 5.6e15, 1.2e12, 'fig1c_As50_1.2e12', (4.5, 4.25, 4.0, 3.75, 3.5)),
       'As 1.0e13 after B 5.6e15': ('As', 1.0e13, 'fig1b_As50_1.0e13_afterB5.6e15', 'B', 5.6e15, 1.2e13, 'fig1c_As50_1.2e13', (4.5, 4.25, 4.0, 3.75, 3.5)),
       'B 5.5e15 after As 1.1e13': ('B', 5.5e15, 'fig2b_B35_5.5e15_afterAs1.1e13', 'As', 1.1e13, 5.6e15, 'fig1a_B35_5.6e15', (4.0, 3.5, 3.0, 2.5)),
       'B 6.4e15 after As 7.6e13': ('B', 6.4e15, 'fig2b_B35_6.4e15_afterAs7.6e13', 'As', 7.6e13, 5.6e15, 'fig1a_B35_5.6e15', (4.0, 3.5, 3.0, 2.5)),
       'B 1.0e16 after As 1.3e14': ('B', 1.0e16, 'fig2b_B35_1.0e16_afterAs1.3e14', 'As', 1.3e14, 5.6e15, 'fig1a_B35_5.6e15', (4.0, 3.5, 3.0, 2.5))}
logf = open(os.path.join(here, 'compare_seq.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def nions(ion, second):
    return 409600 if (ion == 'B' and second) else 102400


_mem = {}
def single(ion, flu, rule, ox, n):
    """first implant or reference run; returns (stopped depths, groups, result or None when read from the cache)"""
    key = ('single', ion, flu, rule, ox, n)
    if key in _mem:
        return _mem[key]
    f = os.path.join(RUNS, '%s_%.2e__%s__ox%g__n%d.npz' % (ion, flu, rule, ox, n))
    if os.path.exists(f):
        z = np.load(f); out = (z['x'], z['grp'], z['frenkel'], float(z['binw']))
    else:
        t = time.time(); kw = dict(ION[ion]['kw']); kw.update(RULE[rule])
        r = C.implant_si(ion, ION[ion]['energy'], flu, tilt=0.0, twist=0.0, n_ions=n, depth=DEPTH, oxide=ox, **kw)
        ok = r.FIN[:, 4] == 0; out = (r.FIN[ok, 0], (np.arange(len(r.FIN)) % NG)[ok], r.frenkel, r.binw)
        np.savez_compressed(f, x=out[0], grp=out[1], frenkel=r.frenkel, binw=r.binw)
        print('   run %s %.1e %s ox%g n%d: %.0f s' % (ion, flu, rule, ox, n, time.time() - t), flush=True)
    _mem[key] = out
    return out


class Prior(object):
    """what implant_si needs of an earlier result, rebuilt from the cache"""
    def __init__(self, frenkel, binw, ox):
        self.frenkel = frenkel; self.binw = binw; self.oxide = float(ox); self.damage_model = 'mcimpl'


def second(name, rule, prule, ox):
    ion2, flu2, _, ion1, flu1 = SEQ[name][:5]; n = nions(ion2, True)
    f = os.path.join(RUNS, 'seq_%s_%.2e_after_%s_%.2e__%s__%s__ox%g__n%d.npz' % (ion2, flu2, ion1, flu1, rule, prule, ox, n))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    x1, g1, fr, bw = single(ion1, flu1, rule, ox, nions(ion1, False)); t = time.time(); kw = dict(ION[ion2]['kw']); kw.update(RULE[rule])
    r = C.implant_si(ion2, ION[ion2]['energy'], flu2, tilt=0.0, twist=0.0, n_ions=n, depth=DEPTH, oxide=ox, seed=(20261116, 5), prior_damage=Prior(fr, bw, ox), prior_rule=prule, **kw)
    ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp, frenkel=r.frenkel)
    print('   run %s | %s %s ox%g: %.0f s' % (name, rule, prule, ox, time.time() - t), flush=True)
    return x, grp


def depths(x, grp, n, flu, offs):
    edges = np.arange(0.0, DEPTH + 500 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:]); levels = [np.log10(flu) + o for o in offs]
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * flu / (nn * BIN * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0]) for L in levels])
    full = one(x, n); jk = np.array([one(x[grp != g], n * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0)), [int(np.count_nonzero(x >= q)) if np.isfinite(q) else 0 for q in full]


def sims_depths(stem, flu, offs):
    d = np.loadtxt(os.path.join(DATA, stem + '_sims.csv'), delimiter=',', skiprows=2)
    return np.array([M.deepest_crossing(d[:, 0] * 10.0, d[:, 1] - np.log10(flu), o)[0] for o in offs])


res = {}; score = {}
log('Phase 5ak: implant sequences along [001]; R = depth at fixed C / fluence with the pre-implant / without; REPRODUCES = every R within 10 % of the measured R')
for name, (ion2, flu2, stem2, ion1, flu1, fref, stemref, offs) in SEQ.items():
    s2 = sims_depths(stem2, flu2, offs); sr = sims_depths(stemref, fref, offs); Rm = s2 / sr
    log('')
    log('=== %s (reference: %s %.1e alone); C / fluence 10^(%s)' % (name, ion2, fref, ', '.join('%.2f' % o for o in offs)))
    log('   SIMS: depth with %s A, alone %s A, R = %s' % (' '.join('%.0f' % q for q in s2), ' '.join('%.0f' % q for q in sr), ' '.join('%.2f' % q for q in Rm)))
    for ox in (5.0, 15.0):
        for rule in RULE:
            xr, gr, _, _ = single(ion2, fref, rule, ox, nions(ion2, True)); dr, er, nr = depths(xr, gr, nions(ion2, True), fref, offs)
            for prule in ('continue', 'sum'):
                x, grp = second(name, rule, prule, ox); d, e, nb = depths(x, grp, nions(ion2, True), flu2, offs)
                R = d / dr; eR = R * np.hypot(e / d, er / dr); dev = R / Rm - 1; ok = bool(np.all(np.isfinite(R)) and min(nb) >= 20 and min(nr) >= 20 and np.all(np.abs(dev) <= TOL))
                key = (rule, prule, ox); score.setdefault(key, {'As': [0, 0, []], 'B': [0, 0, []]}); sc = score[key][ion2]; sc[0] += ok; sc[1] += 1; sc[2] += list(np.abs(dev))
                res['%s|%s|%s|%g' % (name, rule, prule, ox)] = dict(R=R.tolist(), err=eR.tolist(), dev=dev.tolist(), depth=d.tolist(), depth_abs_rel=(d / s2 - 1).tolist(), ions=nb, ok=ok)
                log('   oxide %2g A %-3s %-8s R = %s | against measured %s%s' % (ox, rule, prule, ' '.join('%.2f+-%.2f' % (a, b) for a, b in zip(R, eR)), ' '.join('%+.0f %%' % (100 * q) for q in dev), '   REPRODUCES' if ok else ''))
                log('                              absolute depth of the second implant against SIMS: %s  (ions beyond: %s)' % (' '.join('%+.0f %%' % (100 * q) for q in d / s2 - 1), min(nb)))
log('')
log('=== per combination: curves reproduced (of 3 arsenic-after-boron, of 3 boron-after-arsenic); mean absolute deviation of R')
for (rule, prule, ox), sc in sorted(score.items(), key=lambda t: (t[0][2], t[0][0], t[0][1])):
    log('   oxide %2g A %-3s %-8s: As after B %d of %d (mean |dev| %.0f %%); B after As %d of %d (mean |dev| %.0f %%)'
        % (ox, rule, prule, sc['As'][0], sc['As'][1], 100 * np.nanmean(sc['As'][2]), sc['B'][0], sc['B'][1], 100 * np.nanmean(sc['B'][2])))
json.dump(res, open(os.path.join(here, 'compare_seq.json'), 'w', newline='\n'), indent=1, default=float)
