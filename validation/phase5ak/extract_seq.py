"""Phase 5ak: the SIMS curves of the implant SEQUENCES of Posselt et al., FZR-448 (2005), read from the vector figures
(as validation/phase5aj/extract.py):
  Fig. 1(b): As 50 keV (1.0e13, 1.0e12, 1.3e11 cm^-2) along [001] AFTER B 35 keV 5.6e15 cm^-2
  Fig. 2(b): B 35 keV along [001] AFTER As 50 keV: 1.0e16 B after 1.3e14 As, 6.4e15 after 7.6e13, 5.5e15 after 1.1e13
Curves are assigned by their height (Fig. 1(b)) and by their integral (Fig. 2(b); checked against the fluences).
Also printed (data only): depth at fixed C / fluence, with and without the pre-implant.
Outputs: data/posselt2005/fig1b_*.csv, fig2b_*.csv (+ the paper's histograms), extract_seq.log.
usage: python validation/phase5ak/extract_seq.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, os.path.join(here, '..', 'phase5aj')); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import paths
import compare as M
OUT = os.path.join(root, 'data', 'posselt2005')
logf = open(os.path.join(here, 'extract_seq.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
# figure: (page index, frame path, log10 at the lowest long tick, decades between the long ticks, {name: (SIMS path, histogram path, fluence)})
FIGS = {'fig1b': (30, 7, 14, 5, {'As50_1.0e13_afterB5.6e15': (9, 11, 1.0e13), 'As50_1.0e12_afterB5.6e15': (8, 12, 1.0e12), 'As50_1.3e11_afterB5.6e15': (10, 13, 1.3e11)}),
        'fig2b': (31, 9, 17, 4, {'B35_1.0e16_afterAs1.3e14': (10, 14, 1.0e16), 'B35_6.4e15_afterAs7.6e13': (11, 15, 6.4e15), 'B35_5.5e15_afterAs1.1e13': (12, 13, 5.5e15)})}
for fig, (pidx, kframe, ylo, ndec, curves) in FIGS.items():
    P = paths.page_paths(pidx); fr = P[kframe]; x0, y0, x1, y1 = fr['bbox']
    ty = sorted(set(round(a[1], 2) for a, b in zip(fr['pts'][:-1], fr['pts'][1:]) if a[2] == 2 and b[2] == 0 and abs(a[1] - b[1]) < 0.01 and 1.2 < abs(b[0] - a[0]) < 3))
    assert len(ty) == ndec + 1 and np.ptp(np.diff(ty)) < 0.15, (fig, ty)
    log('%s (page index %d): frame x %.2f-%.2f pt = 0-500 nm; long y ticks %.2f-%.2f pt = 1e%d-1e%d' % (fig, pidx, x0, x1, ty[0], ty[-1], ylo, ylo + ndec))
    for name, (ks, kh, flu) in curves.items():
        for kind, k in (('sims', ks), ('ctrim', kh)):
            pts = np.array([(q[0], q[1]) for q in P[k]['pts']]); d = (pts[:, 0] - x0) * 500.0 / (x1 - x0); c = ylo + (pts[:, 1] - ty[0]) * ndec / (ty[-1] - ty[0])
            with open(os.path.join(OUT, '%s_%s_%s.csv' % (fig, name, kind)), 'w', newline='\n') as fh:
                fh.write('# Posselt et al., Annual Report IIM 2005 (FZR-448), %s, %s (sequence along [001]), fluence %.1e cm^-2: %s; vector path %d of page index %d, validation/phase5ak/extract_seq.py\n'
                         % (fig, name, flu, 'SIMS' if kind == 'sims' else "the paper's Crystal-TRIM histogram", k, pidx))
                fh.write('depth_nm,log10_conc\n')
                for a, b in zip(d, c):
                    fh.write('%.3f,%.4f\n' % (a, b))
            if kind == 'sims':
                lin = 10.0 ** c; I = float(np.sum(0.5 * (lin[1:] + lin[:-1]) * np.diff(d * 1e-7)))
                log('   %s SIMS: %d points, %.1f-%.1f nm, maximum 10^%.2f at %.0f nm; integral %.3g cm^-2 = %.2f x fluence' % (name, len(d), d[0], d[-1], c.max(), d[int(np.argmax(c))], I, I / flu))


def table(title, rows, offs):
    log(''); log(title); log('   C / fluence (cm^-1): ' + ' | '.join('10^%.2f' % o for o in offs))
    for label, stem, flu in rows:
        d = np.loadtxt(os.path.join(OUT, stem + '_sims.csv'), delimiter=',', skiprows=2); y = d[:, 1] - np.log10(flu); out = []
        for o in offs:
            r = M.deepest_crossing(d[:, 0], y, o); i0 = int(np.argmax(y)); first = d[i0:][y[i0:] < o]
            out.append('-' if r is None else '%.0f (%.0f)' % (r[0], first[0, 0]))
        log('   %-34s ' % label + ' | '.join(out))


log(''); log('Data only: depth (nm) at fixed C / fluence, deepest crossing (first crossing in brackets)')
table('ARSENIC 50 keV: alone (Fig. 1(c)) and after B 35 keV 5.6e15 (Fig. 1(b))',
      [('alone 8.1e10', 'fig1c_As50_8.1e10', 8.1e10), ('alone 1.2e12', 'fig1c_As50_1.2e12', 1.2e12), ('alone 1.2e13', 'fig1c_As50_1.2e13', 1.2e13),
       ('after B: 1.3e11', 'fig1b_As50_1.3e11_afterB5.6e15', 1.3e11), ('after B: 1.0e12', 'fig1b_As50_1.0e12_afterB5.6e15', 1.0e12), ('after B: 1.0e13', 'fig1b_As50_1.0e13_afterB5.6e15', 1.0e13)],
      (4.5, 4.25, 4.0, 3.75, 3.5, 3.0))
table('BORON 35 keV: alone 5.6e15 (Fig. 1(a)) and after As 50 keV (Fig. 2(b))',
      [('alone 5.6e15', 'fig1a_B35_5.6e15', 5.6e15), ('5.5e15 after As 1.1e13', 'fig2b_B35_5.5e15_afterAs1.1e13', 5.5e15), ('6.4e15 after As 7.6e13', 'fig2b_B35_6.4e15_afterAs7.6e13', 6.4e15),
       ('1.0e16 after As 1.3e14', 'fig2b_B35_1.0e16_afterAs1.3e14', 1.0e16)],
      (4.5, 4.0, 3.5, 3.0, 2.5, 2.0))
