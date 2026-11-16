"""Phase 5al, ADDITION after the result was seen: the passing reading (a_keV_H) and srim WITH the dose model (default
rule REF, weak rule W) at the two lowest fluences, oxide 5 A (Part 1 ran them with damage off only).
usage: python validation/phase5al/addition.py
"""
import os, sys, runpy
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'compare_as_tables.py'), encoding='utf-8').read()
head = src[:src.index("res = {}; fit = {}")].replace("'compare_as_tables.log'", "'addition.log'")
g = {'__file__': os.path.join(here, 'compare_as_tables.py'), '__name__': 'addition'}
exec(compile(head, 'compare_as_tables.py', 'exec'), g)
log, CURVES, sims, run, analyse = g['log'], g['CURVES'], g['sims'], g['run'], g['analyse']
log('Phase 5al addition: As 50 keV [001], oxide 5 A, with the dose model at the two lowest fluences; depth at fixed C / fluence against SIMS')
for name, (stem, flu, offs, n) in CURVES.items():
    sx, sy, sd = sims(stem, flu, offs); log(''); log('=== %s: SIMS %s A' % (name, ' '.join('%.0f' % q for q in sd)))
    for cand in ('srim', 'a_keV_H'):
        for dmg in ('none', 'W', 'REF'):
            x, grp = run(stem, flu, n, cand, 5.0, dmg); d, e, nb, cr = analyse(x, grp, n, flu, offs, sx, sy); rel = d / sd - 1
            log('   %-8s %-4s ' % (cand, dmg) + ' | '.join('%+.1f +- %.1f %%' % (100 * r, 100 * b / q) for b, r, q in zip(e, rel, sd)) + ('   within 10 % at every level' if np.all(np.abs(rel) <= 0.10) else ''))
