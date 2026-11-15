"""Statistical comparison of two runs (openimplant.engine.Result) that were
tallied in units of the same number of ions.

Every test is a two-sample test of 'both runs sample the same distribution':

  scalars   ratio estimators (e.g. mean range = sum x / stopped ions).
            z = difference / standard error, the standard error from the
            scatter of the per-unit influence values of both runs (Welch).
            In addition an exact permutation test over the units.
  profiles  chi2 = sum over depth bins of (difference)^2 / variance, with
            the p-value from a permutation test over the units (depth bins
            of one ion are correlated, so the chi2 table is not used).
  positions two-sample Kolmogorov-Smirnov tests on x, y, z of the stopped
            ions (scipy.stats.ks_2samp).
"""
import numpy as np
from scipy import stats

from ..kernels import trim_kernel as K


def _full_units(res):
    """indices of complete units"""
    return np.where(res.chunk_ions == res.chunk)[0]


def _scalar_defs(res):
    """name -> (numerator per unit, denominator per unit)"""
    S, T = res.S, res.T
    n = res.chunk_ions
    stop = S[:, K.S_NSTOP]
    nel = res.target.nel
    d = {
        'range (A)': (S[:, K.S_X], stop),
        'lateral |y| (A)': (S[:, K.S_AY], stop),
        'radial (A)': (S[:, K.S_R], stop),
        '<x^2> (A^2)': (S[:, K.S_X2], stop),
        '<y^2> (A^2)': (S[:, K.S_Y2], stop),
        '<x^3> (A^3)': (S[:, K.S_X3], stop),
        'vacancies/ion': (S[:, K.S_VAC], n),
        'displacements/ion': (S[:, K.S_DISP], n),
        'replacements/ion': (S[:, K.S_REPL], n),
        'interstitials/ion': (S[:, K.S_INTER], n),
        'sputtered/ion': (S[:, K.S_SPUT], n),
        'backscattered fraction': (S[:, K.S_NBACK], n),
        'transmitted fraction': (S[:, K.S_NTRANS], n),
        'backscattered energy (eV/ion)': (S[:, K.S_EBACK], n),
        'transmitted energy (eV/ion)': (S[:, K.S_ETRANS], n),
        'ionization by ions (eV/ion)': (T[:, K.T_IONIZ_ION].sum(axis=1), n),
        'ionization by recoils (eV/ion)': (T[:, K.T_IONIZ_REC].sum(axis=1), n),
        'phonons by ions (eV/ion)': (T[:, K.T_PHON_ION].sum(axis=1), n),
        'phonons by recoils (eV/ion)': (T[:, K.T_PHON_REC].sum(axis=1), n),
        'energy to recoils (eV/ion)': (T[:, K.T_FIRST].sum(axis=1), n),
    }
    for i in range(1, nel + 1):
        d['sputtered atom %d /ion' % i] = (res.SP[:, 0, i], n)
        d['sputtered energy atom %d (eV/ion)' % i] = (res.SP[:, 1, i], n)
    return d


def _ratio_se(num, den):
    """ratio estimator sum(num)/sum(den) and its standard error (units)"""
    u = len(num)
    sd = den.sum()
    if sd <= 0:
        return np.nan, np.nan, 0
    m = num.sum() / sd
    infl = (num - m * den) / (sd / u)
    se = infl.std(ddof=1) / np.sqrt(u) if u > 1 else np.nan
    return m, se, int(np.count_nonzero(num))


def _perm_masks(ua, ub, nperm, rng):
    u = ua + ub
    r = rng.random((nperm, u))
    idx = np.argpartition(r, ua, axis=1)[:, :ua]
    m = np.zeros((nperm, u))
    np.put_along_axis(m, idx, 1.0, axis=1)
    return m


