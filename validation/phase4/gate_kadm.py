"""Gate 4c: kinetic accumulative damage model (Tian et al. 1998) on the crystal engine."""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
import numpy as np
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK, kadm as KD
ok = True
def check(name, cond, detail):
    global ok
    ok &= bool(cond)
    print('%-4s %s | %s' % ('PASS' if cond else 'FAIL', name, detail), flush=True)
def info(name, detail):
    print('INFO %s | %s' % (name, detail), flush=True)
def ks(r):
    s = r.S.sum(0); return s, s[CK.C_KADM:CK.C_KADM + KD.NK]
# errors (R7), post-processing only: the windows are independent, so the jackknife groups
# are whole windows (S, T rows are per window because chunk = ions per window); depth
# percentiles get the order-statistic error and the number of ions beyond them.
from openimplant.validation.compare import jackknife, pct_err, pm_tail, amorph_err
def win_err(r, f, rows):
    """jackknife error over windows of f(stacked per-window rows)"""
    return jackknife(f, [rows[w:w + 1] for w in range(r.n_windows)])[1]


# 1. defect bookkeeping is exact
r = C.implant_kadm('As', 50, 1e14, n_windows=8, depth=3000)
s, k = ks(r)
units = s[CK.C_KFIN_I] + s[CK.C_KFIN_V] + 2 * k[KD.K_REC] + k[KD.K_SURF] + k[KD.K_BULK]
check('defects added = defects left + 2 x recombinations + lost at surface and back', units == k[KD.K_NADD] and k[KD.K_FULL] == 0 and k[KD.K_TRUNC] == 0,
      '%d = %d + %d + 2 x %d + %d + %d' % (k[KD.K_NADD], s[CK.C_KFIN_I], s[CK.C_KFIN_V], k[KD.K_REC], k[KD.K_SURF], k[KD.K_BULK]))
# 2. threads
a = C.implant_kadm('As', 50, 1e14, n_windows=4, depth=3000, threads=1)
b = C.implant_kadm('As', 50, 1e14, n_windows=4, depth=3000, threads=2)
check('same result on 1 and 2 threads', np.array_equal(a.T, b.T) and np.array_equal(a.FIN, b.FIN), '')
# 3. vanishing dose: no dechanneling compared with the perfect crystal
lo = C.implant_kadm('B', 15, 3e12, n_windows=2000, depth=4000, window_cells=20, seed=(3, 4))
pc = C.simulate_si('B', 15, tilt=7, twist=30, n_ions=lo.n_ions, thickness=4000, seed=(5, 6))
from scipy import stats
p = stats.ks_2samp(lo.stopped_depths(), pc.stopped[:, 0] if False else pc.stopped()[:, 0]).pvalue
check('low dose (one ion per window): same depths as the perfect crystal', p > 0.0027, 'KS p = %.3f, %d ions' % (p, lo.n_ions))

# 4. dose series
def series(ion, kev, depth, doses, nwin):
    print('     %s %g keV 7/30: dose, ions/window, amorphous to (A) [50 %% level], 99 %% depth (A) [ions deeper], remaining I and V per ion, I+V recombined / generated, s   (errors: jackknife over %d windows; amorphous depth: also bin rounding, bins of depth/100; 99 %% depth: order statistics, FEW = under 5 ions beyond it, error unreliable)' % (ion, kev, nwin))
    out = {}
    for d in doses:
        r = C.implant_kadm(ion, kev, d, n_windows=nwin, depth=depth)
        s, k = ks(r); x = r.stopped_depths()
        gen = k[KD.K_NADD] / 2
        out[d] = (r.amorphous_depth(), np.percentile(x, 99), r)
        nper = r.ions_per_window
        e_am = amorph_err(r.T, r.n_windows, r.binw, out[d][0])
        e_i = win_err(r, lambda a: a[:, CK.C_KFIN_I].sum() / (len(a) * nper), r.S)
        e_v = win_err(r, lambda a: a[:, CK.C_KFIN_V].sum() / (len(a) * nper), r.S)
        e_r = win_err(r, lambda a: a[:, CK.C_KADM + KD.K_REC].sum() / (a[:, CK.C_KADM + KD.K_NADD].sum() / 2), r.S)
        print('     %.0e %5d %6.0f +- %-3.0f %-22s %6.0f +- %-3.0f %6.0f +- %-3.0f   %.3f +- %.3f   %.0f' % (d, nper, out[d][0], e_am, pm_tail(pct_err(x, 99)), s[CK.C_KFIN_I] / r.n_ions, e_i, s[CK.C_KFIN_V] / r.n_ions, e_v, k[KD.K_REC] / gen, e_r, r.seconds), flush=True)
    return out
As = series('As', 50, 3000, (1e13, 3e13, 5e13, 1e14, 2e14, 5e14), 32)
P = series('P', 80, 6000, (1e14, 2e14, 3e14, 6e14, 1e15), 16)
B = series('B', 15, 3000, (1e15, 3e15, 7e15), 8)
check('As: amorphous layer grows with dose and tail shrinks', As[5e14][0] >= As[1e14][0] > 0 and As[5e14][1] < As[1e13][1], '')
info('Tian 1998 text', 'As 50 keV threshold about 1e14 cm^-2, 5e14 cm^-2: 600 A (UT-Marlowe) / 650 A (reflectometry); P threshold about 3e14; B amorphous at about 7e15 (medium current)')

# 5. sensitivity to choices that are not in the paper
for label, kw in (('amorphisation cell 3a', dict(amorph_cell=3.0)), ('flux 1e-5 A/cm^2', dict(flux=1e-5)), ('windows 20a', dict(window_cells=20))):
    pass
r20 = C.implant_kadm('As', 50, 5e14, n_windows=8, depth=3000, window_cells=20)
rfl = C.implant_kadm('As', 50, 5e14, n_windows=32, depth=3000, flux=1e-5)
ea = lambda rr: amorph_err(rr.T, rr.n_windows, rr.binw, rr.amorphous_depth())
info('sensitivity As 5e14', 'amorphous to %.0f +- %.0f A (10a windows), %.0f +- %.0f A (20a windows, 8 windows), %.0f +- %.0f A (flux 1e-5 A/cm^2 instead of 1e-3)' % (As[5e14][0], ea(As[5e14][2]), r20.amorphous_depth(), ea(r20), rfl.amorphous_depth(), ea(rfl)))
np.savez_compressed(os.path.join(here, 'kadm_series.npz'),
                    **{'%s_%g_%s' % (ion, d, nm): v for ion, ser in (('As', As), ('P', P), ('B', B)) for d, (am, p99, r) in ser.items()
                       for nm, v in (('amorph', r.amorphous_fraction()), ('I', r.per_cm3(6)), ('V', r.per_cm3(7)), ('x', r.stopped_depths()))})
print('GATE 4c', 'PASSED' if ok else 'FAILED')
