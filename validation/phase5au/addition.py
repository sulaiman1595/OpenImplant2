"""Phase 5au, ADDITION after the result was seen: the same energy criterion WITHOUT its position dependence, i.e. one
threshold for all depths, e_c(T) at the damage maximum (eq. 5.2 with eq. 5.5), to see whether the misfit comes from
the position dependence (eqs. 5.3, 5.4) or from the threshold itself.  One seed per condition (the seed-to-seed
spread in thickness_ced.log is 0.0-0.5 nm).  Also: the threshold that would give each measured thickness.
usage: python validation/phase5au/addition.py
"""
import csv, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
PTS = [r for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'tian1998', 'fig3_thickness_points.csv')) if not l.startswith('#'))]
out = open(os.path.join(here, 'addition.log'), 'w', newline=chr(10))
def log(s):
    print(s, flush=True); out.write(s + chr(10))


def edge(z, q):
    i = int(np.argmax(q))
    if q[i] < 1.0:
        return np.nan
    j = i
    while j < len(q) and q[j] >= 1.0:
        j += 1
    return np.nan if j == len(q) else z[j - 1] + (q[j - 1] - 1.0) / (q[j - 1] - q[j]) * (z[j] - z[j - 1])


def needed(z, dep, t_nm):
    """deposited energy (eV per atom) at the measured depth, beyond the maximum: the uniform threshold that would give it"""
    i = int(np.argmax(dep)); zz = t_nm * 10.0
    return float(np.interp(zz, z[i:], dep[i:])) if zz > z[i] else np.nan


tmax = {}
for p in PTS:
    tmax[p['energy_keV']] = max(tmax.get(p['energy_keV'], 0.0), float(p['thickness_nm']))
log('Arsenic, 7/30, 300 K: thickness (nm) with ONE threshold e_c(T) taken at the damage maximum; and the threshold each measured point would need')
runs = {}; fit = [0, 0]
for p in PTS:
    key = (p['energy_keV'], p['dose_cm2'])
    if key not in runs:
        r = C.implant_si('As', float(key[0]), float(key[1]), tilt=7, twist=30, n_ions=25600, depth=50.0 * tmax[key[0]], seed=(0, 0))
        dep, ec = r.ced(300.0); runs[key] = (r.depth_grid, dep, float(ec[int(np.argmax(dep))]))
    z, dep, ec0 = runs[key]; m = float(p['thickness_nm']); t = edge(z, dep / ec0) / 10.0
    ok = np.isfinite(t) and abs(t - m) <= max(0.10 * m, float(p['reading_err_nm'])); fit[0] += bool(ok); fit[1] += 1
    log('%3s keV %5s %-3s measured %3.0f nm | uniform threshold %.0f eV/atom: %s%s | threshold needed for the measured value: %.0f eV/atom'
        % (key[0], key[1], p['technique'], m, ec0, 'no layer' if not np.isfinite(t) else '%.1f nm (%+.0f %%)' % (t, 100 * (t / m - 1)), ' F' if ok else '', needed(z, dep, m)))
log('uniform threshold: fitted %d of %d points' % tuple(fit))
