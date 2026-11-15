"""BF2 65 keV, 1e15 cm^-2, 7 deg tilt through 20 A screen oxide into amorphous Si; and a moment table."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from openimplant import tcad
out = os.path.dirname(os.path.abspath(__file__))
r = tcad.run([('SiO2', 20), 'Si'], tcad.Implant('BF2', 65.0, 1e15, tilt=7.0, twist=30.0), n_ions=100000, calc=1)
r.write_csv(os.path.join(out, 'BF2_65keV_1e15.csv'), nbins=100)
for c in r.components:
    m = c.moments()
    print(c.symbol, '%.2f keV/atom' % c.energy_kev, ' '.join('%s %.4g+-%.2g' % (k, *m[k]) for k in ('Rp_A', 'sigma_A', 'skewness', 'kurtosis', 'sigma_y_A')))
    xs = np.linspace(0, r.width + 20, 20001)
    f, info = tcad.pearson(m['Rp_A'][0], m['sigma_A'][0], m['skewness'][0], m['kurtosis'][0], xs)
    print('  Pearson type', info['type'])
x, C, e = r.concentration('B', nbins=25)
print('B', ' '.join('%.0f:%.3g' % (a, b) for a, b in zip(x, C)))
x, C, e = r.concentration('F', nbins=25)
print('F', ' '.join('%.0f:%.3g' % (a, b) for a, b in zip(x, C)))
rows = tcad.moment_table(['Si'], 'As', [5, 10, 20, 50, 100, 200], tilts=(0.0, 7.0), n_ions=30000,
                         path=os.path.join(out, 'As_Si_moments.csv'))
for en, t, m in rows:
    print('As %5g keV tilt %g: Rp %.1f+-%.1f  sigma %.1f+-%.1f  gamma %.3f+-%.3f  beta %.3f+-%.3f' % (en, t, *m['Rp_A'], *m['sigma_A'], *m['skewness'], *m['kurtosis']))
