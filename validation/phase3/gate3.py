"""Gate 3a: crystal engine (perfect silicon crystal, no damage accumulation)."""
import sys, os, hashlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
import numpy as np
import openimplant as oi
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK
from openimplant.validation import cases
from openimplant.validation.compare import mean_err, std_err, pct_err, pm, pm_tail   # errors (R7); post-processing only
ok = True
def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print('%-4s %s | %s' % ('PASS' if cond else ('FAIL' if cond is False else 'INFO'), name, detail), flush=True)
def info(name, detail):
    print('INFO %s | %s' % (name, detail), flush=True)
def stats(r):
    s = r.S.sum(0); x = r.stopped()[:, 0]
    rate = s[CK.C_NCLOSE] / s[CK.C_PATH] / (r.info['atom_density_per_A3'] * np.pi * 0.25)
    return x, rate, rate / np.sqrt(max(s[CK.C_NCLOSE], 1)), s

# 1. thermal vibration amplitudes (Wittmann Table 3.1)
amp = [C.debye_amplitude(300.0, th, 28.086) for th in (645.0, 490.0, 450.0)]
check('Debye amplitudes at 300 K', np.allclose(amp, [0.065, 0.083, 0.090], atol=0.00065), 'computed %.4f %.4f %.4f A, table 0.065 0.083 0.090' % tuple(amp))
info('lattice', 'a = %.4f A, 8 atoms/cell, N = %.4e cm^-3 (Hoessinger Table 2.2 prints 5.02e22), nearest neighbour %.3f A' % (C.A_SI, 8 / C.A_SI**3 * 1e24, C.A_SI * np.sqrt(3) / 4))

# 2. energy balance and 3. every atom met once in a randomised lattice
r = C.simulate_si('B', 15, tilt=23, twist=17, n_ions=4000, thickness=20000, sigma_vib=1.0, pmax=C.A_SI)
parts, tot = r.energy_balance(); x, rate, rerr, s = stats(r)
check('energy balance', abs(tot - 15000) < 1e-6, 'nuclear %.1f + electronic %.1f + residual %.1f + carried out %.1f = %.6f eV of 15000' % (parts[0], parts[1] + parts[2], parts[3], parts[4], tot))
dens = s[CK.C_NCOLL] / s[CK.C_PATH] / (r.info['atom_density_per_A3'] * np.pi * r.info['pmax_A']**2)
check('randomised lattice: collision rates', abs(rate - 1) < 0.02 and abs(dens - 1) < 0.01, 'collisions closer than 0.5 A per unit path / (N pi p^2) = %.3f +- %.3f; atoms met per unit path / (N pi pmax^2) = %.4f' % (rate, rerr, dens))
rb = C.simulate_si('B', 15, tilt=7, twist=30, n_ions=1500, thickness=20000, pmax=C.A_SI, rules='mcimpl-as-read')
xb, rateb, _, _ = stats(rb)
info('thresholds of Hoessinger 4.4.1.2 as extracted', 'close-collision ratio %.2f, mean depth %s A at 7/30 deg: they lose close collisions here, not used' % (rateb, pm(mean_err(xb), 0).strip()))

# 4. randomised lattice against the amorphous engine (same ion, energy, tilt, density)
for ion, kev in (('B', 15), ('P', 30), ('As', 50)):
    rc = C.simulate_si(ion, kev, tilt=23, twist=17, n_ions=6000, thickness=20000, sigma_vib=1.0, pmax=C.A_SI)
    xc = rc.stopped()[:, 0]
    ti = cases.trim_input(ion, kev, ['Si'], 1, 23, 20000)
    ti.layers[0].density = 8 / C.A_SI**3 * 28.086 / 0.6022
    ra = oi.simulate(ti, n_ions=20000); xa = ra.stopped_positions()[:, 0]
    d = xc.mean() / xa.mean() - 1; e = np.hypot(xc.std() / np.sqrt(len(xc)) / xa.mean(), xa.std() / np.sqrt(len(xa)) / xa.mean())
    check('randomised lattice vs amorphous TRIM engine, %s %g keV' % (ion, kev), abs(d) < 0.08,
          'mean depth %.1f vs %.1f A (%+.1f +- %.1f %%), straggling %.1f +- %.1f vs %.1f +- %.1f A' % (xc.mean(), xa.mean(), 100 * d, 100 * e, *std_err(xc), *std_err(xa)))

