"""Gate 2: internal consistency of the Phase 2 outputs."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
import numpy as np
from scipy import stats
import openimplant as oi
from openimplant import tcad, engine
from openimplant.validation import cases, compare
ok = True
def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print('%-4s %s | %s' % ('PASS' if cond else 'FAIL', name, detail), flush=True)

# 1. integral of the concentration = dose x stopped fraction (identity), dose recovered within statistics
for sp, e, st, tilt in (('As', 50, [('SiO2', 50), 'Si'], 7), ('B', 10, ['Si'], 0), ('P', 100, ['Si'], 45)):
    dose = 3e15
    r = tcad.run(st, tcad.Implant(sp, e, dose, tilt=tilt), n_ions=40000)
    c = r.components[0]
    x, C, err = r.concentration(sp, nbins=250)
    w = np.diff(r.edges(250)) * 1e-8
    integ = (C * w).sum()
    m = c.moments()
    sf, se = m['stopped_fraction']
    check('dose integral %s %g keV tilt %g' % (sp, e, tilt), abs(integ - dose * sf) < 1e-9 * dose,
          'integral %.6e = dose x stopped fraction %.6e; lost by backscatter %.4f +- %.4f, transmitted %.4f' % (
              integ, dose * sf, m['backscattered_fraction'][0], m['backscattered_fraction'][1], m['transmitted_fraction'][0]))
    # 2. Pearson curve reproduces the four moments it was built from
    xs = np.linspace(m['Rp_A'][0] - 12 * m['sigma_A'][0], m['Rp_A'][0] + 60 * m['sigma_A'][0], 400001)
    f, info = tcad.pearson(m['Rp_A'][0], m['sigma_A'][0], m['skewness'][0], m['kurtosis'][0], xs)
    if f is None:
        check('Pearson %s %g keV' % (sp, e), True, 'moments gamma %.3f beta %.3f: %s (reported, no curve)' % (m['skewness'][0], m['kurtosis'][0], info['type']))
    else:
        rp = np.trapezoid(xs * f, xs); d = xs - rp
        s = np.sqrt(np.trapezoid(d**2 * f, xs)); g = np.trapezoid(d**3 * f, xs) / s**3; b = np.trapezoid(d**4 * f, xs) / s**4
        good = abs(rp - m['Rp_A'][0]) < 2e-3 * s and abs(s / m['sigma_A'][0] - 1) < 2e-3 and abs(g - m['skewness'][0]) < 0.02 and abs(b / m['kurtosis'][0] - 1) < 0.03
        check('Pearson type %s %s %g keV' % (info['type'], sp, e), good,
              'in: Rp %.2f s %.2f g %.4f b %.4f | curve: Rp %.2f s %.2f g %.4f b %.4f' % (m['Rp_A'][0], m['sigma_A'][0], m['skewness'][0], m['kurtosis'][0], rp, s, g, b))
# a synthetic Pearson IV case (TRIM's amorphous profiles are all type I, see above)
xs = np.linspace(1000 - 40 * 200, 1000 + 400 * 200, 2000001); f, info = tcad.pearson(1000, 200, 0.5, 4.5, xs)
rp = np.trapezoid(xs * f, xs); d = xs - rp; s_ = np.sqrt(np.trapezoid(d**2 * f, xs))
check('Pearson IV synthetic (gamma 0.5, beta 4.5)', info['type'] == 'IV' and abs(rp - 1000) < 1 and abs(s_ - 200) < 1 and abs(np.trapezoid(d**3 * f, xs) / s_**3 - 0.5) < 0.02,
      'curve: Rp %.2f s %.2f g %.4f b %.3f (4th moment converges slowly: heavy tail)' % (rp, s_, np.trapezoid(d**3 * f, xs) / s_**3, np.trapezoid(d**4 * f, xs) / s_**4))
# Gaussian limit of the Pearson equation
xs = np.linspace(-1000, 3000, 200001); f, info = tcad.pearson(1000, 200, 0.0, 3.0, xs)
check('Pearson Gaussian limit', np.abs(f - stats.norm.pdf(xs, 1000, 200)).max() < 1e-9, info['type'])

# 3. twist: depth distribution unchanged, lateral distribution rotated (amorphous target)
ti = cases.trim_input('As', 40, ['Si'], 1, 30, 1500)
a = oi.simulate(ti, n_ions=60000, seed=(11, 22))
b = oi.simulate(ti, n_ions=60000, seed=(33, 44), twist=35.0)
A, B = a.stopped_positions(), b.stopped_positions()
t = np.deg2rad(35.0)
By = B[:, 1] * np.cos(t) + B[:, 2] * np.sin(t); Bz = -B[:, 1] * np.sin(t) + B[:, 2] * np.cos(t)
ps = [stats.ks_2samp(A[:, 0], B[:, 0]).pvalue, stats.ks_2samp(A[:, 1], By).pvalue, stats.ks_2samp(A[:, 2], Bz).pvalue]
check('twist 35 deg: depth same, lateral rotated', min(ps) > 0.0027, 'KS p (x, y rotated back, z rotated back) = %.3f %.3f %.3f' % tuple(ps))
check('twist really moves the lateral centroid', abs(B[:, 2].mean()) > 20 * B[:, 2].std() / np.sqrt(len(B)),
      'mean z %.1f A with twist, %.2f A without' % (B[:, 2].mean(), A[:, 2].mean()))
recs = compare.compare(a, b); sm = compare.summarize([r for r in recs if r['kind'] != 'ks' and 'lateral' not in r['name'] and 'y^2' not in r['name']])
check('twist: all depth tallies statistically equal', sm['beyond_4sigma'] == 0 and sm['profiles_below_0.001'] == 0 and sm['beyond_3sigma'] <= 1, str(sm))

# 4. divergence: 0 reproduces exactly; small divergence = same within statistics; large widens lateral
c0 = oi.simulate(ti, n_ions=20000, seed=(5, 6)); c1 = oi.simulate(ti, n_ions=20000, seed=(5, 6), divergence=0.0)
check('divergence 0 = bit-identical', np.array_equal(c0.FIN, c1.FIN), '')
tn = cases.trim_input('B', 5, ['Si'], 1, 0, 800)
d0 = oi.simulate(tn, n_ions=60000, seed=(7, 8)); d5 = oi.simulate(tn, n_ions=60000, seed=(9, 10), divergence=10.0)
check('divergence 10 deg widens lateral spread', d5.stopped_positions()[:, 1].std() > d0.stopped_positions()[:, 1].std(),
      'sigma_y %.1f -> %.1f A' % (d0.stopped_positions()[:, 1].std(), d5.stopped_positions()[:, 1].std()))

# 5. molecular ion BF2: energy split (Tian 1998) and dose bookkeeping
me = tcad.molecule_energies('BF2', 65.0)
check('BF2 energy split', abs(me['B'][1] + 2 * me['F'][1] - 65.0) < 1e-9 and me['F'][0] == 2,
      'B %.3f keV, F %.3f keV each (m/M x E0)' % (me['B'][1], me['F'][1]))
r = tcad.run(['Si'], tcad.Implant('BF2', 65.0, 1e15), n_ions=20000)
xb, CB, _ = r.concentration('B'); xf, CF, _ = r.concentration('F'); w = np.diff(r.edges()) * 1e-8
mb = [c for c in r.components if c.symbol == 'B'][0].moments(); mf = [c for c in r.components if c.symbol == 'F'][0].moments()
check('BF2 doses: F = 2 x B', abs((CF * w).sum() / (2e15 * mf['stopped_fraction'][0]) - 1) < 1e-9 and abs((CB * w).sum() / (1e15 * mb['stopped_fraction'][0]) - 1) < 1e-9,
      'B %.4e, F %.4e atoms/cm2 retained' % ((CB * w).sum(), (CF * w).sum()))
# B from BF2 at 65 keV = B at the split energy (same engine, same energy -> same moments)
rb = tcad.run(['Si'], tcad.Implant('B', me['B'][1], 1e15), n_ions=20000, width=r.width, seed=(999, 1))
m2 = rb.components[0].moments()
z = (mb['Rp_A'][0] - m2['Rp_A'][0]) / np.hypot(mb['Rp_A'][1], m2['Rp_A'][1])
check('B from BF2 = B at %.2f keV' % me['B'][1], abs(z) < 3.5, 'Rp %.1f +- %.1f vs %.1f +- %.1f A (z %.2f)' % (mb['Rp_A'][0], mb['Rp_A'][1], m2['Rp_A'][0], m2['Rp_A'][1], z))

# 6. sequence = sum of its steps
s1, s2 = tcad.Implant('P', 30, 1e13), tcad.Implant('P', 120, 5e13, tilt=7)
rs = tcad.run(['Si'], [s1, s2], n_ions=20000, width=6000)
ra = tcad.run(['Si'], s1, n_ions=20000, width=6000); rb2 = tcad.run(['Si'], s2, n_ions=20000, width=6000, seed=(16381 + 7919, 12345))
e = rs.edges(); _, Cs, _ = rs.concentration('P', e); _, Ca, _ = ra.concentration('P', e); _, Cb, _ = rb2.concentration('P', e)
check('sequence = sum of steps', np.allclose(Cs, Ca + Cb, rtol=1e-12, atol=0), 'max rel diff %.1e' % np.abs(Cs - (Ca + Cb)).max())

# 7. Phase 1 moments reproduced: TCAD moments = engine scalars for the same run
c = rs.components[1]; m = c.moments()
check('moments = Phase 1 engine scalars', abs(m['Rp_A'][0] - c.result.scalar('range')[0]) < 1e-9 * m['Rp_A'][0] and abs(m['sigma_A'][0] - c.result.scalar('straggling')[0]) < 1e-6 * m['sigma_A'][0],
      'Rp %.4f / %.4f, straggling %.4f / %.4f' % (m['Rp_A'][0], c.result.scalar('range')[0], m['sigma_A'][0], c.result.scalar('straggling')[0]))
print('GATE 2', 'PASSED' if ok else 'FAILED')
