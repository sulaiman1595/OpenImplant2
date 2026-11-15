"""Gate 4b: recoil cascades in the crystal (follow each recoil)."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
import numpy as np
import openimplant as oi
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK, trim_kernel as K
from openimplant.validation import cases
ok = True
def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print('%-4s %s | %s' % ('PASS' if cond else 'FAIL', name, detail), flush=True)
def info(name, detail):
    print('INFO %s | %s' % (name, detail), flush=True)

# 1. ions unchanged, 2. energy balance, 3. defect bookkeeping
for ion, kev, n in (('B', 15, 2000), ('As', 50, 1000)):
    a = C.simulate_si(ion, kev, tilt=7, twist=30, n_ions=n, thickness=6000)
    b = C.simulate_si(ion, kev, tilt=7, twist=30, n_ions=n, thickness=6000, cascades=True)
    s = b.S.sum(0); parts, tot = b.energy_balance()
    check('%s %g keV: ion trajectories the same with and without cascades' % (ion, kev), np.array_equal(a.FIN, b.FIN), 'identical arrays')
    check('%s %g keV: energy balance with cascades' % (ion, kev), abs(tot - kev * 1000) < 1e-6 * kev * 1000,
          'below-threshold transfers %.1f + electronic %.1f + left in stopped particles %.1f + carried out %.1f = %.4f eV of %g' % (parts[0], parts[1] + parts[2], parts[3], parts[4], tot, kev * 1000))
    check('%s %g keV: vacancies = interstitials + recoils that left' % (ion, kev), s[CK.C_NVACF] == s[CK.C_NINTF] + s[CK.C_NRECOUT] and s[CK.C_QOVF] == 0,
          'per ion: %.1f recoils followed, %.1f vacancies, %.1f interstitials, %.1f replacements, %.3f left the crystal; %.2f s for %d ions' % (
              s[CK.C_NRECOIL] / n, s[CK.C_NVACF] / n, s[CK.C_NINTF] / n, s[CK.C_NREPL] / n, s[CK.C_NRECOUT] / n, b.seconds, n))

# 4. randomised lattice against TRIM: full cascades (Phase 1 engine, type 2) and Kinchin-Pease
print('     vacancies per ion, 23/17 deg: crystal engine with lattice randomised (follow each recoil) | TRIM full cascades | TRIM Kinchin-Pease | Kinchin-Pease (MCIMPL constants) in the crystal engine')
for ion, kev, n in (('B', 15, 3000), ('P', 30, 2000), ('As', 50, 1500)):
    r = C.simulate_si(ion, kev, tilt=23, twist=17, n_ions=n, thickness=20000, sigma_vib=1.0, pmax=C.A_SI, cascades=True, damage_constants='mcimpl')
    s = r.S.sum(0); v = s[CK.C_NVACF] / n
    ti = cases.trim_input(ion, kev, ['Si'], 2, 23, 20000); ti.layers[0].density = 8 / C.A_SI**3 * 28.086 / 0.6022
    ti.elements[0].ed = 15.0 if hasattr(ti.elements[0], 'ed') else None
    try:
        ti.ed = [15.0 for _ in ti.ed]
    except Exception:
        pass
    fc = oi.simulate(ti, n_ions=n); vfc = fc.scalar('vacancies')
    ti.cascade = 1; kp = oi.simulate(ti, n_ions=4 * n); vkp = kp.scalar('vacancies')
    edt = float(fc.target.ED[1]); ebt = float(fc.target.LATT[1])
    ratio = v / vfc[0]
    rkp = v / (s[CK.C_VAC] / n)
    check('%s %g keV: follow-each-recoil vacancies vs Kinchin-Pease estimate for the same ions' % (ion, kev), 0.85 < rkp < 1.15,
          '%.1f | %.1f +- %.1f (Ed %.0f eV, lattice binding %.0f eV, stop at 1 eV) | %.1f | %.1f ; ratio to Kinchin-Pease %.2f, to TRIM full cascades %.2f' % (v, vfc[0], vfc[1], edt, ebt, vkp[0], s[CK.C_VAC] / n, rkp, ratio))

# 5. channeled ions make less damage
on = C.simulate_si('B', 15, tilt=0, n_ions=3000, thickness=6000, cascades=True)
off = C.simulate_si('B', 15, tilt=10, twist=30, n_ions=3000, thickness=6000, cascades=True)
von, voff = on.S.sum(0)[CK.C_NVACF] / 3000, off.S.sum(0)[CK.C_NVACF] / 3000
check('channeled boron makes fewer vacancies', von < voff, '%.1f on axis, %.1f at 10 deg tilt' % (von, voff))
d = on.T.sum(0)[3]; d2 = off.T.sum(0)[3]; z = (np.arange(100) + 0.5) * 60
info('vacancy depth', 'mean depth of the vacancies %.0f A on axis, %.0f A at 10 deg' % ((d * z).sum() / d.sum(), (d2 * z).sum() / d2.sum()))

# 6. threads
a = C.simulate_si('As', 30, tilt=7, twist=30, n_ions=320, thickness=3000, cascades=True, threads=1)
b = C.simulate_si('As', 30, tilt=7, twist=30, n_ions=320, thickness=3000, cascades=True, threads=2)
check('same result on 1 and 2 threads (with cascades)', np.array_equal(a.T, b.T) and np.array_equal(a.S, b.S), '')
print('GATE 4b', 'PASSED' if ok else 'FAILED')
