import numpy as np
from openimplant import engine
from openimplant.validation import cases
print('addition 2 (after review): each change alone, and oxygen surface 0 against 4 eV; As 50 keV, 100 A SiO2 on Si, full cascades, 4000 ions, same seed')
def run(lat_si, surf_o):
    ti = cases.trim_input('As', 50, [('SiO2', 100), 'Si'], 2, 7, 2000)
    el = [e.symbol for e in ti.elements]
    ti.lattice[el.index('Si')] = lat_si; ti.surface[el.index('O')] = surf_o
    r = engine.simulate(ti, n_ions=4000, seed=(1, 2))
    return r
base = run(3, 0)
for lat, so in ((3, 0), (3, 4), (2, 0), (3, 2), (2, 2)):
    r = run(lat, so)
    v, ev = r.scalar('vacancies'); s, es = r.scalar('sputtered')
    print('   Si lattice %g eV, O surface %g eV: vacancies %.5g +- %.2g, sputtered %.4g +- %.2g, tallies identical to (3, 0): %s'
          % (lat, so, v, ev, s, es, np.array_equal(r.T, base.T) and np.array_equal(r.S, base.S)))
