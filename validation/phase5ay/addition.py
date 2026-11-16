"""Phase 5ay, ADDITION after the result was seen (statistics only; no parameter changed): the 8e15 curves again with
1,638,400 ions.  With 102,400 ions the level 1e18 at 8e15 is 3 ions per 25 A bin and fails the 20-ion rule ("no tail"),
so those two "misses" said nothing about the physics.  Uses the functions of compare_gupta.py unchanged (its text up to
the comparison loop, with the ion number, the log name and the cache name replaced).
usage: python validation/phase5ay/addition.py
"""
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'compare_gupta.py'), encoding='utf-8').read().split('\nres = {}')[0]
for a, b in (('IONS = 102400', 'IONS = 1638400'), ("'compare_gupta.log'", "'addition.log'"), ("_%s.npz'", "_%s_16x.npz'"),
             ('here = os.path.dirname(os.path.abspath(__file__))', 'here = %r' % here)):
    assert a in src; src = src.replace(a, b)
exec(compile(src, 'compare_gupta.py (functions)', 'exec'))
log('Phase 5ay ADDITION: 8e15 with %d ions (everything else as in compare_gupta.py)' % IONS)
D = {}
for tilt, rot in ORI:
    key = ('8e15', tilt, rot); lv = sorted(DATA[key], reverse=True)
    log(''); log('=== 8e15 cm^-2, tilt %d / rotation %d | SIMS: %s' % (tilt, rot, '  '.join('10^%.1f: %.0f +- %.0f' % (L, DATA[key][L][0], DATA[key][L][1]) for L in lv)))
    for sname in SET:
        x, grp = run('8e15', tilt, rot, sname); D[(key, sname)] = (x, grp); d, e = depths(x, grp, '8e15', lv); st, cells, rels = judge(key, d, e)
        log('   %-21s %s   %s' % (sname, ' | '.join(cells), st))
log(''); log('ratio depth(8/30) / depth(0/0) at 8e15, setting V: measured | simulated')
lv = (18.5, 18.0); a, ea = depths(*D[(('8e15', 0, 0), 'V model A')], '8e15', lv); b, eb = depths(*D[(('8e15', 8, 30), 'V model A')], '8e15', lv)
for L, p, q in zip(lv, a, b):
    m = DATA[('8e15', 8, 30)][L][0] / DATA[('8e15', 0, 0)][L][0]; log('   10^%.1f: %.2f | %.2f (%+.1f %%)' % (L, m, q / p, 100 * (q / p / m - 1)))
