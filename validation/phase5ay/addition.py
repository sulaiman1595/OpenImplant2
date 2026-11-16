"""Phase 5ay, ADDITION after the result was seen (statistics only; no physical parameter changed): all six curves again
with 1,638,400 ions, and setting V at 8e15 once more with another seed.  Reason: with 102,400 ions the level 1e18 at 8e15
is 3 ions per 25 A bin and fails the 20-ion rule ("no tail"); and the question whether the jackknife error describes
the real scatter (all ions of a run share one damage history).
Uses the functions of compare_gupta.py unchanged (its text up to the comparison loop, with the ion number, the log name
and the cache name replaced).                         usage: python validation/phase5ay/addition.py
"""
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'compare_gupta.py'), encoding='utf-8').read().split('\nres = {}')[0]
for a, b in (('IONS = 102400', 'IONS = 1638400'), ("'compare_gupta.log'", "'addition.log'"), ("_%s.npz'", "_%s_16x.npz'"),
             ('here = os.path.dirname(os.path.abspath(__file__))', 'here = %r' % here)):
    assert a in src; src = src.replace(a, b)
exec(compile(src, 'compare_gupta.py (functions)', 'exec'))
old = json.load(open(os.path.join(here, 'compare_gupta.json')))
log('Phase 5ay ADDITION: all curves with %d ions (everything else as in compare_gupta.py); [..] = depth with 102,400 ions minus this one, A' % IONS)
D = {}; state = {}
for dose in DOSES:
    for tilt, rot in ORI:
        key = (dose, tilt, rot); lv = sorted(DATA[key], reverse=True)
        log(''); log('=== %s cm^-2, tilt %d / rotation %d | SIMS: %s' % (dose, tilt, rot, '  '.join('10^%.1f: %.0f +- %.0f' % (L, DATA[key][L][0], DATA[key][L][1]) for L in lv)))
        for sname in SET:
            x, grp = run(dose, tilt, rot, sname); D[(key, sname)] = (x, grp); d, e = depths(x, grp, dose, lv); st, cells, rels = judge(key, d, e); state[(key, sname)] = st
            o = old['%s|%d|%d|%s' % (dose, tilt, rot, sname)]
            diff = ' '.join('-' if (p is None or p != p or q != q) else '%+.0f(%.1f)' % (p - q, abs(p - q) / max(np.hypot(a or 0, b), 1e-9)) for p, q, a, b in zip(o['depth'], d, o['err'], e))
            log('   %-21s %s   %s   [%s]' % (sname, ' | '.join(cells), st, diff))
log(''); log('[..]: difference in A and, in brackets, in units of the combined jackknife error')
log(''); log('SECOND SEED, setting V at 8e15 (seed (1, 0) instead of (0, 0)): depth and difference from the first seed')
for tilt, rot in ORI:
    key = ('8e15', tilt, rot); lv = sorted(DATA[key], reverse=True); f = os.path.join(RUNS, 'BF2_35_8e15_t%d_r%d_V_16x_seed1.npz' % (tilt, rot))
    if not os.path.exists(f):
        r = C.implant_si('BF2', KEV, 8e15, tilt=float(tilt), twist=float(rot), seed=(1, 0), bf2_damage='bohmayr', **COMMON)
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0], grp=(np.arange(len(r.FIN)) % NG)[ok])
    z = np.load(f); d2, e2 = depths(z['x'], z['grp'], '8e15', lv); d1, e1 = depths(*D[(key, 'V model A')], '8e15', lv)
    log('   %d / %-2d  %s' % (tilt, rot, ' | '.join('10^%.1f: %.0f +- %.0f, %+.0f A (%.1f errors)' % (L, q, s, q - p, abs(q - p) / max(np.hypot(s, t), 1e-9)) for L, p, q, t, s in zip(lv, d1, d2, e1, e2))))
log(''); log('STATES with %d ions:' % IONS)
for sname in SET:
    log('   %-21s %s' % (sname, '; '.join('%s %d/%d %s' % (k + (state[(k, sname)],)) for k in [(d, t, r) for d in DOSES for t, r in ORI])))
log(''); log('ratio depth(8/30) / depth(0/0), setting V: measured | simulated | relative difference (two samples, each depth scale good to 10 %)')
for dose, lv in (('1e13', (17.5,)), ('1e14', (18.5, 18.0, 17.5)), ('8e15', (18.5, 18.0))):
    a, ea = depths(*D[((dose, 0, 0), 'V model A')], dose, lv); b, eb = depths(*D[((dose, 8, 30), 'V model A')], dose, lv)
    for L, p, q in zip(lv, a, b):
        m = DATA[(dose, 8, 30)][L][0] / DATA[(dose, 0, 0)][L][0]; log('   %s 10^%.1f: %.2f | %.2f | %+.1f %%' % (dose, L, m, q / p, 100 * (q / p / m - 1)))
