"""Phase 7c, addition (made after the finding, not in the METRIC): what do the lattice and surface binding energies change?

Finding: the targets built by validation/cases.py (Gate 1, tcad.run, the new `amorphous` command) take lattice binding 3 eV
for every atom and surface binding = heat of sublimation (0 eV for oxygen), as lunasrim.api does.  SRIM's own example
file tests/reference/ColFC2Lay/TRIM.IN has silicon 2 eV lattice, oxygen 2 eV surface.  Here the same run is made with
either set, same seed: are the ion end positions the same?  What changes in the damage numbers?
usage: python validation/phase7c/binding_energies.py > validation/phase7c/binding_energies.log
"""
import numpy as np

from openimplant import engine
from openimplant.validation import cases

for calc, name in ((1, 'quick (Kinchin-Pease)'), (2, 'full cascades')):
    for ion, kev in (('B', 15), ('As', 50)):
        n = 20000 if calc == 1 else 4000
        ti = cases.trim_input(ion, kev, [('SiO2', 100), 'Si'], calc, 7, 3000 if ion == 'B' else 2000)
        a = engine.simulate(ti, n_ions=n, seed=(1, 2))
        ti2 = cases.trim_input(ion, kev, [('SiO2', 100), 'Si'], calc, 7, 3000 if ion == 'B' else 2000)
        el = [e.symbol for e in ti2.elements]
        ti2.lattice[el.index('Si')] = 2
        ti2.surface[el.index('O')] = 2
        b = engine.simulate(ti2, n_ions=n, seed=(1, 2))
        same = np.array_equal(a.FIN, b.FIN)
        print('%s %g keV into SiO2 100 A on Si, %s, %d ions' % (ion, kev, name, n))
        print('   energies (Si, O): displacement %s, lattice %s -> %s, surface %s -> %s' % (ti.ed, ti.lattice, ti2.lattice, ti.surface, ti2.surface))
        print('   ion end positions identical: %s' % same)
        for k in ('range', 'straggling', 'vacancies', 'sputtered'):
            (v1, e1), (v2, e2) = a.scalar(k), b.scalar(k)
            print('   %-11s %.5g +- %.2g   ->   %.5g +- %.2g   (%+.2f %%)' % (k, v1, e1, v2, e2, 100 * (v2 / v1 - 1) if v1 else 0.0))
