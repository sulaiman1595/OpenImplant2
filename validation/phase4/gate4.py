"""Gate 3b/4a: oxide on the crystal and dose-dependent damage (statistical model of MCIMPL)."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
import numpy as np
from scipy import stats
import openimplant as oi
from openimplant import crystal as C, rng
from openimplant.engine import beam_directions
from openimplant.validation import cases
from openimplant.validation.compare import mean_err, std_err, pct_err, pm, pm_tail   # errors (R7); post-processing only
ok = True
def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print('%-4s %s | %s' % ('PASS' if cond else 'FAIL', name, detail), flush=True)
def info(name, detail):
    print('INFO %s | %s' % (name, detail), flush=True)

# 1. no oxide, no damage = the Phase 3a engine, ion for ion
a = C.simulate_si('As', 50, tilt=7, twist=30, n_ions=3200, thickness=4000)
b = C.implant_si('As', 50, 1e13, tilt=7, twist=30, n_ions=3200, depth=4000, damage=False)
check('implant_si without oxide and damage = simulate_si', np.array_equal(a.FIN, b.FIN), 'identical arrays')

# 2. vanishing dose = no damage (statistically)
c = C.implant_si('As', 50, 1e8, tilt=7, twist=30, n_ions=6400, depth=4000, seed=(5, 6))
d = C.implant_si('As', 50, 1e8, tilt=7, twist=30, n_ions=6400, depth=4000, damage=False, seed=(7, 8))
p = stats.ks_2samp(c.stopped_depths(), d.stopped_depths()).pvalue
check('dose 1e8: same depth distribution as without damage', p > 0.0027, 'KS p = %.3f; largest damage %.1e cm^-3' % (p, 2 * c.frenkel.max()))

# 3. fully amorphised crystal = amorphous engine
st = C.Setup('As', 50, 4000)
s = rng.default_seeds(0, 0); n = 6400
FIN, T, S = st.run(beam_directions(n, 7, 30)[:, :3], np.full(n, st.e0), s, 0, PD=np.ones(100))
xc = FIN[FIN[:, 4] == 0][:, 0]
ti = cases.trim_input('As', 50, ['Si'], 1, 7, 4000); ti.layers[0].density = 8 / C.A_SI**3 * 28.086 / 0.6022
xa = oi.simulate(ti, n_ions=20000).stopped_positions()[:, 0]
dv = xc.mean() / xa.mean() - 1
check('all partners placed at random = amorphous TRIM engine', abs(dv) < 0.05, 'mean depth %.1f vs %.1f A (%+.1f +- %.1f %%), straggling %.1f +- %.1f vs %.1f +- %.1f A' % (xc.mean(), xa.mean(), 100 * dv, 100 * np.hypot(mean_err(xc)[1] / xa.mean(), mean_err(xa)[1] * xc.mean() / xa.mean() ** 2), *std_err(xc), *std_err(xa)))

# 4. dose series: arsenic 50 keV, 7/30 deg
print('     As 50 keV 7/30: dose, amorphous layer(s) (A), mean depth, 99 % depth [ions deeper], 99.9 % depth [ions deeper], peak damage (rho_V+rho_I)/rho_a (no error: one damage profile per run)')
ser = {}
for dose in (1e12, 1e13, 5e13, 1e14, 2e14, 5e14, 2e15):
    r = C.implant_si('As', 50, dose, tilt=7, twist=30, n_ions=6400, depth=4000)
    x = r.stopped_depths(); ser[dose] = (r.amorphous_layers(), x.mean(), np.percentile(x, 99), np.percentile(x, 99.9), 2 * r.frenkel.max() / C.RHO_AMORPH, r)
    print('     %.0e  %-22s %s %s %s   %.2f   (%.0f s)' % (dose, str([(round(u), round(v)) for u, v in ser[dose][0]]), pm(mean_err(x)), pm_tail(pct_err(x, 99)), pm_tail(pct_err(x, 99.9)), ser[dose][4], r.seconds), flush=True)
check('channeling tail shrinks with dose', ser[2e15][3] < ser[1e12][3] and ser[5e14][2] < ser[1e13][2], '99.9 %% depth %.0f A at 1e12, %.0f A at 2e15 cm^-2' % (ser[1e12][3], ser[2e15][3]))
check('amorphous layer grows with dose', len(ser[1e13][0]) == 0 and len(ser[2e15][0]) > 0 and (len(ser[5e14][0]) == 0 or ser[2e15][0][-1][1] >= ser[5e14][0][-1][1]), 'none at 1e13; %s at 5e14; %s at 2e15' % (ser[5e14][0], ser[2e15][0]))
info('Tian 1998 for comparison', 'As 50 keV: amorphisation threshold about 1e14 cm^-2; at 5e14 the layer is 600 A (their model), 650 A (differential reflectometry)')
# batch convergence
r25 = C.implant_si('As', 50, 5e14, tilt=7, twist=30, n_ions=6400, depth=4000, n_batches=25)
r100 = C.implant_si('As', 50, 5e14, tilt=7, twist=30, n_ions=6400, depth=4000, n_batches=100)
info('dose steps 25 / default (400; 50 until 2026-11-15) / 100', 'amorphous layers %s / %s / %s; 99 %% depth %s / %s / %s A' % (r25.amorphous_layers(), ser[5e14][0], r100.amorphous_layers(), *(pm(pct_err(rr.stopped_depths(), 99), 0).strip() for rr in (r25, ser[5e14][5], r100))))

# 5. phosphorus and boron
print('     P 80 keV 7/30 and B 15 keV 7/30: dose, amorphous layer(s), 99 % depth [ions deeper]')
for ion, kev, depth, doses in (('P', 80, 8000, (1e14, 3e14, 5e14, 2e15)), ('B', 15, 4000, (1e13, 2e15, 8e15))):
    for dose in doses:
        r = C.implant_si(ion, kev, dose, tilt=7, twist=30, n_ions=6400, depth=depth)
        print('     %-2s %.0e  %-22s %s   peak damage %.2f of rho_a' % (ion, dose, str([(round(u), round(v)) for u, v in r.amorphous_layers()]), pm_tail(pct_err(r.stopped_depths(), 99)), 2 * r.frenkel.max() / C.RHO_AMORPH), flush=True)
info('Tian 1998 for comparison', 'P: threshold about 3e14 cm^-2; B: amorphous at about 7e15 cm^-2 (medium beam current)')

# 6. oxide on the crystal: on-axis boron 15 keV
print('     B 15 keV on axis (tilt 0), oxide thickness (A): entered crystal, stopped in oxide, backscattered, mean depth below the oxide, 99 % depth [ions deeper] (counts exact)')
ox = {}; oxe = {}
for t in (0, 15, 50, 200, 600):
    r = C.implant_si('B', 15, 1e12, tilt=0, twist=0, n_ions=6400, depth=4000, oxide=t, damage=False)
    F = r.FIN; x = F[(F[:, 4] == 0) & (F[:, 0] > t)][:, 0] - t
    ox[t] = x.mean()
    check_sum = len(F) == np.count_nonzero(F[:, 4] == 0) + np.count_nonzero(F[:, 4] == 1) + np.count_nonzero(F[:, 4] == 2)
    oxe[t] = mean_err(x)[1]
    print('     %4d  %5d %5d %5d  %s %s  %s' % (t, r.entered, np.count_nonzero((F[:, 4] == 0) & (F[:, 0] <= t)), np.count_nonzero(F[:, 4] == 1), pm(mean_err(x)), pm_tail(pct_err(x, 99)), 'all ions accounted for' if check_sum else 'ION COUNT MISMATCH'), flush=True)
    ok &= check_sum
check('oxide scatters ions out of the channel', ox[0] > ox[50] > ox[200], 'mean depth in the crystal %.0f +- %.0f A (bare), %.0f +- %.0f A (50 A oxide), %.0f +- %.0f A (200 A oxide)' % (ox[0], oxe[0], ox[50], oxe[50], ox[200], oxe[200]))
print('GATE 3b/4a', 'PASSED' if ok else 'FAILED')