def compare(ref, fast, nperm_scalar=20000, nperm_profile=4000, seed=12345, min_events=10):
    """-> list of test records (dicts)"""
    if ref.chunk != fast.chunk:
        raise ValueError('both runs must use the same unit size')
    rng = np.random.default_rng(seed)
    ia, ib = _full_units(ref), _full_units(fast)
    ua, ub = len(ia), len(ib)
    out = []
    # ------------------------------------------------------------- scalars
    da, db = _scalar_defs(ref), _scalar_defs(fast)
    masks = _perm_masks(ua, ub, nperm_scalar, rng)
    for name in da:
        na, ea = da[name][0][ia], da[name][1][ia]
        nb, eb = db[name][0][ib], db[name][1][ib]
        ma, sa, ca = _ratio_se(na, ea)
        mb, sb, cb = _ratio_se(nb, eb)
        rec = {'kind': 'scalar', 'name': name, 'ref': ma, 'ref_se': sa, 'fast': mb, 'fast_se': sb,
               'z': np.nan, 'p': np.nan, 'p_perm': np.nan, 'tested': False}
        tot_events = np.count_nonzero(na) + np.count_nonzero(nb)
        if not (np.isfinite(ma) and np.isfinite(mb)) or tot_events == 0:
            rec['note'] = 'no events'
            out.append(rec)
            continue
        # permutation test of |ratio_A - ratio_B|
        num = np.concatenate([na, nb])
        den = np.concatenate([ea, eb])
        sna, sda = masks @ num, masks @ den
        snb, sdb = num.sum() - sna, den.sum() - sda
        ok = (sda > 0) & (sdb > 0)
        dperm = np.abs(sna[ok] / sda[ok] - snb[ok] / sdb[ok])
        dobs = abs(ma - mb)
        tol = 1e-12 * max(abs(ma), abs(mb), 1e-300)
        rec['p_perm'] = (1 + np.count_nonzero(dperm >= dobs - tol)) / (1 + len(dperm))
        if ca >= min_events and cb >= min_events and sa > 0 and sb > 0:
            rec['z'] = (mb - ma) / np.hypot(sa, sb)
            rec['p'] = 2 * stats.norm.sf(abs(rec['z']))
        else:
            rec['note'] = 'few events: permutation test only'
            rec['p'] = rec['p_perm']
            rec['z'] = np.sign(mb - ma) * stats.norm.isf(min(rec['p'], 1.0) / 2)
        rec['tested'] = True
        out.append(rec)
    # ------------------------------------------------------------ straggling (reported; tested through <x^2>)
    # ------------------------------------------------------------ profiles
    pm = _perm_masks(ua, ub, nperm_profile, rng)
    rows = ref.rows()
    for name, row in rows.items():
        xa = ref.T[ia, row, :] / ref.chunk
        xb = fast.T[ib, row, :] / fast.chunk
        x = np.concatenate([xa, xb])
        nz = np.count_nonzero(x, axis=0)
        var = x.var(axis=0, ddof=1)
        use = (nz >= max(20, 0.02 * (ua + ub))) & (var > 0)
        rec = {'kind': 'profile', 'name': name, 'bins': int(use.sum()), 'chi2': np.nan, 'p': np.nan,
               'tested': False, 'max_abs_z': np.nan}
        if use.sum() < 3:
            rec['note'] = 'too few populated bins'
            out.append(rec)
            continue
        x = x[:, use]
        v = var[use] * (1.0 / ua + 1.0 / ub)
        tot = x.sum(axis=0)
        sa_ = pm @ x
        dperm = sa_ / ua - (tot - sa_) / ub
        chi_perm = (dperm ** 2 / v).sum(axis=1)
        dobs = xa[:, use].mean(axis=0) - xb[:, use].mean(axis=0)
        chi = float((dobs ** 2 / v).sum())
        rec['chi2'] = chi
        rec['p'] = (1 + np.count_nonzero(chi_perm >= chi * (1 - 1e-12))) / (1 + len(chi_perm))
        rec['max_abs_z'] = float(np.abs(dobs / np.sqrt(v)).max())
        rec['tested'] = True
        out.append(rec)
    # ----------------------------------------------------------- positions
    pa, pb = ref.FIN, fast.FIN
    for st_code, label in ((0, 'stopped'), (1, 'backscattered'), (2, 'transmitted')):
        a = pa[pa[:, 4] == st_code]
        b = pb[pb[:, 4] == st_code]
        cols = (('x', 0), ('y', 1), ('z', 2)) if st_code == 0 else (('exit energy', 3), ('exit y', 1), ('exit z', 2))
        for cname, c in cols:
            rec = {'kind': 'ks', 'name': 'KS %s %s' % (label, cname), 'n_ref': len(a), 'n_fast': len(b),
                   'D': np.nan, 'p': np.nan, 'tested': False}
            if len(a) >= 30 and len(b) >= 30:
                k = stats.ks_2samp(a[:, c], b[:, c])
                rec['D'], rec['p'] = float(k.statistic), float(k.pvalue)
                rec['tested'] = True
            out.append(rec)
    return out


def summarize(records):
    """counts for the gate: tests, p below the 3-sigma and 4-sigma levels"""
    p3 = 2 * stats.norm.sf(3)
    p4 = 2 * stats.norm.sf(4)
    t = [r for r in records if r['tested']]
    n = len(t)
    n3 = sum(1 for r in t if r['p'] < p3)
    n4 = sum(1 for r in t if r['p'] < p4)
    prof_fail = sum(1 for r in t if r['kind'] == 'profile' and r['p'] < 0.001)
    return {'tests': n, 'beyond_3sigma': n3, 'beyond_4sigma': n4, 'expected_3sigma': n * p3,
            'profiles_below_0.001': prof_fail}


# ---------------------------------------------------------------------------
# Errors of single-run statistics (rule R7), used by the crystal gates.
# Delete-one-group jackknife, the same estimator as tcad._jackknife: for a statistic
# f of the pooled sample, se^2 = (g-1)/g sum_i (f_(i) - mean f_(.))^2 over the g
# groups left out one at a time.  Groups must be independent of each other:
#   - perfect crystal / statistical dose model: ions are independent (given the damage
#     profile), so `interleaved_groups` splits them by ion index modulo g;
#   - KADM: the windows are independent, the ions inside one window are not
#     (shared damage), so the groups are whole windows (`window_groups`).
# For percentiles the jackknife is the delete-d form (d = n/g ions per group), which is
# what makes it usable for a non-smooth statistic; its agreement with independent
# repeat runs is checked in validation/pc_run/error_check.py.

