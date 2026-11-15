"""Phase 5c: amorphisation compared the way Tian et al. 1998 measured it (sect. IV), against the RBS
curves of Fig. 2(b) (As 50 keV, 7/30, 1e14 and 5e14 cm^-2; data/tian1998/fig2b_rbs_*.csv).

Tian: "we normalize the simulated interstitial profiles with respect to the amorphous concentration";
100 % = amorphous.  Thickness: "find the depth ... at which the percentage of amorphization is
decreasing most rapidly on a linear-linear plot. Next draw a line at this depth through the data and
extrapolate this line to the top of the graph" (100 %).
NOT stated in the paper: the value of "the amorphous concentration".  Two readings are reported:
  I/0.10N  interstitials / (10 % of the atom density)  (the critical point-defect density)
  I/0.05N  interstitials / (5 %): interstitials are half of the point defects at the critical density
and, for comparison, this code's own measure: the fraction of amorphous cells ('cells').
Edge line, the same for data and simulation (this code's reading of the procedure): least-squares
line through the falling edge between 85 % and 25 %, extrapolated to 100 %.
Errors: simulation: delete-one-window jackknife; data: scatter of the fit (standard error of the
100 % intercept) and the digitisation error of a point, in quadrature.
usage: python validation/phase5c/rbs_compare.py [windows]   (default 32)
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
nw = int(sys.argv[1]) if len(sys.argv) > 1 else 32
N = 8 / C.A_SI ** 3 * 1e24
DEPTH = 2000.0                                   # 100 bins of 20 A
logf = open(os.path.join(here, 'rbs_compare.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def edge_points(x, y):
    """points of the falling edge between 85 % and 25 %: from the last point >= 85 to the first < 25 after it"""
    hi = np.where(y >= 85.0)[0]
    if len(hi) == 0:
        return None
    i = hi[-1]; lo = np.where(y[i:] < 25.0)[0]
    j = i + (lo[0] if len(lo) else len(y) - 1 - i)
    return (x[i:j + 1], y[i:j + 1]) if j - i >= 2 else None


def thickness(x, y):
    """depth where the edge line reaches 100 %, slope (% per A); None if the curve never reaches 85 %"""
    e = edge_points(np.asarray(x), np.asarray(y))
    if e is None:
        return None
    b, a = np.polyfit(e[0], e[1], 1)
    return (100.0 - a) / b, b


def data_thickness(name):
    d = np.loadtxt(os.path.join(root, 'data', 'tian1998', name + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0])]
    m = (d[:, 1] <= 85.0) & (d[:, 1] >= 25.0)
    x, y = d[m, 0], d[m, 1]
    (b, a), cov = np.polyfit(x, y, 1, cov=True)
    t = (100.0 - a) / b
    g = np.array([-(100.0 - a) / b ** 2, -1.0 / b])           # d t / d(b, a)
    return t, float(np.sqrt(g @ cov @ g + d[0, 2] ** 2 + (d[0, 3] / b) ** 2)), b, int(m.sum())


def measures(r, rows=None):
    """amorphisation % profiles of a KADM result (optionally of a subset of windows)"""
    T = r.T if rows is None else r.T[rows]
    k = len(T); scale = k * r.window_area_cm2 * r.binw * 1e-8
    ic = T.sum(0)[6] / scale
    return {'I/0.10N': np.minimum(100.0 * ic / (0.10 * N), 100.0), 'I/0.05N': np.minimum(100.0 * ic / (0.05 * N), 100.0),
            'cells': 100.0 * T.sum(0)[8] / k}


log('RBS (Tian Fig. 2b, As 50 keV 7/30), edge line 85-25 % extrapolated to 100 %:')
rbs = {}
for dose, name in ((1e14, 'fig2b_rbs_1e14'), (5e14, 'fig2b_rbs_5e14')):
    t, e, b, n = data_thickness(name); rbs[dose] = (t, e)
    log('   %.0e: thickness %4.0f +- %-3.0f A, slope %.3f %%/A, %d points' % (dose, t, e, b, n))
log('   Tian text for 5e14: 600 A (UT-MARLOWE), 650 A (differential reflectometry)')
log('')
log('implant_kadm As 50 keV 7/30, %d windows, depth %.0f A: thickness (A) by measure; max %% where no edge reaches 85 %%' % (nw, DEPTH))
log('%-9s %-16s %-22s %-22s %-22s %s' % ('dose', 'model', 'I/0.10N', 'I/0.05N', 'cells', 'RBS'))
xc = (np.arange(100) + 0.5) * DEPTH / 100
for dose in (2e13, 5e13, 1e14, 2e14, 5e14):
    for opt in (False, True):
        r = C.implant_kadm('As', 50, dose, n_windows=nw, depth=DEPTH, amorphous_is_si=opt)
        full = measures(r); cells = []
        for key in ('I/0.10N', 'I/0.05N', 'cells'):
            t = thickness(xc, full[key])
            if t is None:
                cells.append('none (max %3.0f %%)' % full[key].max()); continue
            jk = []
            for w in range(nw):
                tw = thickness(xc, measures(r, [i for i in range(nw) if i != w])[key])
                jk.append(tw[0] if tw else np.nan)
            jk = np.array(jk); ok = np.isfinite(jk)
            err = np.sqrt((ok.sum() - 1) / ok.sum() * ((jk[ok] - jk[ok].mean()) ** 2).sum()) if ok.sum() > 1 else np.nan
            cells.append('%4.0f +- %-3.0f' % (t[0], err) + (' z %+5.1f' % ((t[0] - rbs[dose][0]) / np.hypot(err, rbs[dose][1])) if dose in rbs else ''))
        log('%-9.0e %-16s %-22s %-22s %-22s %s' % (dose, 'amorphous_is_si' if opt else 'as first coded', *cells, '%4.0f +- %.0f' % rbs[dose] if dose in rbs else '-'))
