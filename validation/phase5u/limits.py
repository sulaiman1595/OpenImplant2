"""Phase 5u, checks of the new kernel mode that involve no measured data:
 1. fully damaged limit: N_I = N_Si added at random and every lattice site vacant (PV = 1) against the existing
    rule with every lattice partner placed at random (PD = 1; gate4 check 3 shows that this equals the amorphous
    TRIM engine within 1.5 %);
 2. no damage: N_I = 0 and PV = 0 in the new mode = the perfect crystal of the default path, ion for ion;
 3. the number of added interstitials met per unit path against N_I pi pmax^2;
 4. the same with the IMSIL channel stopping (P set, boron preset), where a collision also carries local electronic loss.
usage: python validation/phase5u/limits.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C, rng
from openimplant.engine import beam_directions
logf = open(os.path.join(here, 'limits.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
PMAX = 2.35                     # Setup default
n = 12800; n_si = 8.0 / C.A_SI ** 3
def me(x):
    return x.mean(), x.std(ddof=1) / np.sqrt(len(x))
for ion, kev, depth, kw in (('As', 50, 4000, {}), ('P', 25, 4000, {}), ('B', 15, 6000, {}),
                           ('P', 25, 4000, dict(stopping='hobler', hobler_table='imsil')), ('B', 15, 6000, dict(preset='boron_imsil'))):
    st = C.Setup(ion, kev, depth, **kw); s = rng.default_seeds(0, 0)
    if kw:
        log('with %s:' % kw)
    D = beam_directions(n, 7, 30)[:, :3]; E = np.full(n, st.e0)
    Fa, Ta, Sa = st.run(D, E, s, 0, PD=np.ones(100))
    Fb, Tb, Sb = st.run(D, E, s, 0, PD=np.full(100, n_si), PV=np.ones(100))
    xa = Fa[Fa[:, 4] == 0, 0]; xb = Fb[Fb[:, 4] == 0, 0]
    (ma, ea), (mb, eb) = me(xa), me(xb)
    log('%-2s %3d keV fully damaged: mean depth, every partner at random %.1f +- %.1f A | random atoms of density N_Si, no lattice %.1f +- %.1f A | difference %+.1f +- %.1f %%; '
        'straggling %.1f / %.1f A; stopped %d / %d'
        % (ion, kev, ma, ea, mb, eb, 100 * (mb / ma - 1), 100 * np.hypot(ea, eb) / ma, xa.std(ddof=1), xb.std(ddof=1), len(xa), len(xb)))
    F0, T0, S0 = st.run(D, E, s, 0)
    F1, T1, S1 = st.run(D, E, s, 0, PD=np.zeros(100), PV=np.zeros(100))
    log('   no damage: new mode with N_I = 0, PV = 0 identical to the default path, ion for ion: %s' % np.array_equal(F0, F1))
    path = Sb[:, C.CK.C_PATH].sum(); met = Sb[:, C.CK.C_NADDI].sum()
    log('   added interstitials met per A of path: %.4f; N_Si pi pmax^2 = %.4f (ratio %.3f; path counted inside the crystal only)' % (met / path, n_si * np.pi * PMAX ** 2, met / path / (n_si * np.pi * PMAX ** 2)))
