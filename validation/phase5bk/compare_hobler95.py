"""Phase 5bk: boron 20 keV channeling implants of Hobler et al., J. Appl. Phys. 77, 3697 (1995), Figs. 3-7, on real (110) and
(100) wafers, as fixed in validation/phase5bk/METRIC.md.
usage: python validation/phase5bk/compare_hobler95.py geometry     (the beam directions in crystal axes; no run)
       python validation/phase5bk/compare_hobler95.py              (runs cached in runs/)
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
from openimplant.engine import beam_directions
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
NSUB = 8; BIN = 50.0; DEPTH = 9000.0
W110 = dict(wafer='110', flat=(1, -1, 1))        # the sample edge along a <111> direction is the tilt axis (paper, sect. III)
GEO = {'fig3': dict(tilt=0.0, twist=0.0, oxide=10.0, **W110), 'fig4': dict(tilt=0.0, twist=0.0, oxide=15.0),
       'fig5': dict(tilt=10.0, twist=0.0, oxide=10.0, **W110), 'fig6': dict(tilt=30.0, twist=0.0, oxide=10.0, **W110),
       'fig7': dict(tilt=0.0, twist=0.0, oxide=10.0, **W110)}
TITLE = {'fig3': '[110] on a (110) wafer', 'fig4': '[100] on a (100) wafer', 'fig5': '(111) plane, (110) wafer tilted 10 deg',
         'fig6': '[211], (110) wafer tilted 30 deg', 'fig7': '[110] on a (110) wafer, 1e16'}
# verdict levels (half-decades below the own maximum) fixed in METRIC.md from the SIMS curves alone
LEVELS = {('fig3', '1e13'): (1, 2), ('fig3', '1e14'): (1, 2, 3, 4), ('fig3', '1e15'): (2, 3, 4, 5),
          ('fig4', '1e13'): (1, 2, 3), ('fig4', '1e14'): (1, 2, 3, 4, 5), ('fig4', '1e15'): (1, 2, 3, 4, 5),
          ('fig5', '1e13'): (2, 3), ('fig5', '1e14'): (2, 3, 4, 5), ('fig5', '1e15'): (3, 4, 5),
          ('fig6', '1e13'): (2, 3), ('fig6', '1e14'): (2, 3, 4, 5), ('fig6', '1e15'): (3, 4, 5),
          ('fig7', '1e16'): (3, 4, 5)}
IONS = {'1e13': 102400, '1e14': 102400, '1e15': 409600, '1e16': 409600}
SPLIT = {'fig3': 0.25, 'fig4': 0.20, 'fig5': 0.20, 'fig6': 0.20}      # um: share of the profile beyond this depth (reported only)
# settings: name -> (keywords, doses it is run for)
SET = {'srim, no damage': (dict(damage=False), ('1e13',)),
       'preset, no damage': (dict(damage=False, preset='boron_imsil'), ('1e13',)),
       'preset, damage': (dict(preset='boron_imsil'), ('1e13', '1e14', '1e15', '1e16'))}
# sensitivity rows, no verdict: (figure, dose, base setting, changed keywords)
ROWS = [('fig3', '1e13', 'preset, no damage', 'bare surface', dict(oxide=0.0)),
        ('fig3', '1e13', 'preset, no damage', 'oxide 20 A', dict(oxide=20.0)),
        ('fig3', '1e13', 'preset, no damage', 'divergence 0.5 deg (Gaussian sigma)', dict(divergence=0.5)),
        ('fig6', '1e13', 'preset, no damage', 'tilt 31 instead of 30 (1 deg off [211], towards larger tilt: a choice)', dict(tilt=31.0)),
        ('fig3', '1e15', 'preset, damage', "the paper's damage numbers f_rec 1/8, N_sat 4e21 (explicit)", dict(f_rec=0.125, n_sat=4e21)),
        ('fig7', '1e16', 'preset, damage', "the paper's damage numbers f_rec 1/8, N_sat 4e21 (explicit)", dict(f_rec=0.125, n_sat=4e21))]
logf = open(os.path.join(here, 'geometry.log' if sys.argv[1:] == ['geometry'] else 'compare_hobler95.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


if sys.argv[1:] == ['geometry']:
    (rot, ROT), info = C.wafer_rotation('110', (1, -1, 1)); a = np.array([1.0, -1.0, 1.0]) / np.sqrt(3)
    log('wafer (110), flat (1,-1,1): ROT columns (normal, in-surface axis the beam tilts towards, flat) =')
    for r in ROT.T: log('   %s' % np.round(r, 4))
    for tilt in (0.0, 10.0, 30.0, 31.0):
        d = beam_directions(1, tilt, 0.0)[0, :3]; b = ROT @ d; b = b / np.abs(b).max()
        fam = np.sort(np.abs(b)); ang = np.degrees(np.arccos(min(1.0, abs(float((ROT @ d) @ (np.array([1.0, 2.0, 1.0]) / np.sqrt(6)))))))
        log('tilt %4.1f twist 0: beam in crystal axes proportional to (%.4f, %.4f, %.4f); beam . [1-11] = %+.2e; angle to [121] = %.3f deg; angle to [110] = %.3f deg'
            % (tilt, b[0], b[1], b[2], float((ROT @ d) @ a), ang, np.degrees(np.arccos(min(1.0, abs(float((ROT @ d) @ (np.array([1.0, 1.0, 0.0]) / np.sqrt(2)))))))))
    d10 = ROT @ beam_directions(1, 10.0, 0.0)[0, :3]; d30 = ROT @ beam_directions(1, 30.0, 0.0)[0, :3]
    assert abs(float(d10 @ a)) < 1e-9 and abs(float(d30 @ a)) < 1e-9, 'the beam must lie in the (1-11) plane'
    assert abs(abs(float(d30 @ (np.array([1.0, 2.0, 1.0]) / np.sqrt(6)))) - 1) < 1e-9, 'tilt 30 must be along [121]'
    log('OK: at twist 0 the beam stays in the (1-11) plane for every tilt, and tilt 30 is exactly [121] (a <211> axis)')
    sys.exit(0)


def run(fig, dose, tag, kw):
    f = os.path.join(RUNS, '%s_%s_%s.npz' % (fig, dose, tag))
    if not os.path.exists(f):
        t = time.time(); g = dict(GEO[fig]); g.update(kw)
        r = C.implant_si('B', 20.0, float(dose), n_ions=IONS[dose], depth=DEPTH, **g)
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0], n=IONS[dose]); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    return np.load(f)['x']


def sims(fig, dose):
    a = np.loadtxt(os.path.join(root, 'data', 'hobler1995', '%s_%s.csv' % (fig, dose)), delimiter=',', skiprows=2)
    out = {}
    for k in LEVELS[(fig, dose)]:
        out[k] = M.deepest_crossing(a[:, 0], a[:, 1], a[:, 1].max() - 0.5 * k)[0] * 1e4
    sp = None
    if fig in SPLIT:
        w = 10.0 ** a[:, 1]; sp = float(np.trapezoid(w[a[:, 0] >= SPLIT[fig]], a[a[:, 0] >= SPLIT[fig], 0]) / np.trapezoid(w, a[:, 0]))
    return out, sp, float(a[:, 0].min())


def levels(x, ks):
    full = M.sim_levels(x, DEPTH + 2000.0, ks); sub = [M.sim_levels(x[i::NSUB], DEPTH + 2000.0, ks) for i in range(NSUB)]; out = {}
    edges = np.arange(0.0, DEPTH + 2000.0 + BIN, BIN); h = np.histogram(x, edges)[0]
    for k in ks:
        v = full[k]; s = np.array([q[k] for q in sub]); e = s.std(ddof=1) / np.sqrt(NSUB) if np.isfinite(s).all() else np.nan
        nbin = int(h[min(len(h) - 1, int(v // BIN))]) if np.isfinite(v) else 0
        out[k] = (v, e, nbin)
    return out


def line(fig, dose, x, tol=0.10):
    S, sp, dmin = sims(fig, dose); L = levels(x, sorted(S)); cells = []; devs = []; out = far = border = False
    for k in sorted(S):
        v, e, nb = L[k]
        if not np.isfinite(v) or nb < 40:
            cells.append('%d: too few ions' % k); border = True; continue
        rel = v / S[k] - 1; er = e / S[k] if np.isfinite(e) else np.nan; devs.append(rel)
        bd = (not np.isfinite(er)) or abs(abs(rel) - tol) < 2 * er
        border = border or bd; out = out or (abs(rel) > tol and not bd); far = far or abs(rel) > 0.25
        cells.append('%d: %4.0f A %+5.1f +- %.1f %%%s' % (k, v, 100 * rel, 100 * er, '?' if bd else ''))
    state = 'FAR' if far else 'MISSED' if out else 'UNDECIDED' if border else 'FITTED'
    extra = ''
    if sp is not None:
        xs = x[x >= dmin * 1e4]; extra = ' | share beyond %.2f um: %.3f (SIMS %.3f)' % (SPLIT[fig], float(np.mean(xs >= SPLIT[fig] * 1e4)), sp)
    return state, devs, ' | '.join(cells) + extra, S


res = {}
log('Phase 5bk: boron 20 keV, Hobler et al. 1995, Figs. 3-7; 300 K; oxide 10 A on (110) wafers, 15 A on the (100) wafer (the authors\' fitted values);')
log('   no beam divergence; depth k half-decades below the own maximum (50 A bins): simulated, deviation from SIMS +- honest error (8 subsets); ? = borderline')
for fig in ('fig3', 'fig4', 'fig5', 'fig6', 'fig7'):
    log(''); log('=== %s: %s' % (fig, TITLE[fig]))
    for dose in ('1e13', '1e14', '1e15', '1e16'):
        if (fig, dose) not in LEVELS: continue
        log('   %s | SIMS level depths (A): %s' % (dose, ' '.join('%d: %.0f' % (k, v) for k, v in sorted(sims(fig, dose)[0].items()))))
        for name, (kw, doses) in SET.items():
            if dose not in doses: continue
            st, dv, txt, S = line(fig, dose, run(fig, dose, name.replace(', ', '_').replace(' ', ''), kw))
            res['%s|%s|%s' % (fig, dose, name)] = dict(state=st, dev=dv)
            log('      %-18s %s   %s' % (name, txt, st))
log(''); log('=== sensitivity rows (no verdict)')
for i, (fig, dose, base, what, kw) in enumerate(ROWS):
    k2 = dict(SET[base][0]); k2.update(kw); st, dv, txt, S = line(fig, dose, run(fig, dose, 'row%d' % i, k2))
    res['row%d' % i] = dict(fig=fig, dose=dose, what=what, state=st, dev=dv)
    log('   %s %s, %s, %s: %s   %s' % (fig, dose, base, what, txt, st))
log(''); log('=== statements of METRIC.md')
p = res['fig3|1e13|preset, no damage']; c = res['fig4|1e13|preset, no damage']
d = np.array(p['dev']); verdict = ('THE EXCESS IS CONFIRMED by independent data' if len(d) and (d > 0.25).all() else
                                 'THE EXCESS IS NOT CONFIRMED: the preset fits the independent <110> data' if p['state'] == 'FITTED' else 'MIXED (%s)' % p['state'])
log('primary, [110] at 1e13, preset: %s -> %s' % (' '.join('%+.1f %%' % (100 * v) for v in d), verdict))
log('control, [100] at 1e13, preset: %s -> %s' % (' '.join('%+.1f %%' % (100 * v) for v in c['dev']), c['state']))
n = [v['state'] for k, v in res.items() if k.endswith('|preset, damage')]
log('dose series and other directions, preset with damage: %d curves: fitted %d, undecided %d, missed %d, far %d'
    % (len(n), n.count('FITTED'), n.count('UNDECIDED'), n.count('MISSED'), n.count('FAR')))
json.dump(res, open(os.path.join(here, 'compare_hobler95.json'), 'w', newline='\n'), indent=1, default=float)
