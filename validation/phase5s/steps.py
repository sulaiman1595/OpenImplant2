"""Phase 5s: dose-step convergence of the earlier implant_si comparisons (validation/phase5s/METRIC.md).
Runs cached in validation/phase5s/runs (not in git); the 50-step runs are those of Phases 5a / 5p.
usage: python validation/phase5s/steps.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
R5A = os.path.join(here, '..', 'phase5a', 'runs'); R5P = os.path.join(here, '..', 'phase5p', 'runs')
IONS = 64000
BORON = ['fig10b_sims_1e13', 'fig10a_sims_5e14', 'fig10a_sims_2e15', 'fig10a_sims_8e15', 'fig9a_sims_15keV', 'fig9a_sims_35keV', 'fig9a_sims_80keV']
logf = open(os.path.join(here, 'steps.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def get(curve, stop, nb):
    cfg = M.CURVES[curve]
    if nb == 50:
        f = os.path.join(R5A, '%s__srim__stat__nominal.npz' % curve) if stop == 'srim' else os.path.join(R5P, '%s__stat__preset.npz' % curve)
        if os.path.exists(f):
            z = np.load(f); return z['x'], z['grp']
    f = os.path.join(RUNS, '%s__%s__b%d.npz' % (curve, stop, nb))
    if os.path.exists(f):
        z = np.load(f); return z['x'], z['grp']
    kw = dict(preset='boron_imsil') if stop == 'preset' else {}
    t = time.time()
    r = C.implant_si(cfg['ion'], cfg['kev'], cfg['dose'], tilt=cfg['tilt'], twist=cfg['twist'], n_ions=IONS, depth=cfg['depth'],
                     n_batches=nb, chunk=64 if nb <= 200 else (32 if nb == 400 else 16), **kw)
    F = r.FIN; ok = F[:, 4] == 0; grp = (np.arange(len(F)) % 20)[ok]
    np.savez_compressed(f, x=F[ok, 0], grp=grp); log('   run %s %s %d steps: %.0f s' % (curve, stop, nb, time.time() - t))
    return F[ok, 0], grp


def agree(a, b, ks):
    """levels used in both; True if all agree within 3 % or 2 combined sigma; largest relative difference"""
    ks = [k for k in ks if k in a and k in b]
    worst = max([abs(b[k][0] / a[k][0] - 1) for k in ks] or [0.0])
    ok = all(abs(b[k][0] / a[k][0] - 1) <= 0.03 or abs(b[k][0] - a[k][0]) <= 2 * np.hypot(a[k][1], b[k][1]) for k in ks)
    return ok, worst, ks


res = {}
for stop, curves in (('srim', [c for c in M.CURVES if M.CURVES[c]['role'] != 'excluded']), ('preset', BORON)):
    log('')
    log('=== statistical dose model, stopping %s' % stop)
    for curve in curves:
        cfg = M.CURVES[curve]; cmax, dl = M.data_levels(curve); ks = sorted(dl)
        S = {}
        steps = [50, 200, 400]
        for nb in steps:
            x, grp = get(curve, stop, nb); s = M.sim_levels_err(x, grp, cfg['depth'], ks)
            S[nb] = {k: s[k] for k in ks if np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS}
        if not agree(S[200], S[400], ks)[0]:
            steps.append(800)
            x, grp = get(curve, stop, 800); s = M.sim_levels_err(x, grp, cfg['depth'], ks)
            S[800] = {k: s[k] for k in ks if np.isfinite(s[k][0]) and s[k][2] >= M.MIN_IONS}
        log('%s (%s %g keV, %g cm^-2, %g/%g)' % (curve, cfg['ion'], cfg['kev'], cfg['dose'], cfg['tilt'], cfg['twist']))
        log('   level k        ' + ' '.join('%18d' % k for k in ks))
        log('   SIMS (A)       ' + ' '.join('%11.0f +- %-3.0f' % dl[k] for k in ks))
        out = dict(levels=ks, steps=steps)
        for nb in steps:
            rel = {k: S[nb][k][0] / dl[k][0] - 1 for k in S[nb]}
            rms = float(np.sqrt(np.mean([v ** 2 for v in rel.values()]))) if rel else np.nan
            mean = float(np.mean(list(rel.values()))) if rel else np.nan
            log('   %4d steps      ' % nb + ' '.join(('%6.0f +- %-3.0f(%+5.1f%%)' % (S[nb][k][0], S[nb][k][1], 100 * rel[k])) if k in S[nb] else '%18s' % '-' for k in ks)
                + '   RMS %.1f %%, mean %+.1f %%' % (100 * rms, 100 * mean))
            out[str(nb)] = dict(depth={k: S[nb][k][0] for k in S[nb]}, err={k: S[nb][k][1] for k in S[nb]}, rel=rel, rms=rms, mean=mean)
        last = steps[-1]
        ok50, w50, _ = agree(S[50], S[last], ks); okp, wp, _ = agree(S[steps[-2]], S[last], ks)
        # RMS over the levels common to 50 steps and the last step number
        common = [k for k in ks if k in S[50] and k in S[last]]
        r50 = float(np.sqrt(np.mean([(S[50][k][0] / dl[k][0] - 1) ** 2 for k in common]))) if common else np.nan
        rl = float(np.sqrt(np.mean([(S[last][k][0] / dl[k][0] - 1) ** 2 for k in common]))) if common else np.nan
        log('   50 against %d steps: %s (largest difference %.1f %%); %d against %d: %s (%.1f %%); RMS error against SIMS on common levels %.1f %% -> %.1f %%'
            % (last, 'CONVERGED AT 50' if ok50 else 'NOT CONVERGED AT 50', 100 * w50, steps[-2], last, 'agree' if okp else 'DIFFER', 100 * wp, 100 * r50, 100 * rl))
        out.update(converged50=bool(ok50), worst50=w50, last_pair_agree=bool(okp), rms50_common=r50, rmslast_common=rl)
        res['%s|%s' % (curve, stop)] = out
json.dump(res, open(os.path.join(here, 'steps.json'), 'w', newline='\n'), indent=1, default=float)
log('')
log('summary: curve | stopping | converged at 50? | RMS depth error against SIMS, 50 steps -> largest step number')
for k, v in res.items():
    log('   %-30s %-22s %5.1f %% -> %5.1f %%' % (k, 'converged at 50' if v['converged50'] else 'NOT converged at 50', 100 * v['rms50_common'], 100 * v['rmslast_common']))