def jackknife(f, groups):
    """f(np.concatenate(groups)) and its delete-one-group jackknife standard error"""
    groups = [np.asarray(x) for x in groups]
    g = len(groups)
    full = f(np.concatenate(groups))
    vals = np.array([f(np.concatenate(groups[:i] + groups[i + 1:])) for i in range(g)])
    return full, np.sqrt((g - 1) / g * ((vals - vals.mean(axis=0)) ** 2).sum(axis=0))


def interleaved_groups(x, g=20):
    """split values of independent ions (in ion order) into g groups by index modulo g"""
    x = np.asarray(x)
    return [x[i::g] for i in range(g)]


def window_groups(FIN, n_windows, column=0):
    """stopped-ion values of FIN[:, column] per KADM window (ions of window w are rows
    w*nper ... (w+1)*nper-1, nper = len(FIN) / n_windows)"""
    nper = len(FIN) // n_windows
    out = []
    for w in range(n_windows):
        F = FIN[w * nper:(w + 1) * nper]
        out.append(F[F[:, 4] == 0][:, column])
    return out


def mean_pct(q):
    """statistic for jackknife(): q = None -> mean, else the q-th percentile (np.percentile)"""
    if q is None:
        return lambda x: x.mean()
    return lambda x: np.percentile(x, q)


def order_stat_err(x, q):
    """q-th percentile of x and a distribution-free 1-sigma error from order statistics:
    for independent values, the number of values below the true q-quantile is
    Binomial(n, q/100), so the ranks n p -+ sqrt(n p (1 - p)) bracket it with about 68 %
    probability; the error is half the distance between those two order statistics
    (interpolated as np.percentile does).  Needs independent values (not KADM windows at
    high dose, where ions of one window share their damage)."""
    x = np.asarray(x)
    n = len(x); p = q / 100.0
    d = np.sqrt(n * p * (1 - p)) / n * 100.0
    lo, hi = np.percentile(x, [max(q - d, 0.0), min(q + d, 100.0)])
    return np.percentile(x, q), 0.5 * (hi - lo)


def mean_err(x, g=20):
    """mean of independent values (computed as x.mean(), in the original order) and its
    jackknife error over g interleaved groups"""
    x = np.asarray(x)
    return x.mean(), jackknife(mean_pct(None), interleaved_groups(x, g))[1]


def pct_err(x, q):
    """(q-th percentile, order-statistic error, number of values beyond it)"""
    v, e = order_stat_err(x, q)
    return v, e, int(np.count_nonzero(np.asarray(x) > v))


def pm(ve, width=6):
    """'value +- error' for a (value, error[, ...]) tuple, in A to the nearest unit"""
    return '%*.0f +- %-3.0f' % (width, ve[0], ve[1])


def pm_tail(vek, width=6, few=5):
    """'value +- error [k]' with k = values beyond the percentile; marks k < few as unreliable"""
    return '%s [%d%s]' % (pm(vek, width).rstrip(), vek[2], ' FEW' if vek[2] < few else '')


def std_err(x, g=20):
    """standard deviation (straggling) of independent values (x.std(), original order) and
    its jackknife error over g interleaved groups"""
    x = np.asarray(x)
    return x.std(), jackknife(lambda v: v.std(), interleaved_groups(x, g))[1]


def amorph_crossing(rows, binw, level=0.5):
    """depth (A) where the window-averaged amorphous fraction (rows: per-window fractions on
    100 bins of width binw) first falls below `level`, interpolated linearly between bin
    centres; 0 if the first bin is below `level`.  A smooth stand-in for
    KadmResult.amorphous_depth (which returns the bin edge), used only for its error."""
    f = np.asarray(rows).mean(axis=0)
    if f[0] < level:
        return 0.0
    k = 0
    while k < 100 and f[k] >= level:
        k += 1
    if k == 100:
        return 100 * binw
    return (k - 0.5 + (f[k - 1] - level) / (f[k - 1] - f[k])) * binw


def amorph_err(T, n_windows, binw, value):
    """1-sigma error of KadmResult.amorphous_depth() (= `value`): jackknife over windows of
    the interpolated crossing (amorph_crossing), combined with the rounding of the gate value
    to the bin grid, variance binw^2 / 12 (uniform rounding error).  0 when `value` is 0
    (no amorphous layer at the surface: a yes / no outcome, not a depth).
    Checked against seed-to-seed spreads in validation/pc_run/error_check_amorph.log."""
    if value == 0:
        return 0.0
    rows = [T[w:w + 1, 8, :] for w in range(n_windows)]
    jk = jackknife(lambda a: amorph_crossing(a, binw), rows)[1]
    return float(np.sqrt(jk ** 2 + binw ** 2 / 12.0))
