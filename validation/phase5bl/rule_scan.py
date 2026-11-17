"""Phase 5bl: is there ONE strength of the de-channeling rule that fits both groups of high-dose on-axis boron data?
Klein, Park, Tasch 1991 (15 keV, 2e15 and 8e15; Phase 5bd) and Hobler et al. 1995 (20 keV; [100] at 1e15, [110] at 1e15
and 1e16; Phase 5bk), as fixed in validation/phase5bl/METRIC.md.  Each data set is read exactly as in its own phase.
usage: python validation/phase5bl/rule_scan.py        (new runs cached in runs/; the default and weak-rule runs of
       Phases 5bd / 5bk are read from their folders where they exist)
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
N_SI = 8.0 / C.A_SI ** 3 * 1e24; NSUB = 8
# settings: name -> keywords of the dose model (preset boron_imsil always)
SET = {'rule 2e22 (default)': {}, 'rule 4e22': dict(rho_dechannel=4e22), 'rule 7e22': dict(rho_dechannel=7e22),
       'rule 2 N_Si (weak)': dict(rho_dechannel=2 * N_SI),
       'interstitial, 1/8, 4e21': dict(dechanneling='interstitial', vacancy_sites='keep', f_rec=0.125, n_sat=4e21)}
TAG = {'rule 2e22 (default)': 'def', 'rule 4e22': 'r4e22', 'rule 7e22': 'r7e22', 'rule 2 N_Si (weak)': 'weak', 'interstitial, 1/8, 4e21': 'inter'}
logf = open(os.path.join(here, 'rule_scan.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

# ---------------- Klein 1991 (as compare_klein91.py: verdict setting oxide 10 A, divergence 0.25 deg, tilt 0)
KD = {}
for l in open(os.path.join(root, 'data', 'klein1991', 'fig3a_crossings.csv')):
    q = l.strip().split(',')
    if not l.startswith('#') and q[0] != 'dose':
        KD.setdefault(q[0], {})[float(q[1])] = (10 * float(q[2]), 10 * float(q[3]))
KEDGES = np.arange(0.0, 6025.0, 25.0); KCEN = 0.5 * (KEDGES[:-1] + KEDGES[1:]); KIONS = 819200
def klein_run(dose, name):
    old = {'rule 2e22 (default)': 0, 'rule 2 N_Si (weak)': 3}.get(name)
    f = os.path.join(here, '..', 'phase5bd', 'runs', 'B15_%s_row%d.npz' % (dose, old)) if old is not None else os.path.join(RUNS, 'klein_%s_%s.npz' % (dose, TAG[name]))
    if not os.path.exists(f):
        f = os.path.join(RUNS, 'klein_%s_%s.npz' % (dose, TAG[name]))
    if not os.path.exists(f):
        t = time.time(); r = C.implant_si('B', 15.0, float(dose), tilt=0.0, twist=0.0, n_ions=KIONS, depth=5000, preset='boron_imsil', oxide=10.0, divergence=0.25, **SET[name])
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']
def klein_line(dose, x):
    lv = sorted(KD[dose], reverse=True)
    def one(xx, n):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, KEDGES)[0] * 5e14 / (n * 25e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(KCEN, y, L) is None else M.deepest_crossing(KCEN, y, L)[0]) for L in lv])
    full = one(x, KIONS); sub = np.array([one(x[k::NSUB], KIONS / NSUB) for k in range(NSUB)]); err = sub.std(0, ddof=1) / np.sqrt(NSUB)
    out = []
    for L, a, e in zip(lv, full, err):
        m, hw = KD[dose][L]; tol = max(0.10 * m, hw) / m
        out.append((a / m - 1, e / m, tol))
    return out

# ---------------- Hobler 1995 (as compare_hobler95.py)
W110 = dict(wafer='110', flat=(1, -1, 1)); HDEPTH = 9000.0
HG = {'fig3': dict(tilt=0.0, twist=0.0, oxide=10.0, **W110), 'fig4': dict(tilt=0.0, twist=0.0, oxide=15.0), 'fig7': dict(tilt=0.0, twist=0.0, oxide=10.0, **W110)}
HL = {('fig3', '1e15'): (2, 3, 4, 5), ('fig4', '1e15'): (1, 2, 3, 4, 5), ('fig7', '1e16'): (3, 4, 5)}
SPLIT = {'fig3': 0.25, 'fig4': 0.20, 'fig7': 0.25}; HIONS = 409600
def hob_run(fig, dose, name):
    old = {'rule 2e22 (default)': 'preset_damage', 'rule 2 N_Si (weak)': 'A3', 'interstitial, 1/8, 4e21': 'A2keep'}.get(name)
    f = os.path.join(here, '..', 'phase5bk', 'runs', '%s_%s_%s.npz' % (fig, dose, old)) if old else ''
    if not os.path.exists(f):
        f = os.path.join(RUNS, 'hobler_%s_%s_%s.npz' % (fig, dose, TAG[name]))
    if not os.path.exists(f):
        t = time.time(); r = C.implant_si('B', 20.0, float(dose), n_ions=HIONS, depth=HDEPTH, preset='boron_imsil', **HG[fig], **SET[name])
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']
def sims(fig, dose):
    return np.loadtxt(os.path.join(root, 'data', 'hobler1995', '%s_%s.csv' % (fig, dose)), delimiter=',', skiprows=2)
def share_sims(fig, dose):
    a = sims(fig, dose); w = 10.0 ** a[:, 1]; m = a[:, 0] >= SPLIT[fig]; return float(np.trapezoid(w[m], a[m, 0]) / np.trapezoid(w, a[:, 0])), float(a[:, 0].min())
def share_sim(x, fig, dmin):
    xs = x[x >= dmin * 1e4]; return float(np.mean(xs >= SPLIT[fig] * 1e4))
def hob_line(fig, dose, x):
    a = sims(fig, dose); ks = HL[(fig, dose)]; out = []
    S = {k: M.deepest_crossing(a[:, 0], a[:, 1], a[:, 1].max() - 0.5 * k)[0] * 1e4 for k in ks}
    full = M.sim_levels(x, HDEPTH + 2000.0, ks); sub = [M.sim_levels(x[i::NSUB], HDEPTH + 2000.0, ks) for i in range(NSUB)]
    h = np.histogram(x, np.arange(0.0, HDEPTH + 2050.0, 50.0))[0]
    for k in ks:
        v = full[k]; s = np.array([q[k] for q in sub]); e = s.std(ddof=1) / np.sqrt(NSUB) if np.isfinite(s).all() else np.nan
        few = (not np.isfinite(v)) or h[min(len(h) - 1, int(v // 50.0))] < 40
        out.append((np.nan, np.nan, 0.10) if few else (v / S[k] - 1, e / S[k], 0.10))
    return out

def judge(cells):
    """FITS if every level is inside its tolerance by more than 2 honest errors; NOT if one is outside by more; else UNDECIDED"""
    st = 'FITS'
    for d, e, tol in cells:
        if not np.isfinite(d): st = 'UNDECIDED' if st == 'FITS' else st; continue
        if abs(d) > tol + 2 * e: return 'NOT'
        if abs(d) > tol - 2 * e: st = 'UNDECIDED'
    return st
fmt = lambda cells: ' '.join('too-few' if not np.isfinite(d) else '%+.1f' % (100 * d) for d, e, t in cells)

res = {}
# measured share ratio dose / 1e13 for the two Hobler directions (the fitted oxide largely cancels in it)
x13 = {f: np.load(os.path.join(here, '..', 'phase5bk', 'runs', '%s_1e13_preset_damage.npz' % f))['x'] for f in ('fig3', 'fig4')}
log('Phase 5bl: one de-channeling strength for both data sets?  preset boron_imsil; deviations of the level depths from SIMS in %')
log('   Klein 1991, 15 keV (oxide 10 A, divergence 0.25): levels 10^18.5, 1e18, 10^17.5 of the profile normalised to 5e14')
log('   Hobler 1995, 20 keV (oxide 15 A / 10 A, no divergence): levels below the own maximum; ratio = channeled share at the dose / at 1e13, simulated / measured')
for name in SET:
    log(''); log('=== ' + name); st = {}
    for dose in ('2e15', '8e15'):
        c = klein_line(dose, klein_run(dose, name)); st['klein ' + dose] = judge(c); res['%s|klein|%s' % (name, dose)] = dict(dev=[q[0] for q in c], state=st['klein ' + dose])
        log('   Klein %s: %s   %s' % (dose, fmt(c), st['klein ' + dose]))
    for fig, dose in (('fig4', '1e15'), ('fig3', '1e15'), ('fig7', '1e16')):
        x = hob_run(fig, dose, name); c = hob_line(fig, dose, x); s = judge(c); extra = ''; rr = None
        if fig in x13:
            sm, dmin = share_sims(fig, dose); s13, d13 = share_sims(fig, '1e13')
            rr = (share_sim(x, fig, dmin) / share_sim(x13[fig], fig, d13)) / (sm / s13); extra = ' | share ratio sim / measured: %.2f' % rr
            if not 0.80 <= rr <= 1.25: s = 'NOT'
        st['hobler %s %s' % (fig, dose)] = s; res['%s|hobler|%s|%s' % (name, fig, dose)] = dict(dev=[q[0] for q in c], ratio=rr, state=s)
        log('   Hobler %s %s: %s%s   %s' % ({'fig4': '[100]', 'fig3': '[110]', 'fig7': '[110]'}[fig], dose, fmt(c), extra, s))
    v = list(st.values()); both = 'FITS BOTH' if all(q == 'FITS' for q in v) else 'DOES NOT FIT BOTH' if 'NOT' in v else 'UNDECIDED'
    res[name] = both; log('   -> %s (Klein: %s; Hobler: %s)' % (both, ', '.join(v[:2]), ', '.join(v[2:])))
log(''); log('=== statement of METRIC.md')
rules = [n for n in SET if n.startswith('rule')]; ok = [n for n in rules if res[n] == 'FITS BOTH']
log('rule strengths that fit both data sets: %s' % (', '.join(ok) if ok else 'NONE of the four'))
log("the paper's mechanism (interstitial, 1/8, 4e21): %s" % res['interstitial, 1/8, 4e21'])
json.dump(res, open(os.path.join(here, 'rule_scan.json'), 'w', newline='\n'), indent=1, default=float)