# 5. channeling: tilt scan through the [100] axis (twist 30 deg), B 15 keV, 300 K
print('     tilt scan B 15 keV (twist 30): tilt, close-collision ratio, mean depth, 99 % depth [ions deeper] (A)')
scan = {}; scan_x = {}
for tilt in (0, 0.5, 1, 2, 3, 4, 5, 7, 10, 15):
    r = C.simulate_si('B', 15, tilt=tilt, twist=30, n_ions=3000, thickness=20000)
    x, rate, rerr, s = stats(r); scan[tilt] = (rate, x.mean(), np.percentile(x, 99)); scan_x[tilt] = x
    print('     %5.1f  %.3f +- %.3f  %s  %s' % (tilt, rate, rerr, pm(mean_err(x)), pm_tail(pct_err(x, 99))), flush=True)
check('[100] axial channeling dip', scan[0][0] < 0.5 and scan[0][1] > 1.6 * scan[10][1] and scan[10][0] > 0.9, 'on axis: close collisions %.2f of random, depth %.0f A; at 10 deg: %.2f, %.0f A' % (scan[0][0], scan[0][1], scan[10][0], scan[10][1]))
r110 = C.simulate_si('B', 15, tilt=45, twist=45, n_ions=3000, thickness=40000); x110, rate110, _, _ = stats(r110)
check('<110> channel deeper than <100> (path length)', x110.mean() / np.cos(np.pi / 4) > scan[0][1], 'beam along [110] (tilt 45, twist 45): close collisions %.2f, mean path %s A vs %s A along [100]' % (rate110, pm(mean_err(x110 / np.cos(np.pi / 4)), 0).strip(), pm(mean_err(scan_x[0]), 0).strip()))

# 6. temperature: more vibration, less channeling
tt = {}
for T in (77.0, 300.0, 900.0):
    r = C.simulate_si('B', 15, tilt=0, n_ions=3000, thickness=20000, temperature=T); x, rate, _, _ = stats(r); tt[T] = (r.info['sigma_vib_A'], rate, x.mean(), mean_err(x)[1])
check('temperature dependence of channeling', tt[77.0][2] > tt[300.0][2] > tt[900.0][2], ', '.join('%g K: sigma %.3f A, depth %.0f +- %.0f A' % (T, tt[T][0], tt[T][2], tt[T][3]) for T in tt))

# 7. thread independence
a = C.simulate_si('As', 30, tilt=7, twist=30, n_ions=640, thickness=20000, threads=1)
b = C.simulate_si('As', 30, tilt=7, twist=30, n_ions=640, thickness=20000, threads=2)
check('same result on 1 and 2 threads', np.array_equal(a.FIN, b.FIN) and np.array_equal(a.T, b.T), hashlib.sha256(a.FIN.tobytes()).hexdigest()[:16])

# 8. UNVERIFIED Hobler model: what its random stopping would be, against SRIM
print('     Hobler model (Wittmann Table 3.3), random stopping k_corr k_L sqrt(E) N / SRIM-2013:')
for ion, z in (('B', 5), ('P', 15), ('As', 33)):
    row = []
    for kev in (5, 20, 80, 300):
        r = C.simulate_si(ion, kev, n_ions=64, thickness=100)
        m1 = __import__('lunasrim').resolve_ion(ion)[1]
        se = C.HOBLER_SI[z][0] * C.lindhard_k(z, m1, 14) * np.sqrt(kev * 1000.0) * r.info['atom_density_per_A3']
        row.append('%g keV: %.2f' % (kev, se / r.info['srim_Se_eV_per_A_at_E0']))
    print('     %-2s  %s' % (ion, '   '.join(row)), flush=True)
print('     B 80 keV on axis (tilt 0), depth percentiles 50 / 90 / 99.9 % (A) [ions deeper]; Tian 1998 Fig. 10(b), SIMS at 1e13 cm^-2: profile ends near 7000-7500 A (read by eye)')
for label, kw in (('srim, non-local only', dict()), ('hobler f, eV', dict(stopping='hobler', hobler_column='f', hobler_energy_unit='eV', hobler_table='wittmann')),
                  ('hobler f, keV', dict(stopping='hobler', hobler_column='f', hobler_energy_unit='keV', hobler_table='wittmann')),
                  ('hobler a, eV', dict(stopping='hobler', hobler_column='a', hobler_energy_unit='eV', hobler_table='wittmann')),
                  ('hobler a, keV', dict(stopping='hobler', hobler_column='a', hobler_energy_unit='keV', hobler_table='wittmann'))):
    r = C.simulate_si('B', 80, tilt=0, n_ions=4000, thickness=60000, **kw); x = r.stopped()[:, 0]
    print('     %-22s %s  %s  %s' % (label, *(pm_tail(pct_err(x, q)) for q in (50, 90, 99.9))), flush=True)
print('GATE 3a', 'PASSED' if ok else 'FAILED')
