"""Phase 5an: the implant sequences of Posselt et al. 2005 (validation/phase5ak) run WITH THE PRESETS: boron steps with
preset 'boron_imsil' (default de-channeling rule), arsenic steps with preset 'arsenic_weak' (weak rule); hand-over rule
'continue'; oxide 5 A.  First-implant and reference runs of Phase 5ak are re-used (they are the same options).
R = depth at fixed C / fluence with the pre-implant / without, against the measured R.
usage: python validation/phase5an/seq_presets.py
"""
import os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); ak = os.path.join(here, '..', 'phase5ak')
src = open(os.path.join(ak, 'compare_seq.py'), encoding='utf-8').read()
g = {'__file__': os.path.join(ak, 'compare_seq.py'), '__name__': 'seq_presets'}
exec(compile(src[:src.index("res = {}; score = {}")].replace("logf = open(os.path.join(here, 'compare_seq.log')", "logf = open(os.path.join(%r, 'seq_presets.log')" % here), 'compare_seq.py', 'exec'), g)
log, SEQ, single, Prior, depths, sims_depths, nions, C, NG, DEPTH = (g[k] for k in ('log', 'SEQ', 'single', 'Prior', 'depths', 'sims_depths', 'nions', 'C', 'NG', 'DEPTH'))
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); OX = 5.0
PRESET = {'B': ('boron_imsil', 'REF', 35), 'As': ('arsenic_weak', 'W', 50)}       # preset, the rule it implies, energy
log('Phase 5an: sequences with the presets (boron_imsil: default rule; arsenic_weak: weak rule), hand-over continue, oxide 5 A')
n_ok = {'As': 0, 'B': 0}
for name, (ion2, flu2, stem2, ion1, flu1, fref, stemref, offs) in SEQ.items():
    s2 = sims_depths(stem2, flu2, offs); sr = sims_depths(stemref, fref, offs); Rm = s2 / sr; n = nions(ion2, True)
    x1, g1, fr, bw = single(ion1, flu1, PRESET[ion1][1], OX, nions(ion1, False))            # first implant = its preset's options
    xr, gr, _, _ = single(ion2, fref, PRESET[ion2][1], OX, n); dr, er, nr = depths(xr, gr, n, fref, offs)
    f = os.path.join(RUNS, 'seq_%s_%.2e_after_%s_%.2e__presets.npz' % (ion2, flu2, ion1, flu1))
    if os.path.exists(f):
        z = np.load(f); x, grp = z['x'], z['grp']
    else:
        r = C.implant_si(ion2, PRESET[ion2][2], flu2, tilt=0.0, twist=0.0, n_ions=n, depth=DEPTH, oxide=OX, seed=(20261116, 5), prior_damage=Prior(fr, bw, OX), prior_rule='continue', preset=PRESET[ion2][0])
        ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
    d, e, nb = depths(x, grp, n, flu2, offs); R = d / dr; dev = R / Rm - 1; ok = bool(np.all(np.abs(dev) <= 0.10)); n_ok[ion2] += ok
    log('%s: R measured %s | simulated %s | %s%s' % (name, ' '.join('%.2f' % q for q in Rm), ' '.join('%.2f' % q for q in R), ' '.join('%+.0f %%' % (100 * q) for q in dev), '   REPRODUCES' if ok else ''))
    log('      absolute depth of the second implant against SIMS: %s' % ' '.join('%+.0f %%' % (100 * q) for q in d / s2 - 1))
log('with the presets: arsenic after boron %d of 3, boron after arsenic %d of 3 (Phase 5ak, same rule in both steps: weak 2 and 3, default 0 and 0)' % (n_ok['As'], n_ok['B']))
